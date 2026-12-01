#!/bin/sh
# Runs inside the VM as root, started from /etc/rc.local, when the VM is
# booted as the live medium. It does not start the desktop: it watches
# the live user arrive on tty1 and the session come up by itself.
exec > /dev/ttyS0 2>&1
say() { echo "VM: $*"; }
waitfor() { n=0; until eval "$1" || [ $n -ge "$2" ]; do sleep 1; n=$((n + 1)); done; eval "$1"; }
U=fleuret

say "pid1 $(readlink /proc/1/exe)"
# a battery and a Wi-Fi radio from the kernel's test modules (the host
# gives the VM a network card and a sound card)
modprobe test_power 2>/dev/null; modprobe mac80211_hwsim radios=1 2>/dev/null
say "services: $(for d in NetworkManager bluetoothd upowerd power-profiles-daemon polkitd; do pgrep -x $d >/dev/null && printf '%s ' $d || printf '(no %s) ' $d; done)"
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
	# the compositor tells elogind it is a Wayland session once it has the seat
	waitfor 'loginctl show-session "$sid" -p Type 2>/dev/null | grep -q wayland' 60
	say "session $(loginctl show-session "$sid" -p Seat -p TTY -p Type -p Active -p State 2>/dev/null | tr '\n' ' ')"
else
	say "session NONE ($(loginctl list-sessions --no-legend 2>&1 | tr '\n' ';'))"
fi
[ -d /run/user/$uid ] && say "runtime dir /run/user/$uid" || say "runtime dir MISSING"
waitfor 'pgrep -u $U -x swaybg >/dev/null 2>&1' 120 && say "wallpaper up" || say "wallpaper FAILED"
waitfor 'pgrep -u $U -f /usr/bin/salut >/dev/null 2>&1' 120 && say "salut up" || say "salut FAILED"
say "theme $(cat $H/.config/fleuret/theme 2>/dev/null || echo '(default)')"

# the shell: it is up; the cabinet, the launcher and the session menu
# open; the polkit agent registered; the lock holds against a wrong
# password and lifts for the right one; then the same round in the other
# dress. The host types and takes the pictures for us: it sends the keys
# named on each VM-KEYS line and saves the screen at each VM-SHOT.
Q() { su $U -c "XDG_RUNTIME_DIR=/run/user/$uid WAYLAND_DISPLAY=wayland-0 fleuret-shell ipc $*" 2>/dev/null | tail -n 1; }
waitfor 'pgrep -u $U -x qs >/dev/null 2>&1' 120 && say "shell up" || say "shell FAILED"
sleep ${VM_SETTLE:-60}              # let the software renderer draw it all
note() { su $U -c "XDG_RUNTIME_DIR=/run/user/$uid DBUS_SESSION_BUS_ADDRESS='$BUS' gdbus call --session --dest org.freedesktop.Notifications --object-path /org/freedesktop/Notifications --method org.freedesktop.Notifications.Notify Salut 0 '' Bienvenue 'Fleuret is ready.' '[]' '{}' 60000" >/dev/null 2>&1; }
BUS=$(tr '\0' '\n' < /proc/$(pgrep -u $U -x mango)/environ | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p')
shot() { echo "VM-SHOT $1"; sleep 8; }
tour() {        # the same round in each dress
	note; sleep 6; shot "$1-desktop"
	Q cabinet toggle; sleep 8; shot "$1-cabinet"; [ "$1" = cour ] && say "cabinet $(Q cabinet isOpen)"; Q cabinet toggle
	Q launcher open; sleep 7; shot "$1-launcher"; [ "$1" = cour ] && say "launcher $(Q launcher isOpen)"; Q launcher close
	Q session toggle; sleep 7; shot "$1-session"; [ "$1" = cour ] && say "session menu $(Q session isOpen)"; Q session toggle
	Q sound up; Q light up
}
echo "$U:lys1715" | chpasswd -c SHA512
# the idle lock would cut into the tour: turn it off the way the cabinet
# does, through the kept preferences, and see that the shell heard
waitfor '[ -s $H/.config/fleuret/shell.json ]' 30
sed -i 's/"lockAfter": *[0-9]*/"lockAfter": 0/' $H/.config/fleuret/shell.json
waitfor '[ "$(Q power lockAfter)" = 0 ]' 30 && say "idle lock off for the test" || say "idle lock STILL ON ($(Q power lockAfter))"
# the daily things: each reading has something real behind it
say "user services: $(for d in pipewire wireplumber; do pgrep -u $U -x $d >/dev/null && printf '%s ' $d || printf '(no %s) ' $d; done)"
waitfor '[ "$(Q status network)" = filaire ]' 60; say "network $(Q status network)"
case $(Q status wifi) in absent) say "wifi card MISSING" ;; *) say "wifi card found ($(Q status wifi))" ;; esac
case $(Q status sound) in aucun|"") say "sound card MISSING" ;; *) say "sound card found (volume $(Q status sound))" ;; esac
case $(Q status power) in secteur|"") say "battery MISSING" ;; *) say "battery found ($(Q status power))" ;; esac
say "bluetooth $(Q status bluetooth)"
before=$(Q status profile); powerprofilesctl set power-saver 2>/dev/null; sleep 3
[ "$(Q status profile)" = PowerSaver ] && say "profile set (was $before)" || say "profile NOT set ($(Q status profile))"
# under that profile the shell asks MangoWM to stop its shadows and animations
waitfor 'grep -q "^animations=0" $H/.config/fleuret/mango-power.conf 2>/dev/null' 20 && pgrep -x mango >/dev/null &&
	say "economy: mango draws plainly" || say "economy NOT applied"
