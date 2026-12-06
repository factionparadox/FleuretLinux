// SPDX-License-Identifier: GPL-3.0-or-later
// Fleuret's login screen: the lock screen's plate, asking greetd instead
// of the lock's PAM service. fleuret-greeter runs it, as the user
// 'greeter', in a Mango that binds no keys.
//
// The name shown is the last one that logged in here (or the only
// person on the machine); Tab or the arrow keys go to the next. Enter
// gives greetd the password, and on success it starts fleuret-session.
// The dress and the language are the ones Salut set at installation,
// in /var/lib/greeter/.config/fleuret.
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Services.Greetd
import QtQuick

ShellRoot {
    id: root

    // what LockSurface reads
    property string typed: ""
    property string note: ""
    property bool busy: false
    readonly property string prompt: people.length === 0 ? ""
        : people.length > 1 ? Lang.t(user + " — votre mot de passe   ‹ ›", user + " — your password   ‹ ›")
        : Lang.t(user + " — votre mot de passe", user + " — your password")

    property var people: []
    property string user: ""
    property bool answered: false
    readonly property string lastFile: Quickshell.env("HOME") + "/.cache/fleuret-last-user"

    function submit() {
        if (busy || user === "")
            return;
        busy = true;
        answered = false;
        note = "";
        Greetd.createSession(user);
    }
    function otherUser(step) {
        if (busy || people.length < 2)
            return;
        user = people[(people.indexOf(user) + step + people.length) % people.length];
        typed = "";
        note = "";
    }

    // who can log in: people (uid 1000 and up) with a shell
    FileView {
        path: "/etc/passwd"
        blockLoading: true
        onLoaded: {
            const list = [];
            for (const line of text().split("\n")) {
                const f = line.split(":");
                if (f.length < 7) continue;
                const uid = parseInt(f[2]);
                if (uid >= 1000 && uid < 60000 && !/nologin|false$/.test(f[6]))
                    list.push(f[0]);
            }
            root.people = list;
            if (root.user === "" && list.length > 0)
                root.user = list[0];
        }
    }
    FileView {
        path: root.lastFile
        printErrors: false
        onLoaded: {
            const u = text().trim();
            if (root.people.indexOf(u) >= 0)
                root.user = u;
        }
    }
    FileView {
        id: lastWriter
        path: root.lastFile
        printErrors: false
    }

    Connections {
        target: Greetd
        function onAuthMessage(message, error, responseRequired, echoResponse) {
            if (responseRequired && !root.answered) {
                root.answered = true;
                Greetd.respond(root.typed);
            } else if (responseRequired) {
                // asked again (a second factor, a new password): this screen
                // has nothing more to give
                Greetd.cancelSession();
                root.busy = false;
                root.typed = "";
                root.note = message;
            } else if (message !== "") {
                root.note = message;
            }
        }
        function onAuthFailure(message) {
            root.busy = false;
            root.typed = "";
            root.note = Lang.t("Ce n'est pas cela.", "That is not it.");
        }
        function onReadyToLaunch() {
            lastWriter.setText(root.user + "\n");
            Greetd.launch(["fleuret-session"], ["XDG_SESSION_TYPE=wayland"], true);
        }
        function onError(error) {
            root.busy = false;
            root.typed = "";
            root.note = Lang.t("On ne peut ouvrir la session : ", "The session cannot be opened: ") + error;
        }
    }

    Variants {
        model: Quickshell.screens
        PanelWindow {
            required property var modelData
            screen: modelData
            anchors { top: true; bottom: true; left: true; right: true }
            exclusionMode: ExclusionMode.Ignore
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
            WlrLayershell.namespace: "fleuret-greeter"
            color: Theme.groundDeep
            LockSurface {
                anchors.fill: parent
                lock: root
            }
        }
    }
}
