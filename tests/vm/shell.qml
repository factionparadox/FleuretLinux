// A test panel, not Fleuret's shell: enough to prove Quickshell draws on
// MangoWM. A wallpaper on the background layer and a bar along the top.
import Quickshell
import Quickshell.Wayland
import QtQuick

ShellRoot {
    PanelWindow {
        WlrLayershell.layer: WlrLayer.Background
        exclusionMode: ExclusionMode.Ignore
        anchors { top: true; bottom: true; left: true; right: true }
        color: "#EADFC4"
        Image {
            anchors.fill: parent
            source: "file:///usr/share/backgrounds/fleuret/wallpaper-cour-1080p.png"
            fillMode: Image.PreserveAspectCrop
        }
    }
    PanelWindow {
        anchors { top: true; left: true; right: true }
        implicitHeight: 38
        color: "#F4ECD8"
        Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 2; color: "#B08D3A" }
        Text {
            anchors { left: parent.left; leftMargin: 16; verticalCenter: parent.verticalCenter }
            text: "⚜  Fleuret"; color: "#1F3A7A"; font.pixelSize: 18; font.bold: true
        }
        Text {
            id: clock
            anchors.centerIn: parent
            color: "#2B2118"; font.pixelSize: 15
            text: Qt.formatDateTime(new Date(), "dddd d MMMM   hh:mm")
        }
        Text {
            anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter }
            text: "MangoWM · Quickshell · FleurInit"; color: "#5A4A38"; font.pixelSize: 13; font.italic: true
        }
        Component.onCompleted: console.log("FLEURET-PANEL-UP")
    }
}
