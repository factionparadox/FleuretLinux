# SPDX-License-Identifier: GPL-3.0-or-later
# Stage 3: the salle overlay — build each port with pkgmk inside the image
# and install it. Built archives are kept in $SALLE_OUT so a rebuild only
# compiles ports whose Pkgfile changed.

salle_ports() {
	grep -v '^\s*#' "$REPO/salle/ORDER" | grep -v '^\s*$'
}

salle_stamp() {   # a hash of everything a port is built from
	local dirs=("$REPO/salle/$1")
	case $1 in
		fleurinit)         dirs+=("$REPO/fleurinit") ;;
		piquet)            dirs+=("$REPO/piquet/piquet") ;;
		fleuret-rc)        dirs+=("$REPO/rc" "$REPO/rootfs" "$REPO/salle/systemd") ;;
		fleuret-art)       dirs+=("$REPO/art/png" "$REPO/art/src" "$REPO/art/grub" "$REPO/art/palette.json") ;;
		fleuret-gtk-theme) dirs+=("$REPO/theme" "$REPO/art/palette.json") ;;
		fleuret-icon-theme) dirs+=("$REPO/art/icons" "$REPO/theme/build-icons.py" "$REPO/art/src/lys-gilt.svg" "$REPO/art/src/lys-symbolic.svg") ;;
		fleuret-cursors)   dirs+=("$REPO/art/cursors") ;;
		fleuret-shell)     dirs+=("$REPO/shell") ;;
		fleuret-desktop)   dirs+=("$REPO/desktop") ;;
		salut)             dirs+=("$REPO/salut") ;;
		fleuret-live)      dirs+=("$REPO/live") ;;
	esac
	find "${dirs[@]}" -type f ! -path '*/tests/*' -print0 | sort -z | xargs -0 cat | sha256sum | cut -c1-16
}

stage_salle() {
	mount_chroot "$ROOTFS"
	mkdir -p "$SALLE_OUT"
	# cards.devel brings the compiler and pkgmk. NuTyX's meson does not ask
	# for python or pkgconf, which it cannot run without.
	info "the build tools"
	in_chroot "cards install cards.devel python pkgconf make patch"
	# a pkgmk.conf for salle: no splitting, keep it simple
	in_chroot 'mkdir -p /var/tmp/salle'

	local port stamp ports=("$@")
	[ ${#ports[@]} -gt 0 ] || mapfile -t ports < <(salle_ports)
	for port in "${ports[@]}"; do
		[ -f "$REPO/salle/$port/Pkgfile" ] || die "no port called $port in salle/"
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
				todo=''
				# ports built earlier in this run are already installed
				for d in $deps; do [ -d /var/lib/pkg/DB/\$d ] || todo=\"\$todo \$d\"; done
				[ -z \"\$todo\" ] || cards install \$todo
			"
		fi
		install_halves lib devel
		rm -rf "${ROOTFS:?}/var/tmp/salle/${port:?}"
		cp -a "$REPO/salle/$port" "$ROOTFS/var/tmp/salle/$port"
		salle_sources "$port"
		in_chroot "
			set -e
			cd /var/tmp/salle/$port
			pkgmk -d -if -cf /etc/pkgmk.conf
		"
		rm -rf "${SALLE_OUT:?}/${port:?}"
		mkdir -p "$SALLE_OUT/$port"
		# pkgmk names them NAME.cards-VERSION and splits NAME.devel off itself
		cp "$ROOTFS"/var/tmp/salle/"$port"/*.cards-* "$SALLE_OUT/$port/"
		echo "$stamp" > "$SALLE_OUT/$port/.stamp"
		salle_install "$port"
	done
	umount_chroot "$ROOTFS"
}

# Sources already in $WORK/sources (put there by hand, or by an earlier
# build) are used instead of downloading, so a build can run offline.
salle_sources() {
	local port=$1 url base
	mkdir -p "$WORK/sources"
	while read -r url; do
		base=${url##*/}
		[ -f "$WORK/sources/$base" ] && cp "$WORK/sources/$base" "$ROOTFS/var/tmp/salle/$port/"
	done < <(bash -c '. "$1"; printf "%s\n" "${source[@]}"' _ "$REPO/salle/$port/Pkgfile")
	return 0
}

salle_install() {
	local port=$1 f
	mkdir -p "$ROOTFS/var/tmp/salle-pkgs"
	# what the installed port was built from, for fleuret-salle to compare
	# with Fleuret's repository and rebuild only what has changed
	mkdir -p "$ROOTFS/var/lib/fleuret/stamps"
	bash "$REPO/salle/stamp" "$REPO" "$port" > "$ROOTFS/var/lib/fleuret/stamps/$port"
	for f in "$SALLE_OUT/$port"/*.cards-*; do
		[ -f "$f" ] || continue
		cp "$f" "$ROOTFS/var/tmp/salle-pkgs/"
		local name
		name=$(basename "$f")
		in_chroot "
			cd /var/tmp/salle-pkgs
			n=\$(bsdtar -xOf '$name' .META 2>/dev/null | sed -n 's/^N//p' | head -1)
			[ -n \"\$n\" ] || n=$port
			if [ -d /var/lib/pkg/DB/\$n ]; then pkgadd -u '$name'; else pkgadd '$name'; fi
		"
		# A port that shares its name with a NuTyX package (salle/PORT/HELD
		# says so) is kept in the image, so that rc.d/held can put it back
		# after an upgrade has replaced it. Not its development half.
		if [ -e "$REPO/salle/$port/HELD" ]; then
			case $name in *.devel.cards-*|*.doc.cards-*|*.man.cards-*) ;; *)
				mkdir -p "$ROOTFS/usr/share/fleuret/held"
				rm -f "$ROOTFS/usr/share/fleuret/held/${name%%.cards-*}".cards-*
				cp "$f" "$ROOTFS/usr/share/fleuret/held/" ;;
			esac
		fi
	done
}
