#!/bin/sh
# Password prompts for administrative actions.
for agent in /usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 \
             /usr/libexec/polkit-gnome-authentication-agent-1; do
	[ -x "$agent" ] && exec "$agent"
done
