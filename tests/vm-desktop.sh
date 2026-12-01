#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# tests/vm-desktop.sh — boot the image forge has built in a QEMU VM with a
# virtual GPU: FleurInit as PID 1, the rc scripts, then MangoWM with a
# Quickshell test panel on it. Writes a screenshot and the serial log to
# out/. No KVM needed (it is just slower without).
#
#   sudo tests/vm-desktop.sh            the stack: MangoWM and a test panel, as root
#   sudo tests/vm-desktop.sh session    the live session: the live user is logged
#                                       in on tty1 and the desktop starts by itself;
#                                       then the shell's launcher and lock are tried
#
# Wants: forge's bootstrap, packages and salle stages done (the root must
# hold fleurinit, fleuret-rc, mangowc, quickshell, dbus, seatd, mesa and a
# font), and on the host qemu-system-x86_64, e2fsprogs and python3 (with
# Pillow, for the PNG).

set -euo pipefail
REPO="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
. "$REPO/forge.d/config"
[ -f "$REPO/forge.local" ] && . "$REPO/forge.local"
. "$REPO/forge.d/lib.sh"
need qemu-system-x86_64 mke2fs debugfs python3
[ "$(id -u)" -eq 0 ] || die "needs root (it reads the image root)"
mountpoint -q "$ROOTFS/proc" && die "the image root is in use (a forge stage is running?)"
for f in usr/lib/fleurinit/fleurinit etc/rc.subr usr/bin/mango usr/bin/qs usr/bin/seatd usr/bin/dbus-daemon; do
	[ -e "$ROOTFS/$f" ] || [ -L "$ROOTFS/$f" ] || die "the image root has no /$f yet"
done

mode=${1:-stack}
case $mode in stack|session) ;; *) die "usage: vm-desktop.sh [stack|session]" ;; esac
if [ $mode = session ]; then
	for f in usr/bin/fleuret-session usr/bin/swaybg usr/bin/salut usr/bin/fleuret-shell etc/rc.d/live; do
		[ -e "$ROOTFS/$f" ] || die "the image root has no /$f yet"
	done
fi
name=vm-$([ $mode = stack ] && echo desktop || echo session)

mkdir -p "$OUT"
T=$(mktemp -d "$WORK/vm.XXXXXX")
trap 'rm -rf "$T"' EXIT
img=$T/root.img log=$OUT/$name.log

msg "making a disk image of the root"
used=$(du -sm --exclude=./proc --exclude=./sys "$ROOTFS" | cut -f1)
mke2fs -q -t ext4 -L fleuret -d "$ROOTFS" "$img" "$((used + used / 4 + 1024))M"

# The test's own files go into the image only, never into the root.
cat > "$T/rc.local" <<'EOT'
#!/bin/sh
setsid /root/vm-guest.sh &
EOT
{
	put() { echo "rm $2"; echo "write $1 $2"; echo "sif $2 mode $3"; }
	put "$T/rc.local" /etc/rc.local 0100755
	if [ $mode = stack ]; then
		for d in /etc/mango /usr/share/fleuret /usr/share/fleuret/mango /usr/share/backgrounds /usr/share/backgrounds/fleuret; do
			echo "mkdir $d"
		done
		put "$REPO/tests/vm/guest.sh" /root/vm-guest.sh 0100755
		put "$REPO/tests/vm/shell.qml" /root/shell.qml 0100644
		put "$REPO/desktop/mango/fleuret.conf" /etc/mango/config.conf 0100644
		put "$REPO/desktop/mango/cour.conf" /usr/share/fleuret/mango/cour.conf 0100644
		put "$REPO/desktop/mango/garde.conf" /usr/share/fleuret/mango/garde.conf 0100644
		put "$REPO/art/png/wallpaper-cour-1080p.png" /usr/share/backgrounds/fleuret/wallpaper-cour-1080p.png 0100644
	else
		put "$REPO/tests/vm/guest-session.sh" /root/vm-guest.sh 0100755
		put "$REPO/tests/vm/tray-item.py" /root/tray-item.py 0100755
	fi
} > "$T/debugfs.cmd"
debugfs -w -f "$T/debugfs.cmd" "$img" >/dev/null 2>&1

kernel=$ROOTFS/boot/kernel-stable
[ -f "$kernel" ] || kernel=$ROOTFS/boot/kernel
accel=tcg; [ -w /dev/kvm ] && accel=kvm
live=; [ $mode = session ] && live=' live'
# The session test gets a network card and a sound card, so that the
# shell's network and sound have something real behind them (the guest
# adds a battery and a Wi-Fi radio itself, from the kernel's test modules).
hardware=
if [ $mode = session ]; then
	# a USB stick, formatted and labelled, that the guest asks to have put in
	truncate -s 64M "$T/stick.img"; mke2fs -q -t ext4 -L CLEF "$T/stick.img"
	hardware="-nic user,model=virtio-net-pci -audiodev none,id=snd -device intel-hda -device hda-duplex,audiodev=snd -device qemu-xhci -drive if=none,id=stick,file=$T/stick.img,format=raw"
