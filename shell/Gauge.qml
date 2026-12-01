// SPDX-License-Identifier: GPL-3.0-or-later
// A reading on a gilt rail, 0 to 1. With `live`, the scallop shell on
// it is a handle: drag it, click the rail, or turn the wheel.
import QtQuick

Item {
    id: root
    property real value: 0
    property bool live: true
    signal moved(real to)
    height: 26

    Rectangle {         // the groove
        id: rail
        anchors.verticalCenter: parent.verticalCenter
        x: 14
        width: parent.width - 28
        height: 6
        radius: 3
        color: Theme.ebony
        opacity: 0.55
    }
    Rectangle {         // the gilt in it
        x: rail.x
        y: rail.y + 1
        width: rail.width * Math.max(0, Math.min(1, root.value))
        height: 4
        radius: 2
        gradient: Gradient {
            GradientStop { position: 0; color: Theme.goldLight }
            GradientStop { position: 1; color: Theme.goldDark }
        }
    }
    Image {
        visible: root.live
        x: rail.x + rail.width * Math.max(0, Math.min(1, root.value)) - width / 2
        y: -5
        width: 36
        height: 32
        source: Theme.art + "coquille-" + Theme.name + ".png"
    }
    MouseArea {
        anchors.fill: parent
        enabled: root.live
        function at(mx) { return Math.max(0, Math.min(1, (mx - rail.x) / rail.width)) }
        onPressed: m => root.moved(at(m.x))
        onPositionChanged: m => { if (pressed) root.moved(at(m.x)) }
        onWheel: w => root.moved(Math.max(0, Math.min(1, root.value + (w.angleDelta.y > 0 ? 0.05 : -0.05))))
    }
}
