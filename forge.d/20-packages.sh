# SPDX-License-Identifier: GPL-3.0-or-later
# Stage 2: binaries from the NuTyX repositories.

stage_packages() {
	mount_chroot "$ROOTFS"

	# stable or testing NuTyX base (see NUTYX_RELEASE_TYPE in config)
	sed -i "s/^RELEASE_TYPE=.*/RELEASE_TYPE=$NUTYX_RELEASE_TYPE/" "$ROOTFS/etc/os-release"

	# extra collections
	for c in $EXTRA_COLLECTIONS; do
		grep -q "^collection $c\$" "$ROOTFS/etc/cards.conf" ||
			printf '# added by Fleuret\ncollection %s\n' "$c" >> "$ROOTFS/etc/cards.conf"
	done

	# Keep systemd's PID-1 entry points off the disk from now on ...
	local line
	while IFS= read -r line; do
		[ -n "$line" ] || continue
		grep -qxF -- "$line" "$ROOTFS/var/lib/pkg/pkgadd.conf" 2>/dev/null || printf '%s\n' "$line" >> "$ROOTFS/var/lib/pkg/pkgadd.conf"
	done < "$REPO/rootfs/etc/fleuret/pkgadd.rules"
	in_chroot "cards sync"

	# ... and take back the ones install-nutyx already put there, by
	# reinstalling systemd under the new rules (its database entry then
	# no longer lists them, so no later upgrade will bring them back).
	in_chroot '
		set -e
		f=$(find /var/lib/pkg/depot -name "systemd.cards-*" -o -name "systemd[0-9]*.cards.tar*" | head -1)
		if [ -z "$f" ]; then cards install -f systemd >/dev/null 2>&1 || true
			f=$(find /var/lib/pkg/depot -name "systemd.cards-*" -o -name "systemd[0-9]*.cards.tar*" | head -1)
		fi
		[ -n "$f" ] && pkgadd -u -f "$f"
		# the loginctl of systemd goes; the elogind port links its own there
		[ -L /usr/bin/loginctl ] || rm -f /usr/bin/loginctl
		for t in init halt poweroff reboot shutdown; do
			if [ -e /usr/bin/$t ] && readlink /usr/bin/$t | grep -q systemd; then rm -f /usr/bin/$t; fi
		done
	'

	local all
	all=$(words "$PKGS_SYSTEM $PKGS_FIRMWARE $PKGS_DESKTOP")
	info "installing $(echo "$all" | wc -w) packages and their dependencies"
	in_chroot "cards install $all"
	install_halves lib      # the libraries of split packages (gtk4.lib ...)
	umount_chroot "$ROOTFS"
}
