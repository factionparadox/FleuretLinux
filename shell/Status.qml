// SPDX-License-Identifier: GPL-3.0-or-later
// The four readings at the right of the bar. They are always there:
// network, Bluetooth, sound, power. Each says what it has ("filaire",
// a network's name, "éteint", "absent", a level) and a click opens the
// cabinet at its page.
import Quickshell
import QtQuick

Row {
    spacing: 8
    StatusItem { label: "Réseau"; value: Net.word; onClicked: Session.open("reseau") }
    Fleuron { anchors.verticalCenter: parent.verticalCenter }
    StatusItem { label: "Bluetooth"; value: Net.blue; onClicked: Session.open("bluetooth") }
    Fleuron { anchors.verticalCenter: parent.verticalCenter }
    StatusItem { label: "Son"; value: !Sound.ready ? "aucun" : Sound.muted ? "muet" : Math.round(Sound.volume * 100); onClicked: Session.open("reglages") }
    Fleuron { anchors.verticalCenter: parent.verticalCenter }
    StatusItem { label: Net.hasBattery ? (Net.charging ? "Charge" : "Pile") : "Courant"; value: Net.power
                 warn: Net.hasBattery && Net.charge < 0.15 && !Net.charging; onClicked: Session.open("energie") }
}
