// SPDX-License-Identifier: GPL-3.0-or-later
// A word and a gauge at the foot of the screen for a moment, when the
// volume or the backlight is changed from the keyboard; or just a word
// (Session.say), as when a picture of the screen has been taken.
import Quickshell
import Quickshell.Wayland
import QtQuick

PanelWindow {
    id: win
    visible: false
    anchors.bottom: true
    margins.bottom: 70
    implicitWidth: 380
    implicitHeight: 116
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    mask: Region {}                      // nothing here takes a click
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "fleuret-osd"

    readonly property bool sound: Session.osd === "sound"
    readonly property bool word: Session.osd === "word"
    Connections {
        target: Session
        function onOsdTickChanged() { win.visible = true; away.interval = win.word ? 4000 : 1600; away.restart() }
    }
    Timer { id: away; interval: 1600; onTriggered: win.visible = false }

    Cabinet {
        anchors.fill: parent
        crest: false
        Label {
            x: 14; y: 8
            text: win.word ? Session.word : win.sound ? (Sound.muted ? Lang.t("Son coupé", "Sound off") : Lang.t("Son", "Sound")) : Lang.t("Lumière", "Brightness")
            size: 16
            font.italic: true
        }
        Label {
            anchors.right: parent.right; anchors.rightMargin: 14; y: 6
            visible: !win.word
            text: Math.round((win.sound ? Sound.volume : Light.level) * 100)
            size: 19
            style: Text.Raised; styleColor: Theme.cut
        }
        Label {
            visible: win.word
            x: 14; y: 32
            width: parent.width - 28
            elide: Text.ElideMiddle
            text: Session.detail
            soft: true
        }
        Gauge {
            visible: !win.word
            x: 6; y: 30
            width: parent.width - 12
            live: false
            value: win.sound ? (Sound.muted ? 0 : Sound.volume) : Light.level
        }
    }
}
