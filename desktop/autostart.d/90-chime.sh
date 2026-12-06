#!/bin/sh
# A rolled chord as the desktop comes up, unless the sounds are off in
# the cabinet (Réglages).
prefs=${XDG_CONFIG_HOME:-$HOME/.config}/fleuret/shell.json
grep -qs '"sons": *false' "$prefs" && exit 0
sleep 1
exec pw-play --media-role=Notification /usr/share/sounds/fleuret/stereo/desktop-login.oga
