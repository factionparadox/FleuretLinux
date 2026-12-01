// SPDX-License-Identifier: GPL-3.0-or-later
// The screen's backlight. Read from /sys/class/backlight; set by asking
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
