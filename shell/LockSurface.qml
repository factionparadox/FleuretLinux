// SPDX-License-Identifier: GPL-3.0-or-later
// One monitor's lock screen. The plate (art/lock-*.png) carries the
// emblem, the motto and a tablet either side; this writes the hour in
// the left tablet and the date in the right, and under the ribbon sets
// one small lily for each character typed.
import Quickshell
import QtQuick

Item {
    id: root
    required property var lock
    // The plate is 2880x1920 and fills the screen from its centre, so
    // some of it may be cropped. ph is its height on this screen and
    // at(f) the y of a point a fraction f down it; k scales sizes that
    // were chosen for a plate 1080 high. On the plate the emblem's
    // centre is at 0.40, the tablets' centres are 0.37 of its height
    // either side of the middle, and the ribbon ends at 0.77.
    readonly property real ph: 1920 * Math.max(width / 2880, height / 1920)
    readonly property real k: ph / 1080
    function at(f) { return (height - ph) / 2 + f * ph }

    SystemClock { id: clock; precision: SystemClock.Minutes }

    Image {
        anchors.fill: parent
        fillMode: Image.PreserveAspectCrop
        source: Theme.walls + "lock-" + Theme.name + "-framework.png"
        asynchronous: false
    }
    // a carved piece in each corner of the screen
    Repeater {
        model: [[0, 0], [1, 0], [0, 1], [1, 1]]
        Image {
            required property var modelData
            readonly property real side: 150 * root.k
            x: modelData[0] ? root.width - side - 14 * root.k : 14 * root.k
            y: modelData[1] ? root.height - side - 14 * root.k : 14 * root.k
            width: side
            height: side
            source: Theme.art + "corner-gilt@2x.png"
            mipmap: true
            transform: Scale {
                origin.x: side / 2
                origin.y: side / 2
                xScale: modelData[0] ? -1 : 1
                yScale: modelData[1] ? -1 : 1
            }
        }
    }

    // the hour, in the left tablet
    Text {
        x: root.width / 2 - 0.37 * root.ph - width / 2
        y: root.at(0.40) - height / 2
        text: Qt.formatDateTime(clock.date, "HH:mm")
        font.family: Theme.serif
        font.pixelSize: 110 * root.k
        font.weight: Font.Medium
        color: Theme.ink
    }
    // the date, in the right one
    Column {
        x: root.width / 2 + 0.37 * root.ph - width / 2
        y: root.at(0.40) - height / 2
        spacing: 3 * root.k
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.locale().toString(clock.date, "dddd")
            font.family: Theme.serif
            font.pixelSize: 44 * root.k
            font.italic: true
            color: Theme.ink
        }
        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            width: 240 * root.k
            height: width * 26 / 360
            source: Theme.art + "flourish-" + Theme.name + "@2x.png"
            mipmap: true
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.locale().toString(clock.date, "d MMMM yyyy")
            font.family: Theme.serif
            font.pixelSize: 31 * root.k
            color: Theme.inkSoft
        }
    }

    // the password: a lily for each character
    Row {
        id: lilies
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.795)
        height: 32 * root.k
        spacing: 7 * root.k
        Repeater {
            model: Math.min(root.lock.typed.length, 28)
            Image {
                width: 28 * root.k
                height: 29 * root.k
                source: Theme.art + "lys-gilt.png"
                mipmap: true
            }
        }
    }
    Image {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.83)
        width: 520 * root.k
        height: width * 26 / 360
        source: Theme.art + "flourish-" + Theme.name + "@2x.png"
        mipmap: true
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.868)
        text: root.lock.busy ? "Un instant…" : root.lock.note !== "" ? root.lock.note : "Votre mot de passe"
        font.family: Theme.serif
        font.pixelSize: 24 * root.k
        font.italic: true
        color: root.lock.note !== "" && !root.lock.busy ? Theme.alert : Theme.inkSoft
    }

    TextInput {
        id: input
        focus: true
        width: 1
        height: 1
        opacity: 0
        enabled: !root.lock.busy
        onTextEdited: { root.lock.note = ""; root.lock.typed = text }
        onAccepted: root.lock.submit()
        Keys.onEscapePressed: { text = ""; root.lock.typed = "" }
        Connections {
            target: root.lock
            function onTypedChanged() {
                if (input.text !== root.lock.typed)
                    input.text = root.lock.typed;
            }
        }
        Component.onCompleted: forceActiveFocus()
        onEnabledChanged: if (enabled) forceActiveFocus()
    }
}
