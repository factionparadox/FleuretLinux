// SPDX-License-Identifier: GPL-3.0-or-later
// The tray: one small icon for each program that asks for a place in
// it. A click wakes the program; the other button opens its menu.
import Quickshell
import Quickshell.Widgets
import Quickshell.Services.SystemTray
import QtQuick

Row {
    id: root
    spacing: 6
    Repeater {
        model: SystemTray.items
        Item {
            id: item
            required property var modelData
            width: 22
            height: root.height
            IconImage {
                anchors.centerIn: parent
                implicitSize: 18
                source: item.modelData.icon
            }
            QsMenuAnchor {
                id: menu
                menu: item.modelData.menu
                anchor.item: item
            }
            MouseArea {
                anchors.fill: parent
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                onClicked: m => {
                    if (m.button === Qt.RightButton || item.modelData.onlyMenu) {
                        if (item.modelData.hasMenu)
                            menu.open();
                    } else {
                        item.modelData.activate();
                    }
                }
            }
        }
    }
}
