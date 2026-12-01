// SPDX-License-Identifier: GPL-3.0-or-later
// The cartouche: the hour in the bar, the date in the apron that hangs
// from it.
import Quickshell
import QtQuick

Item {
    id: root
    required property int bandHeight    // the bar's height
    width: 320
    height: bandHeight - 4 + 40

    SystemClock { id: clock; precision: SystemClock.Minutes }

    Image {
        y: root.bandHeight - 4
        width: 320
        height: 40
        source: Theme.art + "pendant-" + Theme.name + ".png"
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: 3
        text: Qt.formatDateTime(clock.date, "HH:mm")
        font.family: Theme.serif
        font.pixelSize: 23
        font.weight: Font.DemiBold
        font.letterSpacing: 1
        color: Theme.ink
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.bandHeight - 5
        text: Qt.locale().toString(clock.date, "dddd d MMMM")
        font.family: Theme.serif
        font.pixelSize: 14
        font.italic: true
        color: Theme.inkSoft
    }
}
