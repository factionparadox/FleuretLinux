// SPDX-License-Identifier: GPL-3.0-or-later
// The cabinet: everything you reach for in a day, in one panel under
// the right end of the bar. Sound and light; the switches (Wi-Fi,
// Bluetooth, silence, keep awake, the dress); battery and power
// profile; what is playing; the networks; the calendar; how the machine
// is doing; and what applications have said lately. Each section shows
// only when there is something behind it.
import Quickshell
import Quickshell.Wayland
import Quickshell.Bluetooth
import Quickshell.Networking
import Quickshell.Services.UPower
import QtQuick

PanelWindow {
    id: win
    visible: Session.cabinet
    anchors { top: true; right: true }
    margins { top: 14; right: 4 }
    implicitWidth: 470
    implicitHeight: Math.min(cab.chrome + col.height + 24, (screen ? screen.height : 900) - 90)
    exclusiveZone: 0
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand
    WlrLayershell.namespace: "fleuret-cabinet"
    onVisibleChanged: { Sys.watched = visible; if (visible) flick.forceActiveFocus() }

    readonly property var battery: UPower.displayDevice
    readonly property bool hasBattery: !!(battery && battery.ready && battery.isLaptopBattery)
    readonly property var adapter: Bluetooth.defaultAdapter
    readonly property var wifi: {
        const ds = Networking.devices ? Networking.devices.values : [];
        return ds.find(d => d.type === DeviceType.Wifi) || null;
    }
    readonly property var networks: wifi ? Array.from(wifi.networks.values)
        .sort((a, b) => (b.connected - a.connected) || (b.signalStrength - a.signalStrength)).slice(0, 6) : []
    property var asking: null            // the network whose password is being typed
    SystemClock { id: clock; precision: SystemClock.Hours }

    component Heading: Item {
        property string text
        width: col.width
        height: 34
        Label { anchors.horizontalCenter: parent.horizontalCenter; y: 2; text: parent.text; size: 17; font.italic: true; style: Text.Raised; styleColor: Theme.cut }
        Fleuron { anchors.verticalCenter: parent.verticalCenter; x: 6 }
        Fleuron { anchors.verticalCenter: parent.verticalCenter; x: parent.width - width - 6; mirror: true }
    }
    component Reading: Item {
        property string label
        property real value: 0
        property bool live: true
        signal moved(real to)
        width: col.width
        height: 30
        Label { x: 4; anchors.verticalCenter: parent.verticalCenter; text: parent.label; width: 76 }
        Gauge { x: 82; width: parent.width - 82 - 44; value: parent.value; live: parent.live; onMoved: to => parent.moved(to) }
        Label { anchors.right: parent.right; anchors.rightMargin: 4; anchors.verticalCenter: parent.verticalCenter; text: Math.round(parent.value * 100); size: 16 }
    }

    Cabinet {
        id: cab
        anchors.fill: parent
        Flickable {
            id: flick
            anchors.fill: parent
            anchors.margins: 10
            contentHeight: col.height
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            Keys.onEscapePressed: Session.cabinet = false

            Column {
                id: col
                width: flick.width
                spacing: 4

                Label {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: Qt.locale().toString(clock.date, "dddd d MMMM yyyy")
                    size: 21
                    style: Text.Raised; styleColor: Theme.cut
                }
                Image {
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: 320; height: 320 * 32 / 360
                    source: Theme.art + "flourish-" + Theme.name + ".png"
                }

                Reading { visible: Sound.ready; label: Sound.muted ? "Son coupé" : "Son"; value: Sound.volume; onMoved: to => Sound.set(to) }
                Reading { visible: Sound.mic; label: "Micro"; value: Sound.mic ? Sound.source.audio.volume : 0; onMoved: to => Sound.setMic(to) }
                Reading { visible: Light.available; label: "Lumière"; value: Light.level; onMoved: to => Light.set(to) }

                Grid {
                    anchors.horizontalCenter: parent.horizontalCenter
                    columns: 2
                    spacing: 2
                    Bouton { visible: !!win.wifi; text: "Wi-Fi"; on: Networking.wifiEnabled; onClicked: Networking.wifiEnabled = !Networking.wifiEnabled }
                    Bouton { visible: !!win.adapter; text: "Bluetooth"; on: !!win.adapter && win.adapter.enabled; onClicked: win.adapter.enabled = !win.adapter.enabled }
                    Bouton { text: "Silence"; on: Notes.silence; onClicked: Notes.silence = !Notes.silence }
                    Bouton { text: "En éveil"; on: Session.awake; onClicked: Session.awake = !Session.awake }
                    Bouton { text: Theme.garde ? "La Garde" : "La Cour"; onClicked: Quickshell.execDetached(["fleuret-theme", "toggle"]) }
                    Bouton { text: "Quitter…"; onClicked: Session.only("leaving") }
                }

                // battery and power profile
                Heading { visible: win.hasBattery; text: "La pile" }
                Reading {
                    visible: win.hasBattery
                    live: false
                    label: win.hasBattery && win.battery.state === UPowerDeviceState.Charging ? "Charge" : "Pile"
                    value: !win.hasBattery ? 0 : win.battery.percentage <= 1 ? win.battery.percentage : win.battery.percentage / 100
                }
                Row {
                    visible: win.hasBattery
                    anchors.horizontalCenter: parent.horizontalCenter
                    spacing: 14
                    Repeater {
                        model: [["Économie", PowerProfile.PowerSaver], ["Équilibre", PowerProfile.Balanced], ["Vigueur", PowerProfile.Performance]]
                        Label {
                            required property var modelData
                            text: modelData[0]
                            size: 16
                            soft: PowerProfiles.profile !== modelData[1]
                            font.weight: PowerProfiles.profile === modelData[1] ? Font.Bold : Font.Normal
                            MouseArea { anchors.fill: parent; onClicked: PowerProfiles.profile = parent.modelData[1] }
                        }
                    }
                }

                // what is playing
                Heading { visible: !!Session.player; text: "La musique" }
                Label {
                    visible: !!Session.player
                    width: col.width
                    horizontalAlignment: Text.AlignHCenter
                    text: Session.player ? (Session.player.trackTitle || Session.player.identity) : ""
                    size: 17; font.weight: Font.DemiBold
                }
                Label {
                    visible: !!Session.player && text !== ""
                    width: col.width
                    horizontalAlignment: Text.AlignHCenter
                    text: Session.player ? Session.player.trackArtist : ""
                    soft: true; font.italic: true
                }
                Row {
                    visible: !!Session.player
                    anchors.horizontalCenter: parent.horizontalCenter
                    spacing: 22
                    Label { text: "Précédent"; MouseArea { anchors.fill: parent; onClicked: Session.player.previous() } }
                    Label { text: Session.player && Session.player.isPlaying ? "Pause" : "Jouer"; font.weight: Font.Bold; MouseArea { anchors.fill: parent; onClicked: Session.player.togglePlaying() } }
                    Label { text: "Suivant"; MouseArea { anchors.fill: parent; onClicked: Session.player.next() } }
                }

                // the networks in range
                Heading { visible: win.networks.length > 0; text: "Les réseaux" }
                Repeater {
                    model: win.networks
                    Item {
                        id: net
                        required property var modelData
                        width: col.width
                        height: win.asking === modelData ? 58 : 28
                        Fleuron { visible: net.modelData.connected; x: 2; y: 8 }
                        Label { x: 34; y: 4; width: parent.width - 120; text: net.modelData.name; font.weight: net.modelData.connected ? Font.Bold : Font.Normal }
                        Label { anchors.right: parent.right; anchors.rightMargin: 4; y: 5; soft: true; size: 13; font.italic: true
                                text: (net.modelData.connected ? "relié" : net.modelData.known ? "connu" : net.modelData.security === WifiSecurityType.Open ? "ouvert" : "à clef")
                                      + "  " + Math.round(net.modelData.signalStrength * 100) }
                        MouseArea {
                            width: parent.width; height: 28
                            onClicked: {
                                const n = net.modelData;
                                if (n.connected) n.disconnect();
                                else if (n.known || n.security === WifiSecurityType.Open) n.connect();
                                else { win.asking = n; key.text = ""; key.forceActiveFocus() }
                            }
                        }
                        Rectangle {
                            visible: win.asking === net.modelData
                            x: 34; y: 30; width: parent.width - 44; height: 24
                            color: Qt.rgba(0, 0, 0, 0.08); border { color: Theme.gold; width: 1 }
                            TextInput {
                                id: key
                                anchors { fill: parent; margins: 4 }
                                echoMode: TextInput.Password
                                font.family: Theme.serif; font.pixelSize: 15
                                color: Theme.ink
                                clip: true
                                onAccepted: { net.modelData.connectWithPsk(text); win.asking = null }
                                Keys.onEscapePressed: win.asking = null
                                Label { visible: key.text === ""; text: "La clef, puis Entrée"; soft: true; font.italic: true; size: 14 }
                            }
                        }
                    }
                }

                // the month
                Heading { text: Qt.locale().toString(clock.date, "MMMM") }
                Grid {
                    id: month
                    anchors.horizontalCenter: parent.horizontalCenter
                    columns: 7
                    readonly property date first: new Date(clock.date.getFullYear(), clock.date.getMonth(), 1)
                    readonly property int lead: (first.getDay() + 6) % 7            // weeks begin on Monday
                    readonly property int days: new Date(clock.date.getFullYear(), clock.date.getMonth() + 1, 0).getDate()
                    Repeater {
                        model: 7
                        Label { required property int index; width: 52; height: 22; horizontalAlignment: Text.AlignHCenter; soft: true; size: 13; font.italic: true
                                text: Qt.locale().dayName((index + 1) % 7, Locale.ShortFormat) }
                    }
                    Repeater {
                        model: Math.ceil((month.lead + month.days) / 7) * 7
                        Item {
                            required property int index
                            readonly property int day: index - month.lead + 1
                            readonly property bool today: day === clock.date.getDate()
                            width: 52; height: 26
                            Image { visible: parent.today; anchors.centerIn: parent; width: 38; height: 34; source: Theme.art + "medaillon-" + Theme.name + ".png" }
                            Label { anchors.centerIn: parent; visible: parent.day >= 1 && parent.day <= month.days; text: parent.day
                                    size: parent.today ? 14 : 16; font.weight: parent.today ? Font.Bold : Font.Normal
                                    color: parent.today ? Theme.accent : Theme.ink }
                        }
                    }
                }

                // the machine
                Heading { text: "La machine" }
                Reading { live: false; label: "Processeur"; value: Sys.cpu }
                Reading { live: false; label: "Mémoire"; value: Sys.memory }
                Reading { live: false; label: "Disque"; value: Sys.disk }

                // what has been said
                Heading { text: Notes.record.length > 0 ? "Les avis" : "Aucun avis" }
                Repeater {
                    model: Notes.record.slice(0, 6)
                    Item {
                        required property var modelData
                        width: col.width
                        height: 40
                        Label { x: 6; y: 1; width: parent.width - 70; text: modelData.summary; font.weight: Font.DemiBold }
                        Label { anchors.right: parent.right; anchors.rightMargin: 6; y: 3; soft: true; size: 13; text: Qt.formatTime(modelData.at, "HH:mm") }
                        Label { x: 6; y: 20; width: parent.width - 12; text: (modelData.app ? modelData.app + " · " : "") + modelData.body; soft: true; size: 13; font.italic: true }
                    }
                }
                Label {
                    visible: Notes.record.length > 0
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Tout oublier"
                    soft: true; font.italic: true
                    MouseArea { anchors.fill: parent; onClicked: Notes.forget() }
                }
                Item { width: 1; height: 6 }
            }
        }
    }
}
