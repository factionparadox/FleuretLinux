// SPDX-License-Identifier: GPL-3.0-or-later
// The cartouche bar, one on each monitor: a console table seen from the
// front. From the top down: parquetry in tumbling blocks, two fillets of
// stringing, a rail of damask, a gilt rule, and lace hanging from the
// rule. A carved bracket turns each end, and the cartouche (Clock) hangs
// from the middle. The carving is gilt bronze in relief and everything
// throws a shadow on what is beneath it. Windows are kept clear of the
// band and the lace; the cartouche's shell is left to spill over their
// edge.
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

        // the shadow the bar throws on the desktop beneath it
        Shade { y: band.height; width: parent.width; height: 16; strength: 0.38 }

        Item {
            id: band
            width: parent.width
            height: 46
            clip: true
            readonly property int inlay: 12         // the marquetry along the top

            // parquetry in tumbling blocks, then two fillets of stringing
            Image {
                width: parent.width
                height: band.inlay
                fillMode: Image.Tile
                horizontalAlignment: Image.AlignLeft
                verticalAlignment: Image.AlignTop
                source: Theme.art + "tile-cubes-" + Theme.name + ".png"
            }
            Rectangle { y: band.inlay; width: parent.width; height: 1; color: Theme.ebony }
            Rectangle { y: band.inlay + 1; width: parent.width; height: 1; color: Theme.boxwood }
            // the damask, rounded like a rail: lit above, shaded below
            Image {
                y: band.inlay + 2
                width: parent.width
                height: parent.height - y - 4
                fillMode: Image.Tile
                horizontalAlignment: Image.AlignHCenter
                verticalAlignment: Image.AlignTop
                source: Theme.art + "tile-damas-" + Theme.name + ".png"
            }
            Shade { y: band.inlay + 2; width: parent.width; height: 7; strength: 0.3 }
            Shade { y: parent.height - 14; width: parent.width; height: 10; from: "bottom"; strength: 0.2 }
            // the gilt rule: a light edge, the gold, a dark edge
            Rectangle { y: parent.height - 5; width: parent.width; height: 1; color: Theme.goldLight }
            Rectangle { y: parent.height - 4; width: parent.width; height: 2; color: Theme.gold }
            Rectangle { y: parent.height - 2; width: parent.width; height: 2; color: Theme.goldDark }

            Row {
                anchors { left: parent.left; leftMargin: 12; top: parent.top; topMargin: band.inlay + 2 }
                height: parent.height - band.inlay - 7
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
                    MouseArea { anchors.fill: parent; onClicked: Session.only("launcher") }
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
            // the right end: the tray, the readings (a click opens the
            // cabinet), and the shell that opens the session menu
            Row {
                anchors { right: parent.right; rightMargin: 10; top: parent.top; topMargin: band.inlay + 2 }
                height: parent.height - band.inlay - 7
                spacing: 10
                Tray { height: parent.height }
                Item {
                    width: status.width
                    height: parent.height
                    Status { id: status; anchors.verticalCenter: parent.verticalCenter }
                    MouseArea { anchors.fill: parent; onClicked: Session.only("cabinet") }
                }
                Item {
                    width: 36
                    height: parent.height
                    Image {
                        anchors.centerIn: parent
                        width: 36; height: 32
                        source: Theme.art + "coquille-" + Theme.name + ".png"
                    }
                    MouseArea { anchors.fill: parent; onClicked: Session.only("leaving") }
                }
            }
        }

        // the lace, from each bracket to the cartouche's swags
        Image {
            x: 124
            y: band.height - 3
            width: Math.max(0, Math.floor((clock.x + 10 - x) / bar.lace) * bar.lace)
            height: 28
            fillMode: Image.TileHorizontally
            horizontalAlignment: Image.AlignLeft
            source: Theme.art + "dentelle-" + Theme.name + ".png"
        }
        Image {
            x: bar.width - 124 - width
            y: band.height - 3
            width: Math.max(0, Math.floor((bar.width - 124 - (clock.x + clock.width - 10)) / bar.lace) * bar.lace)
            height: 28
            fillMode: Image.TileHorizontally
            horizontalAlignment: Image.AlignRight
            source: Theme.art + "dentelle-" + Theme.name + ".png"
        }
        // the brackets
        Image {
            y: band.height - 2
            width: 136
            height: 50
            source: Theme.art + "bracket-" + Theme.name + ".png"
        }
        Image {
            x: bar.width - width
            y: band.height - 2
            width: 136
            height: 50
            mirror: true
            source: Theme.art + "bracket-" + Theme.name + ".png"
        }
        IdleInhibitor { window: bar; enabled: Session.awake }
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
