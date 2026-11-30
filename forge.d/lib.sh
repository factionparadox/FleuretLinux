# SPDX-License-Identifier: GPL-3.0-or-later
# forge.d/lib.sh — helpers shared by the forge stages.

if [ -t 1 ]; then
	GOLD=$'\033[38;5;179m'; RED=$'\033[38;5;124m'; DIM=$'\033[2m'; OFF=$'\033[0m'
else
	GOLD=""; RED=""; DIM=""; OFF=""
fi

msg()  { printf '%s\342\232\234%s %s\n' "$GOLD" "$OFF" "$*"; }
info() { printf '  %s%s%s\n' "$DIM" "$*" "$OFF"; }
warn() { printf '%s\342\234\227%s %s\n' "$RED" "$OFF" "$*" >&2; }
die()  { warn "$*"; exit 1; }

# ask "question" -> 0 for y, 1 for n. One keypress, no Enter.
ask() {
	local k
	while true; do
		printf '%s [y/n] ' "$1"
		read -r -n1 -s k
		case $k in
			y|Y) echo y; return 0 ;;
			n|N) echo n; return 1 ;;
		esac
	done
}

need() {
	local missing=()
	for t in "$@"; do command -v "$t" >/dev/null 2>&1 || missing+=("$t"); done
	[ ${#missing[@]} -eq 0 ] || die "missing on the host: ${missing[*]}"
}

# ---------------------------------------------------------------- chroot
mount_chroot() {
	local r=$1
	mkdir -p "$r"/{dev,proc,sys,run,tmp,fleuret}
	mountpoint -q "$r/dev"     || mount --bind /dev "$r/dev"
	mountpoint -q "$r/dev/pts" || mount -t devpts devpts "$r/dev/pts" -o gid=5,mode=620
	mountpoint -q "$r/proc"    || mount -t proc proc "$r/proc"
	mountpoint -q "$r/sys"     || mount -t sysfs sysfs "$r/sys"
	mountpoint -q "$r/run"     || mount -t tmpfs tmpfs "$r/run"
	mountpoint -q "$r/fleuret" || mount --bind "$REPO" "$r/fleuret"
	[ -e "$r/etc/resolv.conf" ] || cp -L /etc/resolv.conf "$r/etc/resolv.conf" 2>/dev/null || true
}

umount_chroot() {
	local r=$1 m
	for m in fleuret run sys proc dev/pts dev; do
		mountpoint -q "$r/$m" && umount -l "$r/$m"
	done
	return 0
}

# in_chroot "commands" — run a bash snippet inside the image
in_chroot() {
	local proxy=() v
	for v in http_proxy https_proxy no_proxy HTTP_PROXY HTTPS_PROXY NO_PROXY; do
		[ -n "${!v:-}" ] && proxy+=("$v=${!v}")
	done
	chroot "$ROOTFS" env -i HOME=/root TERM="${TERM:-linux}" \
		PATH=/usr/bin:/usr/sbin:/bin:/sbin LANG=C LC_ALL=C FLEURET=/fleuret "${proxy[@]}" \
		/usr/bin/bash -c "$1"
}

# words "list" -> one line, whitespace collapsed
words() { echo $1; }

stage_done() { touch "$WORK/.stage-$1"; }
stage_is_done() { [ -e "$WORK/.stage-$1" ]; }
