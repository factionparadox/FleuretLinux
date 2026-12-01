// SPDX-License-Identifier: GPL-3.0-or-later
// A line of text in the shell's hand.
import QtQuick

Text {
    property int size: 15
    property bool soft: false
    font.family: Theme.serif
    font.pixelSize: size
    color: soft ? Theme.inkSoft : Theme.ink
    elide: Text.ElideRight
}
