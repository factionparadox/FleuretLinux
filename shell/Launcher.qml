// SPDX-License-Identifier: GPL-3.0-or-later
// The lily launcher. Type to narrow the list, Up and Down to move, Enter
// to open, Escape to leave. Applications come from their desktop
// entries; the session's own actions sit at the end of the list; and a
// sum typed in the box is worked out.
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
        { name: Lang.t("Verrouiller", "Lock"), comment: "Lock the screen", run: () => Session.lock() },
        { name: Lang.t("Le cabinet", "The cabinet"), comment: "Sound, light, networks, calendar", run: () => Session.only("cabinet") },
        { name: Lang.t("Presse-papiers", "Clipboard"), comment: "What has been copied", run: () => Session.only("clip") },
        { name: Lang.t("Capture d'écran", "Screenshot"), comment: "A picture of the whole screen", run: () => Quickshell.execDetached(["fleuret-capture", "screen", "1"]) },
        { name: Lang.t("Capturer une zone", "Capture an area"), comment: "A picture of part of the screen", run: () => Quickshell.execDetached(["fleuret-capture", "region"]) },
        { name: Lang.t("Changer de parure", "Change dress"), comment: "Cour or Garde", run: () => Quickshell.execDetached(["fleuret-theme", "toggle"]) },
        { name: Lang.t("Mettre en veille", "Sleep"), comment: Lang.t("Sleep", ""), run: () => Session.sleep() },
        { name: Lang.t("Hiberner", "Hibernate"), comment: Lang.t("Hibernate", ""), run: () => Session.hibernate(), hide: !Power.canHibernate },
        { name: Lang.t("Quitter la session", "Log out"), comment: Lang.t("Log out", ""), run: () => Session.leave() },
        { name: Lang.t("Redémarrer", "Restart"), comment: "Restart the computer", run: () => Session.restart() },
        { name: Lang.t("Éteindre", "Power off"), comment: Lang.t("Power off", ""), run: () => Session.powerOff() }
    ]

    // A sum typed in the box is worked out: digits, + - * / ^ % and
    // brackets only, so nothing else can be run this way.
    function sum(q) {
        if (!/^[0-9+\-*\/^%().,\s]+$/.test(q) || !/[+\-*\/^%]/.test(q) || !/[0-9]/.test(q))
            return null;
        try {
            const v = Function("return (" + q.replace(/,/g, ".").replace(/\^/g, "**") + ")")();
            return Number.isFinite(v) ? String(Math.round(v * 1e10) / 1e10) : null;
        } catch (e) {
            return null;
        }
    }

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
        const answer = sum(q);
        if (answer !== null)
            return [{ name: "= " + answer, comment: Lang.t("Entrée le copie", "Enter copies it"), run: () => Quickshell.clipboardText = answer }];
        const apps = DesktopEntries.applications.values.filter(e => !e.noDisplay);
        const actions = win.actions.filter(a => !a.hide);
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
            Quickshell.execDetached(["foot"].concat(e.command));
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

    // The frame is one piece of cabinet work (art/launcher-*.png), its
    // shadow painted with it: the panel is 500 x 570, 46 from the left
    // and 116 from the top, and the damask field is sunk 30 inside that,
    // within a border of marquetry.
    Item {
        id: card
        anchors.centerIn: parent
        width: 600
        height: 760
        scale: Math.min(1, (win.height - 40) / height)

        Image {
            anchors.fill: parent
            source: Theme.art + "launcher-" + Theme.name + ".png"
        }
        MouseArea { x: 46; y: 116; width: 500; height: 570 }      // clicks on the panel stay on it

        Item {
            id: inner
            x: 46 + 30 + 14
            y: 116 + 30 + 8
            width: 500 - 60 - 28
            height: 570 - 60 - 16

            Image {
                id: lily
                anchors.horizontalCenter: parent.horizontalCenter
                y: 8
                width: 46
                height: 48
                source: Theme.art + "lys-gilt@2x.png"
                mipmap: true
            }
            TextInput {
                id: query
            // a steady cursor: a blinking one redraws the whole screen twice a
            // second for as long as the panel is open
            cursorDelegate: Rectangle { width: 2; color: Theme.ink; visible: parent.cursorVisible }
                anchors { top: lily.bottom; topMargin: 8; left: parent.left; right: parent.right; leftMargin: 30; rightMargin: 30 }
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
                    text: Lang.t("Que désirez-vous ?", "What would you like?")
                    font: query.font
                    color: Theme.inkSoft
                    opacity: 0.6
                }
            }
            Image {
                id: rule
                anchors { top: query.bottom; topMargin: 2; horizontalCenter: parent.horizontalCenter }
                width: 360
                height: 32
                source: Theme.art + "flourish-" + Theme.name + ".png"
            }
            ListView {
                id: list
                anchors { top: rule.bottom; topMargin: 6; left: parent.left; right: parent.right }
                height: Math.floor((foot.y - 6 - y) / 46) * 46      // whole rows only
                clip: true
                model: win.results
                boundsBehavior: Flickable.StopAtBounds
                highlightMoveDuration: 120
                // the row in hand is a raised slip of gilt: lit along its
                // top edge, dark along the bottom, a shadow under it
                highlight: Item {
                    Shade { y: parent.height; width: parent.width; height: 5; strength: 0.3 }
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
                    height: 46
                    Fleuron {
                        visible: row.ListView.isCurrentItem
                        anchors.verticalCenter: parent.verticalCenter
                        x: 6
                    }
                    // the program's own picture: Fleuret's drawing in the
                    // dress being worn, or whatever the program brought
                    Image {
                        id: glyph
                        readonly property string want: row.modelData.icon || ""
                        property bool ours: true
                        onWantChanged: ours = true
                        x: 36
                        anchors.verticalCenter: parent.verticalCenter
                        width: 32
                        height: 32
                        sourceSize: Qt.size(64, 64)
                        asynchronous: true
                        visible: status === Image.Ready
                        source: want === "" ? ""
                              : want.startsWith("/") ? "file://" + want
                              : ours ? "file:///usr/share/icons/Fleuret-" + (Theme.garde ? "Garde" : "Cour") + "/scalable/apps/" + want + ".svg"
                              : Quickshell.iconPath(want, true)
                        onStatusChanged: if (status === Image.Error && ours) ours = false
                    }
                    Text {
                        x: 78
                        y: 3
                        width: parent.width - 90
                        elide: Text.ElideRight
                        text: row.modelData.name
                        font.family: Theme.serif
                        font.pixelSize: 19
                        font.weight: row.ListView.isCurrentItem ? Font.DemiBold : Font.Normal
                        color: Theme.ink
                    }
                    Text {
                        x: 78
                        y: 25
                        width: parent.width - 90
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
            Image {         // flower marquetry at the foot of the list
                id: foot
                anchors { bottom: hint.top; bottomMargin: 4; horizontalCenter: parent.horizontalCenter }
                width: parent.width
                height: width * 64 / 412
                source: Theme.art + "fleurs-" + Theme.name + ".png"
            }
            Text {
                id: hint
                anchors { bottom: parent.bottom; bottomMargin: 2; horizontalCenter: parent.horizontalCenter }
                text: Lang.t("Entrée pour ouvrir  ·  Échap pour fermer", "Enter to open  ·  Esc to close")
                font.family: Theme.serif
                font.pixelSize: 13
                font.italic: true
                color: Theme.inkSoft
                opacity: 0.85
            }
        }
    }
}