tour cour
for page in reseau bluetooth energie; do Q cabinet page $page; sleep 7; shot "cour-$page"; Q cabinet page $page; done
# the things of every day: a picture of the screen, the clipboard's
# memory, a tray program's menu, what the power page may do
R() { su $U -c "XDG_RUNTIME_DIR=/run/user/$uid WAYLAND_DISPLAY=wayland-0 DBUS_SESSION_BUS_ADDRESS='$BUS' $*" 2>/dev/null; }
cap=$(R fleuret-capture screen | tail -n 1)
[ -s "$cap" ] && say "capture taken ($(file -b "$cap" | cut -d, -f1-2))" || say "capture FAILED"
printf 'La beauté est une force' > /tmp/mot; chmod 644 /tmp/mot
# su takes its children down as it leaves, so the copy stays in front for a while
(R "timeout 20 wl-copy --foreground < /tmp/mot" &); sleep 10
kept=$(R fleuret-clip list)
echo "$kept" | grep -q "txt.*La beauté" && say "clipboard kept the text" || say "clipboard text MISSING"
echo "$kept" | grep -q "	png	" && say "clipboard kept the picture" || say "clipboard picture MISSING"
Q clipboard toggle; sleep 9; shot cour-clipboard; say "clipboard panel $(Q clipboard isOpen)"; Q clipboard toggle
cp /root/tray-item.py /tmp/tray-item.py; chmod 755 /tmp/tray-item.py
(R "timeout 600 python3 /tmp/tray-item.py" > /root/tray-item.log 2>&1 &)
if waitfor '[ "$(Q tray count)" = 1 ]' 40; then
	Q tray menu 0; sleep 8; shot cour-tray-menu; say "tray menu $(Q tray isOpen)"
	# take a row: the program hears of it, and this one then leaves the tray
	Q tray choose Quitter
	waitfor '[ "$(Q tray count)" = 0 ]' 30 && say "tray menu row taken" || say "tray menu row NOT taken ($(tail -n 1 /root/tray-item.log))"
else
	say "tray EMPTY ($(tail -n 1 /root/tray-item.log))"
