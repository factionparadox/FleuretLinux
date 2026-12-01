// SPDX-License-Identifier: GPL-3.0-or-later
// The machine's power, beyond what UPower reads (that is in Net): what
// elogind will do for this session (sleep, hibernate, restart, power
// off), the lock that goes on before a sleep however it was asked for
// (the menu, the lid, a timer), and the ceiling on the battery's
// charge, where the hardware has one.
//
// The ceiling is /sys/class/power_supply/*/charge_control_end_threshold.
// A udev rule (60-fleuret-charge.rules) lets the wheel group write it;
// without that the page shows the ceiling but cannot move it.
pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    id: root
    property bool canSleep: true
    property bool canHibernate: false
    property string cell: ""            // the battery with a ceiling, if any
    property int ceiling: 100
    property bool ceilingOurs: false    // may we write it
    readonly property bool hasCeiling: cell !== ""

    function act(what) { Quickshell.execDetached(["loginctl", what]) }
    function sleep() { Session.lock(); later.what = "suspend"; later.restart() }
    function hibernate() { Session.lock(); later.what = "hibernate"; later.restart() }
    function restart() { act("reboot") }
    function off() { act("poweroff") }
    // the lock has a moment to be drawn before the screen goes dark
    Timer { id: later; property string what; interval: 900; onTriggered: root.act(what) }

    function limit(to) {
        Prefs.chargeLimit = to;
        if (!hasCeiling || !ceilingOurs)
            return;
        ceiling = to;
        Quickshell.execDetached(["sh", "-c", "echo \"$1\" > \"/sys/class/power_supply/$2/charge_control_end_threshold\"", "sh", String(to), cell]);
    }

    // what elogind allows, and the battery's ceiling: asked once
    Process {
        running: true
        command: ["sh", "-c", "can() { busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager \"Can$1\" 2>/dev/null | cut -d'\"' -f2; }; "
            + "echo \"sleep $(can Suspend)\"; echo \"hibernate $(can Hibernate)\"; "
            + "for f in /sys/class/power_supply/*/charge_control_end_threshold; do [ -r \"$f\" ] || continue; d=${f%/*}; "
            + "echo \"cell ${d##*/} $(cat \"$f\") $([ -w \"$f\" ] && echo yes || echo no)\"; break; done"]
        stdout: StdioCollector {
            onStreamFinished: {
                for (const line of text.trim().split("\n")) {
                    const f = line.split(" ");
                    if (f[0] === "sleep") root.canSleep = f[1] === "yes";
                    else if (f[0] === "hibernate") root.canHibernate = f[1] === "yes";
                    else if (f[0] === "cell") {
                        root.cell = f[1]; root.ceiling = Number(f[2]); root.ceilingOurs = f[3] === "yes";
                        // some machines forget the ceiling when they lose power: set it again
                        if (root.ceilingOurs && Prefs.chargeLimit !== root.ceiling) root.limit(Prefs.chargeLimit);
                    }
                }
            }
        }
    }
    // elogind says when the machine is about to sleep (a closed lid, the
    // menu, another program): lock first
    Process {
        running: true
        command: ["gdbus", "monitor", "--system", "--dest", "org.freedesktop.login1", "--object-path", "/org/freedesktop/login1"]
        stdout: SplitParser {
            onRead: line => { if (line.includes("PrepareForSleep (true")) Session.lock() }
        }
    }
}
