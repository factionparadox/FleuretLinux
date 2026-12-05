#!/bin/sh
# The terminal's colours, and the emblem fastfetch draws on that ground.
# foot reads theme.ini when a window opens, so new windows take the dress.
conf=${XDG_CONFIG_HOME:-$HOME/.config}/foot
data=${XDG_DATA_HOME:-$HOME/.local/share}/fleuret
mkdir -p "$conf" "$data"
ln -sfn "/usr/share/fleuret/foot/$1.ini" "$conf/theme.ini"
ln -sfn "/usr/share/fleuret/art/png/emblem-term-$1.png" "$data/emblem-term.png"
