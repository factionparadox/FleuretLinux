// SPDX-License-Identifier: GPL-3.0-or-later
// The cartouche bar, one on each monitor. A band along the top with a
// gilt rule under it; the cartouche hangs from the middle, below the
// band; windows are kept clear of the band and most of the cartouche,
// and its knot is left to spill over their edge.
import Quickshell
import Quickshell.Wayland
import QtQuick

Variants {
    model: Quickshell.screens

    PanelWindow {
        id: bar
        required property var modelData
        readonly property var active: ToplevelManager.activeToplevel
        screen: modelData
        anchors { top: true; left: true; right: true }
        implicitHeight: clock.height
        exclusiveZone: band.height + 6     // room for the apron above the windows
        color: "transparent"
        WlrLayershell.namespace: "fleuret-bar"
        mask: Region {
            item: band
            Region { item: clock }
        }

        Rectangle {
            id: band
            width: parent.width
            height: 38
            color: Theme.ground

            Rectangle { y: parent.height - 4; width: parent.width; height: 2; color: Theme.gold }
            Rectangle { y: parent.height - 1; width: parent.width; height: 1; color: Theme.goldDark }

            Row {
                anchors { left: parent.left; leftMargin: 12; top: parent.top }
                height: parent.height - 4
                spacing: 8

                // the lily opens the launcher
                Item {
                    width: 30
                    height: parent.height
                    Image {
                        anchors.centerIn: parent
                        width: 23
                        height: 24
                        source: Theme.art + "lys-gilt.png"
                        sourceSize.width: 128
                        smooth: true
                        mipmap: true
                    }
                    MouseArea { anchors.fill: parent; onClicked: Session.launcher = !Session.launcher }
                }
                Tags {
                    monitor: bar.screen
                    height: parent.height
                }
                Diamond {
                    visible: title.text !== ""
                    anchors.verticalCenter: parent.verticalCenter
                    size: 3
                }
                Text {
                    id: title
                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.min(implicitWidth, band.width / 2 - 320)
                    elide: Text.ElideRight
                    text: bar.active ? bar.active.title : ""
                    font.family: Theme.serif
                    font.pixelSize: 15
                    font.italic: true
                    color: Theme.inkSoft
                }
            }
            Status {
                anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter; verticalCenterOffset: -2 }
            }
        }
        Clock {
            id: clock
            bandHeight: band.height
            anchors.horizontalCenter: parent.horizontalCenter
        }
    }
}
