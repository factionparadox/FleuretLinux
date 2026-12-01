// SPDX-License-Identifier: GPL-3.0-or-later
// A push button: a small gilt frame on wood. When `on`, its ground turns
// to the dress's own and a rose opens at its left end.
import QtQuick

Item {
    id: root
    property string text
    property bool on: false
    property bool current: false        // has the keyboard
    signal clicked()
    width: 164
    height: 46

    Image {
        anchors.fill: parent
        source: Theme.art + "bouton-" + (root.on ? "on" : "off") + "-" + Theme.name + ".png"
        opacity: area.pressed ? 0.8 : 1
    }
    Label {
        anchors.centerIn: parent
        anchors.horizontalCenterOffset: root.on ? 10 : 0
        anchors.verticalCenterOffset: -1
        text: root.text
        size: 15
        font.weight: root.current ? Font.Bold : Font.Normal
        color: root.on ? Theme.ink : (Theme.garde ? Theme.ink : "#FFF6E0")
        style: Text.Raised
        styleColor: root.on ? Theme.cut : Qt.rgba(0, 0, 0, 0.5)
    }
    Rectangle {
        visible: root.current
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height - 4
        width: 40; height: 2
        color: Theme.goldLight
    }
    MouseArea { id: area; anchors.fill: parent; onClicked: root.clicked() }
}
