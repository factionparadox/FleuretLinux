#!/bin/sh
# The launcher (wofi reads this each time it opens).
conf=${XDG_CONFIG_HOME:-$HOME/.config}/wofi
mkdir -p "$conf"
ln -sfn "/usr/share/fleuret/wofi/$1.css" "$conf/style.css"
