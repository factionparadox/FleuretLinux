// SPDX-License-Identifier: GPL-3.0-or-later
// The readings on the right of the bar: network, sound, battery, and
// the word "Cabinet" when there is none of those, so the door is always
// there. Each shows only when there is something to read.
import Quickshell
import Quickshell.Networking
import Quickshell.Services.UPower
import QtQuick

Row {
    id: root
    spacing: 10

    readonly property var battery: UPower.displayDevice
    readonly property string network: {
        const devices = Networking.devices ? Networking.devices.values : [];
        for (const d of devices) {
            if (!d.connected)
                continue;
            if (d.type !== DeviceType.Wifi)
                return "filaire";
            for (const n of d.networks.values)
                if (n.connected)
                    return n.name;
            return "sans fil";
        }
        return "";
    }

    StatusItem {
        id: net
        visible: root.network !== ""
        label: "Réseau"
        value: root.network
    }
    Fleuron { visible: net.visible && sound.visible; anchors.verticalCenter: parent.verticalCenter }
    StatusItem {
        id: sound
        visible: Sound.ready
        label: "Son"
        value: Sound.muted ? "muet" : Math.round(Sound.volume * 100)
    }
    Fleuron { visible: (net.visible || sound.visible) && pile.visible; anchors.verticalCenter: parent.verticalCenter }
    StatusItem {
        id: pile
        readonly property real pct: !root.battery ? 0 : root.battery.percentage <= 1 ? root.battery.percentage * 100 : root.battery.percentage
        visible: !!(root.battery && root.battery.ready && root.battery.isLaptopBattery)
        label: root.battery && root.battery.state === UPowerDeviceState.Charging ? "Charge" : "Pile"
        value: Math.round(pct)
        warn: pct < 15 && UPower.onBattery
    }
    StatusItem {
        visible: !net.visible && !sound.visible && !pile.visible
        label: "Cabinet"
        value: ""
    }
}
