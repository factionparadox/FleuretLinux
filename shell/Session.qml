// SPDX-License-Identifier: GPL-3.0-or-later
// What is open, and the doors in from outside (fleuret-shell ipc ...):
//   launcher toggle | open | close | isOpen
//   lock lock | isLocked
//   cabinet toggle            the settings panel under the bar
//   session toggle            lock, sleep, leave, restart, power off
//   sound up | down | mute
//   light up | down
//   music toggle | next | previous
pragma Singleton
import Quickshell
import Quickshell.Io
import Quickshell.Services.Mpris
import QtQuick

Singleton {
    id: root
    property bool launcher: false
    property bool locked: false
    property bool cabinet: false
    property bool leaving: false        // the session menu
    property bool awake: false          // keep the screen from idling
    property string osd: ""             // "sound" or "light": what the OSD shows
    property int osdTick: 0

    readonly property var player: {
        const all = Mpris.players.values;
        return all.find(p => p.isPlaying) || all[0] || null;
    }
    function show(what) { osd = what; osdTick++ }
    function only(what) {               // one panel at a time
        launcher = what === "launcher" ? !launcher : false;
        cabinet = what === "cabinet" ? !cabinet : false;
        leaving = what === "leaving" ? !leaving : false;
    }
    function lock() { launcher = cabinet = leaving = false; locked = true }
    function sleep() { lock(); Quickshell.execDetached(["sh", "-c", "sleep 1; loginctl suspend"]) }
    function leave() { Quickshell.execDetached(["mmsg", "dispatch", "quit"]) }
    function restart() { Quickshell.execDetached(["loginctl", "reboot"]) }
    function powerOff() { Quickshell.execDetached(["loginctl", "poweroff"]) }

    IpcHandler {
        target: "launcher"
        function toggle(): void { root.only("launcher") }
        function open(): void { root.launcher = true }
        function close(): void { root.launcher = false }
        function isOpen(): bool { return root.launcher }
    }
    IpcHandler {
        target: "lock"
        function lock(): void { root.lock() }
        function isLocked(): bool { return root.locked }
    }
    IpcHandler {
        target: "cabinet"
        function toggle(): void { root.only("cabinet") }
        function isOpen(): bool { return root.cabinet }
    }
    IpcHandler {
        target: "session"
        function toggle(): void { root.only("leaving") }
        function isOpen(): bool { return root.leaving }
    }
    IpcHandler {
        target: "sound"
        function up(): void { Sound.step(0.05); root.show("sound") }
        function down(): void { Sound.step(-0.05); root.show("sound") }
        function mute(): void { Sound.mute(); root.show("sound") }
    }
    IpcHandler {
        target: "light"
        function up(): void { Light.step(0.05); root.show("light") }
        function down(): void { Light.step(-0.05); root.show("light") }
    }
    IpcHandler {
        target: "music"
        function toggle(): void { if (root.player) root.player.togglePlaying() }
        function next(): void { if (root.player) root.player.next() }
        function previous(): void { if (root.player) root.player.previous() }
    }
}
