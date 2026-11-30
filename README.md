# Fleuret Linux

*La beauté est une force.*

![The boot plate](docs/screenshots/plate-boot-1080p.jpg)

Fleuret is a "hyper aesthete" distribution: the system itself is the art.
It dresses NuTyX in Louis XV rocaille, brocade and marquetry, with a
French military second theme for pomp. Its emblem is a dagger balanced
point-down on a fleur-de-lis.

Underneath, it is a NuTyX system with **sysvinit as PID 1**. NuTyX's
binaries and its `cards` package manager do the heavy lifting, and
`piquet` runs the systemd unit files that NuTyX packages ship, without
systemd ever booting.

| | |
|---|---|
| Base | NuTyX binaries via `cards`, plus Fleuret's own `salle` collection |
| PID 1 | sysvinit 3.15 with CRUX-style `rc` scripts |
| Services | `piquet`: runs `.service` and `.socket` units directly |
| Sessions | elogind; systemd stays installed only as libsystemd, udevd, tmpfiles and sysusers |
| Desktop | MangoWM, Quickshell, GTK 3 and 4 themes Fleuret-Cour and Fleuret-Garde |
| Target | Framework 13 Pro (Intel and AMD boards) |

## Building

On any Linux with `git`, `curl`, `bsdtar` and about 25 GB free:

```sh
git clone https://github.com/factionparadox/FleuretLinux && cd FleuretLinux && sudo ./forge
```

The ISO lands in `out/`. Forge runs six stages and skips any that are
already done. You can re-run one stage on its own with `sudo ./forge salle`,
for example:

1. **bootstrap**: NuTyX's own `install-nutyx` lays down the base.
2. **packages**: binaries from the NuTyX repositories (`forge.d/config`).
3. **salle**: builds the overlay ports with `pkgmk` inside the image.
4. **fleuret**: identity, GRUB defaults, `piquet` services.
5. **live**: the squashfs, and a live initramfs derived from NuTyX's.
6. **iso**: a hybrid ISO that boots on UEFI (themed GRUB) and BIOS.

`sudo ./forge chroot` gives you a shell inside the image, and
`sudo ./forge status` shows which stages are done.

## How sysvinit and systemd share the house

NuTyX dropped SysV at the end of 2026, so every NuTyX package now expects
systemd. Fleuret keeps systemd installed for its libraries and tools but
takes away its PID-1 entry points:

* `pkgadd.conf` rules (`rootfs/etc/fleuret/pkgadd.rules`) stop
  `usr/bin/{init,halt,poweroff,reboot,shutdown}` from ever being
  installed. systemd is then reinstalled once under those rules, so its
  package database no longer claims them and no upgrade brings them back.
  This has been tested against the real NuTyX repository.
* sysvinit lives in `/usr/lib/sysvinit` and links the familiar names.
  GRUB passes `init=/usr/lib/sysvinit/init`.
* `elogind` provides `org.freedesktop.login1`; PAM uses `pam_elogind`.
* `piquet` reads unit files where packages put them: `Type=simple`,
  `exec`, `forking`, `oneshot`, `notify` and `dbus`, along with
  `Restart=`, drop-ins, templates, conditions and socket activation
  (polkit 128's agent helper needs `Accept=yes`). It has a test suite:

  ```sh
  python3 -m unittest discover piquet/tests
  ```

  ```sh
  piquet enable --now NetworkManager
  ```

## The look

| Cour | Garde |
|---|---|
| ![](docs/screenshots/gtk4-cour.png) | ![](docs/screenshots/gtk4-garde.png) |
| ![](docs/screenshots/salut-cour.png) | ![](docs/screenshots/salut-garde.png) |

The art kit in `art/` is generated vector ornament: C- and S-scrolls
integrated from curvature, acanthus, rocaille shells, garlands, the
cartouche frame, a trophée d'armes, and marquetry, brocade and semé
tiles. `python3 art/tools/build.py` regenerates every SVG and PNG. The
GTK themes are built on the target from GTK's own default theme,
recoloured by role through `art/palette.json`, so they always match the
installed GTK.

On the 29th of each month (the 28th in a February without a 29th) GRUB
shows the Saint-Michel plate. On 29 September it shows the grand one.

See [docs/DESIGN.md](docs/DESIGN.md) for the full design.

## Layout

```
forge, forge.d/   the build
salle/            Fleuret's cards ports (ORDER is the build order)
piquet/           the unit runner and its tests
rc/               inittab, rc, rc.d services, getty, fleuret-plate
initramfs/        live-init.sh: the patches to NuTyX's initramfs init
desktop/          Mango config, session, fleuret-theme, skel
salut/            the graphical installer and its root backend
live/             the live session hooks
theme/            GTK theme builder and ornament layers
art/              palette, generators, sources and renders
```

## Status

Tested so far:
* the NuTyX bootstrap
* the systemd/sysvinit hand-over in `pkgadd`
* piquet's 15 tests, plus real NuTyX unit files
* the live-init patches against NuTyX's shipped `init.in`
* both GTK themes rendered with GTK 3 and 4
* the installer UI, and its backend in dry run
* shellcheck over every script

Not yet run end to end:
* the salle builds (wlroots, scenefx, Mango, Quickshell, elogind)
* booting the ISO
* the Framework hardware

The Quickshell shell (cartouche bar, lily launcher, lock screen) is the
next piece.

## Credits

Built on [NuTyX](https://nutyx.org) and its `cards`, `install-nutyx` and
initramfs (LGPL-2.1+), [sysvinit](https://github.com/slicer69/sysvinit),
[elogind](https://github.com/elogind/elogind),
[MangoWM](https://github.com/DreamMaoMao/mangowc),
[Quickshell](https://quickshell.org) and
[EB Garamond](https://github.com/octaviopardo/EBGaramond12) (OFL). The
ornament is drawn in the spirit of Meissonnier and Mondon, whose plates
have been in the public domain for centuries.

Fleuret's own code and art are GPL-3.0-or-later.
