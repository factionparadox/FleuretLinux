# Fleuret — the design

## The idea

Fleuret is a hyper-aesthete distribution in which the system itself is
the art. It takes its look from Louis XV (Louis Quinze) furniture and
ornament: the rocaille of Meissonnier's *Table d'appartement* and
Mondon's plates, red-chalk console designs, gilt arabesque panels, and
the mirror-and-mantel designs of the period. That means rocaille,
brocade and marquetry, with asymmetry where rococo wants it.

## The name

A *fleuret* is a fencing foil. The word comes from the Italian
*fioretto*, "little flower", after the bud-shaped button on the tip. A
blade named after a flower carries the emblem, the motto and the One in
a Million Dalek in a single word.

Fencing names the parts of the system:

* **FleurInit**: PID 1, Fleuret's own
* **salle**: the overlay repository (the fencing hall)
* **piquet**: the unit runner (a picket guard, and the court card game,
  which suits a distribution run on *cards*)
* **salut**: the installer (the salute before a bout)
* **Garde**: the military theme (the guard, and the on-guard stance)

## The emblem and the motto

The regimental mark is a dagger point-down, balanced on the top petal of
a fleur-de-lis: strength resting on beauty, and held up by it.

The motto is ***La beauté est une force***. It comes from the One in a
Million Dalek (*Shadow of Humanity*), who wore flowers and was told by
the Emperor that the flowers were dying, so beauty could not be
strength. The motto is the answer to that.

**The easter egg:** a single tiny flower tucked behind the dagger's left
quillon, small enough to pass for scrollwork until you look closely. It
appears only on the full-size emblem (the boot screen, the About panel
and the Garde lock screen), never at launcher size.

## The fleur-de-lis

The fleur-de-lis is a recurring leitmotif that appears now and again,
not on every surface:

* full size on the boot screen
* on the launcher, and as its button at the end of the bar
* on the lock screen, one small lily for each character of the password
* occasionally elsewhere: a notification cartouche, the About
  watermark, the regimental colour, the repository's mark, the
  checkbox tick

Everywhere else, the rocaille, brocade and marquetry do the work, so the
lily reads as a signature rather than as wallpaper.

## Two dresses

**La Cour** (the default): pale cream `#F4ECD8` for surfaces, bleu roi
`#1F3A7A` for accents and the focused border, and old gold `#B08D3A` for
every moulding and scroll. Title bars are paper brocade with a gilt rule
beneath, sidebars are marquetry under a cream veil, and the selected
row carries a gilt mark.

**La Garde**: French military pomp, drawn from the 1er RPIMa and the
Ancien Régime's Gardes françaises.
* Colours: regimental blue `#1B2A55`, red facings `#A3232E`, white lace
  `#F6F2E8` and gold lace `#C29A44`.
* Amaranth `#8E2A55` (the regiment's beret) appears rarely: urgent
  notifications, the lock screen's ribbon, the shutdown prompt.
* The trophée d'armes: crossed colours (a white cross on blue powdered
  with lilies), sabres, a drum and laurel, tied with an amaranth ribbon.
* *Qui ose gagne* on the lock screen.
* Notifications drop in from the top edge on a small canopy, which
  folds away.

Empire is part of the regiment's history and is fair game.

## The shell

The shell is cabinet work, and it is built in layers the way a Louis XV
commode is: veneer, then stringing, then the ground, then gilt-bronze
mounts standing proud of all of it.

* **The mounts** (scrolls, shells, swags, lace, frames) are lit from the
  upper left as rounded relief, with a glint, and each throws a soft
  shadow down and to the right. This is done once, in the art kit
  (`kit.relief`), so every piece is lit the same way.
* **Chasing.** The relief follows what is drawn on each piece: a darker
  line is a groove, so shells are fluted, leaves veined and roses cut
  petal by petal, and a fine grain mats the gilt.
* **Shells and living things.** The scallop is the shell's signature
  after the lily: it crowns every frame between two crossed palms, hangs
  from the bar's apron and from every joint of its lace, turns the
  bar's ends, and is the handle of every gauge. Roses end the scrolls
  and fill the swags; a flowering branch climbs each side of the
  launcher; a bird sits on its crest and a butterfly has found the
  flowers.
* **Flower marquetry.** A panel of veneer with flowers let into it in
  stained woods: a ribbon and a rose in the middle, branches of roses
  and tulips to either side, a bird on one and a butterfly over the
  other. It heads the cabinet and the session menu and closes the
  launcher's list. In Garde it is brass and pewter in tortoiseshell.
* **Marquetry.** Parquetry in tumbling blocks (three veneers, so the flat
  band reads as little steps) runs along the top of the bar and borders
  the launcher, the notifications and the lock screen's tablets; a
  trellis with flowers borders the lock screen. Cour is tulipwood,
  kingwood and satinwood, each with its grain. Garde is Boulle work: brass on ebony and red
  tortoiseshell.
* **Stringing.** Wherever marquetry meets a ground there are two fillets,
  ebony and boxwood.
