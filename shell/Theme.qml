// SPDX-License-Identifier: GPL-3.0-or-later
// The current dress, Cour or Garde. The colours come from the art kit's
// palette.json and the choice from the file fleuret-theme writes; change
// it and every part of the shell follows.
pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    id: root

    readonly property string art: "file:///usr/share/fleuret/art/png/"
    readonly property string walls: "file:///usr/share/backgrounds/fleuret/"
    readonly property string serif: "EB Garamond"

    property string name: "cour"
    readonly property bool garde: name === "garde"

    readonly property var palette: JSON.parse(paletteFile.text())
    readonly property var c: palette.cour
    readonly property var g: palette.garde

    readonly property color ground: garde ? g.habit : c.creme
    readonly property color groundDeep: garde ? g.habit_profond : c.papier
    readonly property color ink: garde ? g.dentelle : c.encre
    readonly property color inkSoft: garde ? g.argent : c.encre_douce
    readonly property color gold: garde ? g.or_vieux : c.or_vieux
    readonly property color goldLight: garde ? g.or_clair : c.or_clair
    readonly property color goldDark: garde ? g.or_sombre : c.or_sombre
    readonly property color accent: garde ? g.or_clair : c.bleu_roi
    readonly property color alert: garde ? g.parement : c.sanguine
    readonly property color urgent: garde ? g.amarante : c.sanguine      // used rarely
    // woods and what a letter cut into the surface catches the light with
    readonly property color ebony: garde ? "#0E0806" : "#3A2616"
    readonly property color boxwood: garde ? "#E8D08E" : "#EAD7A4"
    readonly property color cut: garde ? Qt.rgba(0, 0, 0, 0.55) : Qt.rgba(1, 1, 1, 0.75)
    readonly property color veil: garde ? Qt.rgba(0.05, 0.08, 0.15, 0.55) : Qt.rgba(0.17, 0.13, 0.09, 0.35)

    FileView {
        id: paletteFile
        path: "/usr/share/fleuret/art/palette.json"
        blockLoading: true
    }
    FileView {
        path: (Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config") + "/fleuret/theme"
        watchChanges: true
        printErrors: false
        onFileChanged: reload()
        onLoaded: root.name = text().trim() === "garde" ? "garde" : "cour"
    }
}
