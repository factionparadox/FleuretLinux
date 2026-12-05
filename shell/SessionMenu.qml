// SPDX-License-Identifier: GPL-3.0-or-later
// Leaving: lock, sleep, hibernate (where the machine can), log out,
// restart, power off. Up and Down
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
        { text: Lang.t("Verrouiller", "Lock"), run: () => Session.lock() },
        { text: Lang.t("Mettre en veille", "Sleep"), run: () => Session.sleep(), hide: !Power.canSleep },
        { text: Lang.t("Hiberner", "Hibernate"), run: () => Session.hibernate(), hide: !Power.canHibernate },
        { text: Lang.t("Quitter", "Log out"), run: () => Session.leave() },
        { text: Lang.t("Redémarrer", "Restart"), run: () => Session.restart() },
        { text: Lang.t("Éteindre", "Power off"), run: () => Session.powerOff() }
    ].filter(c => !c.hide)
    property int at: 0
    function go(i) { Session.leaving = false; choices[i].run() }
    onVisibleChanged: if (visible) { at = 0; keys.forceActiveFocus() }

    MouseArea { anchors.fill: parent; onClicked: Session.leaving = false }
    Cabinet {
        anchors.centerIn: parent
        width: 420
        height: chrome + 130 + win.choices.length * 50 + 14
        MouseArea { anchors.fill: parent }
        Item {
            id: keys
            focus: true
            Keys.onEscapePressed: Session.leaving = false
            Keys.onUpPressed: win.at = (win.at + win.choices.length - 1) % win.choices.length
            Keys.onDownPressed: win.at = (win.at + 1) % win.choices.length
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
            text: Lang.t("Vous nous quittez ?", "Leaving us?")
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
