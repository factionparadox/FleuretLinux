// SPDX-License-Identifier: GPL-3.0-or-later
// The network, the radio and the power, as the bar and the cabinet both
// need them: what there is, whether it is on, and one word for each.
// Nothing here hides when hardware is missing; it says so.
pragma Singleton
import Quickshell
import Quickshell.Bluetooth
import Quickshell.Networking
import Quickshell.Services.UPower
import QtQuick

Singleton {
    id: root
    // --- network
    readonly property bool running: Networking.backend === NetworkBackendType.NetworkManager
    readonly property var devices: Networking.devices ? Networking.devices.values : []
    readonly property var wifi: devices.find(d => d.type === DeviceType.Wifi) || null
    readonly property var wired: devices.filter(d => d.type === DeviceType.Wired)
    readonly property var joined: wifi ? (Array.from(wifi.networks.values).find(n => n.connected) || null) : null
    readonly property var networks: wifi ? Array.from(wifi.networks.values)
        .sort((a, b) => (b.connected - a.connected) || (b.signalStrength - a.signalStrength)).slice(0, 8) : []
    readonly property string word: !running ? "arrêté"
        : wired.some(d => d.connected) ? "filaire"
        : joined ? joined.name
        : wifi && !Networking.wifiEnabled ? "éteint"
        : "hors ligne"

    // --- bluetooth
    readonly property var adapter: Bluetooth.defaultAdapter
    readonly property var gear: adapter ? Array.from(adapter.devices.values)
        .sort((a, b) => (b.connected - a.connected) || (b.paired - a.paired) || a.name.localeCompare(b.name)) : []
    readonly property string blue: !adapter ? "absent" : !adapter.enabled ? "éteint"
        : (gear.find(d => d.connected) || { name: "actif" }).name

    // --- power
    readonly property var battery: UPower.displayDevice
    readonly property bool hasBattery: !!(battery && battery.ready && battery.isLaptopBattery)
    readonly property real charge: !hasBattery ? 0 : battery.percentage <= 1 ? battery.percentage : battery.percentage / 100
    readonly property bool charging: hasBattery && (battery.state === UPowerDeviceState.Charging || battery.state === UPowerDeviceState.PendingCharge)
    readonly property string power: !hasBattery ? "secteur" : Math.round(charge * 100) + (charging ? " ↑" : "")
    function span(seconds) {
        const m = Math.round(seconds / 60);
        return Math.floor(m / 60) + " h " + String(m % 60).padStart(2, "0");
    }
    readonly property string remaining: !hasBattery ? ""
        : charging && battery.timeToFull > 0 ? Lang.t("Pleine dans ", "Full in ") + span(battery.timeToFull)
        : !charging && battery.timeToEmpty > 0 ? Lang.t("Encore ", "Left: ") + span(battery.timeToEmpty)
        : battery.state === UPowerDeviceState.FullyCharged ? Lang.t("Pleine", "Full") : ""

    // the charger, coming and going
    Connections {
        target: UPower
        function onOnBatteryChanged() { Chime.play(UPower.onBattery ? "power-unplug" : "power-plug") }
    }
}
