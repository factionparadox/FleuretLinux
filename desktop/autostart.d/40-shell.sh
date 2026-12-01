#!/bin/sh
# The Fleuret shell: the bar, the launcher, the lock screen, notifications.
#
# If it dies it is started again: without it there is no bar, and no way
# to lift a lock. (A locked screen stays locked while it is away; MangoWM
# sees to that. The shell remembers that it was locked and comes back
# asking for the password.) Five deaths in a minute and it is left down,
# so that a shell that cannot start does not spin for ever.
command -v fleuret-shell >/dev/null || exit 0
deaths=0 since=$(date +%s)
while :; do
	fleuret-shell
	[ $? -eq 0 ] && exit 0          # it was asked to stop
	pgrep -x mango >/dev/null || exit 0   # the session itself is over
	now=$(date +%s)
	[ $((now - since)) -gt 60 ] && { deaths=0; since=$now; }
	deaths=$((deaths + 1))
	[ $deaths -ge 5 ] && { echo "the shell died five times in a minute; leaving it down" >&2; exit 1; }
	sleep 1
done
