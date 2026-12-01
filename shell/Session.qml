// SPDX-License-Identifier: GPL-3.0-or-later
// What is open, and the doors in from outside (fleuret-shell ipc ...):
//   launcher toggle | open | close | isOpen
//   lock lock | isLocked
//   cabinet toggle | page NAME | where     the settings panel under the bar
//   session toggle            lock, sleep, leave, restart, power off
//   sound up | down | mute
//   light up | down
//   music toggle | next | previous
//   status network | wifi | bluetooth | sound | power | profile
pragma Singleton
import Quickshell
import Quickshell.Io
import Quickshell.Services.Mpris
import Quickshell.Services.UPower
import Quickshell.Networking
import QtQuick

Singleton {
    id: root
    property bool launcher: false
    property bool locked: false
    property bool cabinet: false
    property string tab: "reglages"    // the cabinet's page: reglages reseau bluetooth energie agenda avis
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
    function open(page) {               // the cabinet, at a page; again closes it
        if (cabinet && tab === page) { cabinet = false; return }
        launcher = leaving = false; tab = page; cabinet = true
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
        function page(name: string): void { root.open(name) }
        function isOpen(): bool { return root.cabinet }
        function where(): string { return root.tab }
    }
    IpcHandler {            // what the bar's four readings say, for scripts and tests
        target: "status"
        function network(): string { return Net.word }
        function bluetooth(): string { return Net.blue }
        function sound(): string { return !Sound.ready ? "aucun" : Sound.muted ? "muet" : String(Math.round(Sound.volume * 100)) }
        function power(): string { return Net.power }
        function profile(): string { return PowerProfile.toString(PowerProfiles.profile) }
        function wifi(): string { return !Net.wifi ? "absent" : Networking.wifiEnabled ? "allumé" : "éteint" }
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
