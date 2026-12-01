// SPDX-License-Identifier: GPL-3.0-or-later
// The lock. It holds what has been typed and asks PAM (the service
// fleuret-lock) whether it is right; LockSurface draws it on each
// monitor. Nothing but the right password lifts it.
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Pam
import QtQuick

Scope {
    id: root
    property string typed: ""
    property string note: ""
    readonly property bool busy: pam.active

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
                Session.locked = false;
            } else {
                root.note = "Ce n'est pas cela.";
            }
        }
        onError: {
            root.typed = "";
            root.note = "On ne peut vérifier le mot de passe.";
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
