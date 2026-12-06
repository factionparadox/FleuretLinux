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
//   clipboard toggle | isOpen   what has been copied
//   capture taken FILE          fleuret-capture reports a picture
//   power sleep | hibernate | canSleep | canHibernate | lockAfter | sleepAfter
//   say word WHAT UNDER         a word on the screen for a moment
//   display scale | asleep | economy | night
//   tray count | menu N | choose TEXT   the tray's programs; open the Nth
//                               one's menu; take the row that reads TEXT
pragma Singleton
import Quickshell
import Quickshell.Io
import Quickshell.Services.Mpris
import Quickshell.Services.SystemTray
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
    property bool clip: false           // the clipboard panel
    property var trayMenu: null         // the tray menu being shown, and where
    property real trayX: 0
    property var trayScreen: null
    property string osd: ""             // "sound", "light" or "word": what the OSD shows
    property string word: ""            // for "word": what to say, and under it
    property string detail: ""
    property int osdTick: 0
    signal chosen(string text)          // a row of the open tray menu, by what it says

    readonly property var player: {
        const all = Mpris.players.values;
        return all.find(p => p.isPlaying) || all[0] || null;
    }
    function show(what) { osd = what; osdTick++ }
    function say(what, under) { word = what; detail = under || ""; show("word") }
    function only(what) {               // one panel at a time
        launcher = what === "launcher" ? !launcher : false;
        cabinet = what === "cabinet" ? !cabinet : false;
        leaving = what === "leaving" ? !leaving : false;
        clip = what === "clip" ? !clip : false;
        trayMenu = null;
    }
    function open(page) {               // the cabinet, at a page; again closes it
        if (cabinet && tab === page) { cabinet = false; return }
        launcher = leaving = clip = false; trayMenu = null; tab = page; cabinet = true
    }
    function menu(handle, x, screen) {  // a tray menu, under its icon; again closes it
        const again = trayMenu === handle;
        launcher = cabinet = leaving = clip = false;
        trayX = x; trayScreen = screen; trayMenu = again ? null : handle;
    }
    // That the screen is locked is written down, so that a shell started
    // again after dying comes back locked: MangoWM keeps the screen shut
    // meanwhile, and only a shell that asks for the password can open it.
    readonly property string lockNote: (Quickshell.env("XDG_RUNTIME_DIR") || "/tmp") + "/fleuret-locked"
    onLockedChanged: Quickshell.execDetached(["sh", "-c", locked ? ": > \"$1\"" : "unlink \"$1\" 2>/dev/null; true", "sh", lockNote])
    Process {
        running: true
        command: ["test", "-e", root.lockNote]
        onExited: code => { if (code === 0) root.locked = true }
    }
    // The live medium's user has no password, and whoever is trying it
    // or reading the installer should not find the screen locked on them.
    property bool live: false
    Process {
        running: true
        command: ["test", "-e", "/run/fleuret/live"]
        onExited: code => root.live = code === 0
    }
    function lock() { launcher = cabinet = leaving = clip = false; trayMenu = null; locked = true }
    function sleep() { Power.sleep() }
    function hibernate() { Power.hibernate() }
    function leave() { Quickshell.execDetached(["mmsg", "dispatch", "quit"]) }
    function restart() { Power.restart() }
    function powerOff() { Power.off() }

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
        target: "clipboard"
        function toggle(): void { root.only("clip") }
        function isOpen(): bool { return root.clip }
    }
    IpcHandler {
        target: "capture"
        function taken(file: string): void {
            const name = file.slice(file.lastIndexOf("/") + 1);
            Notes.keep(Lang.t("Capture", "Screenshot"), name, file);
            root.say(Lang.t("Capture prise", "Screenshot taken"), name);
            Chime.play("screen-capture");
        }
    }
    IpcHandler {
        target: "power"
        function sleep(): void { Power.sleep() }
        function hibernate(): void { Power.hibernate() }
        function canSleep(): bool { return Power.canSleep }
        function canHibernate(): bool { return Power.canHibernate }
        function lockAfter(): int { return Prefs.lockAfter }
        function sleepAfter(): int { return Prefs.sleepAfter }
    }
    IpcHandler {            // a word on the screen for a moment, from a script
        target: "say"
        function word(what: string, under: string): void { Notes.keep("Fleuret", what, under); root.say(what, under) }
    }
    IpcHandler {
        target: "display"
        function scale(): string { return Display.chosen }
        function asleep(): bool { return Display.asleep }
        function economy(): bool { return Display.economy }
        function night(): bool { return Prefs.nightLight }
    }
    IpcHandler {
        target: "tray"
        function count(): int { return SystemTray.items.values.length }
        function menu(n: int): void {
            const it = SystemTray.items.values[n];
            if (it && it.hasMenu)
                root.menu(it.menu, 99999, Quickshell.screens[0]);
        }
        function choose(text: string): void { root.chosen(text) }
        function isOpen(): bool { return root.trayMenu !== null }
    }
    IpcHandler {
        target: "sound"
        function up(): void { Sound.step(0.05); root.show("sound"); Chime.play("audio-volume-change") }
        function down(): void { Sound.step(-0.05); root.show("sound"); Chime.play("audio-volume-change") }
        function mute(): void { Sound.mute(); root.show("sound") }
    }
    IpcHandler {
        target: "light"
        function up(): void { Light.step(0.05); root.show("light") }
        function down(): void { Light.step(-0.05); root.show("light") }
        function keysUp(): void { Light.stepKeys(0.34) }
        function keysDown(): void { Light.stepKeys(-0.34) }
    }
    IpcHandler {
        target: "music"
        function toggle(): void { if (root.player) root.player.togglePlaying() }
        function next(): void { if (root.player) root.player.next() }
        function previous(): void { if (root.player) root.player.previous() }
    }
}
