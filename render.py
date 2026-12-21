# SPDX-License-Identifier: GPL-3.0-only
"""Make the listening examples and figures. No inputs, network or playback."""

import math
import struct
import wave
from pathlib import Path

from examples import PAIRS, coherent_mean, modes, offsets, partials
from phrase import RATE, phrase
from fresh import CENTRES, LAG, listen_parts, worst_kick
from bridge import comparison
from room import listening_lines, SECONDS as ROOM_SECONDS

ROOT = Path(__file__).resolve().parent


def mix(seconds, lines):
    """Sum (Hz, signed amplitude, phase in radians), with short listening fades."""
    n = round(seconds*RATE)
    samples = []
    for i in range(n):
        gain = 0.5 - 0.5*math.cos(math.pi*min(1, i/192, (n-1-i)/192))
        value = sum(a*math.cos(math.tau*f*i/RATE + p) for f, a, p in lines)
        samples.append(round(10_000*gain*value))
    return samples


def notes(seconds, *freqs):
    return mix(seconds, [(f, 1/len(freqs), 0) for f in freqs])


def sequence(*parts):
    return sum((part + [0]*(RATE//5) for part in parts), [])[:-RATE//5]


def residual(n):
    """Real part of a 440 Hz tone minus its best complex 440.25 Hz fit."""
    weight = coherent_mean(0.25, n, RATE)
    phase = -math.pi*0.25*(n-1)/RATE
    return mix(n/RATE, [(440, 1, 0), (440.25, -weight, phase)])


def pulse():
    """One half-second stroke. Alternating its sign makes two steady tones."""
    return [round(10_000*math.sin(math.tau*i/RATE)*math.cos(math.tau*440*i/RATE))
            for i in range(RATE//2)]


QUESTION = (0, RATE//3, RATE, 4*RATE//3)


def question():
    """The drummer's four notes, with two readings and no audible click."""
    samples = [0]*(2*RATE)
    for start, midi in zip(QUESTION, (62, 66, 69, 64)):
        strike = notes(0.25, 440*2**((midi-69)/12))
        samples[start:start+len(strike)] = strike
    return samples


def with_grid(samples, beat):
    """A quiet pitched count on each beat, as a reference for the listener."""
    buf = samples.copy()
    tick = [round(3000*math.sin(math.tau*1320*i/RATE)*math.exp(-60*i/RATE))
            for i in range(RATE//14)]
    for pos in range(0, len(buf), beat):
        for i, x in enumerate(tick[:len(buf)-pos]):
            buf[pos+i] += x
    return buf


def clips():
    stroke = pulse()
    yield "jam-question", question()
    yield "jam-90", with_grid(question(), 2*RATE//3)
    yield "jam-120", with_grid(question(), RATE//2)
    yield "jam-straight", phrase(False)
    yield "jam-swing", phrase(True)
    yield "00-a", (stroke + [-x for x in stroke])*4
    yield "00-b", stroke*8
    upper = [f for h in (3, 5, 7) for f in partials(h)]
    yield "01-upper", notes(2, *upper)
    yield "01-first", sequence(*(notes(3, *partials(1, s)) for s in (1, -1)))
    yield "01-second", sequence(*(notes(2, *partials(2, s)) for s in (1, -1)))
    low = [modes(*pair)[2] for pair in PAIRS]
    yield "02-return", sequence(*(mix(2, [(439, w, 0), (441, 1-w, 0)]) for w in low))
    yield "02-three-strings", sequence(*(mix(5, line) for line in comparison()))
    yield "02-room", sequence(*(mix(ROOM_SECONDS, line) for line in listening_lines()))
    yield "03-residual", sequence(residual(2*RATE), residual(RATE//5)*10)
    parts = list(listen_parts())
    for part in parts:
        for i in range(192):
            gain = 0.5-0.5*math.cos(math.pi*i/192)
            part[i] = round(part[i]*gain)
            part[-1-i] = round(part[-1-i]*gain)
    yield "03-fresh", sequence(*parts)
    a, b, c = (440*2**(i/1200) for i in (1, 0, -1))
    yield "04-path", sequence(notes(4, a, b), notes(4, b, c), notes(4, a, c))
    yield "05-target", sequence(notes(1, 879), notes(1, 881))
    yield "05-duets", sequence(notes(1, 879, 881), notes(1, 879, 881))
    yield "06-probes", sequence(notes(1, 111), notes(1, 879), notes(1, 879, 881))


def figure():
    """Draw each straight line as a function of squared partial order."""
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="408" viewBox="0 0 1000 408">'
    yield '<title>Two possible tunings. Every dot in orders 3, 5 and 7 agrees.</title>'
    yield '<rect width="1000" height="408" rx="12" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans, sans-serif" fill="#202c34">'
    for sign, origin, label in [(1, 58, "Tuning A"), (-1, 553, "Tuning B")]:
        def x(h):
            return origin+(h*h-1)*8

        def y(d):
            return 198-7*float(d)

        yield f'<text x="{origin}" y="40" font-size="24" font-weight="bold">{label}</text>'
        for h in (1, 3, 5, 7):
            yield f'<path d="M{x(h)} 71 V319" stroke="#c9c5bc" stroke-dasharray="4 4"/>'
            yield f'<text x="{x(h)}" y="344" font-size="17" text-anchor="middle">{h}</text>'
        yield f'<path d="M{origin} 198 h384" stroke="#c9c5bc"/>'
        for j, colour in enumerate(("#00756e", "#bc4e29", "#524e92")):
            lo, hi = (y(sign*offsets(h)[j]) for h in (1, 7))
            yield f'<path d="M{origin} {lo} L{x(7)} {hi}" stroke="{colour}" stroke-width="3.5"/>'
            for h in (1, 3, 5, 7):
                d = sign*offsets(h)[j]
                fill = "#faf6ed" if h == 1 else "#202c34"
                yield f'<circle cx="{x(h)}" cy="{y(d)}" r="6" fill="{fill}" stroke="#202c34" stroke-width="2"/>'
                if h == 1:
                    yield f'<text x="{origin-12}" y="{y(d)+5}" text-anchor="end" font-size="16">{d:+}</text>'
    yield '<g font-size="16" text-anchor="middle">'
    yield '<text x="500" y="385">Partial order (spaced by its square)   ·   Open circles show the missing first partial.</text>'
    yield '</g></g></svg>'


def beats_figure():
    """One second of signed gain, then its square, for the opening puzzle."""
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="348" viewBox="0 0 1000 348">'
    yield '<title>A changes sign. B repeats. Their squared gains agree.</title>'
    yield '<rect width="1000" height="348" rx="14" fill="#142d32"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" font-size="17" fill="#f8f2db">'
    for x, label in [(206, "0"), (573, "½"), (940, "1 s")]:
        yield f'<path d="M{x} 38 V291" stroke="#527174" stroke-dasharray="3 5"/>'
        yield f'<text x="{x}" y="321" text-anchor="middle">{label}</text>'
    for name, mid, f, color in [
            ("A    signed gain", 69, lambda a: a, "#fbc16b"),
            ("B    signed gain", 182, abs, "#84e0cf"),
            ("Both    squared", 282, lambda a: a*a, "#fff9e5")]:
        yield f'<text x="26" y="{mid-8}" fill="{color}">{name}</text>'
        yield f'<path d="M206 {mid} h734" stroke="#627d80"/>'
        points = " ".join(f"{206+i},{mid-46*f(math.sin(math.tau*i/734)):.3f}"
                          for i in range(735))
        yield f'<polyline points="{points}" stroke="{color}" stroke-width="4" fill="none"/>'
    yield '</g></svg>'


def timing_figure():
    """Two phase choices for the repeated note with a one-ms timing error."""
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="456" viewBox="0 0 1000 456">'
    yield '<title>Two sets of samples cover each other’s blind spots</title>'
    yield '<rect width="1000" height="456" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" font-size="18" fill="#142d32">'
    yield '<text x="40" y="42" font-size="24" font-weight="bold">Weakest response to a unit kick</text>'
    yield '<rect x="110" y="265" width="840" height="105" fill="#e7e4d9"/>'
    for i in range(5):
        y = 370-70*i
        yield f'<path d="M110 {y}h840" stroke="#c9c5bc"/>'
        label = f"{0.005*i:.3f}" if i else "0"
        yield f'<text x="94" y="{y+6}" text-anchor="end">{label}</text>'
    for i, label in enumerate(("−1 ms", "−0.5", "On time", "+0.5", "+1 ms")):
        x = 110+i*210
        yield f'<path d="M{x} 90V370" stroke="#bdbab1" stroke-dasharray="4 5"/>'
        yield f'<text x="{x}" y="399" text-anchor="middle">{label}</text>'
    yield '<text x="530" y="436" text-anchor="middle">Strike relative to the suggested beat</text>'
    yield '<path d="M110 265h840" stroke="#526060" stroke-width="2" stroke-dasharray="3 5"/>'
    yield '<text x="94" y="271" text-anchor="end" font-size="16">0.0075</text>'
    for j, (c, colour) in enumerate(zip(CENTRES, ("#00756e", "#b14220"))):
        x = 548+210*j
        dash = ' stroke-dasharray="11 5"' if j else ''
        yield f'<path d="M{x} 34h46" stroke="{colour}" stroke-width="5"{dash}/>'
        yield f'<text x="{x+57}" y="41" fill="{colour}">+{c} frames</text>'
        points = " ".join(f"{110+i*840/384:.2f},{370-14000*worst_kick(c+LAG-i/8):.2f}"
                          for i in range(385))
        yield f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="4"{dash}/>'
    yield '</g></svg>'


def main():
    for name, signal in clips():
        with wave.open(str(ROOT/"audio"/(name + ".wav")), "wb") as f:
            f.setparams((1, 2, RATE, 0, "NONE", "PCM"))
            f.writeframes(struct.pack(f"<{len(signal)}h", *signal))
    (ROOT/"figures"/"timing.svg").write_text("\n".join(timing_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"beats.svg").write_text("\n".join(beats_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"strings.svg").write_text("\n".join(figure()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
