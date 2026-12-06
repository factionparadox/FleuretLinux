// SPDX-License-Identifier: GPL-3.0-or-later
// What applications have had to say: the notification server, a record
// of what came (the newest first), and "silence", which keeps new ones
// off the screen but still on the record.
pragma Singleton
import Quickshell
import Quickshell.Services.Notifications
import QtQuick

Singleton {
    id: root
    property bool silence: false
    property var record: []
    readonly property alias server: server

    function forget() { record = [] }
    function keep(app, summary, body) {     // the shell's own word, for the record
        record = [{ app: app, summary: summary, body: body, at: new Date() }].concat(record).slice(0, 30);
    }

    NotificationServer {
        id: server
        bodySupported: true
        actionsSupported: true
        onNotification: n => {
            root.keep(n.appName, n.summary, n.body);
            n.tracked = true;
            if (!root.silence && !Session.locked && n.urgency !== NotificationUrgency.Low)
                Chime.play(n.urgency === NotificationUrgency.Critical ? "dialog-warning" : "message-new-instant");
        }
    }
}
