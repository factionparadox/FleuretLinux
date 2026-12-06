// SPDX-License-Identifier: GPL-3.0-or-later
// Fleuret's sounds (a harpsichord, plucked: art/tools/sounds.py), played
// through PipeWire when something happens: a notification, the volume
// keys, the charger, a picture of the screen. Prefs.sons turns them off.
pragma Singleton
import Quickshell
import QtQuick

Singleton {
    readonly property string dir: "/usr/share/sounds/fleuret/stereo/"
    function play(name) {
        if (Prefs.sons)
            Quickshell.execDetached(["pw-play", "--media-role=Notification", dir + name + ".oga"]);
    }
}
