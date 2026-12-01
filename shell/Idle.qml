// SPDX-License-Identifier: GPL-3.0-or-later
// Left alone, the screen locks itself, and later the machine may sleep:
// after as many minutes as the cabinet's Énergie page says (Prefs), or
// never. "En éveil" (Session.awake) holds both off.
import Quickshell
import Quickshell.Wayland
import QtQuick

Scope {
    IdleMonitor {
        timeout: Math.max(1, Prefs.lockAfter) * 60
        enabled: Prefs.lockAfter > 0 && !Session.awake && !Session.locked
        onIsIdleChanged: if (isIdle) Session.lock()
    }
    IdleMonitor {
        timeout: Math.max(1, Prefs.sleepAfter) * 60
        enabled: Prefs.sleepAfter > 0 && !Session.awake && Power.canSleep
        onIsIdleChanged: if (isIdle) Power.sleep()
    }
}
