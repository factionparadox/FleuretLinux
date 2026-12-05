// SPDX-License-Identifier: GPL-3.0-or-later
// The menu of a program in the tray, drawn by the shell so that it
// wears the dress: a small cabinet under the icon. Ticks and radio
// marks show as a fleuron; a row with more behind it opens that in
// place, with a way back at the top. A click elsewhere, or Escape,
// closes it.
import Quickshell
import Quickshell.Wayland
import Quickshell.Widgets
import QtQuick

PanelWindow {
    id: win
    visible: Session.trayMenu !== null
    screen: Session.trayScreen || Quickshell.screens[0]
    anchors { top: true; bottom: true; left: true; right: true }
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand
    WlrLayershell.namespace: "fleuret-tray-menu"

    property var path: []                // the menus opened inside the first
    Connections {
        target: Session
        function onTrayMenuChanged() { win.path = []; keys.forceActiveFocus() }
        function onChosen(text) {
            const row = win.opener.children.values.find(e => e.text === text);
            if (row)
                win.take(row);
        }
    }
    function take(entry) {
        if (!entry.enabled)
            return;
        if (entry.hasChildren) {
            if (path.length < 3)
                path = path.concat([entry]);
        } else {
            entry.triggered();
            Session.trayMenu = null;
        }
    }
    // Each level keeps its own opener, and they all stay open: a menu
    // that is closed forgets what was inside it, the menu we stepped
    // into included. Three levels below the first is as deep as it goes.
    QsMenuOpener { id: level0; menu: Session.trayMenu }
    QsMenuOpener { id: level1; menu: win.path.length > 0 ? win.path[0] : null }
    QsMenuOpener { id: level2; menu: win.path.length > 1 ? win.path[1] : null }
    QsMenuOpener { id: level3; menu: win.path.length > 2 ? win.path[2] : null }
    readonly property var opener: [level0, level1, level2, level3][path.length]

    MouseArea { anchors.fill: parent; acceptedButtons: Qt.AllButtons; onClicked: Session.trayMenu = null }
    Cabinet {
        id: cab
        crest: false
        width: 320
        height: chrome + col.height + 12
        x: Math.max(4, Math.min(win.width - width - 4, Session.trayX - width / 2))
        y: 10
        MouseArea { anchors.fill: parent }
        Item { id: keys; focus: true; Keys.onEscapePressed: Session.trayMenu = null }

        Column {
            id: col
            x: 4
            y: 6
            width: cab.inside.width - 8
            Item {                       // the way back out of a menu within a menu
                visible: win.path.length > 0
                width: col.width
                height: 30
                Label { x: 10; anchors.verticalCenter: parent.verticalCenter; text: Lang.t("‹  Retour", "‹  Back"); soft: true; font.italic: true }
                MouseArea { anchors.fill: parent; onClicked: win.path = win.path.slice(0, -1) }
            }
            Repeater {
                model: win.opener.children
                Item {
                    id: row
                    required property var modelData
                    readonly property bool rule: modelData.isSeparator
                    width: col.width
                    height: rule ? 11 : 30
                    Rectangle {
                        visible: row.rule
                        anchors.centerIn: parent
                        width: parent.width - 24; height: 1
                        color: Theme.boxwood
                        opacity: 0.7
                    }
                    Rectangle {
                        visible: !row.rule && hover.containsMouse && row.modelData.enabled
                        anchors.fill: parent
                        color: Qt.rgba(Theme.goldLight.r, Theme.goldLight.g, Theme.goldLight.b, Theme.garde ? 0.3 : 0.5)
                    }
                    Fleuron {
                        visible: !row.rule && row.modelData.checkState === Qt.Checked
                        x: 2
                        anchors.verticalCenter: parent.verticalCenter
                    }
                    IconImage {
                        visible: !row.rule && row.modelData.icon !== "" && row.modelData.checkState !== Qt.Checked
                        x: 8
                        anchors.verticalCenter: parent.verticalCenter
                        implicitSize: 16
                        source: row.modelData.icon
                    }
                    Label {
                        visible: !row.rule
                        x: 34
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width - 34 - 24
                        text: row.modelData.text
                        opacity: row.modelData.enabled ? 1 : 0.45
                    }
                    Label {
                        visible: !row.rule && row.modelData.hasChildren
                        anchors.right: parent.right; anchors.rightMargin: 8
                        anchors.verticalCenter: parent.verticalCenter
                        text: "›"
                        size: 18
                    }
                    MouseArea {
                        id: hover
                        anchors.fill: parent
                        enabled: !row.rule
                        hoverEnabled: true
                        onClicked: win.take(row.modelData)
                    }
                }
            }
        }
    }
}
