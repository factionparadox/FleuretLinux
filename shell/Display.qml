// SPDX-License-Identifier: GPL-3.0-or-later
// The screen: how large things are drawn on it, its warmth in the
// evening, its sleep, and what MangoWM spends on it.
//
//   scale     fleuret-display works a scale out from how fine the screen
//             is, or keeps the one chosen here (~/.config/fleuret/display)
//   night     wlsunset warms the colours from 19:30 to 07:00 while
//             Prefs.nightLight is on
//   off, on   the screens sleep and wake (Idle asks for it)
//   economy   under the power-saving profile MangoWM draws no shadows and
//             runs no animations: ~/.config/fleuret/mango-power.conf,
//             which its settings read last
pragma Singleton
import Quickshell
import Quickshell.Io
import Quickshell.Services.UPower
import QtQuick

Singleton {
    id: root
    property string chosen: "auto"       // "auto", or the scale kept for every screen
    property bool asleep: false
    readonly property var steps: ["auto", "1", "1.25", "1.5", "1.75", "2"]
    readonly property bool economy: PowerProfiles.profile === PowerProfile.PowerSaver
    readonly property string home: Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config"

    function scale(to) {
        chosen = to;
        Quickshell.execDetached(["fleuret-display", "scale", to]);
    }
    function next() { scale(steps[(steps.indexOf(chosen) + 1) % steps.length]) }
    function off() { if (!asleep) { asleep = true; Quickshell.execDetached(["fleuret-display", "off"]) } }
    function on() { if (asleep) { asleep = false; Quickshell.execDetached(["fleuret-display", "on"]) } }

    FileView {
        path: root.home + "/fleuret/display"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            const all = text().split("\n").map(l => l.trim().split(/\s+/)).find(f => f[0] === "*");
            root.chosen = all && root.steps.includes(all[1]) ? all[1] : "auto";
        }
        onLoadFailed: root.chosen = "auto"
    }
    // a screen plugged in later is scaled as the others were
    Connections {
        target: Quickshell
        function onScreensChanged() { Quickshell.execDetached(["fleuret-display"]) }
    }
    Process {
        running: Prefs.nightLight
        command: ["wlsunset", "-t", "4000", "-T", "6500", "-S", "07:00", "-s", "19:30"]
    }
    onEconomyChanged: thrift.restart()
    Component.onCompleted: thrift.restart()
    Timer {
        id: thrift
        interval: 400
        onTriggered: Quickshell.execDetached(["sh", "-c",
            "f=\"$1/fleuret/mango-power.conf\"; mkdir -p \"${f%/*}\"; want=\"$2\"; "
            + "[ \"$(cat \"$f\" 2>/dev/null)\" = \"$want\" ] && exit 0; "
            + "printf '%s\\n' \"$want\" > \"$f\"; mmsg dispatch reload_config",
            "sh", root.home,
            root.economy ? "# written by the shell: the power-saving profile is on\nanimations=0\nlayer_animations=0\nshadows=0"
                         : "# written by the shell: nothing to save just now"])
    }
}
