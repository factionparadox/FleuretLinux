#!/bin/sh
# The terminal's colours (Alacritty reloads by itself).
conf=${XDG_CONFIG_HOME:-$HOME/.config}/alacritty
mkdir -p "$conf"
ln -sfn "/usr/share/fleuret/alacritty/$1.toml" "$conf/theme.toml"
