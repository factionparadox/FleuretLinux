// SPDX-License-Identifier: GPL-3.0-or-later
// Leaving: lock, sleep, log out, restart, power off. Left and Right
// move, Enter does it, Escape thinks better of it.
import Quickshell
import Quickshell.Wayland
import QtQuick

PanelWindow {
    id: win
    visible: Session.leaving
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    color: Theme.veil
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
    WlrLayershell.namespace: "fleuret-session"

    readonly property var choices: [
        { text: "Verrouiller", run: () => Session.lock() },
        { text: "Mettre en veille", run: () => Session.sleep() },
        { text: "Quitter", run: () => Session.leave() },
        { text: "Redémarrer", run: () => Session.restart() },
        { text: "Éteindre", run: () => Session.powerOff() }
    ]
    property int at: 0
    function go(i) { Session.leaving = false; choices[i].run() }
    onVisibleChanged: if (visible) { at = 0; keys.forceActiveFocus() }

    MouseArea { anchors.fill: parent; onClicked: Session.leaving = false }
    Cabinet {
        anchors.centerIn: parent
        width: 420
        height: chrome + 130 + 5 * 50 + 14
        MouseArea { anchors.fill: parent }
        Item {
            id: keys
            focus: true
            Keys.onEscapePressed: Session.leaving = false
            Keys.onUpPressed: win.at = (win.at + 4) % 5
            Keys.onDownPressed: win.at = (win.at + 1) % 5
            Keys.onReturnPressed: win.go(win.at)
            Keys.onEnterPressed: win.go(win.at)
        }
        Image {
            x: 8; y: 8
            width: parent.width - 16
            height: width * 64 / 412
            source: Theme.art + "fleurs-" + Theme.name + ".png"
        }
        Label {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 70
            text: "Vous nous quittez ?"
            size: 22
            style: Text.Raised; styleColor: Theme.cut
        }
        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 98
            width: 300; height: 300 * 32 / 360
            source: Theme.art + "flourish-" + Theme.name + ".png"
        }
        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 130
            spacing: 4
            Repeater {
                model: win.choices
                Bouton {
                    required property var modelData
                    required property int index
                    text: modelData.text
                    current: win.at === index
                    on: win.at === index
                    onClicked: win.go(index)
                }
            }
        }
    }
}
