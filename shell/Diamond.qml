// SPDX-License-Identifier: GPL-3.0-or-later
// A small lozenge, the shell's punctuation mark.
import QtQuick

Item {
    property real size: 5
    property color color: Theme.gold
    width: size * 1.42
    height: size * 1.42
    Rectangle {
        anchors.centerIn: parent
        width: parent.size
        height: parent.size
        rotation: 45
        color: parent.color
        antialiasing: true
    }
}
