// SPDX-License-Identifier: GPL-3.0-or-later
// The clipboard's memory: the last things copied, text and pictures,
// newest first. Type to narrow, Up and Down to move, Enter puts the one
// in hand back on the clipboard, Delete forgets it, Escape leaves.
// fleuret-clip does the keeping; this panel only asks it.
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import QtQuick

PanelWindow {
    id: win
    visible: Session.clip
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    color: Theme.veil
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
    WlrLayershell.namespace: "fleuret-clipboard"

    property var entries: []            // { name, picture, text }
    readonly property var results: {
        const q = query.text.trim().toLowerCase();
        return q === "" ? entries : entries.filter(e => !e.picture && e.text.toLowerCase().includes(q));
    }
    function pick(e) {
        if (!e)
            return;
        Quickshell.execDetached(["fleuret-clip", "pick", e.name]);
        Session.clip = false;
    }
    function drop(e) {
        if (!e)
            return;
        Quickshell.execDetached(["fleuret-clip", "drop", e.name]);
        entries = entries.filter(x => x.name !== e.name);
    }
    function wipe() {
        Quickshell.execDetached(["fleuret-clip", "wipe"]);
        entries = [];
    }
    onVisibleChanged: {
        if (!visible)
            return;
        query.text = "";
        lister.running = true;
        query.forceActiveFocus();
    }
    Process {
        id: lister
        command: ["fleuret-clip", "list"]
        stdout: StdioCollector {
            onStreamFinished: {
                win.entries = text.split("\n").filter(l => l !== "").map(l => {
                    const f = l.split("\t");
                    return { name: f[0], picture: f[1] === "png", text: f.slice(2).join(" ") };
                });
                list.currentIndex = 0;
            }
        }
    }

    MouseArea { anchors.fill: parent; onClicked: Session.clip = false }
    Cabinet {
        id: cab
        anchors.centerIn: parent
        width: 600
        height: Math.min(parent.height - 80, 640)
        MouseArea { anchors.fill: parent }

        Label {
            id: title
            anchors.horizontalCenter: parent.horizontalCenter
            y: 8
            text: Lang.t("Ce qui fut copié", "What was copied")
            size: 22
            style: Text.Raised; styleColor: Theme.cut
        }
        TextInput {
            id: query
            // a steady cursor: a blinking one redraws the whole screen twice a
            // second for as long as the panel is open
            cursorDelegate: Rectangle { width: 2; color: Theme.ink; visible: parent.cursorVisible }
            anchors.horizontalCenter: parent.horizontalCenter
            y: 40
            width: parent.width - 80
            horizontalAlignment: TextInput.AlignHCenter
            font.family: Theme.serif
            font.pixelSize: 19
            color: Theme.ink
            selectionColor: Theme.goldLight
            selectedTextColor: Theme.ink
            clip: true
            onTextChanged: list.currentIndex = 0
            Keys.onEscapePressed: Session.clip = false
            Keys.onDownPressed: list.incrementCurrentIndex()
            Keys.onUpPressed: list.decrementCurrentIndex()
            Keys.onReturnPressed: win.pick(win.results[list.currentIndex])
            Keys.onEnterPressed: win.pick(win.results[list.currentIndex])
            Keys.onDeletePressed: win.drop(win.results[list.currentIndex])
            Text {
                anchors.centerIn: parent
                visible: query.text === ""
                text: Lang.t("Chercher…", "Search…")
                font: query.font
                color: Theme.inkSoft
                opacity: 0.6
            }
        }
        Image {
            id: rule
            anchors.horizontalCenter: parent.horizontalCenter
            y: 66
            width: 320; height: 320 * 32 / 360
            source: Theme.art + "flourish-" + Theme.name + ".png"
        }
        Label {
            visible: win.results.length === 0
            anchors.horizontalCenter: parent.horizontalCenter
            y: 150
            soft: true
            font.italic: true
            text: win.entries.length === 0 ? Lang.t("Rien n'a encore été copié.", "Nothing has been copied yet.") : Lang.t("Rien de tel.", "Nothing like that.")
        }
        ListView {
            id: list
            x: 8
            y: 100
            width: parent.width - 16
            height: parent.height - y - 40
            clip: true
            model: win.results
            spacing: 2
            boundsBehavior: Flickable.StopAtBounds
            highlightMoveDuration: 120
            highlight: Item {
                Rectangle {
                    anchors.fill: parent
                    gradient: Gradient {
                        GradientStop { position: 0; color: Qt.rgba(Theme.goldLight.r, Theme.goldLight.g, Theme.goldLight.b, Theme.garde ? 0.34 : 0.62) }
                        GradientStop { position: 1; color: Qt.rgba(Theme.gold.r, Theme.gold.g, Theme.gold.b, Theme.garde ? 0.30 : 0.42) }
                    }
                }
                Rectangle { width: parent.width; height: 1; color: Theme.goldLight }
                Rectangle { y: parent.height - 1; width: parent.width; height: 1; color: Theme.goldDark }
            }
            delegate: Item {
                id: row
                required property var modelData
                required property int index
                width: list.width
                height: modelData.picture ? 84 : 46
                Fleuron {
                    visible: row.ListView.isCurrentItem
                    anchors.verticalCenter: parent.verticalCenter
                    x: 4
                }
                Label {
                    visible: !row.modelData.picture
                    x: 38
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width - 50
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    lineHeight: 0.9
                    textFormat: Text.PlainText
                    text: row.modelData.text
                }
                Rectangle {         // a picture, in a small gilt frame
                    visible: row.modelData.picture
                    x: 38
                    anchors.verticalCenter: parent.verticalCenter
                    width: thumb.paintedWidth + 6
                    height: 76
                    color: Theme.ebony
                    border { color: Theme.gold; width: 2 }
                    Image {
                        id: thumb
                        x: 3; y: 3
                        width: 240; height: 70
                        horizontalAlignment: Image.AlignLeft
                        fillMode: Image.PreserveAspectFit
                        asynchronous: true
                        sourceSize.height: 140
                        source: row.modelData.picture ? "file://" + row.modelData.text : ""
                    }
                }
                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    onPositionChanged: list.currentIndex = row.index
                    onClicked: win.pick(row.modelData)
                }
            }
        }
        Label {
            x: 12
            y: parent.height - 28
            soft: true
            size: 13
            font.italic: true
            text: Lang.t("Entrée le reprend  ·  Suppr l'oublie  ·  Échap ferme", "Enter takes it back  ·  Del forgets it  ·  Esc closes")
        }
        Label {
            visible: win.entries.length > 0
            anchors.right: parent.right; anchors.rightMargin: 12
            y: parent.height - 28
            size: 13
            font.weight: Font.Bold
            color: Theme.accent
            text: Lang.t("Tout oublier", "Forget it all")
            MouseArea { anchors.fill: parent; anchors.margins: -6; onClicked: win.wipe() }
        }
    }
}
