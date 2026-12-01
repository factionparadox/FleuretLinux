// SPDX-License-Identifier: GPL-3.0-or-later
// The screen's backlight, and the keyboard's where it has one (the
// Framework's is /sys/class/leds/chromeos::kbd_backlight). Read from
// /sys/class/backlight and /sys/class/leds; set by asking
// elogind (which may write there for the session at the seat), so no
// helper program and no special rights are needed.
pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    id: root
    property string device: ""
    property int max: 0
    property int raw: 0
    readonly property bool available: device !== "" && max > 0
    readonly property real level: available ? raw / max : 0

    function set(v) {
        if (!available)
            return;
        const want = Math.round(Math.max(0.02, Math.min(1, v)) * max);
        raw = want;
        Quickshell.execDetached(["busctl", "call", "org.freedesktop.login1", "/org/freedesktop/login1/session/auto",
            "org.freedesktop.login1.Session", "SetBrightness", "ssu", "backlight", device, String(want)]);
    }
    function step(d) { set(level + d) }

    property string keys: ""             // the keyboard's light, if it has one
    property int keysMax: 0
    property int keysRaw: 0
    readonly property bool hasKeys: keys !== "" && keysMax > 0
    readonly property real keysLevel: hasKeys ? keysRaw / keysMax : 0
    function setKeys(v) {
        if (!hasKeys)
            return;
        const want = Math.round(Math.max(0, Math.min(1, v)) * keysMax);
        keysRaw = want;
        Quickshell.execDetached(["busctl", "call", "org.freedesktop.login1", "/org/freedesktop/login1/session/auto",
            "org.freedesktop.login1.Session", "SetBrightness", "ssu", "leds", keys, String(want)]);
    }
    function stepKeys(d) { setKeys(keysLevel + d) }
    Process {
        running: true
        command: ["sh", "-c", "for d in /sys/class/leds/*kbd_backlight*; do [ -e \"$d/brightness\" ] && echo \"${d##*/} $(cat \"$d/max_brightness\") $(cat \"$d/brightness\")\" && break; done"]
        stdout: StdioCollector {
            onStreamFinished: {
                const f = text.trim().split(" ");
                if (f.length === 3) { root.keys = f[0]; root.keysMax = Number(f[1]); root.keysRaw = Number(f[2]) }
            }
        }
    }

    Process {
        running: true
        command: ["sh", "-c", "for d in /sys/class/backlight/*; do [ -e \"$d/brightness\" ] && echo \"${d##*/} $(cat \"$d/max_brightness\") $(cat \"$d/brightness\")\" && break; done"]
        stdout: StdioCollector {
            onStreamFinished: {
                const f = text.trim().split(" ");
                if (f.length === 3) { root.device = f[0]; root.max = Number(f[1]); root.raw = Number(f[2]) }
            }
        }
    }
}
