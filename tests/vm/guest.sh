#!/bin/sh
# Runs inside the VM, started from /etc/rc.local. Reports on the serial
# console; the host script reads the lines that start with "VM:".
exec > /dev/ttyS0 2>&1
say() { echo "VM: $*"; }
waitfor() { n=0; until eval "$1" || [ $n -ge "$2" ]; do sleep 1; n=$((n + 1)); done; eval "$1"; }

say "pid1 $(readlink /proc/1/exe)"
waitfor '[ -e /dev/dri/card0 ]' 60
say "gpu $(basename "$(readlink /sys/class/drm/card0/device/driver 2>/dev/null)" 2>/dev/null)"
for s in dbus elogind piquet; do say "service $s: $(service $s status 2>&1 | head -1)"; done
say "enabled: $(service -e | sed 's|.*/||' | tr '\n' ' ')"

export HOME=/root XDG_RUNTIME_DIR=/run/user/0 LIBSEAT_BACKEND=seatd
mkdir -p "$XDG_RUNTIME_DIR" && chmod 700 "$XDG_RUNTIME_DIR"
seatd -g root > /tmp/seatd.log 2>&1 &
waitfor '[ -S /run/seatd.sock ]' 20

mango -c /etc/mango/config.conf > /tmp/mango.log 2>&1 &
mango=$!
if waitfor 'ls "$XDG_RUNTIME_DIR"/wayland-*.lock >/dev/null 2>&1' 120 && kill -0 $mango 2>/dev/null; then
	WAYLAND_DISPLAY=$(basename "$(ls "$XDG_RUNTIME_DIR"/wayland-*.lock | head -1)" .lock)
	export WAYLAND_DISPLAY
	say "mango up on $WAYLAND_DISPLAY"
	QT_QPA_PLATFORM=wayland QT_QUICK_BACKEND=software qs -p /root/shell.qml > /tmp/qs.log 2>&1 &
	qs=$!
	if waitfor 'grep -q FLEURET-PANEL-UP /tmp/qs.log' 180; then say "panel up"; else say "panel FAILED"; fi
	sleep 20                      # let the software renderer finish the frame
	echo "VM-SCREENSHOT-NOW"
	sleep 30
	kill -0 $mango 2>/dev/null && say "mango still running"
	kill $qs $mango 2>/dev/null
else
	say "mango FAILED"
fi
say "mango log: $(grep -ci error /tmp/mango.log) error lines"
grep -i "error" /tmp/mango.log | head -8 | sed 's/^/VM:   /'
if grep -q "Xwayland startup failed" /tmp/mango.log; then
	say "xwayland FAILED: $(grep -A3 'Fatal server error' /tmp/mango.log | tr '\n' ' ')"
else
	say "xwayland ok"
fi
sed 's/\x1b\[[0-9;]*m//g' /tmp/qs.log | grep -i "error\|fatal\|warn" | grep -v locale | head -6 | sed 's/^/VM:   qs: /'
say "done"
sleep 1
poweroff
