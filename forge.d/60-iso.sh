# SPDX-License-Identifier: GPL-3.0-or-later
# Stage 6: a hybrid ISO that boots on UEFI (GRUB, themed) and legacy BIOS
# (ISOLINUX), from a DVD or a USB stick. All the tools come from the image.

stage_iso() {
	[ -f "$ISO_STAGE/boot/fleuret.sfs" ] || die "run the live stage first"
	local s="$ISO_STAGE"
	mkdir -p "$s/boot/grub/themes" "$s/isolinux" "$s/EFI/BOOT"

	# GRUB theme from the fleuret-art package
	rm -rf "$s/boot/grub/themes/fleuret"
	cp -a "$ROOTFS/usr/share/grub/themes/fleuret" "$s/boot/grub/themes/fleuret"
	cp "$ROOTFS/usr/share/grub/unicode.pf2" "$s/boot/grub/" 2>/dev/null || true

	local cmd="init=/usr/lib/fleurinit/fleurinit live"
	cat > "$s/boot/grub/grub.cfg" <<-EOF
	# Fleuret Linux live medium
	set default=0
	set timeout=8
	insmod all_video
	insmod gfxterm
	insmod png
	loadfont /boot/grub/themes/fleuret/garamond-24.pf2
	loadfont /boot/grub/themes/fleuret/garamond-18.pf2
	loadfont /boot/grub/unicode.pf2
	set gfxmode=auto
	terminal_output gfxterm
	set theme=/boot/grub/themes/fleuret/theme.txt

	menuentry "Fleuret Linux $FLEURET_VERSION" --class fleuret {
	    linux /boot/kernel $cmd quiet loglevel=3
	    initrd /boot/initrd-live
	}
	menuentry "Fleuret Linux — copied into memory" --class fleuret {
	    linux /boot/kernel $cmd toram quiet loglevel=3
	    initrd /boot/initrd-live
	}
	menuentry "Fleuret Linux — every line of the boot" --class fleuret {
	    linux /boot/kernel $cmd testiso rootdelay=5
	    initrd /boot/initrd-live
	}
	if [ "\$grub_platform" = "efi" ]; then
	menuentry "Firmware settings" --class settings { fwsetup }
	fi
	EOF

	cat > "$s/isolinux/isolinux.cfg" <<-EOF
	UI vesamenu.c32
	MENU TITLE Fleuret Linux $FLEURET_VERSION
	MENU BACKGROUND splash.png
	MENU COLOR title  * #FF2B2118 #00000000 none
	MENU COLOR sel    * #FFF4ECD8 #FF1F3A7A none
	MENU COLOR unsel  * #FF2B2118 #00000000 none
	MENU COLOR border * #00000000 #00000000 none
	MENU VSHIFT 18
	MENU MARGIN 20
	TIMEOUT 80
	DEFAULT live
	LABEL live
	  MENU LABEL Fleuret Linux $FLEURET_VERSION
	  KERNEL /boot/kernel
	  APPEND initrd=/boot/initrd-live $cmd quiet loglevel=3
	LABEL toram
	  MENU LABEL Fleuret Linux - copied into memory
	  KERNEL /boot/kernel
	  APPEND initrd=/boot/initrd-live $cmd toram quiet loglevel=3
	LABEL verbose
	  MENU LABEL Fleuret Linux - every line of the boot
	  KERNEL /boot/kernel
	  APPEND initrd=/boot/initrd-live $cmd testiso rootdelay=5
	EOF
	cp "$ROOTFS/usr/share/fleuret/art/isolinux-splash.png" "$s/isolinux/splash.png"

	# Build the EFI image and the ISO inside the image, where GRUB,
	# syslinux, mtools and xorriso all are.
	mount_chroot "$ROOTFS"
	mkdir -p "$ROOTFS/tmp/iso"
	mount --bind "$s" "$ROOTFS/tmp/iso"
	local name
	name="Fleuret-$FLEURET_VERSION-$(date +%Y%m%d).iso"
	in_chroot "
		set -e
		cd /tmp/iso
		for f in isolinux.bin ldlinux.c32 libcom32.c32 libutil.c32 vesamenu.c32; do
			cp /usr/lib/syslinux/\$f isolinux/ 2>/dev/null || cp /usr/share/syslinux/\$f isolinux/
		done
		cat > /tmp/grub-early.cfg <<'EOG'
search --no-floppy --set=root --file /boot/fleuret.sfs
set prefix=(\$root)/boot/grub
configfile \$prefix/grub.cfg
EOG
		grub-mkimage -O x86_64-efi -o EFI/BOOT/BOOTX64.EFI -c /tmp/grub-early.cfg -p /boot/grub \
			iso9660 part_gpt part_msdos fat normal search search_fs_file configfile linux \
			all_video efi_gop gfxterm gfxmenu png jpeg font echo test true loadenv \
			chain reboot halt
		rm -f efiboot.img
		mkfs.vfat -C -n FLEURETEFI efiboot.img 4096 >/dev/null
		mmd -i efiboot.img ::/EFI ::/EFI/BOOT
		mcopy -i efiboot.img EFI/BOOT/BOOTX64.EFI ::/EFI/BOOT/
		mbr=/usr/lib/syslinux/isohdpfx.bin; [ -f \$mbr ] || mbr=/usr/share/syslinux/isohdpfx.bin
		xorriso -as mkisofs -iso-level 3 -full-iso9660-filenames -R -J \
			-volid '$ISO_LABEL' -appid 'Fleuret Linux $FLEURET_VERSION' \
			-publisher 'Fleuret Linux' -preparer 'forge' \
			-isohybrid-mbr \$mbr \
			-eltorito-boot isolinux/isolinux.bin -eltorito-catalog isolinux/boot.cat \
			-no-emul-boot -boot-load-size 4 -boot-info-table \
			-eltorito-alt-boot -e efiboot.img -no-emul-boot -isohybrid-gpt-basdat \
			-o /tmp/$name /tmp/iso
	"
	umount "$ROOTFS/tmp/iso"
	umount_chroot "$ROOTFS"
	mv "$ROOTFS/tmp/$name" "$OUT/$name"
	(cd "$OUT" && sha256sum "$name" > "$name.sha256")
	msg "ISO: $OUT/$name ($(du -h "$OUT/$name" | cut -f1))"
}
