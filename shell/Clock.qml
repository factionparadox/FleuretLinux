// SPDX-License-Identifier: GPL-3.0-or-later
// The cartouche: the hour in the bar, the date in the apron that hangs
// from it, a shell at the apron's dip and a swag of flowers either side.
// The apron's own shadow is painted with it.
import Quickshell
import QtQuick

Item {
    id: root
    required property int bandHeight    // the bar's height
    readonly property int opening: 300  // the apron's width, without its swags
    width: 500
    height: bandHeight - 4 + 64

    SystemClock { id: clock; precision: SystemClock.Minutes }

    Image {
        y: root.bandHeight - 4
        width: 500
        height: 64
        source: Theme.art + "apron-" + Theme.name + ".png"
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.bandHeight - 35
        style: Text.Raised
        styleColor: Theme.cut
        text: Qt.formatDateTime(clock.date, "HH:mm")
        font.family: Theme.serif
        font.pixelSize: 23
        font.weight: Font.DemiBold
        font.letterSpacing: 1
        color: Theme.ink
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.bandHeight - 4
        text: Lang.locale().toString(clock.date, "dddd d MMMM")
        font.family: Theme.serif
        font.pixelSize: 14
        font.italic: true
        color: Theme.inkSoft
    }
}