* **Grounds** are damask, woven: the figure is satin standing a thread
  proud of a twill ground (palmettes in an ogival lattice, with no lily
  in it: this covers whole panels, and the lily is kept for where it
  means something). They sit below the marquetry, in its shadow.
* **Lettering** is EB Garamond throughout; the hour is cut into the
  surface. There are no icon fonts: tags are Roman numerals, the one in
  view in a gilt medallion; readings are a word and a number; a bud
  between two leaves is every separator.

The bar is a console table seen from the front: parquetry, stringing, a
rail of damask, a gilt rule, and lace hanging from the rule in scallops.
A bracket with a shell turns each end. The cartouche hangs from the
middle like the table's apron, with a shell at its dip and a swag of
flowers either side; the hour is in the rail and the date in the apron.
The bar throws a shadow on the desktop, and the apron's shell spills
over the window beneath it.

The launcher is one framed panel: crest, swags, a bud half way up each
side, a shell beneath. Notifications are the same frame small. The lock
screen is a plate: the emblem, a tablet either side for the hour and the
date like the supporters of a shield, and a carved piece in each corner.
Both dresses use the same compositions.

The clipboard's memory and a tray program's menu are the same cabinet
again: the first with a list like the launcher's (pictures in small gilt
frames), the second a small one under its icon. Nothing a program draws
for itself is left on the bar: a tray menu drawn by GTK or Qt would be
the one plain thing on a carved surface.

The power key asks rather than acts (elogind is told to leave it alone,
and MangoWM opens the session menu for it), and restart and power off on
the Énergie page want a second click. The screen locks before any sleep,
however it was asked for.

MangoWM's own shadows are kept for windows only. It gives a layer a
plain rectangle, which is wrong for carved pieces, so the shell paints
its shadows itself.

## The plates

* **Boot:** an engraved title plate. A double-ruled border, the emblem
  in a cartouche, the name in spaced capitals, the motto in italic, and
  plate captions in the corners (*Fleuret inv. et sculp.*, *Planche I*).
* **Saint-Michel:** on the 29th of every month (the 28th in a February
  without a 29th), GRUB shows the Saint-Michel plate. It appears
  monthly so it isn't obscure.
* **Saint-Michel, grand:** on 29 September, the real Saint-Michel day,
  the plate gets a gilt border and the full motto: *La beauté est une
  force · Qui ose gagne*. Nothing else is added.

GRUB cannot read a calendar, so `fleuret-plate` chooses the plate at boot
(for today) and at shutdown (for the next boot).

## Art

The art is Fleuret's own vector work, not pixel art, drawn from
centuries-old public-domain sources. Every motif is generated in
`art/tools`. Scrolls are integrated from a curvature function that is
gentle in the middle and tightens exponentially at the ends, which is how
a carver cuts a volute. Each motif can be inked four ways: gilt,
engraved (with burin hatching), sanguine (red chalk) and Garde.

## Technical shape

One job each, in the Unix manner: PID 1 only looks after processes; each
rc.d script sets up one thing; `fleuret-theme` only records the choice
and runs the parts in `theme.d`, each of which dresses one thing; the
session starts whatever is in `autostart.d`.

* NuTyX binaries and cards for everything. NuTyX's `install-nutyx`
  lays the base, and forge pins NuTyX's stable `os` collection.
* FleurInit as PID 1: a small BSD-style init written for Fleuret. No
  runlevels and no `inittab`: `/etc/rc` at boot, `/etc/ttys` for the
  logins, signals for halt, power-off, reboot and single user.
* rc in FreeBSD's manner: `rc.subr`, `/etc/rc.d` scripts with `PROVIDE:`
  and `REQUIRE:` lines ordered by `rcorder`, `rc.conf` switches, and the
  `service` and `sysrc` commands.
* systemd is kept only as a library and toolbox (libsystemd, libudev,
  udevd, tmpfiles, sysusers), in the Devuan way. Its PID-1 entry points
  are excluded by `pkgadd.conf`.
* elogind for seats and sessions; `pam_systemd` becomes `pam_elogind`.
* polkit is rebuilt (`salle/polkit`) to find sessions through elogind.
  NuTyX's asks libsystemd, which reads systemd's cgroup names; under
  FleurInit there are none, so it could never tell who was sitting at
  the machine, and no agent could register. Quickshell carries a small
  patch for the same reason (it takes the session from
  `XDG_SESSION_ID`). A NuTyX update of polkit would undo this; the port
  has the same version and a later release.
* The kernel is NuTyX's default. The userspace kernel headers are ours
  (`linux-headers`), matched to that kernel; they live in
  `/usr/lib/linux-headers` with links from `/usr/include`, and a pkgadd
  rule keeps `glibc.devel`'s Linux 6.1 copies off the disk.
* piquet runs unit files directly, so NuTyX's packages work unchanged.
* The live and installed systems are the same image. salut copies the
  squashfs to disk, then removes the live-only packages.
