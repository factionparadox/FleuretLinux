// SPDX-License-Identifier: GPL-3.0-or-later
// Notifications, as small framed plaques under the right end of the bar,
// each with a crest. They leave by themselves after a few seconds
// (critical ones stay); a click sends one away.
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Notifications
import QtQuick

Scope {
    NotificationServer {
        id: server
        bodySupported: true
        onNotification: n => n.tracked = true
    }
    PanelWindow {
        visible: server.trackedNotifications.values.length > 0 && !Session.locked
        anchors { top: true; right: true }
        margins { top: 16; right: 6 }
        implicitWidth: 400
        implicitHeight: Math.max(1, stack.height)
        exclusiveZone: 0
        color: "transparent"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "fleuret-notifications"

        Column {
            id: stack
            width: parent.width
            spacing: 2
            Repeater {
                model: server.trackedNotifications
                Item {
                    id: note
                    required property var modelData
                    readonly property bool critical: modelData.urgency === NotificationUrgency.Critical
                    width: stack.width
                    height: body.height + 30 + 62      // the crest's room above, the frame around

                    // the plaque is cut in nine: its frame is 12 inside the image
                    BorderImage {
                        y: 30 - 12
                        width: parent.width
                        height: parent.height - 30 + 12
                        border { left: 52; right: 52; top: 52; bottom: 52 }
                        source: Theme.art + "plaque-" + Theme.name + ".png"
                    }
                    Image {         // the damask, laid inside the frame
                        x: 25
                        y: 30 + 13
                        width: parent.width - 50
                        height: parent.height - 30 - 12 - 26
                        fillMode: Image.Tile
                        opacity: 0.9
                        source: Theme.art + "tile-damas-" + Theme.name + ".png"
                    }
                    Image {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 30 - 31
                        width: 124
                        height: 44
                        source: Theme.art + "crest-" + Theme.name + ".png"
                    }
                    Column {
                        id: body
                        x: 36
                        y: 30 + 20
                        width: parent.width - 72
                        spacing: 2
                        Text {
                            width: parent.width
                            elide: Text.ElideRight
                            text: note.modelData.appName
                            visible: text !== ""
                            font { family: Theme.serif; pixelSize: 13; italic: true }
                            color: note.critical ? Theme.urgent : Theme.inkSoft
                        }
                        Text {
                            width: parent.width
                            wrapMode: Text.Wrap
                            maximumLineCount: 2
                            elide: Text.ElideRight
                            text: note.modelData.summary
                            font { family: Theme.serif; pixelSize: 18; weight: Font.DemiBold }
                            color: Theme.ink
                        }
                        Text {
                            width: parent.width
                            wrapMode: Text.Wrap
                            maximumLineCount: 4
                            elide: Text.ElideRight
                            textFormat: Text.PlainText
                            text: note.modelData.body
                            visible: text !== ""
                            font { family: Theme.serif; pixelSize: 15 }
                            color: Theme.ink
                        }
                    }
                    Timer {
                        running: !note.critical
                        interval: note.modelData.expireTimeout > 0 ? note.modelData.expireTimeout : 7000
                        onTriggered: note.modelData.expire()
                    }
                    MouseArea { anchors.fill: parent; onClicked: note.modelData.dismiss() }
                }
            }
        }
    }
}
