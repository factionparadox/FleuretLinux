#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
#
# qemu-boot.sh KERNEL — boot FleurInit as the real PID 1 under KERNEL in
# QEMU, with Fleuret's own rc scripts and a static busybox for a userland,
# then ask it to power off. Passes if it reached a login and went down in
# order. Needs qemu-system-x86_64, a static busybox, cpio and a C compiler
# that can link statically.
#
#   sh fleurinit/tests/qemu-boot.sh /boot/kernel

set -e
kernel=${1:?usage: qemu-boot.sh KERNEL}
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
bb=$(command -v busybox)
i=$(mktemp -d)
log=$(mktemp)
trap 'rm -rf "$i" "$i.gz"' EXIT

mkdir -p "$i/bin" "$i/usr/bin" "$i/usr/lib/fleurinit" "$i/etc/rc.d" "$i/etc/defaults" \
	"$i/dev" "$i/proc" "$i/sys" "$i/run" "$i/tmp" "$i/var/log"
for p in fleurinit halt; do cc -O2 -static -o "$i/usr/lib/fleurinit/$p" "$repo/fleurinit/$p.c"; done
cc -O2 -static -o "$i/usr/bin/rcorder" "$repo/fleurinit/rcorder.c"
cp "$repo/fleurinit/shutdown" "$i/usr/lib/fleurinit/"
for t in poweroff reboot; do ln -s halt "$i/usr/lib/fleurinit/$t"; done
for t in halt poweroff reboot shutdown; do ln -s "/usr/lib/fleurinit/$t" "$i/usr/bin/$t"; done
cp "$bb" "$i/bin/busybox"
for a in $("$bb" --list); do
	[ -e "$i/usr/bin/$a" ] || [ -e "$i/bin/$a" ] || ln -s busybox "$i/bin/$a"
done
cp "$repo/rc/rc" "$repo/rc/rc.subr" "$repo/rc/rc.shutdown" "$repo/rc/rc.final" "$repo/rc/rc.conf" "$i/etc/"
cp "$repo/rc/defaults.rc.conf" "$i/etc/defaults/rc.conf"
cp "$repo"/rc/rc.d/* "$i/etc/rc.d/"
cp "$repo/rc/service" "$repo/rc/sysrc" "$i/usr/bin/"
echo "ttyS0  \"/bin/sh -c 'echo LOGIN-ON-ttyS0; exec sleep 1000'\"  vt100  on" > "$i/etc/ttys"
cat > "$i/etc/rc.local" <<'EOT'
#!/bin/sh
echo "RC-LOCAL pid1=$(readlink /proc/1/exe) host=$(hostname) lo=$(cat /sys/class/net/lo/operstate)"
(trap 'echo STRAGGLER-GOT-TERM > /dev/console; exit 0' TERM; while :; do sleep 1; done) &
(sleep 5; shutdown -h now) &
EOT
chmod 755 "$i/etc/rc.local"
# rc.final here only reports: there is no disk to put away
# shellcheck disable=SC2016
printf '#!/bin/sh\necho "RC-FINAL $1 with $(ls -d /proc/[0-9]* | wc -l) tasks left, kernel threads included" > /dev/console\n' > "$i/etc/rc.final"
(cd "$i" && find . | cpio -o -H newc --quiet | gzip -1 > "$i.gz")

timeout 600 qemu-system-x86_64 -m 1024 -nographic -no-reboot -kernel "$kernel" -initrd "$i.gz" \
	-append "console=ttyS0 rdinit=/usr/lib/fleurinit/fleurinit panic=-1 loglevel=4" > "$log" 2>&1 || true

fail=0
n=0
for want in "FleurInit" "RC-LOCAL pid1=/usr/lib/fleurinit/fleurinit host=fleuret lo=unknown" \
            "LOGIN-ON-ttyS0" "standing down" "STRAGGLER-GOT-TERM" "RC-FINAL poweroff" "reboot: Power down"; do
	line=$(grep -an -- "$want" "$log" | head -1 | cut -d: -f1)
	if [ -z "$line" ]; then echo "MISSING: $want"; fail=1
	elif [ "$line" -lt "$n" ]; then echo "OUT OF ORDER: $want"; fail=1
	else n=$line; echo "ok  $want"; fi
done
grep -a "RC-FINAL" "$log" | tr -d '\r'
[ $fail -eq 0 ] && { echo "PASS"; rm -f "$log"; exit 0; }
echo "FAIL: full log in $log"
exit 1
