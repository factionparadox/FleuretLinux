// SPDX-License-Identifier: GPL-3.0-or-later
// One reading in the bar: a word and its value.
import QtQuick

Item {
    property string label
    property string value
    property bool warn: false
    implicitWidth: row.width
    implicitHeight: row.height

    Row {
        id: row
        spacing: 5
        Text {
            anchors.baseline: reading.baseline
            text: parent.parent.label
            font.family: Theme.serif
            font.pixelSize: 14
            font.italic: true
            color: Theme.inkSoft
        }
        Text {
            id: reading
            text: parent.parent.value
            font.family: Theme.serif
            font.pixelSize: 16
            style: Text.Raised
            styleColor: Theme.cut
            color: parent.parent.warn ? Theme.alert : Theme.ink
        }
    }
}
