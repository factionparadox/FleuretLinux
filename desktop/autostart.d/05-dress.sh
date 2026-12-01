#!/bin/sh
# Tell GSettings the user's dress now that the session's D-Bus is up:
# GTK programs take their theme from there, and fleuret-session chose
# the dress before the bus existed.
exec /usr/share/fleuret/theme.d/10-gtk.sh "$(cat "${XDG_CONFIG_HOME:-$HOME/.config}/fleuret/theme" 2>/dev/null || echo cour)"
