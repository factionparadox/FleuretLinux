#!/bin/sh
# The wallpaper. Does nothing outside a running session.
[ -n "${WAYLAND_DISPLAY:-}" ] || exit 0
command -v swaybg >/dev/null || exit 0
img=/usr/share/backgrounds/fleuret/wallpaper-$1-framework.png
[ -f "$img" ] || exit 0
pkill -x swaybg 2>/dev/null
setsid swaybg -m fill -i "$img" >/dev/null 2>&1 &
