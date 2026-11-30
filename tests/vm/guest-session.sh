#!/bin/sh
# Runs inside the VM as root, started from /etc/rc.local, when the VM is
# booted as the live medium. It does not start the desktop: it watches
# the live user arrive on tty1 and the session come up by itself.
exec > /dev/ttyS0 2>&1
say() { echo "VM: $*"; }
waitfor() { n=0; until eval "$1" || [ $n -ge "$2" ]; do sleep 1; n=$((n + 1)); done; eval "$1"; }
U=fleuret

say "pid1 $(readlink /proc/1/exe)"
if waitfor 'pgrep -u $U -x mango >/dev/null 2>&1' 400; then
	say "mango up as $U"
else
	say "mango FAILED"
	say "who: $(who | tr '\n' ';')"
	ps -eo user,tty,args | grep -v '\[' | tail -25 | sed 's/^/VM:   ps: /'
fi
H=$(getent passwd $U | cut -d: -f6)
uid=$(id -u $U 2>/dev/null)
sid=$(loginctl list-sessions --no-legend 2>/dev/null | awk -v u=$U '$3 == u { print $1; exit }')
if [ -n "$sid" ]; then
	say "session $(loginctl show-session "$sid" -p Type -p Seat -p TTY -p Active -p State 2>/dev/null | tr '\n' ' ')"
else
	say "session NONE ($(loginctl list-sessions --no-legend 2>&1 | tr '\n' ';'))"
fi
[ -d /run/user/$uid ] && say "runtime dir /run/user/$uid" || say "runtime dir MISSING"
waitfor 'pgrep -u $U -x swaybg >/dev/null 2>&1' 120 && say "wallpaper up" || say "wallpaper FAILED"
waitfor 'pgrep -u $U -f /usr/bin/salut >/dev/null 2>&1' 120 && say "salut up" || say "salut FAILED"
say "theme $(cat $H/.config/fleuret/theme 2>/dev/null || echo '(default)')"
sleep ${VM_SETTLE:-90}              # let the software renderer draw it all
echo "VM-SCREENSHOT-NOW"
sleep 30
pgrep -u $U -x mango >/dev/null && say "mango still running"
say "running: $(ps -u $U -o comm= | sort -u | tr '\n' ' ')"
L=$H/.cache/fleuret/session.log
say "session log: $(grep -ci error $L 2>/dev/null) error lines"
grep -i "error\|backend\|seat" $L 2>/dev/null | head -12 | sed 's/^/VM:   /'
pgrep -u $U -f /usr/bin/salut >/dev/null && say "salut still running" || say "salut GONE"
grep -iv "pipewire\|mod\.rt\|EGL\|xkbcomp\|^$" $L 2>/dev/null | tail -25 | sed 's/^/VM:   log: /'
say "done"
sleep 1
poweroff
