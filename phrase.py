# SPDX-License-Identifier: GPL-3.0-only
"""An original four-bar phrase with the same melody in two arrangements."""

import math

RATE = 24000
BEAT = RATE // 2
# 4/4 in D. Pairs of eighths, a rest, then a sustained tonic.
MELODY = (
    (66, 69), (74, 73), (71, 69), (66, None),
    (67, 71), (76, 74), (73, 71), (69, None),
    (71, 74), (78, 76), (74, 71), (73, 69),
    (66, 69), (64, 61), (62, None), (None, None),
)
TRIADS = [
    (50, 54, 57, 62), (47, 54, 59, 62),
    (43, 50, 59, 62), (45, 52, 57, 61),
    (47, 54, 59, 62), (45, 52, 57, 61),
    (45, 52, 55, 61), (38, 50, 54, 57),
]
WALK = (38, 42, 47, 45, 43, 44, 45, 46, 47, 42, 40, 43, 45, 37, 38, 45)
VOICES = [(54, 59, 61), (50, 57, 61), (54, 57, 59), (55, 59, 61),
          (54, 57, 61), (52, 55, 62), (49, 55, 59), (54, 59, 64)]


def play(buffer, pitch, start, duration, level, voice="keys"):
    """One pluck or struck tone. Durations and starts are measured in beats."""
    first = round(start*BEAT)
    size = min(len(buffer)-first, round(duration*BEAT))
    freq = 440*2**((pitch-69)/12)
    decay, attack, bright = {
        "keys": (2.7, 0.003, 0.32),
        "lead": (1.8, 0.005, 0.20),
        "bass": (4.4, 0.008, 0.57),
    }[voice]
    for i in range(size):
        t = i/RATE
        ramp = min(1, (size-1-i)/800)
        gain = level*ramp*(1-math.exp(-t/attack))*math.exp(-decay*t)
        x = math.tau*freq*t
        core = math.sin(x) + 0.09*math.sin(1.0009*x)
        over = math.sin(2.0004*x) + 0.50*math.sin(3.001*x) + 0.25*math.sin(4.003*x)
        buffer[first+i] += gain*(core + bright*math.exp(-2.6*t)*over)


def melody(swing):
    """Yield (MIDI pitch, start, duration, amplitude) for the melody."""
    off = 2/3 if swing else 1/2
    for i, (a, b) in enumerate(MELODY):
        if a is not None:
            length = 2 if i == 14 else 0.92*off
            yield a, i, length, 4700
        if b is not None:
            yield b, i+off, 0.9*(1-off), 5300 if swing else 3900


def phrase(swing):
    buffer = [0.]*(16*BEAT)
    for pitch, start, length, level in melody(swing):
        play(buffer, pitch, start, length, level, "lead")
    if swing:
        for i, bass in enumerate(WALK):
            play(buffer, bass, i, 0.92, 4200, "bass")
        for i, chord in enumerate(VOICES):
            start = 2*i + (2/3 if i % 2 == 0 else 0)
            for p in chord:
                play(buffer, p, start, 0.62, 1550)
    else:
        for i, (root, third, fifth, top) in enumerate(TRIADS):
            play(buffer, root, 2*i, 1.94, 3600, "bass")
            for j, p in enumerate((third, top, fifth, top)):
                play(buffer, p, 2*i+j/2, 0.84, 2250)
    return [round(v) for v in buffer]
