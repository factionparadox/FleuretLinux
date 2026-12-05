// SPDX-License-Identifier: GPL-3.0-or-later
// When a program needs an administrator's leave, polkit asks here: the
// request, a place for the password (a lily for each character, as on
// the lock screen), Enter to give it, Escape to refuse.
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Polkit
import QtQuick

Scope {
    PolkitAgent { id: agent }

    PanelWindow {
        id: win
        readonly property var flow: agent.flow
        visible: agent.isActive
        anchors { top: true; bottom: true; left: true; right: true }
        exclusionMode: ExclusionMode.Ignore
        color: Theme.veil
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
        WlrLayershell.namespace: "fleuret-polkit"
        onVisibleChanged: if (visible) { input.text = ""; input.forceActiveFocus() }

        Cabinet {
            anchors.centerIn: parent
            width: 480
            height: chrome + 200
            Label {
                x: 16; y: 12; width: parent.width - 32
                text: Lang.t("Il faut votre permission", "Your permission is needed")
                size: 21
                horizontalAlignment: Text.AlignHCenter
                style: Text.Raised; styleColor: Theme.cut
            }
            Label {
                x: 16; y: 44; width: parent.width - 32
                text: win.flow ? win.flow.message : ""
                wrapMode: Text.Wrap
                maximumLineCount: 3
                horizontalAlignment: Text.AlignHCenter
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                y: 112
                height: 24
                spacing: 5
                Repeater {
                    model: Math.min(input.text.length, 24)
                    Image { width: 20; height: 21; source: Theme.art + "lys-gilt.png"; mipmap: true }
                }
            }
            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                y: 136
                width: 300; height: 300 * 32 / 360
                source: Theme.art + "flourish-" + Theme.name + ".png"
            }
            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                y: 166
                soft: true
                font.italic: true
                color: win.flow && win.flow.supplementaryIsError ? Theme.alert : Theme.inkSoft
                text: win.flow && win.flow.supplementaryMessage ? win.flow.supplementaryMessage
                      : win.flow && win.flow.failed ? Lang.t("Ce n'est pas cela.", "That is not it.") : Lang.t("Votre mot de passe, puis Entrée  ·  Échap pour refuser", "Your password, then Enter  ·  Esc to refuse")
            }
            TextInput {
                id: input
                width: 1; height: 1; opacity: 0
                onAccepted: { if (win.flow) win.flow.submit(text); text = "" }
                Keys.onEscapePressed: if (win.flow) win.flow.cancelAuthenticationRequest()
            }
        }
    }
}
