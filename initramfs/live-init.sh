#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# live-init.sh IN OUT — derive Fleuret's live-boot /init from NuTyX's.
#
# NuTyX's initramfs init (LGPL-2.1-or-later, by Gerard Beekmans and
# Thierry Nuttens) already knows how to find the boot medium, mount the
# squashfs and overlay it in RAM. Fleuret changes only what it must:
#   - PID 1 is FleurInit, not systemd
#   - the medium is labelled FLEURET and the image is boot/fleuret.sfs
#   - a live boot goes straight to the system, without NuTyX's text
#     installer being required
# Each patch is checked, so a change upstream stops the build loudly
# instead of producing an ISO that cannot boot.

set -euo pipefail
in=$1
out=$2
cp "$in" "$out"

patch_line() {   # patch_line 'sed expression' 'what must now be present'
	sed -i "$1" "$out"
	grep -qF -- "$2" "$out" || { echo "live-init: patch failed: $2" >&2; exit 1; }
}

patch_line 's|^init=/usr/lib/systemd/systemd$|init=/usr/lib/fleurinit/fleurinit|' \
	'init=/usr/lib/fleurinit/fleurinit'
patch_line 's|^ISOLABEL="nutyxcd"$|ISOLABEL="FLEURET"|' \
	'ISOLABEL="FLEURET"'
patch_line 's|NuTyX\.squashfs|fleuret.sfs|g' \
	'$SQFS/fleuret.sfs'
patch_line 's|^\tSETUP_INIT_FILE=$(which setup-nutyx)$|\t[ "$live" == "yes" ] \&\& do_start_live\n\tSETUP_INIT_FILE=$(which setup-nutyx)|' \
	'[ "$live" == "yes" ] && do_start_live'
# A live boot is the only kind this initramfs is for.
patch_line 's|^live=$|live="yes"|; s|^device=$|device=\nlive="yes"|' \
	'live="yes"'
chmod 755 "$out"
