// SPDX-License-Identifier: GPL-3.0-or-later
// Fleuret's shell. Each part is its own file and does one thing.
//
// On the screen:
//   Bar            the cartouche bar (Tags, Clock, Tray, Status)
//   Launcher       the lily launcher, with sums
//   Dash           the cabinet: settings, network, Bluetooth, power, calendar, notices
//   Notifications  what applications say, as it is said
//   Osd            volume and backlight, when the keys change them
//   SessionMenu    lock, sleep, leave, restart, power off
//   Lock           the lock screen
//   Polkit         the administrator's password, when a program needs it
// Behind it:
//   Theme          the colours of the current dress
//   Session        what is open, and the commands from outside
//   Sound, Light, Net, Notes, Sys the things the panels read and set
//   Idle           locks an unattended screen
// Shared parts: Cabinet, Gauge, Bouton, Label, Fleuron, Shade.
import Quickshell

ShellRoot {
    Bar {}
    Launcher {}
    Dash {}
    Notifications {}
    Osd {}
    SessionMenu {}
    Lock {}
    Polkit {}
    Idle {}
}
