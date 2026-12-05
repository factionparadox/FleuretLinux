// SPDX-License-Identifier: GPL-3.0-or-later
// Which voice the shell speaks in: French, or English for anyone who
// would rather. Kept in Prefs (~/.config/fleuret/shell.json, "langue")
// and switched with fleuret-langue, or the button in the cabinet; the
// shell changes the moment the file does. The names of things stay
// French in both: Fleuret, La Cour, La Garde, the motto.
pragma Singleton
import Quickshell
import QtQuick

Singleton {
    readonly property string code: Prefs.langue === "en" ? "en" : "fr"
    readonly property bool en: code === "en"

    // the French and the English of a phrase; the French is the default
    function t(fr, english) { return en ? english : fr }

    // the shell's own state words (Net.word and the rest stay French
    // underneath, since scripts and the tests read them); a network's
    // or a device's name passes through as it is
    readonly property var words: ({
        "arrêté": "stopped", "filaire": "wired", "éteint": "off", "hors ligne": "offline",
        "absent": "none", "actif": "on", "secteur": "mains", "aucun": "none", "muet": "muted",
        "allumé": "on", "jamais": "never"
    })
    function word(s) { return en && words[s] !== undefined ? words[s] : s }

    // dates and day names in the same voice
    function locale() { return Qt.locale(en ? "en_GB" : "fr_FR") }
}
