#!/bin/sh
# On the live medium, greet the visitor with the installer.
[ -e /run/fleuret/live ] && exec salut