fi
# the machine under the desktop: swap in memory, the clock kept, held packages
grep -q '^/dev/zram0 ' /proc/swaps && say "zram swap on ($(awk '/zram0/ {print int($3/1024)}' /proc/swaps) MB)" || say "zram swap OFF"
piquet status 2>/dev/null | grep -q "systemd-timesyncd.service *active" && say "time service running" || say "time service NOT running ($(piquet status 2>/dev/null | grep timesync | tr -s ' '))"
[ -f /usr/share/fleuret/held/polkit.cards-* ] 2>/dev/null && grep -qx 'csalle' /var/lib/pkg/DB/polkit/META && say "held polkit in place" || say "held polkit MISSING"
# the screen: its scale, and its sleep
say "display: $(R fleuret-display list | head -n 1)"
R "fleuret-display scale 2"; sleep 12
R wlr-randr | grep -q "Scale: 2\.0" && say "display scaled to 2" || say "display NOT scaled ($(R wlr-randr | grep Scale))"
[ "$(Q display scale)" = 2 ] && say "the shell knows the scale" || say "the shell DOES NOT know the scale ($(Q display scale))"
shot cour-scale2
R "fleuret-display scale auto"; sleep 10
R wlr-randr | grep -q "Scale: 1\.0" && say "display back to its own scale" || say "display STILL scaled"
R "fleuret-display off"; sleep 4; off=$(R wlopm | head -n 1); R "fleuret-display on"; sleep 6
case "$off" in *off*) say "screen sleeps and wakes ($(R wlopm | head -n 1))" ;; *) say "screen DID NOT sleep ($off)" ;; esac
# a USB stick put in while the session runs
echo "VM-MON device_add usb-storage,drive=stick,id=clef"
waitfor 'findmnt -rno TARGET LABEL=CLEF >/dev/null 2>&1' 60 && say "usb stick mounted at $(findmnt -rno TARGET LABEL=CLEF)" || say "usb stick NOT mounted"
# the launcher open and left alone: how busy that keeps the machine
Q launcher toggle; sleep 12
t1=$(for n in qs mango; do sed 's/.*) //' /proc/$(pgrep -x $n | head -n 1)/stat | awk '{print $12 + $13}'; done | tr '\n' ' '); sleep 20
t2=$(for n in qs mango; do sed 's/.*) //' /proc/$(pgrep -x $n | head -n 1)/stat | awk '{print $12 + $13}'; done | tr '\n' ' ')
say "launcher open and idle: shell $(echo "$t1 $t2" | awk '{printf "%d%%, mango %d%%", ($3-$1)/20, ($4-$2)/20}') of a processor"
Q launcher toggle; sleep 4
# the shell dies: it is started again
pkill -x qs; sleep 3
waitfor 'pgrep -u $U -x qs >/dev/null 2>&1' 40 && say "shell came back" || say "shell STAYED DOWN"
sleep 25
# Xwayland is to sleep until an X program asks, and then to answer
pgrep -x Xwayland >/dev/null && say "xwayland RUNNING before it was asked for" || say "xwayland asleep"
xd=$(tr '\0' '\n' < /proc/$(pgrep -x qs | head -n 1)/environ | sed -n 's/^DISPLAY=//p')
R "DISPLAY=$xd timeout 60 xset q" >/dev/null 2>&1 && pgrep -x Xwayland >/dev/null &&
	say "xwayland woke for an X program" || say "xwayland DID NOT wake (display '$xd')"
# where the boot spent its time: the six slowest steps
[ -r /run/fleuret/boot.times ] && say "boot: $(awk 'NR>1 {printf "%.1f %s\n", $1-t, n} {t=$1; n=$2}' /run/fleuret/boot.times | sort -rn | head -6 | tr '\n' ';') ready at $(tail -n 1 /run/fleuret/boot.times | cut -d' ' -f1)"
say "power: sleep $(Q power canSleep), hibernate $(Q power canHibernate)"
grep -q "failed to register listener" $H/.cache/fleuret/session.log && say "polkit agent NO" || say "polkit agent yes"
Q lock lock; sleep 10
say "lock $(Q lock isLocked)"
# left alone, the lock is to be still: how much of a processor the shell
# and the compositor take over twenty seconds
ticks() { for n in qs mango; do sed 's/.*) //' /proc/$(pgrep -x $n | head -n 1)/stat | awk '{print $12 + $13}'; done | tr '\n' ' '; }
t1=$(ticks); sleep 20; t2=$(ticks)
say "locked and idle: shell $(echo "$t1 $t2" | awk '{s = ($3-$1)/20; m = ($4-$2)/20; printf "%d%%, mango %d%% of a processor: %s", s, m, (s < 20 && m < 20) ? "still" : "NOT still"}')"
# the shell dies while the screen is locked: it comes back locked
pkill -x qs; sleep 3
waitfor 'pgrep -u $U -x qs >/dev/null 2>&1' 40; sleep 30
say "after the shell died locked: locked $(Q lock isLocked)"
echo "VM-KEYS x ret"; sleep 30
say "wrong password: locked $(Q lock isLocked)"
echo "VM-KEYS l y s 1"; sleep 6; shot cour-lock
echo "VM-KEYS 7 1 5 ret"; sleep 30
say "right password: locked $(Q lock isLocked)"
if [ -z "${VM_QUICK:-}" ]; then
	su $U -c "fleuret-theme garde" >/dev/null 2>&1; sleep 8
	tour garde
	Q lock lock; sleep 10; echo "VM-KEYS l y s"; sleep 6; shot garde-lock
	echo "VM-KEYS 1 7 1 5 ret"; sleep 30
	say "garde: locked $(Q lock isLocked)"
fi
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
