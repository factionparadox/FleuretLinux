// SPDX-License-Identifier: GPL-3.0-or-later
// Fleuret's shell. Each part is its own file and does one thing.
//
// On the screen:
//   Bar            the cartouche bar (Tags, Clock, Tray, Status)
//   Launcher       the lily launcher, with sums
//   Clip           what has been copied, to be had again
//   TrayMenu       the menu of a program in the tray
//   Dash           the cabinet: settings, network, Bluetooth, power, calendar, notices
//   Notifications  what applications say, as it is said
//   Osd            volume and backlight, when the keys change them
//   SessionMenu    lock, sleep, hibernate, leave, restart, power off
//   Lock           the lock screen
//   Polkit         the administrator's password, when a program needs it
// Behind it:
//   Theme          the colours of the current dress
//   Session        what is open, and the commands from outside
//   Sound, Light, Net, Power, Notes, Sys   the things the panels read and set
//   Display        the screen's scale, night light, sleep and thrift
//   Prefs          what the user chose, kept between sessions
//   Idle           locks an unattended screen, and may put the machine to sleep
//   Chime          Fleuret's sounds
// The login screen is greeter.qml, its own root (fleuret-greeter runs it).
// Shared parts: Cabinet, Gauge, Bouton, Label, Fleuron, Shade.
import Quickshell

ShellRoot {
    Bar {}
    Launcher {}
    Clip {}
    TrayMenu {}
    Dash {}
    Notifications {}
    Osd {}
    SessionMenu {}
    Lock {}
    Polkit {}
    Idle {}
}
