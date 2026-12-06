# Fleuret Linux

*La beauté est une force.*

![The boot plate](docs/screenshots/plate-boot-1080p.jpg)

Fleuret is a "hyper aesthete" distribution: the system itself is the art.
It dresses NuTyX in Louis XV rocaille, brocade and marquetry, with a
French military second theme for pomp. Its emblem is a dagger balanced
point-down on a fleur-de-lis.

Underneath, it is a NuTyX system whose PID 1 is **FleurInit**, Fleuret's
own init in the BSD manner, with FreeBSD-style rc scripts. NuTyX's
binaries and its `cards` package manager do the heavy lifting, and
`piquet` runs the systemd unit files that NuTyX packages ship, without
systemd ever booting.

| | |
|---|---|
| Base | NuTyX binaries via `cards`, plus Fleuret's own `salle` collection |
| PID 1 | FleurInit: `/etc/rc`, `/etc/ttys`, `rc.d` ordered by `rcorder`, `rc.conf` |
| Services | `piquet`: runs `.service` and `.socket` units directly |
| Sessions | elogind; systemd (liberated: no birthDate, no homed or userdbd) stays installed only as libsystemd, udevd, tmpfiles and sysusers |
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
   What only the build needed stays out of it: the package archives
   cards downloaded, the `.devel` halves the ports were built against,
   static libraries. The image is 1.6 GB and unpacks to 4.7 GB (the
   build root is 8.8 GB). `cards install NAME.devel` brings a
   development half back on an installed system.
6. **iso**: a hybrid ISO that boots on UEFI (themed GRUB) and BIOS.

`sudo ./forge chroot` gives you a shell inside the image, and
`sudo ./forge status` shows which stages are done.

To build only some ports, name them: `sudo ./forge salle mangowc`. The
packages land in `work/salle-packages/` as ordinary cards packages, so
they install on any NuTyX with `pkgadd`. Source archives placed in
`work/sources/` are used instead of downloading.

The kernel is NuTyX's own. Its `glibc.devel` still carries userspace
kernel headers from Linux 6.1, so the `linux-headers` port supplies the
ones that match the kernel Fleuret boots (7.3.6). Bump its version when
NuTyX moves the kernel.

## FleurInit

FleurInit looks after processes and nothing else: it runs `/etc/rc`,
keeps the logins in `/etc/ttys` alive, reaps orphans, and stands the
machine down when signalled. It never mounts or unmounts anything; that
is the rc scripts' work. There are no runlevels and no `inittab`.

Each piece does one job. Every `/etc/rc.d` script sets up one thing
(`hostname`, `loopback`, `localtime`, `clock`, `fsck`, `root`, `swap`,
`sysusers`, `tmpfiles` ...). `halt`, `poweroff` and `reboot` only signal
PID 1; `shutdown` is a script that warns, waits and then calls them.

| | |
|---|---|
| `/etc/rc` | runs every `/etc/rc.d` script in the order `rcorder` works out from their `PROVIDE:` and `REQUIRE:` lines |
| `/etc/rc.conf` | your settings (`dbus_enable="YES"`); defaults are in `/etc/defaults/rc.conf` |
| `service dbus restart` | run one script; `service -e` lists what is enabled |
| `sysrc hostname=salon` | change `rc.conf` |
| `/etc/ttys` | the logins; `kill -HUP 1` rereads it |
| `halt`, `poweroff`, `reboot`, `shutdown` | signal PID 1 (`SIGUSR1`, `SIGUSR2`, `SIGINT`); `-f` goes straight to the kernel |
| `kill -TERM 1` | single user; leaving the shell boots again |

If `/etc/rc` fails (a root file system `fsck` cannot mend, say), you get
a single-user shell instead of a dead machine. A shutdown runs
`/etc/rc.shutdown` with a time limit, asks every process to leave, then
runs `/etc/rc.final`, which puts the file systems away. Adding `single` to the kernel line in GRUB boots to the shell.

```sh
sudo make -C fleurinit check
```

```sh
sudo tests/vm-desktop.sh
```

The second boots what forge has built in QEMU and leaves a screenshot
and the serial log in `out/`.

That runs FleurInit as PID 1 of a PID namespace, 20 tests in all. It has
also been booted in QEMU under the NuTyX kernel with the real rc scripts.

## The shell

Fleuret's shell is a Quickshell configuration in `/usr/share/fleuret/shell`
(a copy in `~/.config/quickshell/fleuret` takes its place). Each part
is one file.

