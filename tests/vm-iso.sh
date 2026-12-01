#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# tests/vm-iso.sh [bios|uefi] — the whole way from the ISO to an
# installed system, in a VM.
#
#   1. boots out/Fleuret-*.iso through its own boot loader (ISOLINUX for
#      bios, GRUB for uefi) with a blank 16 GB disk beside it
#   2. waits for the live desktop and takes its picture
#   3. opens a terminal in the live session and has salut-backend install onto
#      the blank disk: the same steps the installer's window asks for
#   4. boots that disk on its own, and checks that FleurInit is PID 1,
#      the new user is logged in, and MangoWM and the shell are up
#
# Nothing in the ISO knows it is being tested. The commands come in on
# a third, raw disk that the live user runs with one typed line, and the
# answers go out on the serial port. Without KVM this takes most of an
# hour. Pictures and logs land in out/.
set -eu
REPO=$(cd "$(dirname "$0")/.." && pwd)
mode=${1:-bios}
case $mode in bios|uefi) ;; *) sed -n '3,19p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;; esac
OUT=$REPO/out
iso=$(ls -t "$OUT"/Fleuret-*.iso 2>/dev/null | head -n 1)
[ -n "$iso" ] || { echo "no ISO in out/: run ./forge iso first" >&2; exit 1; }
msg() { printf '\033[1;33m⚜\033[0m %s\n' "$*"; }
warn() { printf '\033[1;31m!\033[0m %s\n' "$*" >&2; }
for tool in qemu-system-x86_64 python3; do
	command -v $tool >/dev/null || { warn "$tool is needed"; exit 1; }
done

T=$(mktemp -d "${TMPDIR:-/var/tmp}/fleuret-iso.XXXXXX")
trap 'kill $qemu 2>/dev/null || true; rm -rf "$T"' EXIT
qemu=0
disk=$T/disk.img
# DISK=file boots an already installed disk again and skips the installation;
# KEEP_DISK=file keeps a copy of the freshly installed one
if [ -n "${DISK:-}" ]; then disk=$DISK; else truncate -s 16G "$disk"; fi
log1=$OUT/vm-iso-$mode-live.log log2=$OUT/vm-iso-$mode-installed.log
accel=tcg; [ -w /dev/kvm ] && accel=kvm
slow=1; [ $accel = tcg ] && slow=6

firmware=()
if [ $mode = uefi ]; then
	code=; for f in /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd /usr/share/edk2/x64/OVMF_CODE.4m.fd; do
		[ -f "$f" ] && { code=$f; break; }
	done
	[ -n "$code" ] || { warn "no OVMF firmware found"; exit 1; }
	cp "${code/CODE/VARS}" "$T/vars.fd"
	firmware=(-drive "if=pflash,format=raw,readonly=on,file=$code" -drive "if=pflash,format=raw,file=$T/vars.fd")
fi

# What the live user is to run: an installation, then a note left on
# the new system so that its first boot reports back.
cat > "$T/orders.sh" <<'EOF'
#!/bin/sh
exec > /dev/ttyS0 2>&1
echo "ISO: desktop $(pgrep -u fleuret -x mango >/dev/null && echo up || echo DOWN), shell $(pgrep -u fleuret -x qs >/dev/null && echo up || echo DOWN)"
echo "ISO: firmware $([ -d /sys/firmware/efi ] && echo uefi || echo bios), root on $(findmnt -no FSTYPE /)"
echo "ISO: time service $(piquet status 2>/dev/null | grep 'timesyncd.service' | awk '{print $3}'), zram $(grep -c zram0 /proc/swaps)"
echo "ISO: compiler $(command -v gcc >/dev/null && echo PRESENT || echo left out)"
cat > /tmp/salut.json <<EOC
{"disk": "/dev/vda", "mode": "erase", "filesystem": "ext4", "swap_gb": 1,
 "hostname": "essai", "keymap": "uk", "timezone": "Europe/London", "locale": "en_GB.UTF-8",
 "theme": "garde",
 "user": {"name": "louis", "full_name": "Louis", "password": "lys1715", "admin": true, "autologin": true}}
EOC
/usr/lib/salut/salut-backend /tmp/salut.json | grep -v "^@log   " | sed 's/^/SALUT: /'
mkdir -p /mnt/new && mount LABEL=fleuret /mnt/new || { echo "ISO: the new system cannot be mounted"; poweroff; exit; }
cat > /mnt/new/etc/rc.local <<'EOT'
#!/bin/sh
# left by tests/vm-iso.sh: report the first boot on the serial port
(
	n=0; until pgrep -x qs >/dev/null || [ $n -ge 240 ]; do sleep 2; n=$((n + 1)); done
	sleep 20
	exec > /dev/ttyS0 2>&1
	echo "INSTALLED: pid1 $(cat /proc/1/comm), host $(hostname)"
	echo "INSTALLED: session of $(ps -o user= -C mango | head -n 1 | tr -d ' ')"
	echo "INSTALLED: mango $(pgrep -x mango >/dev/null && echo up || echo DOWN), shell $(pgrep -x qs >/dev/null && echo up || echo DOWN)"
	echo "INSTALLED: dress $(cat /home/louis/.config/fleuret/theme 2>/dev/null)"
	echo "INSTALLED: swap $(swapon --noheadings --show=NAME | tr '\n' ' ')"
	echo "INSTALLED: live helpers $(command -v salut >/dev/null && echo STILL THERE || echo gone)"
	echo "INSTALLED: network $(nmcli -t -f STATE general 2>/dev/null)"
	echo "INSTALLED: time service $(piquet status 2>/dev/null | grep 'timesyncd.service' | awk '{print $3}'), zram $(grep -c zram0 /proc/swaps), scale $(su louis -c 'XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0 fleuret-display list' 2>/dev/null | head -n 1)"
	echo "INSTALLED: boot ready at $(tail -n 1 /run/fleuret/boot.times | cut -d' ' -f1)"
	echo "INSTALLED-SHOT"
	sleep 25
	echo "INSTALLED: done"
	poweroff
) &
EOT
chmod 755 /mnt/new/etc/rc.local
umount /mnt/new
echo "ISO: done"
poweroff
exit
EOF
truncate -s 1M "$T/orders.img"
dd if="$T/orders.sh" of="$T/orders.img" conv=notrunc status=none

