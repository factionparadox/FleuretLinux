// SPDX-License-Identifier: GPL-3.0-or-later
// One monitor's lock screen. The plate (art/lock-*.png) carries the
// emblem and the motto; this sets the hour to its left, the date to its
// right, and under the ribbon one small lily for each character typed.
import Quickshell
import QtQuick

Item {
    id: root
    required property var lock
    // The plate is 2880x1920 and fills the screen from its centre, so
    // some of it may be cropped. ph is its height on this screen and
    // at(f) the y of a point a fraction f down it; k scales sizes that
    // were chosen for a plate 1080 high. On the plate the emblem's
    // centre is at 0.40 and the ribbon ends at 0.77.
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
    Text {
        anchors.right: parent.horizontalCenter
        anchors.rightMargin: 230 * root.k
        y: root.at(0.40) - height / 2
        text: Qt.formatDateTime(clock.date, "HH:mm")
        font.family: Theme.serif
        font.pixelSize: 132 * root.k
        font.weight: Font.Medium
        color: Theme.ink
    }
    Column {
        anchors.left: parent.horizontalCenter
        anchors.leftMargin: 230 * root.k
        y: root.at(0.40) - height / 2
        spacing: 2 * root.k
        Text {
            text: Qt.locale().toString(clock.date, "dddd")
            font.family: Theme.serif
            font.pixelSize: 44 * root.k
            font.italic: true
            color: Theme.ink
        }
        Rectangle { width: 120 * root.k; height: Math.max(1, 2 * root.k); color: Theme.gold }
        Text {
            text: Qt.locale().toString(clock.date, "d MMMM yyyy")
            font.family: Theme.serif
            font.pixelSize: 34 * root.k
            color: Theme.inkSoft
        }
    }

    // the password: a lily for each character
    Row {
        id: lilies
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.79)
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
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.826)
        width: 300 * root.k
        height: Math.max(1, 1.5 * root.k)
        color: Theme.gold
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.836)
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
