// SPDX-License-Identifier: GPL-3.0-or-later
// One monitor's lock screen (and the login screen's: greeter.qml). The plate (art/lock-*.png) carries the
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
    // a border of marquetry round the whole screen, with its stringing
    // and the shadow it throws inward
    readonly property real edge: Math.round(30 * k)
    Repeater {
        model: ["top", "bottom", "left", "right"]
        Item {
            id: side
            required property string modelData
            readonly property bool flat: modelData === "top" || modelData === "bottom"
            x: modelData === "right" ? root.width - root.edge : 0
            y: modelData === "bottom" ? root.height - root.edge : 0
            width: flat ? root.width : root.edge
            height: flat ? root.edge : root.height
            Image {
                anchors.fill: parent
                fillMode: Image.Tile
                horizontalAlignment: Image.AlignLeft
                verticalAlignment: Image.AlignTop
                source: Theme.art + "tile-treillage-" + Theme.name + ".png"
            }
        }
    }
    Rectangle {
        x: root.edge; y: root.edge
        width: root.width - 2 * root.edge; height: root.height - 2 * root.edge
        color: "transparent"
        border { color: Theme.ebony; width: Math.max(1, 2 * root.k) }
    }
    Rectangle {
        x: root.edge + 3 * root.k; y: root.edge + 3 * root.k
        width: root.width - 2 * root.edge - 6 * root.k; height: root.height - 2 * root.edge - 6 * root.k
        color: "transparent"
        border { color: Theme.gold; width: Math.max(1, 1.5 * root.k) }
    }
    Shade { x: root.edge; y: root.edge; width: root.width - 2 * root.edge; height: 16 * root.k; strength: 0.4 }
    Shade { x: root.edge; y: root.edge; width: 14 * root.k; height: root.height - 2 * root.edge; from: "left"; strength: 0.35 }

    // a carved piece in each corner of the screen
    Repeater {
        model: [[0, 0], [1, 0], [0, 1], [1, 1]]
        Image {
            required property var modelData
            readonly property real side: 170 * root.k
            x: modelData[0] ? root.width - side - 4 * root.k : 4 * root.k
            y: modelData[1] ? root.height - side - 4 * root.k : 4 * root.k
            width: side
            height: side
            source: Theme.art + "coin-" + Theme.name + "@2x.png"
            mipmap: true
            mirror: modelData[0] === 1
            mirrorVertically: modelData[1] === 1
        }
    }

    // the hour, in the left tablet
    Text {
        x: root.width / 2 - 0.37 * root.ph - width / 2
        y: root.at(0.40) - height / 2
        text: Qt.formatDateTime(clock.date, "HH:mm")
        font.family: Theme.serif
        font.pixelSize: 100 * root.k
        font.weight: Font.Medium
        color: Theme.ink
        style: Text.Raised
        styleColor: Theme.cut
    }
    // the date, in the right one
    Column {
        x: root.width / 2 + 0.37 * root.ph - width / 2
        y: root.at(0.40) - height / 2
        spacing: 3 * root.k
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Lang.locale().toString(clock.date, "dddd")
            font.family: Theme.serif
            font.pixelSize: 44 * root.k
            font.italic: true
            color: Theme.ink
        }
        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            width: 240 * root.k
            height: width * 32 / 360
            source: Theme.art + "flourish-" + Theme.name + "@2x.png"
            mipmap: true
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Lang.locale().toString(clock.date, "d MMMM yyyy")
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
        height: width * 32 / 360
        source: Theme.art + "flourish-" + Theme.name + "@2x.png"
        mipmap: true
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.at(0.868)
        text: root.lock.busy ? Lang.t("Un instant…", "One moment…")
            : root.lock.note !== "" ? root.lock.note
            : root.lock.prompt ? root.lock.prompt
            : Lang.t("Votre mot de passe", "Your password")
        font.family: Theme.serif
        font.pixelSize: 24 * root.k
        font.italic: true
        color: root.lock.note !== "" && !root.lock.busy ? Theme.alert : Theme.inkSoft
    }

    // The keys are taken as they come and nothing is drawn for them but
    // the lilies: a text field would blink a cursor nobody can see, and
    // redraw the whole plate twice a second for as long as the screen
    // is locked. Left alone, the lock is still; it redraws once a minute.
    Item {
        id: input
        focus: true
        Keys.onPressed: event => {
            event.accepted = true;
            if (root.lock.busy)
                return;
            if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                root.lock.submit();
            } else if (typeof root.lock.otherUser === "function"
                       && (event.key === Qt.Key_Tab || event.key === Qt.Key_Right || event.key === Qt.Key_Left)) {
                // the login screen: the next person, or the one before
                root.lock.otherUser(event.key === Qt.Key_Left ? -1 : 1);
            } else if (event.key === Qt.Key_Escape) {
                root.lock.typed = "";
            } else if (event.key === Qt.Key_Backspace) {
                root.lock.note = "";
                root.lock.typed = root.lock.typed.slice(0, -1);
            } else if (event.text.length > 0 && event.text.charCodeAt(0) >= 32 && event.text.charCodeAt(0) !== 127) {
                root.lock.note = "";
                root.lock.typed += event.text;
            }
        }
        Component.onCompleted: forceActiveFocus()
    }
}
