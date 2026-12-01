// SPDX-License-Identifier: GPL-3.0-or-later
// The sound: the default output and input, and how loud they are.
pragma Singleton
import Quickshell
import Quickshell.Services.Pipewire
import QtQuick

Singleton {
    id: root
    readonly property var sink: Pipewire.defaultAudioSink
    readonly property var source: Pipewire.defaultAudioSource
    readonly property bool ready: !!(sink && sink.audio)
    readonly property real volume: ready ? sink.audio.volume : 0
    readonly property bool muted: ready ? sink.audio.muted : false
    readonly property bool mic: !!(source && source.audio)

    function set(v) { if (ready) { sink.audio.muted = false; sink.audio.volume = Math.max(0, Math.min(1, v)) } }
    function step(d) { set(volume + d) }
    function mute() { if (ready) sink.audio.muted = !sink.audio.muted }
    function setMic(v) { if (mic) source.audio.volume = Math.max(0, Math.min(1, v)) }

    PwObjectTracker { objects: [root.sink, root.source].filter(o => !!o) }
}