| | |
|---|---|
| the bar | the lily opens the launcher; MangoWM's tags in Roman numerals; the window's title; the hour and date in the cartouche; the tray (the other mouse button opens a program's menu, drawn by the shell); four readings that are always there, network, Bluetooth, sound and power (a click opens that page of the cabinet); the shell at the end opens the session menu |
| `Super`+`Space` | the launcher: type, `Up`/`Down`, `Enter`. A sum typed there is worked out. The session's own actions are at the end of the list |
| `Super`+`D` | the cabinet, six pages that are always there: **Réglages** (volume, microphone, backlight, mute, silence, keep awake, the dress, what is playing, processor/memory/disk), **Réseau** (wired links, Wi-Fi on and off, networks in range, the key for a new one), **Bluetooth** (on and off, search, connect and pair), **Énergie** (battery, time left, power profile, a ceiling on the charge where the battery has one, how long before an idle screen locks and the machine sleeps, and the machine itself: lock, sleep, hibernate, leave, restart, power off), **Agenda**, **Avis** (recent notifications). A page whose hardware is missing says so |
| `Super`+`Escape`, or the power key | the session menu: lock, sleep, hibernate (where the machine can), log out, restart, power off. The power key asks; it does not act. Held down, it still cuts the power |
| `Super`+`V` | what has been copied, text and pictures, the last forty: `Enter` puts one back on the clipboard, `Delete` forgets it. Anything a password manager marks as secret is never kept |
| `Print` | a picture of the screen; `Shift`+`Print` or `Super`+`Shift`+`S`, of a part you drag out. Saved in your pictures folder under `Captures` and put on the clipboard |
| `Super`+`L` | the lock screen. One lily for each character typed, or a finger on the reader once one is enrolled (`fleuret-empreinte`, or the cabinet's Réglages). An unattended screen locks itself after five minutes (the Énergie page changes that), and the screen is locked before any sleep, a closed lid included |
| `Super`+`T` or `Super`+`Return` | a terminal (foot). `Super`+`E`, the files (Thunar); `Super`+`B`, Firefox; `Super`+`C`, Vesktop |
| `Super`+`Shift`+`T` | the other dress, everywhere at once |
| volume, brightness and media keys | change them, with a gauge on the screen |
| `fleuret-shell launcher`, `cabinet`, `session`, `clipboard`, `lock`, `sound up`, `light down`, `music next` ...; `fleuret-capture`, `fleuret-clip` | the same from a terminal or a script |

The shell is also the polkit agent (it asks for the administrator's
password when a program needs it) and the notification server.

The **login screen** is the lock screen's plate, run by greetd as its own
user in a Mango with no keys bound: the name of the last person to log
in (Tab or the arrows for another), the password, and the session.
Autologin, if you chose it in Salut, logs you in once after each boot.

Things happen to the sound of a harpsichord: a message, the volume keys,
the charger, a picture of the screen, a rolled chord as the desktop
comes up. **Les sons** in the cabinet's Réglages turns them off. Each
dress has three wallpapers; **Un autre tableau**, or `fleuret-tableau
next`, goes to the next, and each dress remembers its own.

Firefox and Vesktop wear the dress too: Firefox through a line
`fleuret-theme` puts at the top of each profile's `userChrome.css`
(your own rules there stay, after it), Vesktop through a Vencord theme
it switches on once (switch it off in Vencord and it stays off). Both
change with `Super`+`Shift`+`T`; Firefox at its next start. Writer sets
new documents in EB Garamond.

## Keeping it

    fleuret-upgrade

does everything, in this order: a snapshot of the system as it is; NuTyX's
packages through cards (with Fleuret's liberated systemd built first
when NuTyX moves systemd on); Fleuret's own ports, rebuilt from its
repository where they have changed since they were built
(`fleuret-salle`, which keeps a copy in `/var/lib/fleuret/source`); and
the boot image's changes put back (`fleuret-initrd`).

On Btrfs (Salut's default) the system is the subvolume `@`, beside
`@home`, `@snapshots` and `@swap`, so going back never touches your
files. The last eight snapshots taken before upgrades are kept.

    fleuret-retour                     list them, and go back to one
    fleuret-retour take before ...     take one now
    fleuret-retour /dev/nvme0n1p2      the same from the live USB, for a Fleuret that will not start

The system you leave is kept as `@old-DATE` until `fleuret-retour`
asks, next time, whether to delete it.

Hibernation wakes from the swap partition, or from the swap file:
Salut puts `resume=` (and `resume_offset=`) on the kernel's command
line, and `fleuret-initrd` teaches NuTyX's initramfs to act on it.

## French, or English

Fleuret speaks French: the shell, the cabinet, the lock screen, Salut,
fastfetch's labels. Anyone who would rather have English can switch
with the button in the cabinet's Réglages, the button in Salut's
header, or

    fleuret-langue en        (fr to go back, toggle for the other one)

The shell changes at once. Names stay French in both: Fleuret, La Cour,
La Garde and the motto. Salut sets the installed system to whichever
language it was used in.

## How FleurInit and systemd share the house

Fleuret's systemd is its own build, not NuTyX's: the same version, with
the `birthDate` field systemd added to its user records (for age
verification) patched out, and with `systemd-homed` and `systemd-userdbd`
not built at all. The patch is ported from Jeffrey Sardina's Liberated
systemd, the fork the AUR's `systemd-liberated-git` builds. It is held
over NuTyX's build like polkit and fastfetch, and when NuTyX moves
systemd on, `fleuret-upgrade` builds the liberated systemd at the new
version before it upgrades anything else. If the patch ever stops
fitting, it stops and asks rather than upgrade around it.

NuTyX dropped SysV at the end of 2026, so every NuTyX package now expects
systemd. Fleuret keeps systemd installed for its libraries and tools but
takes away its PID-1 entry points:

* `pkgadd.conf` rules (`rootfs/etc/fleuret/pkgadd.rules`) stop
  `usr/bin/{init,halt,poweroff,reboot,shutdown}` from ever being
  installed. systemd is then reinstalled once under those rules, so its
  package database no longer claims them and no upgrade brings them back.
  This has been tested against the real NuTyX repository.
* FleurInit lives in `/usr/lib/fleurinit` and links the familiar names.
  GRUB passes `init=/usr/lib/fleurinit/fleurinit`.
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

The terminal is foot, which can show pictures, so fastfetch draws the
emblem, the dagger on the lily, as the real gilt artwork rather than as
text. Fleuret builds its own fastfetch for this (with ImageMagick), and
foot with its fcft and tllist, since NuTyX carries none of them.
Vesktop (Discord with Vencord) comes from its own release, with
xdg-desktop-portal-wlr built here so it, and Firefox, can share the
screen; with two screens, you click the one to share.

EB Garamond is the house face everywhere a proportional face can go:
GTK, the shell, the installer, GRUB, and fontconfig's default serif and
sans-serif, so Firefox and anything else that asks for a default gets
it too. The terminal and the text console keep a monospace.

Fleuret draws its own icons for what you meet everywhere: the programs
it ships, folders and places, drives and devices, and documents by type. One set of shapes,
two dresses that switch with the rest: in the Cour, cream lacquer and
gilt with the marks in bleu roi; in the Garde, regimental blue with red
facings and gold lace. A folder's front is a cartouche edged in gilt,
a document is a sheet with its corner turned and a gilt rule.

Each program is an object of the period in the same lacquer and gilt:
Thunar a commode, Firefox a terrestrial globe, foot a slate, mpv a little
theatre, xarchiver a coffer, galculator a Pascaline, the text editor a
scroll, Loupe an oval frame, Papers an open book, GParted a cut disc,
htop a gauge, Bluetooth a medallion, Vesktop a painted fan, the network settings a Chappe
telegraph. LibreOffice is one bound set, a colour of morocco for each
program with its mark on the cover. The launcher shows them beside each
name. A program Fleuret does not ship keeps the icon it came with:
nothing falls back to Papirus's program icons. The toolbar and status
glyphs are Fleuret's as well: 94 drawings under 152 names (close, menu,
search, back, volume, network, the padlock...), a pen 1.5 wide with
lozenges for dots, taking the dress's ink from GTK
(`art/tools/glyphs.py`). The few a program asks for that Fleuret has
not drawn come from the **Fleuret** theme underneath (Papirus in
Fleuret's colours, built on the target from the Papirus that is
installed), and the start-here logo is the gilt lily.

![](docs/screenshots/icons.png)

![](docs/screenshots/icons-apps.png)

![](docs/screenshots/glyphs.png)

![](docs/screenshots/wallpapers.png)

The **Fleuret-cursors** theme is old gold edged in ink; links are pointed at
with the fleur-de-lis, and the busy cursor is a ring of gilt beads.

![](docs/screenshots/cursors.png)

On the 29th of each month (the 28th in a February without a 29th) GRUB
shows the Saint-Michel plate. On 29 September it shows the grand one.

See [docs/DESIGN.md](docs/DESIGN.md) for the full design.

## Layout

```
forge, forge.d/   the build
salle/            Fleuret's cards ports (ORDER is the build order)
piquet/           the unit runner and its tests
fleurinit/        PID 1, halt/reboot/poweroff/shutdown, rcorder, tests
tests/            vm-desktop.sh: the stack, and the live session, in a QEMU VM
rc/               rc, rc.subr, rc.d scripts, rc.conf, ttys, service, sysrc
initramfs/        live-init.sh: the patches to NuTyX's initramfs init
desktop/          Mango config, session, theme.d and autostart.d parts, skel
shell/            the Quickshell shell: bar, launcher, lock screen, notifications
salut/            the graphical installer and its root backend
live/             the live session hooks
theme/            GTK theme builder and ornament layers
art/              palette, generators, sources and renders
```

## Status

Tested so far:
* the NuTyX bootstrap
* the systemd hand-over in `pkgadd`
* FleurInit: 20 tests as a real PID 1, and a QEMU boot to login and
  power-off under the NuTyX kernel
* piquet's 15 tests, plus real NuTyX unit files
* the live-init patches against NuTyX's shipped `init.in`
* both GTK themes rendered with GTK 3 and 4
* the installer UI, and its backend in dry run
* shellcheck over every script

* every port built as a NuTyX package by `forge salle`: the kernel
  headers, FleurInit, elogind 257.16, polkit 128 (for elogind),
  power-profiles-daemon 0.30, piquet, the rc scripts, wlroots
  0.20.2, scenefx 0.5, mangowc 0.19.6, swaybg, CLI11, quickshell 0.3.2,
  EB Garamond, the art, both GTK themes, the desktop, the installer and
  the live hooks
* the stack booted in a VM (`tests/vm-desktop.sh`): FleurInit as PID 1
  on the NuTyX root, udev, D-Bus, elogind and piquet from the rc
  scripts, MangoWM on a virtual GPU, a Quickshell panel on it, and a
  clean power-off
* the live session in a VM (`tests/vm-desktop.sh session`): the live
  user is logged in on tty1, elogind gives it a session and the seat,
  MangoWM starts by itself with the wallpaper and sound, Xwayland
  stays asleep until an X program asks for it, and the installer opens
  in the Cour theme. This is run on the tree unpacked from the live
  image, so on what is shipped and not on the build root

* the shell in that same session, in both dresses: the bar, the cabinet,
  the launcher, the session menu, a notification, the polkit agent
  registering, and the lock screen refusing a wrong password and
  lifting for the right one

![The Cour desktop](docs/screenshots/shell-cour.jpg)
![The cabinet](docs/screenshots/shell-cabinet-cour.jpg)
![The cabinet's network page](docs/screenshots/shell-reseau-cour.jpg)
![The cabinet's power page](docs/screenshots/shell-energie-cour.jpg)
![What has been copied](docs/screenshots/shell-clipboard-cour.jpg)
![A tray program's menu](docs/screenshots/shell-tray-menu-cour.jpg)
![The launcher](docs/screenshots/shell-launcher-cour.jpg)
![The lock screen](docs/screenshots/shell-lock-cour.jpg)
![The Garde launcher](docs/screenshots/shell-launcher-garde.jpg)
![The Garde lock screen](docs/screenshots/shell-lock-garde.jpg)

### The laptop under the desktop

| | what happens | by |
|---|---|---|
| a fine screen | each screen is scaled to its fineness when the session starts and when one is plugged in: 2 from 240 dots per inch (the Framework 13's 2880×1920 panel has 257), 1.5 from 185, 1.25 from 150. The cabinet's *Échelle de l'écran* line, or `fleuret-display scale 1.75`, keeps another | `fleuret-display`, wlr-randr |
| left alone | the screen locks after 5 minutes, goes dark after 10, and the machine may sleep; the Énergie page sets all three. The live medium never locks by itself | the shell, wlopm |
| the evening | *Veilleuse* in the cabinet warms the screen's colours from 19:30 to 07:00 | wlsunset |
| memory short | swap kept compressed in memory, half of it and at most 8 GB, ahead of any swap on disk (`sysrc zram_enable=NO` to have none). Salut can add a swap file | `rc.d/zram` |
| on the battery | the sound card, PCIe links and idle USB devices (not keyboards or mice) are let sleep, and under the *Économie* profile MangoWM draws no shadows and runs no animations | `power-source`, the shell |
| a USB stick | mounted under `/run/media/YOU` when it is put in, and the shell says where | `fleuret-mount`, udisks2 |
| the clock | kept by systemd's time service, run by piquet | systemd-timesyncd |
| the shell dies | it is started again, and if the screen was locked it comes back locked | the session |
| an upgrade | `fleuret-upgrade` is `cards sync` and `cards upgrade`. cards calls Fleuret's ports "unmaintained" (NuTyX does not carry them) and leaves them alone. polkit shares its name with NuTyX's, so Fleuret's build is kept in the image and put back, then and at each boot, if an upgrade replaced it | `rc.d/held` |
| the keyboard's light | a slider in the cabinet and the two keys, where the keyboard has one | elogind |

What stands behind those pages, and how far each has been run:

| | service | in the VM |
|---|---|---|
| network | NetworkManager | wired link up by DHCP and shown as *filaire*; a test Wi-Fi radio found and switched; no access point in range, so joining a network is not exercised |
| sound | PipeWire and WirePlumber (in NuTyX's `pipewire`) | a sound card found; volume read and changed |
| power | UPower, power-profiles-daemon (our port: NuTyX has none) | a test battery read; the profile changed |
| Bluetooth | BlueZ | no adapter in a VM: the page says so. Untested beyond that |
| backlight | elogind | no backlight in a VM. Untested |
| screen pictures | grim, slurp (our ports: NuTyX has neither) | a picture of the whole screen taken, saved and put on the clipboard. Dragging out a region needs a hand on the mouse: not exercised |
| clipboard | wl-clipboard (our port), `fleuret-clip` | text and a picture copied, kept, and listed in the panel. Putting one back with `Enter` is not exercised |
| tray | the shell's own menu | a test program takes a place in the tray; its menu opens with a tick, a greyed row, a rule and a menu within the menu; a row taken reaches the program |
| sleep and idle | elogind | sleep is offered (the VM cannot hibernate, so that is hidden); the idle lock fires after five minutes, and the time is changed through the kept preferences. Sleep itself, the lock on a closed lid, the power key and the charge ceiling need the real machine: untested |

Measured in that VM (emulated, and drawn in software, so only the
proportions mean anything): left locked and alone the shell takes 2% of
a processor and MangoWM 1%. It had been 115% and 87%: where a frame
takes longer to draw than Qt will wait to hear it was shown, Qt draws
it again without end, and the lock's hidden text field set that off
twice a second. The shell now waits longer and the lock keeps no text
field. A machine with a graphics card never met this; a VM without one
did. `/run/fleuret/boot.times` says when each boot script was begun;
waiting for devices (udev) is the longest step.

* the ISO, from its boot loader to an installed system
  (`tests/vm-iso.sh bios` and `tests/vm-iso.sh uefi`, both pass):
  ISOLINUX or GRUB, the live desktop from the squashfs, an installation
  by salut's backend onto a blank disk with a swap file, and that disk
  booted on its own: FleurInit as PID 1, the new user logged in, MangoWM
  and the shell up in the dress that was chosen, the network connected,
  the live helpers gone

![The installed system, in the Garde](docs/screenshots/installed-garde.jpg)

Not there, or not run:
* the Framework itself: sleep, the lid, the power key, the charge
  ceiling, the backlight, the keyboard's light, Wi-Fi and Bluetooth with
  real radios, the battery savings
* the night light (a VM's screen has no colour table to warm)
* firmware updates and the fingerprint reader: NuTyX carries neither
  fwupd nor fprintd, and Fleuret does not port them yet
* hibernation: the swap file is made, but nothing yet tells the kernel
  where to resume from
* the installer's own window driven by hand; the test drives its
  backend, which is what the window calls
* a VM with no virtio or other accelerated graphics card (plain VGA,
  VirtualBox's default): MangoWM refuses to draw in software there and
  the session does not start

## Credits

Built on [NuTyX](https://nutyx.org) and its `cards`, `install-nutyx` and
initramfs (LGPL-2.1+), [elogind](https://github.com/elogind/elogind),
[MangoWM](https://github.com/DreamMaoMao/mangowc),
[Quickshell](https://quickshell.org) and
[EB Garamond](https://github.com/octaviopardo/EBGaramond12) (OFL).
FleurInit's rc scripts follow FreeBSD's `rc.subr` and `rcorder` in
design; the code is Fleuret's own. The
ornament is drawn in the spirit of Meissonnier and Mondon, whose plates
have been in the public domain for centuries.

Fleuret's own code and art are GPL-3.0-or-later.
