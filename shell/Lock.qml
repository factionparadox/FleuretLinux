// SPDX-License-Identifier: GPL-3.0-or-later
// The lock. It holds what has been typed and asks PAM (the service
// fleuret-lock) whether it is right; LockSurface draws it on each
// monitor. Nothing but the right password lifts it, or a finger on the
// reader: when fprintd has one enrolled for you, a second PAM service
// (fleuret-lock-finger) listens for it all the while the screen is
// locked.
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Services.Pam
import QtQuick

Scope {
    id: root
    property string typed: ""
    property string note: ""
    property bool finger: false          // a finger is enrolled, and a reader there
    readonly property string prompt: finger ? Lang.t("Votre mot de passe, ou votre doigt", "Your password, or your finger") : ""
    readonly property bool busy: pam.active

    function listen() {
        if (finger && Session.locked && !fingerPam.active)
            fingerPam.start();
    }
    Connections {
        target: Session
        function onLockedChanged() {
            if (Session.locked)
                enrolled.running = true;
            else if (fingerPam.active)
                fingerPam.abort();
        }
    }
    // has fprintd a finger for this user? asked each time the screen locks,
    // so one enrolled since is used at once
    Process {
        id: enrolled
        command: ["sh", "-c", "command -v fprintd-list >/dev/null && fprintd-list \"$USER\" 2>/dev/null | grep -q ' - #'"]
        onExited: code => { root.finger = code === 0; root.listen() }
    }
    PamContext {
        id: fingerPam
        config: "fleuret-lock-finger"
        onPamMessage: {
            if (responseRequired)
                respond("");
        }
        onCompleted: result => {
            if (result === PamResult.Success) {
                root.typed = "";
                root.note = "";
                Session.locked = false;
            } else if (Session.locked) {
                root.note = Lang.t("Ce doigt n'est pas connu.", "That finger is not known.");
                again.restart();
            }
        }
        onError: { if (Session.locked) again.restart() }
    }
    Timer { id: again; interval: 1500; onTriggered: root.listen() }

    function submit() {
        if (!pam.active)
            pam.start();
    }

    PamContext {
        id: pam
        config: "fleuret-lock"
        onPamMessage: {
            if (responseRequired)
                respond(root.typed);
        }
        onCompleted: result => {
            root.typed = "";
            if (result === PamResult.Success) {
                root.note = "";
                if (fingerPam.active)
                    fingerPam.abort();
                Session.locked = false;
            } else {
                root.note = Lang.t("Ce n'est pas cela.", "That is not it.");
            }
        }
        onError: {
            root.typed = "";
            root.note = Lang.t("On ne peut vérifier le mot de passe.", "The password cannot be checked.");
        }
    }
    WlSessionLock {
        locked: Session.locked
        WlSessionLockSurface {
            color: Theme.groundDeep
            LockSurface {
                anchors.fill: parent
                lock: root
            }
        }
    }
}
