// SPDX-License-Identifier: GPL-3.0-or-later
// The cartouche bar, one on each monitor: a console table seen from the
// front. From the top down: a string of marquetry, a band of damask, a
// gilt rule, and lace hanging from the rule. A carved bracket turns each
// end, and the cartouche (Clock) hangs from the middle. Windows are kept
// clear of the band and the lace; the cartouche's shell is left to spill
// over their edge.
import Quickshell
import Quickshell.Wayland
import QtQuick

Variants {
    model: Quickshell.screens

    PanelWindow {
        id: bar
        required property var modelData
        readonly property var active: ToplevelManager.activeToplevel
        readonly property int lace: 32      // one scallop of the lace
        screen: modelData
        anchors { top: true; left: true; right: true }
        implicitHeight: clock.height
        exclusiveZone: band.height + 16
        color: "transparent"
        WlrLayershell.namespace: "fleuret-bar"
        mask: Region {
            item: band
            Region { item: apron }
        }

        Item {
            id: band
            width: parent.width
            height: 38
            clip: true

            Image {
                anchors.fill: parent
                fillMode: Image.Tile
                horizontalAlignment: Image.AlignHCenter
                verticalAlignment: Image.AlignTop
                source: Theme.art + "tile-damas-" + Theme.name + ".png"
            }
            // the string of marquetry along the top edge
            Image {
                width: parent.width
                height: 4
                fillMode: Image.Tile
                horizontalAlignment: Image.AlignLeft
                verticalAlignment: Image.AlignVCenter
                sourceSize { width: 16; height: 16 }
                source: Theme.art + "tile-marqueterie.png"
            }
            Rectangle { y: 4; width: parent.width; height: 1; color: Theme.goldDark }
            Rectangle { y: parent.height - 4; width: parent.width; height: 2; color: Theme.gold }
            Rectangle { y: parent.height - 1; width: parent.width; height: 1; color: Theme.goldDark }

            Row {
                anchors { left: parent.left; leftMargin: 12; top: parent.top; topMargin: 4 }
                height: parent.height - 8
                spacing: 6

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
                Fleuron {
                    visible: title.text !== ""
                    anchors.verticalCenter: parent.verticalCenter
                }
                Text {
                    id: title
                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.min(implicitWidth, band.width / 2 - 420)
                    elide: Text.ElideRight
                    text: bar.active ? bar.active.title : ""
                    font.family: Theme.serif
                    font.pixelSize: 15
                    font.italic: true
                    color: Theme.inkSoft
                }
            }
            Status {
                anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter }
            }
        }

        // the lace, from each bracket to the cartouche's swags
        Image {
            x: 124
            y: band.height - 3
            width: Math.max(0, Math.floor((clock.x + 10 - x) / bar.lace) * bar.lace)
            height: 24
            fillMode: Image.TileHorizontally
            horizontalAlignment: Image.AlignLeft
            source: Theme.art + "dentelle-" + Theme.name + ".png"
        }
        Image {
            x: bar.width - 124 - width
            y: band.height - 3
            width: Math.max(0, Math.floor((bar.width - 124 - (clock.x + clock.width - 10)) / bar.lace) * bar.lace)
            height: 24
            fillMode: Image.TileHorizontally
            horizontalAlignment: Image.AlignRight
            source: Theme.art + "dentelle-" + Theme.name + ".png"
        }
        // the brackets
        Image {
            y: band.height - 2
            width: 130
            height: 36
            source: Theme.art + "bracket-" + Theme.name + ".png"
        }
        Image {
            x: bar.width - width
            y: band.height - 2
            width: 130
            height: 36
            mirror: true
            source: Theme.art + "bracket-" + Theme.name + ".png"
        }
        Clock {
            id: clock
            bandHeight: band.height
            anchors.horizontalCenter: parent.horizontalCenter
        }
        // where the cartouche takes clicks: its opening, not its swags
        Item {
            id: apron
            anchors.horizontalCenter: parent.horizontalCenter
            y: band.height
            width: clock.opening
            height: 24
        }
    }
}
