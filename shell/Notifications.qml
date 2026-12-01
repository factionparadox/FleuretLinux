// SPDX-License-Identifier: GPL-3.0-or-later
// Notifications on the screen, as small cabinets under the right end of
// the bar. They leave by themselves after a few seconds (critical ones
// stay); a click sends one away, and its buttons are the actions the
// program offered. Notes keeps the record; with silence on, nothing
// shows here.
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Notifications
import QtQuick

PanelWindow {
    visible: Notes.server.trackedNotifications.values.length > 0 && !Notes.silence && !Session.locked && !Session.cabinet
    anchors { top: true; right: true }
    margins { top: 16; right: 6 }
    implicitWidth: 420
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
            model: Notes.server.trackedNotifications
            Cabinet {
                id: note
                required property var modelData
                readonly property bool critical: modelData.urgency === NotificationUrgency.Critical
                width: stack.width
                height: chrome + body.height + 22

                MouseArea { anchors.fill: parent; onClicked: note.modelData.dismiss() }
                Column {
                    id: body
                    x: 14
                    y: 10
                    width: parent.width - 28
                    spacing: 2
                    Label {
                        width: parent.width
                        text: note.modelData.appName
                        visible: text !== ""
                        size: 13; font.italic: true
                        color: note.critical ? Theme.urgent : Theme.inkSoft
                    }
                    Label {
                        width: parent.width
                        wrapMode: Text.Wrap
                        maximumLineCount: 2
                        text: note.modelData.summary
                        size: 18; font.weight: Font.DemiBold
                    }
                    Label {
                        width: parent.width
                        wrapMode: Text.Wrap
                        maximumLineCount: 4
                        textFormat: Text.PlainText
                        text: note.modelData.body
                        visible: text !== ""
                    }
                    Row {
                        spacing: 16
                        visible: note.modelData.actions.length > 0
                        Repeater {
                            model: note.modelData.actions
                            Label {
                                required property var modelData
                                text: modelData.text
                                font.weight: Font.Bold
                                color: Theme.accent
                                MouseArea { anchors.fill: parent; onClicked: parent.modelData.invoke() }
                            }
                        }
                    }
                }
                Timer {
                    running: !note.critical
                    interval: note.modelData.expireTimeout > 0 ? note.modelData.expireTimeout : 7000
                    onTriggered: note.modelData.expire()
                }
            }
        }
    }
}
