// SPDX-License-Identifier: GPL-3.0-or-later
// The readings on the right of the bar: network, sound, battery. Each
// shows only when there is something to read. The wheel over the sound
// changes the volume; a click mutes it.
import Quickshell
import Quickshell.Networking
import Quickshell.Services.Pipewire
import Quickshell.Services.UPower
import QtQuick

Row {
    id: root
    spacing: 10

    readonly property var sink: Pipewire.defaultAudioSink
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

    PwObjectTracker { objects: root.sink ? [root.sink] : [] }

    StatusItem {
        id: net
        visible: root.network !== ""
        label: "Réseau"
        value: root.network
    }
    Diamond { visible: net.visible && sound.visible; anchors.verticalCenter: parent.verticalCenter; size: 3 }
    StatusItem {
        id: sound
        visible: !!(root.sink && root.sink.audio)
        label: "Son"
        value: !visible ? "" : root.sink.audio.muted ? "muet" : Math.round(root.sink.audio.volume * 100)
        MouseArea {
            anchors.fill: parent
            onClicked: root.sink.audio.muted = !root.sink.audio.muted
            onWheel: w => {
                const v = root.sink.audio.volume + (w.angleDelta.y > 0 ? 0.05 : -0.05);
                root.sink.audio.volume = Math.max(0, Math.min(1, v));
            }
        }
    }
    Diamond { visible: (net.visible || sound.visible) && pile.visible; anchors.verticalCenter: parent.verticalCenter; size: 3 }
    StatusItem {
        id: pile
        readonly property real pct: !root.battery ? 0 : root.battery.percentage <= 1 ? root.battery.percentage * 100 : root.battery.percentage
        visible: !!(root.battery && root.battery.ready && root.battery.isLaptopBattery)
        label: root.battery && root.battery.state === UPowerDeviceState.Charging ? "Charge" : "Pile"
        value: Math.round(pct)
        warn: pct < 15 && UPower.onBattery
    }
}
