// SPDX-License-Identifier: GPL-3.0-or-later
// Notifications, as cards under the right end of the bar. They leave by
// themselves after a few seconds (critical ones stay); a click sends
// one away.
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
        margins { top: 10; right: 14 }
        implicitWidth: 380
        implicitHeight: Math.max(1, stack.height)
        exclusiveZone: 0
        color: "transparent"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "fleuret-notifications"

        Column {
            id: stack
            width: parent.width
            spacing: 8
            Repeater {
                model: server.trackedNotifications
                Rectangle {
                    id: note
                    required property var modelData
                    width: stack.width
                    height: body.height + 24
                    color: Theme.ground
                    border { color: modelData.urgency === NotificationUrgency.Critical ? Theme.urgent : Theme.gold; width: 2 }

                    Column {
                        id: body
                        x: 16
                        y: 12
                        width: parent.width - 32
                        spacing: 2
                        Text {
                            width: parent.width
                            elide: Text.ElideRight
                            text: note.modelData.appName
                            visible: text !== ""
                            font { family: Theme.serif; pixelSize: 13; italic: true }
                            color: Theme.inkSoft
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
                        running: note.modelData.urgency !== NotificationUrgency.Critical
                        interval: note.modelData.expireTimeout > 0 ? note.modelData.expireTimeout : 7000
                        onTriggered: note.modelData.expire()
                    }
                    MouseArea { anchors.fill: parent; onClicked: note.modelData.dismiss() }
                }
            }
        }
    }
}
