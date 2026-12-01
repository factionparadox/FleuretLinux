# SPDX-License-Identifier: GPL-3.0-or-later
# Stage 5: the live system — a squashfs of the image and a live initramfs.
#
# The same image boots live and is what the installer copies, so a fresh
# install is exactly the system you tried. The fleuret-live package only
# acts when the kernel command line says 'live', and the installer
# removes it (and itself) from the installed copy.

stage_live() {
	mount_chroot "$ROOTFS"
	local kver
	local mods=("$ROOTFS"/usr/lib/modules/*)
	kver=$(basename "${mods[0]}")
	[ -n "$kver" ] || die "no kernel in the image"
	info "kernel $kver"

	# Live initramfs: NuTyX's mkinitramfs, pointed at our patched init.
	mkdir -p "$ROOTFS/usr/share/fleuret/initramfs"
	"$REPO/initramfs/live-init.sh" "$ROOTFS/usr/share/nutyx/init.in" \
		"$ROOTFS/usr/share/fleuret/initramfs/init.in"
	sed 's|^SHAREDIR=/usr/share/nutyx$|SHAREDIR=/usr/share/fleuret/initramfs|' \
		"$ROOTFS/usr/bin/mkinitramfs" > "$ROOTFS/usr/share/fleuret/initramfs/mkinitramfs-live"
	grep -q 'SHAREDIR=/usr/share/fleuret/initramfs' "$ROOTFS/usr/share/fleuret/initramfs/mkinitramfs-live" ||
		die "could not point mkinitramfs at the live init"
	# mkinitramfs writes /boot/initrd-<version>; NuTyX's own initrd for
	# the installed system is /boot/initrd-stable and stays as it is.
	in_chroot "
		set -e
		bash /usr/share/fleuret/initramfs/mkinitramfs-live $kver >/dev/null
		mv /boot/initrd-$kver /tmp/initrd-live
	"
	umount_chroot "$ROOTFS"

	mkdir -p "$ISO_STAGE/boot"
	mv "$ROOTFS/tmp/initrd-live" "$ISO_STAGE/boot/initrd-live"
	local kernel
	for kernel in "$ROOTFS"/boot/kernel* "$ROOTFS"/boot/vmlinuz*; do
		[ -f "$kernel" ] && break
	done
	[ -f "$kernel" ] || die "no kernel image in /boot"
	cp "$kernel" "$ISO_STAGE/boot/kernel"

	info "squashing the image (zstd)"
	rm -f "$ISO_STAGE/boot/fleuret.sfs"
	# What the build needed and a running system does not stays behind:
	#   - the packages cards downloaded (they are installed already)
	#   - the .devel halves, headers and static libraries the ports were
	#     built against, and their records, so cards knows they are not
	#     there ('cards install NAME.devel' brings one back)
	#   - the ports' build trees, interface descriptions and Ruby's
	#     manual (both only read when building), NuTyX's own wallpapers
	local leave="$ROOTFS/tmp/iso-leave" db="$ROOTFS/var/lib/pkg/DB" d
	mkdir -p "$ROOTFS/tmp/iso-boot"
	{
		printf '%s\n' 'var/tmp/*' 'var/lib/pkg/depot/*/*.cards-*' '... *.a' \
			'usr/share/gir-1.0' 'usr/share/ri' 'usr/share/backgrounds/nutyx'
		for d in "$db"/*.devel; do
			[ -d "$d" ] || continue
			echo "var/lib/pkg/DB/${d##*/}"
			# files only: a directory may be shared with the other half
			{ grep -v '/$' "$d/files" || true; } | sed 's/[][*?\\]/\\&/g'
		done
	} > "$leave"
	info "left out of the live image: $(grep -c . "$leave") paths, $(ls -d "$db"/*.devel 2>/dev/null | wc -l) .devel halves"
	# Squash from inside the image, with its own squashfs-tools. NuTyX's
	# live init uses the usual top-level directories; /boot rides along
	# for the installer, which copies this same image to disk.
	mount_chroot "$ROOTFS"
	in_chroot "
		set -e
		cd /
		dirs=''
		for d in boot opt bin etc lib lib64 root run sbin usr var home srv; do [ -e /\$d ] && dirs=\"\$dirs \$d\"; done
		mksquashfs \$dirs /tmp/iso-boot/fleuret.sfs -comp zstd -Xcompression-level 15 \\
			-noappend -no-progress -wildcards -ef /tmp/iso-leave
	"
	umount_chroot "$ROOTFS"
	rm -f "$leave"
	mv "$ROOTFS/tmp/iso-boot/fleuret.sfs" "$ISO_STAGE/boot/fleuret.sfs"
	info "live image: $(du -h "$ISO_STAGE/boot/fleuret.sfs" | cut -f1)"
}
