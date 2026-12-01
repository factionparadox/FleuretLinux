// SPDX-License-Identifier: GPL-3.0-or-later
// One reading in the bar: a word and its value. A click on it is a door.
import QtQuick

Item {
    id: root
    property string label
    property string value
    property bool warn: false
    signal clicked()
    implicitWidth: row.width
    implicitHeight: row.height

    Row {
        id: row
        spacing: 5
        Text {
            anchors.baseline: reading.baseline
            text: root.label
            font.family: Theme.serif
            font.pixelSize: 14
            font.italic: true
            color: Theme.inkSoft
        }
        Text {
            id: reading
            text: root.value
            font.family: Theme.serif
            font.pixelSize: 16
            style: Text.Raised
            styleColor: Theme.cut
            color: root.warn ? Theme.alert : Theme.ink
        }
    }
    MouseArea { anchors.fill: parent; anchors.margins: -5; onClicked: root.clicked() }
}
