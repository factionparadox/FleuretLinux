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

    NotificationServer {
        id: server
        bodySupported: true
        actionsSupported: true
        onNotification: n => {
            root.record = [{ app: n.appName, summary: n.summary, body: n.body, at: new Date() }].concat(root.record).slice(0, 30);
            n.tracked = true;
        }
    }
}
