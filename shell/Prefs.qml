// SPDX-License-Identifier: GPL-3.0-or-later
// What the user has chosen in the cabinet and wants kept: written to
// ~/.config/fleuret/shell.json as it changes, read back at the start.
//   lockAfter    minutes left alone before the screen locks (0: never)
//   sleepAfter   minutes left alone before the machine sleeps (0: never)
//   chargeLimit  how full the battery may get, in hundredths (100: full)
//   screenOffAfter  minutes left alone before the screen sleeps (0: never)
//   nightLight   warm the screen's colours in the evening
//   langue       the shell's voice: "fr" or "en" (see Lang.qml)
//   sons         Fleuret's sounds (see Chime.qml)
pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    property alias lockAfter: store.lockAfter
    property alias sleepAfter: store.sleepAfter
    property alias chargeLimit: store.chargeLimit
    property alias screenOffAfter: store.screenOffAfter
    property alias nightLight: store.nightLight
    property alias langue: store.langue
    property alias sons: store.sons

    FileView {
        path: (Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config") + "/fleuret/shell.json"
        watchChanges: true
        onFileChanged: reload()
        onAdapterUpdated: writeAdapter()
        onLoadFailed: e => { if (e === FileViewError.FileNotFound) writeAdapter() }
        JsonAdapter {
            id: store
            property int lockAfter: 5
            property int sleepAfter: 0
            property int chargeLimit: 100
            property int screenOffAfter: 10
            property bool nightLight: false
            property string langue: "fr"
            property bool sons: true
        }
    }
}
