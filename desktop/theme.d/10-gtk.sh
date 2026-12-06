#!/bin/sh
# GTK 3, GTK 4 and libadwaita applications.
conf=${XDG_CONFIG_HOME:-$HOME/.config}
case $1 in garde) name=Fleuret-Garde dark=true scheme=prefer-dark ;; *) name=Fleuret-Cour dark=false scheme=prefer-light ;; esac

set_key() {   # set_key FILE KEY VALUE
	if grep -q "^$2=" "$1"; then sed -i "s|^$2=.*|$2=$3|" "$1"; else echo "$2=$3" >> "$1"; fi
}
for v in 3.0 4.0; do
	mkdir -p "$conf/gtk-$v"
	f=$conf/gtk-$v/settings.ini
	[ -f "$f" ] || printf '[Settings]\n' > "$f"
	set_key "$f" gtk-theme-name "$name"
	set_key "$f" gtk-icon-theme-name "$name"     # the icons wear the dress too
	set_key "$f" gtk-application-prefer-dark-theme "$dark"
	set_key "$f" gtk-sound-theme-name fleuret
done
# libadwaita ignores GTK themes; it reads this
printf '@import url("file:///usr/share/themes/%s/gtk-4.0/libadwaita.css");\n' "$name" > "$conf/gtk-4.0/gtk.css"

# running applications follow these settings
if command -v gsettings >/dev/null && [ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ]; then
	gsettings set org.gnome.desktop.interface gtk-theme "$name" 2>/dev/null
	gsettings set org.gnome.desktop.interface icon-theme "$name" 2>/dev/null
	gsettings set org.gnome.desktop.interface color-scheme "$scheme" 2>/dev/null
fi
exit 0
