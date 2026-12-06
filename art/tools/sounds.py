#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fleuret's sounds: a harpsichord, plucked.

Each sound is a few notes of a plucked string (Karplus-Strong: a burst of
noise through a short delay line that loses a little brightness on each
pass, which is very nearly what a quill does to a harpsichord string),
two strings a hair apart in tune as a harpsichord's choirs are, with the
body's resonance added. Written as Ogg Vorbis into art/sounds/fleuret,
a freedesktop sound theme.

    python3 art/tools/sounds.py      (needs numpy and ffmpeg)
"""
import os
import subprocess
import tempfile
import wave

import numpy as np

RATE = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sounds", "fleuret")
rng = np.random.default_rng(1715)

NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def freq(name):
    """'A4' -> 440"""
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[pitch] + 12 * (octave - 4) - 9) / 12)


def string(f, dur, bright=0.996):
    n = int(RATE * dur)
    period = max(2, int(round(RATE / f)))
    buf = rng.uniform(-1, 1, period)
    # the quill plucks near the end of the string: a brighter, thinner burst
    buf = buf - np.roll(buf, period // 7)
    out = np.empty(n)
    for i in range(n):
        j = i % period
        out[i] = buf[j]
        buf[j] = bright * 0.5 * (buf[j] + buf[(j + 1) % period])
    return out


def pluck(name, dur=1.2, gain=1.0):
    f = freq(name)
    s = string(f, dur) + 0.7 * string(f * 1.0016, dur) + 0.25 * string(f * 2.002, dur, 0.993)
    # a little of the case: a short decaying resonance at the body's note
    t = np.arange(len(s)) / RATE
    body = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.08
    s = s + body * np.abs(s).max()
    # a gentle release so nothing clicks
    env = np.ones_like(s)
    tail = int(RATE * 0.08)
    env[-tail:] = np.linspace(1, 0, tail)
    return s * env * gain


def phrase(notes, length):
    """notes: (start in seconds, note, duration, gain)"""
    out = np.zeros(int(RATE * length))
    for start, name, dur, gain in notes:
        p = pluck(name, dur, gain)
        a = int(RATE * start)
        b = min(len(out), a + len(p))
        out[a:b] += p[:b - a]
    # a small room
    d = int(RATE * 0.031)
    room = np.zeros_like(out)
    room[d:] = out[:-d] * 0.22
    d2 = int(RATE * 0.053)
    room[d2:] += out[:-d2] * 0.12
    out = out + room
    out = out / max(1e-9, np.abs(out).max()) * 0.6
    return out


SOUNDS = {
    # a message: two notes rising, a fifth
    "message-new-instant": ([(0, "G5", 0.9, 1), (0.11, "D6", 1.0, 0.9)], 1.1),
    "message": ([(0, "G5", 0.9, 1), (0.11, "D6", 1.0, 0.9)], 1.1),
    # something is wrong: two falling, a third, lower down
    "dialog-warning": ([(0, "E5", 1.0, 1), (0.14, "C5", 1.1, 1)], 1.3),
    "dialog-error": ([(0, "E5", 1.0, 1), (0.12, "C5", 1.0, 1), (0.24, "A4", 1.2, 1)], 1.5),
    "dialog-information": ([(0, "A5", 1.0, 1)], 1.0),
    "bell": ([(0, "A5", 1.0, 1)], 1.0),
    # the volume keys: one short high note, quiet
    "audio-volume-change": ([(0, "E6", 0.35, 0.6)], 0.4),
    # coming in: a rolled chord of D, then the octave
    "desktop-login": ([(0, "D4", 1.6, 0.8), (0.07, "F#4", 1.5, 0.8), (0.14, "A4", 1.5, 0.8),
                       (0.21, "D5", 1.4, 0.9), (0.42, "F#5", 1.2, 0.8), (0.55, "A5", 1.3, 0.9),
                       (0.70, "D6", 1.6, 1.0)], 2.4),
    # going: the same, falling away
    "desktop-logout": ([(0, "D6", 1.2, 0.9), (0.12, "A5", 1.2, 0.8), (0.24, "F#5", 1.2, 0.8),
                        (0.36, "D5", 1.6, 0.9)], 2.0),
    "service-login": ([(0, "D5", 1.0, 0.9), (0.1, "A5", 1.2, 0.9)], 1.3),
    # a picture of the screen: two quick high notes, like a shutter
    "screen-capture": ([(0, "A6", 0.3, 0.8), (0.07, "A6", 0.4, 0.6)], 0.5),
    "camera-shutter": ([(0, "A6", 0.3, 0.8), (0.07, "A6", 0.4, 0.6)], 0.5),
    "complete": ([(0, "C6", 0.8, 0.9), (0.1, "G6", 1.0, 0.9)], 1.1),
    # the charger: rising when it comes, falling when it goes
    "power-plug": ([(0, "C5", 0.8, 0.9), (0.12, "G5", 1.0, 0.9)], 1.1),
    "power-unplug": ([(0, "G5", 0.8, 0.9), (0.12, "C5", 1.0, 0.9)], 1.1),
    "device-added": ([(0, "E5", 0.7, 0.8), (0.1, "B5", 0.9, 0.8)], 1.0),
    "device-removed": ([(0, "B5", 0.7, 0.8), (0.1, "E5", 0.9, 0.8)], 1.0),
    "trash-empty": ([(0, "C6", 0.6, 0.7), (0.06, "A5", 0.6, 0.7), (0.12, "F5", 0.6, 0.7),
                     (0.18, "D5", 0.6, 0.7), (0.24, "A4", 1.0, 0.8)], 1.3),
    "battery-low": ([(0, "C5", 0.8, 1), (0.25, "C5", 0.8, 1)], 1.1),
    "suspend-error": ([(0, "E5", 1.0, 1), (0.14, "C5", 1.1, 1)], 1.3),
}


def write(name, samples):
    stereo = np.stack([samples, np.roll(samples, int(RATE * 0.0007))], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        with wave.open(tmp.name, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-c:a", "libvorbis",
                        "-q:a", "4", os.path.join(OUT, "stereo", name + ".oga")], check=True)


def main():
    os.makedirs(os.path.join(OUT, "stereo"), exist_ok=True)
    for name, (notes, length) in SOUNDS.items():
        write(name, phrase(notes, length))
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("[Sound Theme]\nName=Fleuret\nComment=A harpsichord, plucked\n"
                "Inherits=freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
    print("wrote %d sounds" % len(SOUNDS))


if __name__ == "__main__":
    main()
