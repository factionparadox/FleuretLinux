// SPDX-License-Identifier: GPL-3.0-or-later
// Fleuret's shell. Each part is its own file and does one thing:
//   Bar            the cartouche bar (Tags, Clock, Status)
//   Launcher       the lily launcher
//   Lock           the lock screen
//   Notifications  what applications have to say
// Fleuron and Shade are the small parts they share.
// Theme holds the colours of the current dress; Session what is open.
import Quickshell

ShellRoot {
    Bar {}
    Launcher {}
    Lock {}
    Notifications {}
}
