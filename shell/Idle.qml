// SPDX-License-Identifier: GPL-3.0-or-later
// Left alone for five minutes, the screen locks itself. "En éveil" in
// the cabinet (Session.awake) holds that off.
import Quickshell
import Quickshell.Wayland
import QtQuick

Scope {
    IdleMonitor {
        timeout: 300
        enabled: !Session.awake && !Session.locked
        onIsIdleChanged: if (isIdle) Session.lock()
    }
}
