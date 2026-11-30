#!/bin/sh
# MangoWM's borders and shadows.
conf=${XDG_CONFIG_HOME:-$HOME/.config}/fleuret
mkdir -p "$conf"
ln -sfn "/usr/share/fleuret/mango/$1.conf" "$conf/mango-theme.conf"
[ -n "${WAYLAND_DISPLAY:-}" ] && command -v mmsg >/dev/null && mmsg dispatch reload_config >/dev/null 2>&1
exit 0
