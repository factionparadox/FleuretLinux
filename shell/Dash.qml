// SPDX-License-Identifier: GPL-3.0-or-later
// The cabinet: the settings panel under the right end of the bar. Six
// pages, always the same six, named along the top:
//   Réglages    sound, microphone, backlight, switches, music, the machine
//   Réseau      NetworkManager: wired links, Wi-Fi on and off, networks
//   Bluetooth   the adapter on and off, searching, devices
//   Énergie     battery, time left, power profile, charge ceiling, idle
//               times, and the machine: lock, sleep, hibernate, leave,
//               restart, power off
//   Agenda      the month
//   Avis        what applications have said
// A page never disappears because its hardware is missing; it says what
// is missing instead.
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
    implicitWidth: 480
    implicitHeight: Math.min(cab.chrome + col.height + 24, (screen ? screen.height : 900) - 90)
    exclusiveZone: 0
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand
    WlrLayershell.namespace: "fleuret-cabinet"
    onVisibleChanged: { Sys.watched = visible; if (visible) flick.forceActiveFocus() }

    readonly property var pages: [["reglages", Lang.t("Réglages", "Settings")], ["reseau", Lang.t("Réseau", "Network")], ["bluetooth", "Bluetooth"],
                                  ["energie", Lang.t("Énergie", "Power")], ["agenda", Lang.t("Agenda", "Calendar")], ["avis", Lang.t("Avis", "Notices")]]
    readonly property string page: Session.tab
    property var asking: null            // the network whose key is being typed
    function minutes(m) { return m === 0 ? Lang.t("jamais", "never") : m === 60 ? "1 h" : m + " min" }
    function after(steps, now) { return steps[(steps.indexOf(now) + 1) % steps.length] }
    SystemClock { id: clock; precision: SystemClock.Hours }
    Binding { target: Net.wifi; property: "scannerEnabled"; value: win.visible && win.page === "reseau"; when: !!Net.wifi }

    component Heading: Item {
        property string text
        width: col.width
        height: 32
        Label { anchors.horizontalCenter: parent.horizontalCenter; y: 2; text: parent.text; size: 17; font.italic: true; style: Text.Raised; styleColor: Theme.cut }
        Fleuron { anchors.verticalCenter: parent.verticalCenter; x: 6 }
        Fleuron { anchors.verticalCenter: parent.verticalCenter; x: parent.width - width - 6; mirror: true }
    }
    component Note: Label {              // what is missing, said plainly
        width: col.width
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.Wrap
        soft: true
        font.italic: true
        topPadding: 4; bottomPadding: 4
    }
    component Reading: Item {
        property string label
        property real value: 0
        property bool live: true
        signal moved(real to)
        width: col.width
        height: 30
        Label { x: 4; anchors.verticalCenter: parent.verticalCenter; text: parent.label; width: 84 }
        Gauge { x: 90; width: parent.width - 90 - 44; value: parent.value; live: parent.live; onMoved: to => parent.moved(to) }
        Label { anchors.right: parent.right; anchors.rightMargin: 4; anchors.verticalCenter: parent.verticalCenter; text: Math.round(parent.value * 100); size: 16 }
    }
    component Line: Item {               // a name, a state, a click
        id: line
        property string name
        property string state
        property bool marked: false
        signal clicked()
        width: col.width
        height: 28
        Fleuron { visible: line.marked; x: 2; anchors.verticalCenter: parent.verticalCenter }
        Label { x: 34; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 170; text: line.name; font.weight: line.marked ? Font.Bold : Font.Normal }
        Label { anchors.right: parent.right; anchors.rightMargin: 4; anchors.verticalCenter: parent.verticalCenter; soft: true; size: 13; font.italic: true; text: line.state }
        MouseArea { anchors.fill: parent; onClicked: line.clicked() }
    }

    Cabinet {
        id: cab
        anchors.fill: parent
        Flickable {
            id: flick
            anchors.fill: parent
            anchors.margins: 8
            contentHeight: col.height
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            Keys.onEscapePressed: Session.cabinet = false

            Column {
                id: col
                width: flick.width
                spacing: 4

                // the head: flower marquetry, the date, the six pages
                Image {
                    width: parent.width
                    height: width * 64 / 412
                    source: Theme.art + "fleurs-" + Theme.name + ".png"
                }
                Label {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: Lang.locale().toString(clock.date, "dddd d MMMM yyyy")
                    size: 20
                    style: Text.Raised; styleColor: Theme.cut
                }
                Row {
                    anchors.horizontalCenter: parent.horizontalCenter
                    spacing: 11
                    Repeater {
                        model: win.pages
                        Label {
                            required property var modelData
                            readonly property bool here: win.page === modelData[0]
                            text: modelData[1]
                            size: 15
                            soft: !here
                            font.italic: !here
                            font.weight: here ? Font.Bold : Font.Normal
                            color: here ? Theme.accent : Theme.inkSoft
                            Rectangle { visible: parent.here; y: parent.height; width: parent.width; height: 1; color: Theme.gold }
                            MouseArea { anchors.fill: parent; anchors.margins: -4; onClicked: Session.tab = parent.modelData[0] }
                        }
                    }
                }
                Image {
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: 320; height: 320 * 32 / 360
                    source: Theme.art + "flourish-" + Theme.name + ".png"
                }

                // ------------------------------------------------ Réglages
                Column {
                    visible: win.page === "reglages"
                    width: parent.width
                    spacing: 4
                    Reading { visible: Sound.ready; label: Sound.muted ? Lang.t("Son coupé", "Sound off") : Lang.t("Son", "Sound"); value: Sound.volume; onMoved: to => Sound.set(to) }
                    Note { visible: !Sound.ready; text: Lang.t("Aucune sortie son : PipeWire n'en présente pas.", "No sound output: PipeWire offers none.") }
                    Reading { visible: Sound.mic; label: Lang.t("Micro", "Microphone"); value: Sound.mic ? Sound.source.audio.volume : 0; onMoved: to => Sound.setMic(to) }
                    Reading { visible: Light.available; label: Lang.t("Lumière", "Brightness"); value: Light.level; onMoved: to => Light.set(to) }
                    Note { visible: !Light.available; text: Lang.t("Cet écran n'a pas de rétroéclairage réglable.", "This screen's backlight cannot be set.") }
                    Reading { visible: Light.hasKeys; label: Lang.t("Clavier", "Keyboard"); value: Light.keysLevel; onMoved: to => Light.setKeys(to) }
                    Line { name: Lang.t("Échelle de l'écran", "Screen scale"); state: Display.chosen === "auto" ? Lang.t("selon l'écran", "as the screen likes") : "× " + Display.chosen; onClicked: Display.next() }
                    Grid {
                        anchors.horizontalCenter: parent.horizontalCenter
                        columns: 2
                        spacing: 2
                        Bouton { text: Sound.muted ? Lang.t("Son coupé", "Sound off") : Lang.t("Couper le son", "Mute"); on: Sound.muted; onClicked: Sound.mute() }
                        Bouton { text: Lang.t("Silence", "Do not disturb"); on: Notes.silence; onClicked: Notes.silence = !Notes.silence }
                        Bouton { text: Lang.t("En éveil", "Stay awake"); on: Session.awake; onClicked: Session.awake = !Session.awake }
                        Bouton { text: Lang.t("Veilleuse", "Night light"); on: Prefs.nightLight; onClicked: Prefs.nightLight = !Prefs.nightLight }
                        Bouton { text: Theme.garde ? "La Garde" : "La Cour"; onClicked: Quickshell.execDetached(["fleuret-theme", "toggle"]) }
                        Bouton { text: Lang.en ? "Français" : "English"; onClicked: Quickshell.execDetached(["fleuret-langue", "toggle"]) }
                        Bouton { text: Lang.t("Un autre tableau", "Another wallpaper"); onClicked: Quickshell.execDetached(["fleuret-tableau", "next"]) }
                        Bouton { text: Lang.t("Les sons", "Sounds"); on: Prefs.sons; onClicked: { Prefs.sons = !Prefs.sons; Chime.play("bell") } }
                        Bouton { text: Lang.t("Une empreinte", "A fingerprint"); onClicked: Quickshell.execDetached(["foot", "-T", "Fleuret", "fleuret-empreinte"]) }
                    }
                    Heading { text: Lang.t("La musique", "Music") }
                    Note { visible: !Session.player; text: Lang.t("Rien ne joue.", "Nothing is playing.") }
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
                        Label { text: Lang.t("Précédent", "Previous"); MouseArea { anchors.fill: parent; onClicked: Session.player.previous() } }
                        Label { text: Session.player && Session.player.isPlaying ? "Pause" : Lang.t("Jouer", "Play"); font.weight: Font.Bold; MouseArea { anchors.fill: parent; onClicked: Session.player.togglePlaying() } }
                        Label { text: Lang.t("Suivant", "Next"); MouseArea { anchors.fill: parent; onClicked: Session.player.next() } }
                    }
                    Heading { text: Lang.t("La machine", "The machine") }
                    Reading { live: false; label: Lang.t("Processeur", "Processor"); value: Sys.cpu }
                    Reading { live: false; label: Lang.t("Mémoire", "Memory"); value: Sys.memory }
                    Reading { live: false; label: Lang.t("Disque", "Disk"); value: Sys.disk }
                }

                // -------------------------------------------------- Réseau
                Column {
                    visible: win.page === "reseau"
                    width: parent.width
                    spacing: 4
                    Note { visible: !Net.running; text: Lang.t("NetworkManager ne répond pas : le réseau n'est pas géré.", "NetworkManager is not answering: the network is not managed.") }
                    Heading { visible: Net.running; text: Lang.t("Filaire", "Wired") }
                    Note { visible: Net.running && Net.wired.length === 0; text: Lang.t("Pas de prise filaire.", "No wired socket.") }
                    Repeater {
                        model: Net.wired
                        Line {
                            required property var modelData
                            name: modelData.name
                            marked: modelData.connected
                            state: modelData.connected ? Lang.t("relié", "connected") : modelData.hasLink ? Lang.t("branché", "plugged in") : Lang.t("débranché", "unplugged")
                        }
                    }
                    Heading { visible: Net.running; text: "Wi-Fi" }
                    Note { visible: Net.running && !Net.wifi; text: Lang.t("Pas de carte Wi-Fi.", "No Wi-Fi card.") }
                    Bouton {
                        visible: !!Net.wifi
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: Networking.wifiEnabled ? Lang.t("Wi-Fi allumé", "Wi-Fi on") : Lang.t("Wi-Fi éteint", "Wi-Fi off")
                        on: Networking.wifiEnabled
                        onClicked: Networking.wifiEnabled = !Networking.wifiEnabled
                    }
                    Note { visible: !!Net.wifi && Networking.wifiEnabled && Net.networks.length === 0; text: Lang.t("On cherche des réseaux…", "Looking for networks…") }
                    Repeater {
                        model: Net.wifi && Networking.wifiEnabled ? Net.networks : []
                        Item {
                            id: net
                            required property var modelData
                            width: col.width
                            height: win.asking === modelData ? 58 : 28
                            Line {
                                name: net.modelData.name
                                marked: net.modelData.connected
                                state: (net.modelData.connected ? Lang.t("relié", "connected") : net.modelData.stateChanging ? "…" : net.modelData.known ? Lang.t("connu", "known")
                                        : net.modelData.security === WifiSecurityType.Open ? Lang.t("ouvert", "open") : Lang.t("à clef", "locked"))
                                       + "  " + Math.round(net.modelData.signalStrength * 100)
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
                                    Label { visible: key.text === ""; text: Lang.t("La clef, puis Entrée", "The key, then Enter"); soft: true; font.italic: true; size: 14 }
                                }
                            }
                        }
                    }
                }

                // ----------------------------------------------- Bluetooth
                Column {
                    visible: win.page === "bluetooth"
                    width: parent.width
                    spacing: 4
                    Note { visible: !Net.adapter; text: Lang.t("Pas d'adaptateur Bluetooth, ou bluetoothd ne répond pas.", "No Bluetooth adapter, or bluetoothd is not answering.") }
                    Row {
                        visible: !!Net.adapter
                        anchors.horizontalCenter: parent.horizontalCenter
                        spacing: 2
                        Bouton { text: Net.adapter && Net.adapter.enabled ? Lang.t("Allumé", "On") : Lang.t("Éteint", "Off"); on: !!Net.adapter && Net.adapter.enabled; onClicked: Net.adapter.enabled = !Net.adapter.enabled }
                        Bouton { text: Net.adapter && Net.adapter.discovering ? Lang.t("On cherche…", "Looking…") : Lang.t("Chercher", "Search"); on: !!Net.adapter && Net.adapter.discovering
                                 onClicked: Net.adapter.discovering = !Net.adapter.discovering }
                    }
                    Note { visible: !!Net.adapter && Net.adapter.enabled && Net.gear.length === 0; text: Lang.t("Aucun appareil connu. « Chercher » en trouve.", "No known devices. Search finds some.") }
                    Repeater {
                        model: Net.adapter && Net.adapter.enabled ? Net.gear : []
                        Line {
                            required property var modelData
                            name: modelData.name || modelData.address
                            marked: modelData.connected
                            state: (modelData.state === BluetoothDeviceState.Connecting || modelData.pairing ? "…"
                                    : modelData.connected ? Lang.t("relié", "connected") : modelData.paired ? Lang.t("appairé", "paired") : Lang.t("nouveau", "new"))
                                   + (modelData.batteryAvailable ? "  " + Math.round(modelData.battery * 100) : "")
                            onClicked: modelData.connected ? modelData.disconnect() : modelData.paired ? modelData.connect() : modelData.pair()
                        }
                    }
                }

                // ------------------------------------------------- Énergie
                Column {
                    visible: win.page === "energie"
                    width: parent.width
                    spacing: 4
                    Reading { visible: Net.hasBattery; live: false; label: Net.charging ? Lang.t("Charge", "Charging") : Lang.t("Pile", "Battery"); value: Net.charge }
                    Note { visible: Net.hasBattery && Net.remaining !== ""; text: Net.remaining }
                    Note { visible: !Net.hasBattery; text: Lang.t("Sur secteur : cette machine n'a pas de pile.", "On mains power: this machine has no battery.") }
                    Heading { text: Lang.t("Le régime", "Power mode") }
                    Column {
                        anchors.horizontalCenter: parent.horizontalCenter
                        spacing: 2
                        Repeater {
                            model: [[Lang.t("Économie", "Saver"), PowerProfile.PowerSaver], [Lang.t("Équilibre", "Balanced"), PowerProfile.Balanced], [Lang.t("Vigueur", "Performance"), PowerProfile.Performance]]
                            Bouton {
                                required property var modelData
                                visible: modelData[1] !== PowerProfile.Performance || PowerProfiles.hasPerformanceProfile
                                text: modelData[0]
                                on: PowerProfiles.profile === modelData[1]
                                onClicked: PowerProfiles.profile = modelData[1]
                            }
                        }
                    }
                    Heading { visible: Power.hasCeiling; text: Lang.t("La pile", "The battery") }
                    Row {
                        visible: Power.hasCeiling
                        anchors.horizontalCenter: parent.horizontalCenter
                        spacing: 2
                        Repeater {
                            model: [[Lang.t("Ménagée, 80", "Gentle, 80"), 80], [Lang.t("Pleine, 100", "Full, 100"), 100]]
                            Bouton {
                                required property var modelData
                                text: modelData[0]
                                on: Power.ceiling === modelData[1]
                                onClicked: Power.limit(modelData[1])
                            }
                        }
                    }
                    Note { visible: Power.hasCeiling && !Power.ceilingOurs; text: Lang.t("Le plafond de charge se lit mais ne se règle pas d'ici.", "The charge limit can be read but not set from here.") }
                    Heading { text: Lang.t("Le repos", "Resting") }
                    Line {
                        name: Lang.t("Verrouiller après", "Lock after")
                        state: win.minutes(Prefs.lockAfter)
                        onClicked: Prefs.lockAfter = win.after([1, 2, 5, 10, 15, 30, 0], Prefs.lockAfter)
                    }
                    Line {
                        name: Lang.t("Éteindre l'écran après", "Screen off after")
                        state: win.minutes(Prefs.screenOffAfter)
                        onClicked: Prefs.screenOffAfter = win.after([0, 2, 5, 10, 15, 30], Prefs.screenOffAfter)
                    }
                    Line {
                        visible: Power.canSleep
                        name: Lang.t("Dormir après", "Sleep after")
                        state: win.minutes(Prefs.sleepAfter)
                        onClicked: Prefs.sleepAfter = win.after([0, 10, 15, 30, 60], Prefs.sleepAfter)
                    }
                    Note { text: Lang.t("Un clic change la durée.", "A click changes the time.") }
                    Bouton {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: Lang.t("En éveil", "Stay awake"); on: Session.awake; onClicked: Session.awake = !Session.awake
                    }
                    Heading { text: Lang.t("La machine", "The machine") }
                    Grid {
                        id: machine
                        anchors.horizontalCenter: parent.horizontalCenter
                        columns: 2
                        spacing: 2
                        // restart and power off want a second click
                        property string armed: ""
                        Timer { id: disarm; interval: 4000; onTriggered: machine.armed = "" }
                        function sure(what, run) {
                            if (armed === what) { armed = ""; run() } else { armed = what; disarm.restart() }
                        }
                        Bouton { text: Lang.t("Verrouiller", "Lock"); onClicked: Session.lock() }
                        Bouton { visible: Power.canSleep; text: Lang.t("Mettre en veille", "Sleep"); onClicked: Session.sleep() }
                        Bouton { visible: Power.canHibernate; text: Lang.t("Hiberner", "Hibernate"); onClicked: Session.hibernate() }
                        Bouton { text: machine.armed === "leave" ? Lang.t("Vraiment ?", "Really?") : Lang.t("Quitter", "Log out"); on: machine.armed === "leave"; onClicked: machine.sure("leave", () => Session.leave()) }
                        Bouton { text: machine.armed === "restart" ? Lang.t("Vraiment ?", "Really?") : Lang.t("Redémarrer", "Restart"); on: machine.armed === "restart"; onClicked: machine.sure("restart", () => Session.restart()) }
                        Bouton { text: machine.armed === "off" ? Lang.t("Vraiment ?", "Really?") : Lang.t("Éteindre", "Power off"); on: machine.armed === "off"; onClicked: machine.sure("off", () => Session.powerOff()) }
                    }
                }

                // -------------------------------------------------- Agenda
                Column {
                    visible: win.page === "agenda"
                    width: parent.width
                    spacing: 4
                    Heading { text: Lang.locale().toString(clock.date, "MMMM yyyy") }
                    Grid {
                        id: month
                        anchors.horizontalCenter: parent.horizontalCenter
                        columns: 7
                        readonly property date first: new Date(clock.date.getFullYear(), clock.date.getMonth(), 1)
                        readonly property int lead: (first.getDay() + 6) % 7            // weeks begin on Monday
                        readonly property int days: new Date(clock.date.getFullYear(), clock.date.getMonth() + 1, 0).getDate()
                        Repeater {
                            model: 7
                            Label { required property int index; width: 54; height: 22; horizontalAlignment: Text.AlignHCenter; soft: true; size: 13; font.italic: true
                                    text: Lang.locale().dayName((index + 1) % 7, Locale.ShortFormat) }
                        }
                        Repeater {
                            model: Math.ceil((month.lead + month.days) / 7) * 7
                            Item {
                                required property int index
                                readonly property int day: index - month.lead + 1
                                readonly property bool today: day === clock.date.getDate()
                                width: 54; height: 28
                                Image { visible: parent.today; anchors.centerIn: parent; width: 38; height: 34; source: Theme.art + "medaillon-" + Theme.name + ".png" }
                                Label { anchors.centerIn: parent; visible: parent.day >= 1 && parent.day <= month.days; text: parent.day
                                        size: parent.today ? 14 : 16; font.weight: parent.today ? Font.Bold : Font.Normal
                                        color: parent.today ? Theme.accent : Theme.ink }
                            }
                        }
                    }
                }

                // ---------------------------------------------------- Avis
                Column {
                    visible: win.page === "avis"
                    width: parent.width
                    spacing: 4
                    Bouton { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("Silence", "Do not disturb"); on: Notes.silence; onClicked: Notes.silence = !Notes.silence }
                    Note { visible: Notes.record.length === 0; text: Lang.t("Personne n'a rien dit.", "Nobody has said anything.") }
                    Repeater {
                        model: Notes.record.slice(0, 10)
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
                        text: Lang.t("Tout oublier", "Forget it all")
                        soft: true; font.italic: true
                        MouseArea { anchors.fill: parent; onClicked: Notes.forget() }
                    }
                }
                Item { width: 1; height: 6 }
            }
        }
    }
}
