// SPDX-License-Identifier: GPL-3.0-or-later
// How hard the machine is working: processor, memory, disk. Read from
// /proc every few seconds, and only while something is looking
// (`watched`).
pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    id: root
    property bool watched: false
    property real cpu: 0
    property real memory: 0
    property real disk: 0
    property var last: [0, 0]

    Timer {
        interval: 3000
        running: root.watched
        repeat: true
        triggeredOnStart: true
        onTriggered: { stat.reload(); mem.reload(); df.running = true }
    }
    FileView {
        id: stat
        path: "/proc/stat"
        onLoaded: {
            const f = text().split("\n")[0].trim().split(/\s+/).slice(1).map(Number);
            const total = f.reduce((a, b) => a + b, 0), idle = f[3] + f[4];
            if (root.last[0] > 0 && total > root.last[0])
                root.cpu = 1 - (idle - root.last[1]) / (total - root.last[0]);
            root.last = [total, idle];
        }
    }
    FileView {
        id: mem
        path: "/proc/meminfo"
        onLoaded: {
            const t = text(), get = k => Number((t.match(new RegExp(k + ":\\s+(\\d+)")) || [0, 0])[1]);
            const total = get("MemTotal");
            if (total > 0)
                root.memory = 1 - get("MemAvailable") / total;
        }
    }
    Process {
        id: df
        command: ["df", "-P", "/"]
        stdout: StdioCollector {
            onStreamFinished: {
                const f = text.trim().split("\n").pop().split(/\s+/);
                if (f.length > 4)
                    root.disk = Number(f[4].replace("%", "")) / 100;
            }
        }
    }
}
