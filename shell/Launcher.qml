// SPDX-License-Identifier: GPL-3.0-or-later
// The lily launcher. Type to narrow the list, Up and Down to move, Enter
// to open, Escape to leave. Applications come from their desktop
// entries; the session's own actions sit at the end of the list.
import Quickshell
import Quickshell.Wayland
import QtQuick

PanelWindow {
    id: win
    visible: Session.launcher
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    color: Theme.veil
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
    WlrLayershell.namespace: "fleuret-launcher"

    readonly property var actions: [
        { name: "Verrouiller", comment: "Lock the screen", run: () => Session.locked = true },
        { name: "Changer de parure", comment: "Cour or Garde", run: () => Quickshell.execDetached(["fleuret-theme", "toggle"]) },
        { name: "Quitter la session", comment: "Log out", run: () => Quickshell.execDetached(["mmsg", "dispatch", "quit"]) },
        { name: "Redémarrer", comment: "Restart the computer", run: () => Quickshell.execDetached(["loginctl", "reboot"]) },
        { name: "Éteindre", comment: "Power off", run: () => Quickshell.execDetached(["loginctl", "poweroff"]) }
    ]

    // how well an entry answers the query: 0 not at all, 3 best
    function rank(e, q) {
        const name = (e.name || "").toLowerCase();
        if (name.startsWith(q))
            return 3;
        if (name.includes(q))
            return 2;
        const rest = [e.genericName, e.comment].concat(e.keywords || []).join(" ").toLowerCase();
        return rest.includes(q) ? 1 : 0;
    }
    readonly property var results: {
        const q = query.text.trim().toLowerCase();
        const apps = DesktopEntries.applications.values.filter(e => !e.noDisplay);
        const all = apps.concat(actions);
        if (q === "")
            return apps.sort((a, b) => a.name.localeCompare(b.name)).concat(actions);
        return all.map(e => ({ e: e, r: rank(e, q) })).filter(x => x.r > 0)
                  .sort((a, b) => b.r - a.r || a.e.name.localeCompare(b.e.name)).map(x => x.e);
    }
    function open(e) {
        if (!e)
            return;
        Session.launcher = false;
        if (e.run)
            e.run();
        else if (e.runInTerminal)
            Quickshell.execDetached(["alacritty", "-e"].concat(e.command));
        else
            e.execute();
    }
    onVisibleChanged: {
        if (!visible)
            return;
        query.text = "";
        list.currentIndex = 0;
        query.forceActiveFocus();
    }

    MouseArea { anchors.fill: parent; onClicked: Session.launcher = false }

    Card {
        anchors.centerIn: parent
        width: 540
        height: Math.min(600, win.height - 120)
        MouseArea { anchors.fill: parent }          // clicks on the card stay on it

        Image {
            id: lily
            anchors.horizontalCenter: parent.horizontalCenter
            y: 22
            width: 46
            height: 48
            source: Theme.art + "lys-gilt@2x.png"
            mipmap: true
        }
        TextInput {
            id: query
            anchors { top: lily.bottom; topMargin: 10; left: parent.left; right: parent.right; leftMargin: 48; rightMargin: 48 }
            horizontalAlignment: TextInput.AlignHCenter
            font.family: Theme.serif
            font.pixelSize: 24
            color: Theme.ink
            selectionColor: Theme.goldLight
            selectedTextColor: Theme.ink
            clip: true
            onTextChanged: list.currentIndex = 0
            Keys.onEscapePressed: Session.launcher = false
            Keys.onDownPressed: list.incrementCurrentIndex()
            Keys.onUpPressed: list.decrementCurrentIndex()
            Keys.onReturnPressed: win.open(win.results[list.currentIndex])
            Keys.onEnterPressed: win.open(win.results[list.currentIndex])

            Text {
                anchors.centerIn: parent
                visible: query.text === ""
                text: "Que désirez-vous ?"
                font: query.font
                color: Theme.inkSoft
                opacity: 0.6
            }
        }
        Item {
            id: rule
            anchors { top: query.bottom; topMargin: 8; left: parent.left; right: parent.right; leftMargin: 40; rightMargin: 40 }
            height: 9
            Rectangle { anchors.verticalCenter: parent.verticalCenter; width: parent.width; height: 1; color: Theme.gold }
            Rectangle { anchors.centerIn: parent; width: 22; height: 9; color: Theme.ground }
            Diamond { anchors.centerIn: parent; size: 5 }
        }
        ListView {
            id: list
            anchors { top: rule.bottom; topMargin: 10; bottom: hint.top; bottomMargin: 8; left: parent.left; right: parent.right; leftMargin: 26; rightMargin: 26 }
            clip: true
            model: win.results
            boundsBehavior: Flickable.StopAtBounds
            highlightMoveDuration: 120
            highlight: Item {
                Rectangle { anchors.fill: parent; color: Theme.goldLight; opacity: Theme.garde ? 0.16 : 0.38 }
                Rectangle { width: parent.width; height: 1; color: Theme.gold }
                Rectangle { y: parent.height - 1; width: parent.width; height: 1; color: Theme.gold }
            }
            delegate: Item {
                id: row
                required property var modelData
                required property int index
                width: list.width
                height: 46
                Diamond {
                    visible: row.ListView.isCurrentItem
                    anchors.verticalCenter: parent.verticalCenter
                    x: 8
                    size: 4
                    color: Theme.accent
                }
                Text {
                    id: label
                    x: 26
                    y: 3
                    width: parent.width - 40
                    elide: Text.ElideRight
                    text: row.modelData.name
                    font.family: Theme.serif
                    font.pixelSize: 19
                    font.weight: row.ListView.isCurrentItem ? Font.DemiBold : Font.Normal
                    color: Theme.ink
                }
                Text {
                    x: 26
                    y: 25
                    width: parent.width - 40
                    elide: Text.ElideRight
                    text: row.modelData.comment || row.modelData.genericName || ""
                    font.family: Theme.serif
                    font.pixelSize: 13
                    font.italic: true
                    color: Theme.inkSoft
                }
                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    onPositionChanged: list.currentIndex = row.index
                    onClicked: win.open(row.modelData)
                }
            }
        }
        Text {
            id: hint
            anchors { bottom: parent.bottom; bottomMargin: 16; horizontalCenter: parent.horizontalCenter }
            text: "Entrée pour ouvrir  ·  Échap pour fermer"
            font.family: Theme.serif
            font.pixelSize: 13
            font.italic: true
            color: Theme.inkSoft
            opacity: 0.8
        }
    }
}
