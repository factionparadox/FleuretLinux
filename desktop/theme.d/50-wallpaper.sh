#!/bin/sh
# The wallpaper: the one chosen for this dress (fleuret-tableau), or its
# first. Does nothing outside a running session.
[ -n "${WAYLAND_DISPLAY:-}" ] || exit 0
command -v swaybg >/dev/null || exit 0
n=$(cat "${XDG_CONFIG_HOME:-$HOME/.config}/fleuret/tableau-$1" 2>/dev/null)
case $n in 2|3) img=/usr/share/backgrounds/fleuret/wallpaper-$1-$n-framework.png ;;
	*) img=/usr/share/backgrounds/fleuret/wallpaper-$1-framework.png ;; esac
[ -f "$img" ] || img=/usr/share/backgrounds/fleuret/wallpaper-$1-framework.png
[ -f "$img" ] || exit 0
pkill -x swaybg 2>/dev/null
setsid swaybg -m fill -i "$img" >/dev/null 2>&1 &
