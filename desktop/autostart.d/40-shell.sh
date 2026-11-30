#!/bin/sh
# The Fleuret shell (bar, launcher, notifications), once its Quickshell
# configuration is installed.
command -v qs >/dev/null || exit 0
[ -f /etc/xdg/quickshell/fleuret/shell.qml ] || exit 0
exec qs -c fleuret
