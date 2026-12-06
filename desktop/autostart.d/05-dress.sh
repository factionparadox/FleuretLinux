#!/bin/sh
# Tell GSettings the user's dress now that the session's D-Bus is up:
# GTK programs take their theme from there, and fleuret-session chose
# the dress before the bus existed. The terminal's links are made again
# too, so foot and fastfetch are dressed even for a user made without
# fleuret-theme, and Firefox and Vesktop (whose profiles appear only
# once they have been run).
dress=$(cat "${XDG_CONFIG_HOME:-$HOME/.config}/fleuret/theme" 2>/dev/null || echo cour)
/usr/share/fleuret/theme.d/30-terminal.sh "$dress"
/usr/share/fleuret/theme.d/40-apps.sh "$dress"
exec /usr/share/fleuret/theme.d/10-gtk.sh "$dress"
