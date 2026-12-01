// SPDX-License-Identifier: GPL-3.0-or-later
// What is open, and the doors in from outside:
//   fleuret-shell launcher     (ipc call launcher toggle)
//   fleuret-shell lock         (ipc call lock lock)
pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    id: root
    property bool launcher: false
    property bool locked: false

    IpcHandler {
        target: "launcher"
        function toggle(): void { root.launcher = !root.launcher }
        function open(): void { root.launcher = true }
        function close(): void { root.launcher = false }
        function isOpen(): bool { return root.launcher }
    }
    IpcHandler {
        target: "lock"
        function lock(): void { root.launcher = false; root.locked = true }
        function isLocked(): bool { return root.locked }
    }
}
