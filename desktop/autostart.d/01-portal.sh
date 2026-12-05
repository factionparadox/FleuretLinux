#!/bin/sh
# Tell D-Bus where the desktop is, so a portal it starts later (to share
# the screen in Vesktop or Firefox, or to choose a file) finds Mango.
dbus-update-activation-environment WAYLAND_DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE \
	XDG_SESSION_DESKTOP XCURSOR_THEME XCURSOR_SIZE 2>/dev/null || true
