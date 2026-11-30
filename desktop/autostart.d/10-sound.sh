#!/bin/sh
# Sound: PipeWire, its session manager and the PulseAudio bridge.
command -v pipewire >/dev/null || exit 0
pipewire &
sleep 0.4
command -v wireplumber >/dev/null && wireplumber &
command -v pipewire-pulse >/dev/null && pipewire-pulse &
wait
