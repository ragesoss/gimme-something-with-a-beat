# SPDX-License-Identifier: GPL-3.0-only
"""Make the four listening exercises from the two sibling engines. No recordings.

The site uses the committed result. Only rebuilding it needs the siblings and
their Python dependencies. Run with -B, and --check to compare without writing.
"""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import random
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "pocket_scores.js"
sys.path[:0] = [str(ROOT), str(ROOT.parent / "dobro-transcription/pipeline/src"),
                str(ROOT.parent / "ambient-synth")]
from ud import bandpocket, bandvoice
from transcribe.bends import pitch_moves
from ambient import bossa, mathrock
from ambient.compose import preset
from ambient.perform import perform
from rhythm import change_pair


def note(voice, at, midi, seconds, gain, ms=0, **kwargs):
    """'at' is a position in eighths. Keep performed offsets and lengths separately."""
    return dict(voice=voice, at=at, midi=midi, seconds=round(seconds, 5),
                gain=round(gain, 5), ms=round(ms, 3), **kwargs)


def strokes(waltz, ways, bpm):
    """UD counts four booms across our two duple bars. A waltz counts all six beats."""
    pocket = bandpocket.make("pushed", seed=41)
    step = 30/bpm
    per_beat, beats = (2, 3) if waltz else (4, 4)
    spb = step * per_beat
    guitar, band = [], []
    for i, way in enumerate(ways):
        root = ([7, 7, 7, 2, 2, 2] if waltz else [7, 7, 0, 2])[i]
        pitch = 7 if not waltz and i == 1 else 0
        play = SimpleNamespace(chord=(root, "maj"), tone=pitch, muted=True)
        name = ["boom-chuck", "boom chuck-a", "boom-a chuck-a"][way]
        comp = bandvoice.BAND_COMP
        comp = replace(comp, boomchuck=replace(comp.boomchuck, pattern=name, swing=1.35))
        beat, when = i % beats + 1, i*spb

        def place(part, group, tick, voice, target, role):
            cls = bandpocket.note_class(group[0][0], when, spb)
            placed, _ = pocket.place(group, part, i, when, spb, cls)
            for t, dur, _, m, v in placed:
                target.append(note(voice, tick, m, dur, v/100, (t-tick*step)*1000, role=role))

        groups = bandvoice.shape_strokes(play, when, spb, beat, comp=comp, key=7,
                                         beats_per_bar=beats)
        for group in groups:
            tick = round(group[0][0]/step)
            role = "up" if tick % 2 else "boom" if len(group) == 1 else "chuck"
            place("comp", group, tick, "guitar", guitar, role)
        if not waltz or beat == 1:
            group = bandvoice.play_notes("bass", play, when, spb, beat, comp=comp)
            place("bass", group, i*per_beat, "bass", band, "bass")
        if not waltz or beat != 1:
            tick = i*per_beat + (0 if waltz else 2)
            group = bandvoice.play_notes("chop", play, tick*step, spb, beat, comp=comp)
            place("chop", group, tick, "chop", band, "chop")
    return guitar, band


def bluegrass():
    bpm = 144
    a, band = strokes(False, [0, 1, 1, 2], bpm)
    b, check = strokes(False, [0, 1, 2, 1], bpm)
    assert band == check
    return dict(n=16, bpm=bpm, a=a, b=b, band=band)


def dobro():
    bpm = 108
    guitar, band = strokes(True, [0]*6, bpm)
    # One new phrase, played on a single string. The two right hands have
    # the same left-hand destinations and differ only in where they pick.
    pitches = [67, None, 69, 71, 72, 71, 69, 66, 67, 69, None, 66]
    arrivals = [i for i, m in enumerate(pitches) if m is not None]
    step = 30/bpm

    def hand(word):
        score = [(i, nxt-i, pitches[i], 0.95 if i % 6 == 0 else 0.68,
                  "pick" if word[i] == "x" else "slide")
                 for i, nxt in zip(arrivals, arrivals[1:] + [12])]
        moves = bandvoice.break_moves("dobro", score, 0, step)
        out = []
        for i, m, path in zip(arrivals, moves, pitch_moves(moves)):
            if path and path["after"] is not None:
                prev = out[-1]
                start = prev["at"] * step
                prev["seconds"] = round(m["end"] - start, 5)
                prev["path"].extend([round(m["t"] - start + t, 5), round(key, 5)]
                                    for t, key in path["path"])
            else:
                out.append(note("dobro", i, m["midi"], m["end"]-m["t"], m["vel"]/100, path=[]))
        assert [v["at"] for v in out] == [i for i, ch in enumerate(word) if ch == "x"]
        return out

    a, b = map(hand, change_pair(12))
    return dict(n=12, bpm=bpm, a=a, b=b, band=guitar+band, arrivals=arrivals)


