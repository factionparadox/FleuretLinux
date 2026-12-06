#!/bin/sh
# Firefox and Vesktop in the dress.
#
# Firefox: each profile's chrome/userChrome.css gets one line at its top
# importing Fleuret's stylesheet for the dress (Fleuret's policies.json
# lets Firefox read that file). Anything else you keep in userChrome.css
# stays, after it. Firefox reads it when it starts.
#
# Vesktop: Fleuret's Vencord theme is written to its themes folder, and
# switched on once; if you switch it off in Vencord's settings, it stays
# off. Vencord picks the change up while it runs.
dress=$1
line="@import url(\"file:///usr/share/fleuret/firefox/$dress.css\"); /* fleuret-theme */"

for root in "${XDG_CONFIG_HOME:-$HOME/.config}/mozilla/firefox" "$HOME/.mozilla/firefox"; do
	for prof in "$root"/*/; do
		[ -f "$prof/prefs.js" ] || [ -f "$prof/times.json" ] || continue
		css="$prof/chrome/userChrome.css"
		mkdir -p "$prof/chrome"
		if [ -f "$css" ]; then
			grep -v '/\* fleuret-theme \*/$' "$css" > "$css.fleuret"
		else
			: > "$css.fleuret"
		fi
		{ echo "$line"; cat "$css.fleuret"; } > "$css"
		rm -f "$css.fleuret"
	done
done

vk=${XDG_CONFIG_HOME:-$HOME/.config}/vesktop
if [ -d "$vk" ] || command -v vesktop >/dev/null 2>&1; then
	mkdir -p "$vk/themes" "$vk/settings"
	cp "/usr/share/fleuret/vesktop/$dress.css" "$vk/themes/fleuret.theme.css"
	once=${XDG_CONFIG_HOME:-$HOME/.config}/fleuret/vesktop-theme-on
	mkdir -p "${once%/*}"
	if [ ! -e "$once" ]; then
		python3 - "$vk/settings/settings.json" <<'PY' && touch "$once"
import json, sys
p = sys.argv[1]
try:
    s = json.load(open(p))
except (OSError, ValueError):
    s = {}
on = s.setdefault("enabledThemes", [])
if "fleuret.theme.css" not in on:
    on.append("fleuret.theme.css")
json.dump(s, open(p, "w"), indent=4)
PY
	fi
fi
exit 0
