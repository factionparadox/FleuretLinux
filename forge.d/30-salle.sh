# SPDX-License-Identifier: GPL-3.0-or-later
# Stage 3: the salle overlay — build each port with pkgmk inside the image
# and install it. Built archives are kept in $SALLE_OUT so a rebuild only
# compiles ports whose Pkgfile changed.

salle_ports() {
	grep -v '^\s*#' "$REPO/salle/ORDER" | grep -v '^\s*$'
}

salle_stamp() {   # a hash of the port's files, to know when to rebuild
	(cd "$REPO/salle/$1" && cat ./* 2>/dev/null; [ "$1" = piquet ] && cat "$REPO/piquet/piquet";
	 case $1 in fleuret-rc) cat "$REPO"/rc/* "$REPO"/rc/rc.d/* ;; fleuret-art) find "$REPO/art/png" -type f | sort | xargs cat ;;
	 fleuret-gtk-theme) cat "$REPO"/theme/*.css "$REPO"/theme/*.py ;; fleuret-desktop) find "$REPO/desktop" -type f | sort | xargs cat ;;
	 salut) find "$REPO/salut" -type f | sort | xargs cat ;; fleuret-live) find "$REPO/live" -type f | sort | xargs cat ;; esac
	) | sha256sum | cut -c1-16
}

stage_salle() {
	mount_chroot "$ROOTFS"
	mkdir -p "$SALLE_OUT"
	info "the build tools (cards.devel)"
	in_chroot "cards install cards.devel"
	# a pkgmk.conf for salle: no splitting, keep it simple
	in_chroot 'mkdir -p /var/tmp/salle'

	local port stamp
	for port in $(salle_ports); do
		stamp=$(salle_stamp "$port")
		if [ -f "$SALLE_OUT/$port/.stamp" ] && [ "$(cat "$SALLE_OUT/$port/.stamp")" = "$stamp" ]; then
			info "$port is up to date"
			salle_install "$port"
			continue
		fi
		msg "salle: building $port"
		local deps
		deps=$(bash -c '. "$1"; echo "${makedepends[*]:-} ${run[*]:-}"' _ "$REPO/salle/$port/Pkgfile")
		if [ -n "$(words "$deps")" ]; then
			in_chroot "
				want=''
				for d in $deps; do
					want=\"\$want \$d\"
					grep -qs \"^@\$d.devel.cards-\" /var/lib/pkg/depot/*/.REPO && want=\"\$want \$d.devel\"
				done
				# ports built earlier in this run are already installed
				todo=''
				for d in \$want; do pkginfo -i 2>/dev/null | grep -q \"^\$d \" || todo=\"\$todo \$d\"; done
				[ -z \"\$todo\" ] || cards install \$todo
			"
		fi
		in_chroot "
			set -e
			rm -rf /var/tmp/salle/$port
			cp -a /fleuret/salle/$port /var/tmp/salle/$port
			cd /var/tmp/salle/$port
			pkgmk -d -if -cf /etc/pkgmk.conf
		"
		rm -rf "${SALLE_OUT:?}/${port:?}"
		mkdir -p "$SALLE_OUT/$port"
		cp "$ROOTFS"/var/tmp/salle/"$port"/*.cards.tar* "$SALLE_OUT/$port/"
		echo "$stamp" > "$SALLE_OUT/$port/.stamp"
		salle_install "$port"
	done
	umount_chroot "$ROOTFS"
}

salle_install() {
	local port=$1 f
	mkdir -p "$ROOTFS/var/tmp/salle-pkgs"
	for f in "$SALLE_OUT/$port"/*.cards.tar*; do
		[ -f "$f" ] || continue
		cp "$f" "$ROOTFS/var/tmp/salle-pkgs/"
		local name
		name=$(basename "$f")
		in_chroot "
			cd /var/tmp/salle-pkgs
			n=\$(bsdtar -xOf '$name' .META 2>/dev/null | sed -n 's/^N//p' | head -1)
			[ -n \"\$n\" ] || n=$port
			if pkginfo -i | grep -q \"^\$n \"; then pkgadd -u '$name'; else pkgadd '$name'; fi
		"
	done
}