mon() { python3 - "$T/mon" "$@" <<'EOP'
import socket, sys, time
KEY = {" ": "spc", "-": "minus", ".": "dot", "/": "slash", "\n": "ret"}
s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); time.sleep(0.5); s.recv(65536)
what, arg = sys.argv[2], sys.argv[3]
if what == "shot":
    s.sendall(("screendump %s.ppm\n" % arg).encode()); time.sleep(4)
    from PIL import Image
    Image.open(arg + ".ppm").save(arg)
elif what == "key":
    s.sendall(("sendkey %s\n" % arg).encode()); time.sleep(1)
else:
    for ch in arg:
        s.sendall(("sendkey %s\n" % KEY.get(ch, ch)).encode()); time.sleep(0.3)
s.close()
EOP
}
shot() { mon shot "$T/$1.png" && mv "$T/$1.png" "$OUT/vm-iso-$mode-$1.png" && msg "picture: out/vm-iso-$mode-$1.png"; }
# wait_for LOG PATTERN SECONDS
wait_for() {
	local t=0
	until grep -aq -- "$2" "$1" 2>/dev/null; do
		# the machine may have said it and gone: look once more before giving up
		kill -0 $qemu 2>/dev/null || { sleep 2; grep -aq -- "$2" "$1" 2>/dev/null; return; }
		sleep 5; t=$((t + 5)); [ $t -ge "$3" ] && return 1
	done
	return 0
}

if [ -z "${DISK:-}" ]; then
# ------------------------------------------------------------ the live medium
msg "booting $(basename "$iso") ($mode, accel: $accel)"
: > "$log1"
qemu-system-x86_64 -M q35,accel=$accel -m 3072 -smp 2 -display none -no-reboot "${firmware[@]}" \
	-cdrom "$iso" -boot d \
	-drive "file=$disk,format=raw,if=virtio" \
	-drive "file=$T/orders.img,format=raw,if=none,id=orders" -device ide-hd,drive=orders \
	-device virtio-vga -nic user,model=virtio-net-pci \
	-serial "file:$log1" -monitor "unix:$T/mon,server,nowait" &
qemu=$!
sleep 6; shot loader
msg "waiting for the live desktop"
sleep $((90 * slow))
shot live
# a terminal in the live session (Super+Return), and one typed line
mon key meta_l-ret; sleep $((15 * slow))
mon keys "sudo sh /dev/sda
"
if ! wait_for "$log1" "ISO: desktop" $((200 * slow)); then
	shot stuck; warn "the live session never answered; see out/vm-iso-$mode-stuck.png"; exit 1
fi
msg "installing onto the blank disk"
wait_for "$log1" "ISO: done" $((600 * slow)) || warn "the installation did not finish in time"
t=0; while kill -0 $qemu 2>/dev/null && [ $t -lt 180 ]; do sleep 3; t=$((t + 3)); done
kill $qemu 2>/dev/null || true; wait $qemu 2>/dev/null || true
grep -a "^ISO:\|^SALUT: @\(done\|error\)" "$log1" | tr -d '\r' || true

[ -n "${KEEP_DISK:-}" ] && cp --sparse=always "$disk" "$KEEP_DISK"
fi

# ------------------------------------------------------------ the installed disk
msg "booting the installed disk"
: > "$log2"
# no -no-reboot here: UEFI firmware resets the machine once on finding
# its boot entries changed, and that must not end the test
qemu-system-x86_64 -M q35,accel=$accel -m 3072 -smp 2 -display none "${firmware[@]}" \
	-drive "file=$disk,format=raw,if=virtio" \
	-device virtio-vga -nic user,model=virtio-net-pci \
	-serial "file:$log2" -monitor "unix:$T/mon,server,nowait" &
qemu=$!
sleep 12; shot installed-loader || true
if wait_for "$log2" "INSTALLED-SHOT" $((200 * slow)); then shot installed; fi
wait_for "$log2" "INSTALLED: done" 120 || true
kill $qemu 2>/dev/null || true; wait $qemu 2>/dev/null || true
grep -a "INSTALLED:" "$log2" | tr -d '\r' || true

fail=0
want() { grep -aq -- "$2" "$1" || { warn "missing: $2"; fail=1; }; }
if [ -z "${DISK:-}" ]; then
want "$log1" "ISO: desktop up, shell up"
want "$log1" "ISO: firmware $mode"
want "$log1" "SALUT: @done"
fi
want "$log2" "INSTALLED: pid1 fleurinit, host essai"
want "$log2" "INSTALLED: session of louis"
want "$log2" "INSTALLED: mango up, shell up"
want "$log2" "INSTALLED: dress garde"
want "$log2" "INSTALLED: swap .*/swapfile"
want "$log2" "INSTALLED: live helpers gone"
if [ $fail = 0 ]; then msg "PASS"; else warn "FAIL"; exit 1; fi
