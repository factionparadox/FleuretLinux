// SPDX-License-Identifier: GPL-3.0-or-later
// The shadow one surface throws on the next: dark at one edge, gone at
// the other. `from` says which edge is dark.
import QtQuick

Rectangle {
    property string from: "top"
    property real strength: 0.3
    readonly property color dark: Qt.rgba(0.08, 0.05, 0.02, strength)
    gradient: Gradient {
        orientation: (from === "left" || from === "right") ? Gradient.Horizontal : Gradient.Vertical
        GradientStop { position: 0; color: (from === "top" || from === "left") ? dark : "transparent" }
        GradientStop { position: 1; color: (from === "top" || from === "left") ? "transparent" : dark }
    }
}