fi
msg "booting (accel: $accel); the serial log is $log"
: > "$log"
qemu-system-x86_64 -M q35,accel=$accel -m 3072 -smp 2 -display none -no-reboot \
	-kernel "$kernel" \
	-append "root=/dev/sda rw console=tty0 console=ttyS0 init=/usr/lib/fleurinit/fleurinit loglevel=4$live" \
	-drive "file=$img,format=raw" -device virtio-vga $hardware \
	-serial "file:$log" -monitor "unix:$T/mon,server,nowait" &
qemu=$!

limit=${VM_TIMEOUT:-2100} t=0 shots_done=0 keys_sent=0 mon_sent=0
while kill -0 $qemu 2>/dev/null; do
	# the guest asks for a screenshot with a line "VM-SHOT name"
	shots_seen=$(grep -ac "^VM-SHOT " "$log" || true)
	while [ "$shots_done" -lt "$shots_seen" ]; do
		shots_done=$((shots_done + 1))
		what=$(grep -a "^VM-SHOT " "$log" | sed -n "${shots_done}p" | tr -d '\r' | cut -d' ' -f2)
		python3 - "$T/mon" "$T/shot.ppm" "$OUT/$name-$what.png" <<'EOP'
import socket, sys, time
mon, ppm, png = sys.argv[1:]
s = socket.socket(socket.AF_UNIX); s.connect(mon); time.sleep(0.5); s.recv(65536)
s.sendall(("screendump %s\n" % ppm).encode()); time.sleep(4); s.close()
from PIL import Image
Image.open(ppm).save(png)
EOP
		msg "screenshot: $OUT/$name-$what.png"
	done
	# the guest asks for key presses with lines "VM-KEYS key key ..."
	keys_seen=$(grep -ac "^VM-KEYS " "$log" || true)
	while [ "$keys_sent" -lt "$keys_seen" ]; do
		keys_sent=$((keys_sent + 1))
		# shellcheck disable=SC2046
		python3 - "$T/mon" $(grep -a "^VM-KEYS " "$log" | sed -n "${keys_sent}p" | tr -d '\r' | cut -d' ' -f2-) <<'EOP'
import socket, sys, time
s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); time.sleep(0.5); s.recv(65536)
for key in sys.argv[2:]:
    s.sendall(("sendkey %s\n" % key).encode()); time.sleep(0.4)
s.close()
EOP
	done
	# and for a word to QEMU itself (plugging something in) with "VM-MON command"
	mon_seen=$(grep -ac "^VM-MON " "$log" || true)
	while [ "$mon_sent" -lt "$mon_seen" ]; do
		mon_sent=$((mon_sent + 1))
		python3 - "$T/mon" "$(grep -a "^VM-MON " "$log" | sed -n "${mon_sent}p" | tr -d '\r' | cut -d' ' -f2-)" <<'EOP'
import socket, sys, time
s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); time.sleep(0.5); s.recv(65536)
s.sendall((sys.argv[2] + "\n").encode()); time.sleep(1); s.close()
EOP
	done
	sleep 2; t=$((t + 2))
	if [ $t -ge "$limit" ]; then warn "the VM took more than $limit s; stopping it"; kill $qemu; break; fi
done
wait $qemu 2>/dev/null || true

grep -a "^VM:" "$log" | tr -d '\r' || true
fail=0
if [ $mode = stack ]; then
	wants=("VM: pid1 /usr/lib/fleurinit/fleurinit" "VM: mango up" "VM: panel up" "VM: mango still running" "VM: xwayland ok" "reboot: Power down")
else
	wants=("VM: pid1 /usr/lib/fleurinit/fleurinit" "VM: mango up as fleuret" "Type=wayland Active=yes" "VM: runtime dir /run/user/" "VM: wallpaper up" "VM: salut still running" "VM: shell up" "VM: network filaire" "VM: wifi card found" "VM: sound card found" "VM: battery found" "VM: profile set" "VM: launcher true" "VM: cabinet true" "VM: session menu true" "VM: capture taken" "VM: clipboard kept the text" "VM: clipboard kept the picture" "VM: clipboard panel true" "VM: tray menu true" "VM: tray menu row taken" "VM: idle lock off for the test" "VM: power: sleep true" "of a processor: still" "VM: economy: mango draws plainly" "VM: zram swap on" "VM: time service running" "VM: held polkit in place" "VM: display scaled to 2" "VM: the shell knows the scale" "VM: display back to its own scale" "VM: screen sleeps and wakes" "VM: usb stick mounted" "VM: shell came back" "VM: after the shell died locked: locked true" "VM: xwayland asleep" "VM: xwayland woke for an X program" "VM: polkit agent yes" "VM: lock true" "VM: wrong password: locked true" "VM: right password: locked false" "VM: mango still running" "reboot: Power down")
fi
for want in "${wants[@]}"; do
	grep -aq -- "$want" "$log" || { warn "missing: $want"; fail=1; }
done
[ "$shots_done" -gt 0 ] || fail=1
[ $fail -eq 0 ] && msg "PASS" || { warn "FAIL (see $log)"; exit 1; }
