# SPDX-License-Identifier: GPL-3.0-or-later
# Stage 4: make the image Fleuret — identity, boot, services, users.

stage_fleuret() {
	mount_chroot "$ROOTFS"
	local r="$ROOTFS"

	# Identity. cards builds its repository URLs from ID and VARIANT_ID,
	# so those stay NuTyX's; everything a person reads says Fleuret.
	sed -i \
		-e "s|^NAME=.*|NAME=\"Fleuret Linux\"|" \
		-e "s|^PRETTY_NAME=.*|PRETTY_NAME=\"Fleuret Linux $FLEURET_VERSION ($FLEURET_CODENAME)\"|" \
		-e "s|^HOME_URL=.*|HOME_URL=https://github.com/factionparadox/FleuretLinux|" \
		-e "s|^LOGO=.*|LOGO=fleuret|" \
		-e "s|^VERSION=.*|VERSION=\"$FLEURET_VERSION (FleurInit)\"|" \
		"$r/etc/os-release"
	grep -q '^FLEURET_VERSION=' "$r/etc/os-release" ||
		printf 'ID_LIKE=nutyx\nFLEURET_VERSION=%s\nFLEURET_CODENAME=%s\nBASED_ON=NuTyX\n' \
			"$FLEURET_VERSION" "$FLEURET_CODENAME" >> "$r/etc/os-release"
	echo fleuret > "$r/etc/hostname"
	cat > "$r/etc/issue" <<-EOF

	  ⚜  Fleuret Linux $FLEURET_VERSION — la beauté est une force

	EOF

	# A clean fstab (install-nutyx's genfstab saw the build host's mounts)
	printf '# /etc/fstab — written by the Fleuret installer\n' > "$r/etc/fstab"

	# sudo for the wheel group
	mkdir -p "$r/etc/sudoers.d"
	echo '%wheel ALL=(ALL:ALL) ALL' > "$r/etc/sudoers.d/10-wheel"
	chmod 440 "$r/etc/sudoers.d/10-wheel"

	# GRUB defaults: FleurInit is PID 1, the Fleuret theme, quiet boot
	mkdir -p "$r/etc/default"
	cat > "$r/etc/default/grub" <<-'EOF'
	# /etc/default/grub — Fleuret Linux
	GRUB_DEFAULT=0
	GRUB_TIMEOUT=4
	GRUB_DISTRIBUTOR="Fleuret"
	GRUB_CMDLINE_LINUX="init=/usr/lib/fleurinit/fleurinit"
	GRUB_CMDLINE_LINUX_DEFAULT="quiet loglevel=3"
	GRUB_GFXMODE=auto
	GRUB_GFXPAYLOAD_LINUX=keep
	GRUB_THEME=/boot/grub/themes/fleuret/theme.txt
	GRUB_DISABLE_OS_PROBER=false
	EOF

	# GRUB no longer ships efi_uga.mod, but its own script still asks for
	# it: on UEFI every boot stopped on "efi_uga.mod not found, press any
	# key" for some seconds.
	sed -i '/insmod efi_uga/d' "$r/etc/grub.d/00_header"

	# Services piquet starts at boot (only those whose units exist)
	local units
	units=$(words "$PIQUET_ENABLE")
	in_chroot "
		for u in $units; do
			if PIQUET_ROOT= piquet cat \$u >/dev/null 2>&1; then
				piquet enable \$u
			else
				echo \"  (no unit file for \$u, skipped)\"
			fi
		done
	"

	# The installed system's initramfs is NuTyX's own (the kernel package
	# makes /boot/initrd-stable); init= on the command line is what hands
	# PID 1 to FleurInit, so nothing here needs changing.

	# Caches
	in_chroot '
		fc-cache -f >/dev/null 2>&1 || true
		glib-compile-schemas /usr/share/glib-2.0/schemas 2>/dev/null || true
		gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor 2>/dev/null || true
		update-desktop-database -q 2>/dev/null || true
		systemd-sysusers 2>/dev/null || true
	'

	# Shadow passwords. The bootstrap leaves the hashes in /etc/passwd,
	# which everyone can read; move them where only root can.
	in_chroot 'pwconv && grpconv && chmod 600 /etc/shadow /etc/gshadow'
	umount_chroot "$ROOTFS"

	# The initramfs NuTyX's kernel package ships lacks libgcc_s, which its
	# udev needs to cancel a thread: something in it aborts at every boot
	# ("libgcc_s.so.1 must be installed for pthread_cancel to work") and
	# the root device is then found only after a wait. Put the library in.
	local ird
	for ird in "$r"/boot/initrd-stable "$r"/boot/initrd-[0-9]*; do
		[ -f "$ird" ] || continue
		in_chroot "
			set -e
			zstd -dc /boot/${ird##*/} | cpio -t 2>/dev/null | grep -q 'usr/lib/libgcc_s.so.1' && exit 0
			d=\$(mktemp -d /var/tmp/initrd.XXXXXX)
			cd \$d
			zstd -dc /boot/${ird##*/} | cpio -id --quiet 2>/dev/null
			cp /usr/lib/libgcc_s.so.1 usr/lib/
			find . | cpio -o -H newc --quiet | zstd -17 -q > /boot/${ird##*/}.new
			mv /boot/${ird##*/}.new /boot/${ird##*/}
			cd / && rm -rf \$d
		"
		info "libgcc_s added to ${ird##*/}"
	done
}