def bossa_nova():
    # Use a preset for instrument settings only. Supply a fresh chart, omit
    # its placeholder melody and retain exactly the same backing in both takes.
    state = preset("Cognitive Surrender")
    state["beat"].update(bass="Bossa nova", drums="Bossa nova", chords="Bossa nova")
    state["shape"]["swing"] = 0
    tune = dict(key="C", tempo=132, notes=[[i, 1, 62] for i in range(8)], chords="Dm7 | G7")
    plan = perform(state, seed=17, parts=["bass", "drums"], tune=tune, recordings=False)
    beat = 60/tune["tempo"]
    band = []
    for row in plan["notes"]:
        voice = "bass" if row["part"] == "bass" else {"Cross-stick": "rim", "Acoustic snare": "brush"}[row["voice"]]
        band.append(note(voice, row["beat"]*2, row.get("midi"), beat*row["beats"], 4*row["gain"]))

    def guitar(name):
        hand = SimpleNamespace(shaped_for=None, shape=None)
        out = []
        for i, c in enumerate(bossa.BATIDA[name]):
            if c != "x":
                continue
            # Anticipate the next harmony on the last eighth of each bar.
            chord = (2, 5, 9, 0) if (i+1) % 16 < 8 else (7, 11, 2, 5)
            keys = bossa.held(hand, chord)[1:]
            rng = random.Random(17+i)
            offset = rng.uniform(-11, -3)
            length = (0.75 if i % 8 == 7 else 0.55)*beat
            for j, m in enumerate(keys):
                out.append(note("nylon", i, m, length, (0.63 if i%2 else 0.55), offset+j*1.3))
        return out

    return dict(n=16, bpm=132, a=guitar("begin"), b=guitar("again"), band=band)


def seven():
    bpm = 128
    # Use the first seven eighths of the 'a' drum part, with a fixed bass.
    keys = mathrock.shape((4, 7, 11, 2), frozenset((0, 2, 4, 5, 7, 9, 11)), 0)
    kit = mathrock.BEATS[3.5]["a"]
    band = []
    dice = random.Random(73)
    clock = SimpleNamespace(luck=lambda *args: dice)
    for voice, row in kit.items():
        for i, c in enumerate(row[:14]):
            if c != ".":
                v = int(c)/10
                band.append(note(voice, i/2, None, 0.17, v, mathrock.lies(clock, voice, v)*1000))
    for i, m in zip((0, 3, 4), (40, 47, 38)):
        band.append(note("electric", i, m, (0.20 if i == 3 else 0.42), 0.86, 3))

    def guitar(figure):
        return [note("clean", i, keys[int(c)], 0.36, 0.87 if i in (0, 4) else 0.64)
                for i, c in enumerate(figure) if c != "."]

    a, b = map(guitar, mathrock.FIGURES[7][:2])
    return dict(n=7, bpm=bpm, a=a, b=b, band=band)


def generate():
    data = dict(bluegrass=bluegrass(), dobro=dobro(), bossa=bossa_nova(), seven=seven())
    return ("// SPDX-License-Identifier: GPL-3.0-only\n"
            "// Event data generated by research/pocket_scores.py. See Study 0h for sources.\n"
            "const POCKET_SCORES = " + json.dumps(data, separators=(",", ":")).replace("},{", "},\n{")
            + ";\nif (typeof module !== 'undefined') module.exports = POCKET_SCORES;\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = generate()
    if args.check:
        if SCORES.read_text() != result:
            raise SystemExit("The sibling engines now give different events.")
        print("All four event sets match.")
    else:
        SCORES.write_text(result)
