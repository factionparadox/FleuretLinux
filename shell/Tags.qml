// SPDX-License-Identifier: GPL-3.0-or-later
// MangoWM's tags on one monitor, in Roman numerals. Only tags that hold
// a window, and the one in view, are shown; the one in view sits in a
// small gilt medallion. A click goes there.
import Quickshell
import Quickshell.WindowManager
import QtQuick

Row {
    id: root
    required property var monitor
    readonly property var roman: ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
    readonly property var projection: WindowManager.screenProjection(monitor)
    readonly property var tags: {
        const all = projection ? Array.from(projection.windowsets) : [];
        return all.filter(t => Number(t.name) >= 1 && Number(t.name) <= 9)
                  .sort((a, b) => Number(a.name) - Number(b.name));
    }

    Repeater {
        model: root.tags
        Item {
            id: tag
            required property var modelData
            visible: modelData.shouldDisplay
            width: visible ? 36 : 0
            height: root.height

            Image {
                visible: tag.modelData.active
                anchors.centerIn: parent
                width: 38
                height: 34
                anchors.verticalCenterOffset: 1
                source: Theme.art + "medaillon-" + Theme.name + ".png"
            }
            Text {
                anchors.centerIn: parent
                anchors.verticalCenterOffset: -1
                text: root.roman[Number(tag.modelData.name)]
                font.family: Theme.serif
                font.pixelSize: tag.modelData.active ? 13 : 16
                font.weight: tag.modelData.active ? Font.Bold : Font.Normal
                color: tag.modelData.urgent ? Theme.alert : tag.modelData.active ? Theme.accent : Theme.inkSoft
            }
            MouseArea {
                anchors.fill: parent
                onClicked: tag.modelData.activate()
            }
        }
    }
}
