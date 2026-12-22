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


def target_examples():
    """A fresh tone on the original instrument, then two old-only rivals.

    All three give (-12,-12,12,12) after rounding. Only the generator uses
    the exact model frequencies. Each clip uses the two modes below 440 Hz.
    """
    from fresh import FREQUENCIES, T, witness, optimal_four
    from transfer import HZ, SEPARATE, SHARED

    for pair in (None, SEPARATE, SHARED):
        outer, inner = (FREQUENCIES[:2] if pair is None
                        else (440-pair[1]/HZ, 440-pair[0]/HZ))
        s, p = (math.sin(math.tau*(440-f)*T) for f in (outer, inner))
        eps = 0 if pair is None else 0.00005
        terms, _ = witness(s, noise=eps, inner=p)
        capacity = optimal_four(s, noise=eps, inner=p)[1]
        scale = 1 if pair is None else 0.0024/capacity
        jump = 0.0024-capacity if pair is None else 0
        # For the two flat modes, change the sign of the outer sine so
        # the sampled responses correspond to the coordinates +s and -p.
        part = []
        for n in range(-RATE, RATE):
            x = math.tau*n/RATE
            old = -terms[0][1]*math.sin(outer*x)+terms[1][1]*math.sin(inner*x)
            new = (jump/2 if n >= 0 else -jump/2)*math.cos(440*x)
            gain = 0.5-0.5*math.cos(math.pi*min(1, (n+RATE)/192, (RATE-1-n)/192))
            part.append(round(10_000*(scale*old+new)*gain))
        yield part


def overlap():
    """One unison, then the two fading voices it contains, at the same gain."""
    n = 3*RATE//2
    parts = ([], [], [])
    for i in range(n):
        u = i/RATE
        angle = math.tau*440*u
        a = 10_000*math.exp(-4*u)*math.cos(angle)
        b = 3500*math.exp(-u)*math.cos(angle+0.3)
        gain = 0.5-0.5*math.cos(math.pi*min(1, i/192, (n-1-i)/192))
        for part, value in zip(parts, (a+b, a, b)):
            part.append(round(gain*value))
    return sequence(*parts)


def contact():
    """One unison, two overlapping partials, a control and a calibration."""
    from contact import MODES, RATE, STRIDE, NOMINAL
    parts = []
    length = 3*RATE//2
    for amplitudes, stop in [((10000, 3500), 0.975),
                             ((8000, 2800, 6000, 2100), 0.975),
                             ((8000, 2800, 6000, 2100), None),
                             ((10000, 3500), 0.150)]:
        part = []
        for i in range(length):
            t = i/RATE
            extra = float(NOMINAL)**(max(0, t-stop)*RATE/STRIDE) if stop is not None else 1
            value = sum(a*float(r)**(i/STRIDE)*math.cos(math.tau*h*440*t+phase)
                        * (extra if string == "A" else 1)
                        for a, (h, string, r), phase in zip(amplitudes, MODES, (0, 0.3, 1.3, -0.2)))
            fade = 0.5-0.5*math.cos(math.pi*min(1, i/192, (length-1-i)/192))
            part.append(round(fade*value))
        parts.append(part)
    return sequence(*parts)


def presses():
    """Step, gradual press and 200 times their difference before rounding."""
    from joint_press import LENGTH, row
    from phase import PHASES, coefficients
    from dominance import dot

    c = coefficients(PHASES)
    step, rise, difference = [], [], []
    for i in range(LENGTH):
        fade = 0.5-0.5*math.cos(math.pi*min(1, i/192, (LENGTH-1-i)/192))
        x, y = (dot(row(i, r, 975), c)*fade for r in (False, True))
        step.append(round(x))
        rise.append(round(y))
        difference.append(round(200*(x-y)))
    return sequence(step, rise, difference)


def durations():
    """Steps and rises with the same midpoint, then two short residuals."""
    from dominance import dot
    from phase import PHASES, coefficients
    from press_duration import CLIPS, LENGTH, damped, gain

    c = coefficients(PHASES)
    raw = [[] for _ in CLIPS]
    for i in range(LENGTH):
        fade = 0.5-0.5*math.cos(math.pi*min(1, i/192, (LENGTH-1-i)/192))
        for wave, width in zip(raw, CLIPS):
            wave.append(dot(damped(i, gain(i, 975, width)), c)*fade)
    parts = [list(map(round, wave)) for wave in raw]
    for a, b in zip(raw, raw[1:]):
        parts.append([round(400*(a[i]-b[i])) for i in range(21000, 25800)])
    return sequence(*parts)


def bridge_motion(state, matrix, count):
    from operator import mul
    from damped import FIXED

    step = [tuple(x/FIXED for x in row) for row in matrix]
    sound = []
    for _ in range(count):
        sound.append(state[-1])
        state = [sum(map(mul, row, state)) for row in step]
    return sound, state


def bridge_starts():
    from bridge import A, B, LIMIT

    r = LIMIT
    scale = (2*r+1)/(math.sqrt(3)*(2+r))
    return {A: [0]*4+[7500*r, 7500, 7500*r, 0],
            B: [0]*4+[7500*scale, 7500*(r*scale), 7500*scale, 0]}


def bridge_clip(part):
    for i in range(192):
        gain = 0.5-0.5*math.cos(math.pi*i/192)
        part[i] *= gain
        part[-1-i] *= gain
    return list(map(round, part))


def damped_bridge():
    """Two matched hammer strikes, six string contacts and a free control."""
    from damped import CLIPS, LABELS, LENGTH, RING, transition

    starts = {p: bridge_motion(state, transition(p, 0, 0, 1), RATE)
              for p, state in bridge_starts().items()}
    parts = []
    for label in CLIPS:
        model, site = LABELS[label]
        free, state = starts[model]
        matrix = transition(model, site, 0 if label == RING else 8, 1)
        tail, _ = bridge_motion(state, matrix, LENGTH-RATE)
        parts.append(bridge_clip(free + tail))
    return sequence(*parts)


def fading_bridge(gradual=False):
    """Repeat clip 5 with two loss profiles and either an abrupt or a gradual press."""
    from bridge import B
    from fading import LENGTH, PROFILES, STRING, step
    from paired import RISE, ramp

    parts = []
    half = RISE//2 if gradual else 0
    for loss in PROFILES:
        free, state = bridge_motion(bridge_starts()[B], step(loss, STRING, 0, 1), RATE-half)
        press = []
        if gradual:
            press, state = ramp(loss, STRING, 8, play=state)
        tail, _ = bridge_motion(state, step(loss, STRING, 8, 1), LENGTH-RATE-half)
        parts.append(bridge_clip(free + press + tail))
    return sequence(*parts)


def hammer_note(case):
    """One unrounded velocity trace for the hammer experiments."""
    from before import HALF, flow
    from damped import LENGTH
    from fading import UNEQUAL
    from paired import ramp

    ms, gamma, spread, kick, rise = case
    state = [0]*4+list(map(float, kick))+[0]
    free, state = bridge_motion(state, flow(1, spread, 0, 1), 24*ms-HALF*rise)
    press = []
    if rise:
        press, state = ramp(UNEQUAL, "A middle", gamma, play=state, spread=spread)
    tail, _ = bridge_motion(state, flow(1, spread, gamma, 1), LENGTH-24*ms-HALF*rise)
    return free+press+tail


def before_bridge():
    """Two histories in Study 2f, then the unrounded difference times 90."""
    from before import DOUBLE

    parts = list(map(hammer_note, DOUBLE))
    difference = [90*(a-b) for a, b in zip(*parts)]
    return sequence(*(bridge_clip(part) for part in (*parts, difference)))


def clips():
    from calibration import SOFT, FIRM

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
    yield "02-damper", damped_bridge()
    yield "02-fading", fading_bridge()
    yield "02-press", fading_bridge(gradual=True)
    yield "02-before", before_bridge()
    yield "02-calibration", sequence(*(bridge_clip(hammer_note(h)) for h in SOFT+FIRM))
    yield "03-residual", sequence(residual(2*RATE), residual(RATE//5)*10)
    parts = list(listen_parts())
    for part in parts:
        for i in range(192):
            gain = 0.5-0.5*math.cos(math.pi*i/192)
            part[i] = round(part[i]*gain)
            part[-1-i] = round(part[-1-i]*gain)
    yield "03-fresh", sequence(*parts)
    yield "03-overlap", overlap()
    yield "03-contact", contact()
    yield "03-press", presses()
    yield "03-duration", durations()
    a, b, c = (440*2**(i/1200) for i in (1, 0, -1))
    yield "04-path", sequence(notes(4, a, b), notes(4, b, c), notes(4, a, c))
    yield "05-target", sequence(notes(1, 879), notes(1, 881))
    yield "05-duets", sequence(notes(1, 879, 881), notes(1, 879, 881))
    yield "05-transfer", sequence(*target_examples())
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


def drift_figure():
    """Motion of the two flat modes, in millihertz, from the recovered bands."""
    from transfer import SEPARATE, SHARED, calibrate, takes, pair_interval

    outer, inner = calibrate(takes()).brackets()[:2]
    # At each fixed outer shift, the capacity increases with inner shift
    # here (p < s/2). The pale strip allows for calibration uncertainty.
    def crossing(x, index):
        def enough(y):
            p = -inner[1]+y, -inner[0]+y
            s = -outer[1]+x, -outer[0]+x
            return pair_interval(p, s)[index] >= 24
        lo, hi = -1, 801
        while hi-lo > 1:
            mid = (hi+lo)//2
            if enough(mid):
                hi = mid
            else:
                lo = mid
        return min(800, hi)

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="540" viewBox="0 0 1000 540">'
    yield '<title>Two ways to allow 50 millihertz of motion</title>'
    yield '<rect width="1000" height="540" rx="12" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" font-size="18" fill="#142d32">'
    yield '<text x="32" y="42" font-size="25" font-weight="bold">How far did the two flat modes move?</text>'
    yield '<text x="32" y="73">Both move down in pitch. Each axis measures the change in millihertz.</text>'
    yield '<rect x="110" y="109" width="368" height="368" fill="#eef1ef"/>'
    for j, colour in ((1, "#efcfb8"), (0, "#b8ded6")):
        edge = " ".join(f"{110+0.46*x:.1f},{477-0.46*crossing(x,j):.1f}"
                        for x in range(800, -1, -5))
        yield f'<polygon points="110,109 478,109 {edge}" fill="{colour}"/>'
    for i in range(0, 81, 10):
        x, y = 110+i*4.6, 477-i*4.6
        yield f'<path d="M{x} 109V477 M110 {y}H478" stroke="#849692" opacity=".4"/>'
        yield f'<text x="{x}" y="500" text-anchor="middle">{i}</text>'
        yield f'<text x="94" y="{y+6}" text-anchor="end">{i}</text>'
    yield '<text x="294" y="526" text-anchor="middle">Outer mode</text>'
    yield '<text transform="translate(42 293) rotate(-90)" text-anchor="middle">Inner mode</text>'
    yield '<path d="M110 477V247H340V477Z" fill="none" stroke="#7c3a23" stroke-width="3" stroke-dasharray="8 5"/>'
    yield '<path d="M110 477V247L340 477Z" stroke="#142d32" stroke-width="3.5" fill="#fbc16b" fill-opacity=".65"/>'
    for label, (p, s) in enumerate((SEPARATE, SHARED), 2):
        x = round(110+0.46*(s+sum(outer)/2))
        y = round(477-0.46*(p+sum(inner)/2))
        yield f'<circle cx="{x}" cy="{y}" r="13" fill="#142d32"/>'
        yield f'<text x="{x}" y="{y+6}" fill="white" font-weight="bold" text-anchor="middle">{label}</text>'
    for y, colour, label in [(133, "#b8ded6", "Ringing alone can fit"),
                             (172, "#efcfb8", "Boundary with uncertain tuning"),
                             (211, "#eef1ef", "This pair falls short")]:
        yield f'<rect x="532" y="{y-17}" width="29" height="20" fill="{colour}" stroke="#96a7a0"/>'
        yield f'<text x="577" y="{y}">{label}</text>'
    yield '<path d="M532 244H962" stroke="#c9c5bc"/>'
    yield '<text x="532" y="284" font-size="20" font-weight="bold">Triangle · 50 mHz to share</text>'
    yield '<text x="532" y="315">Neither rival fits in the triangle.</text>'
    yield '<text x="532" y="365" font-size="20" font-weight="bold" fill="#7c3a23">Dashed box · 50 mHz each</text>'
    yield '<text x="532" y="396">Clip 2 fits in the box.</text>'
    yield '<text x="532" y="447">Clip 3 needs less total motion,</text>'
    yield '<text x="532" y="474">but more than 50 mHz on one mode.</text>'
    yield '</g></svg>'


def overlap_figure():
    """Attainable scores with two block lengths and known exponentials."""
    from dominance import LONG, SHORT, fit, read, verdict

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="424" viewBox="0 0 1000 424">'
    yield '<title>Which string dominates? Longer fits narrow the possible margins.</title>'
    yield '<rect width="1000" height="424" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" font-size="17" fill="#142d32">'
    colours = {"A": "#a13b18", "B": "#00746e", "open": "#646679"}
    for left, n in ((106, SHORT), (574, LONG)):
        label = f"{n:,} samples · {1000*n/RATE:.1f} ms"
        yield f'<text x="{left}" y="39" font-size="23" font-weight="bold">{label}</text>'
        for y, name in ((76, "+0.6"), (136, "+0.3"), (196, "0"), (256, "−0.3")):
            colour = "#142d32" if y == 196 else "#c9c5bc"
            yield f'<path d="M{left-18} {y} h396" stroke="{colour}"/>'
            yield f'<text x="{left-28}" y="{y+6}" text-anchor="end">{name}</text>'
        for i, ms in enumerate(range(200, 601, 50)):
            r = fit(read(ms, n))
            status = verdict(r.margin, r.width)
            colour = colours[status]
            x, y, h = left+i*45, 196-200*r.margin, 200*r.width
            yield (f'<path d="M{x} {y-h:.2f} V{y+h:.2f} M{x-6} {y-h:.2f} h12 '
                   f'M{x-6} {y+h:.2f} h12" stroke="{colour}" stroke-width="3.5"/>')
            yield f'<circle cx="{x}" cy="{y:.2f}" r="5" fill="{colour}"/>'
            mark = "?" if status == "open" else status
            yield f'<text x="{x}" y="307" text-anchor="middle" fill="{colour}" font-weight="bold">{mark}</text>'
            if i % 2 == 0:
                yield f'<text x="{x}" y="336" text-anchor="middle">{ms}</text>'
    yield '<text x="520" y="371" text-anchor="middle">Time from onset (ms)</text>'
    yield '<text x="520" y="405" text-anchor="middle">A below zero · B above zero · A range crossing zero permits both answers.</text>'
    yield '</g></svg>'


def bridge_figure():
    """Two fitted tails predict different bridge velocities before contact."""
    from damped import Interval, HOP, SCALE, readings, rows

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="396" viewBox="0 0 900 396">'
    yield '<title>Clip 5. Two fits to the same tail predict different motion one frame later.</title>'
    yield '<rect width="900" height="396" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" font-size="18" fill="#142d32">'
    yield '<text x="34" y="40" font-size="26" font-weight="bold">One frame changes the answer</text>'
    yield '<text x="34" y="72">Predictions before contact from two fits to the same 12 later samples</text>'
    for value in (0, 500, 1000, 1500, 2000):
        y = 284-value/12
        yield f'<path d="M112 {y}H606" stroke="#c5c5ba"/>'
        yield f'<text x="96" y="{y+6}" text-anchor="end">{value}</text>'
    for i in range(4):
        x = 134+i*152
        yield f'<text x="{x}" y="334" text-anchor="middle">{5700-i}</text>'
    yield '<text x="360" y="371" text-anchor="middle">Frames before contact at 24 kHz</text>'
    yield '<text transform="translate(25 200) rotate(-90)" text-anchor="middle">Counts</text>'
    for label, name, colour, y in (("A bridge", "Bridge of A", "#9c4428", 292),
                                   ("B middle", "Middle string of B", "#00756e", 130)):
        state, _ = Interval(label, 8, 8).fit(readings(5))
        points = []
        for i in range(4):
            row = rows(label, 8, 2*HOP-i)[0]
            pred = sum(a*b for a, b in zip(row, state))/SCALE
            points.append((134+i*152, 284-float(pred)/12))
        path = ' '.join(f'{a},{b:.2f}' for a, b in points)
        yield f'<polyline points="{path}" fill="none" stroke="{colour}" stroke-width="3"/>'
        for a, b in points:
            yield f'<circle cx="{a}" cy="{b:.2f}" r="5" fill="{colour}"/>'
        yield f'<text x="624" y="{y}" fill="{colour}" font-weight="bold">{name}</text>'
    yield '</g></svg>'


def contact_figure():
    """Feasible times at each selected strength, with a second clip's constraint."""
    from fractions import Fraction as Q
    from contact import calibration_counts, calibration, inner

    def y(q):
        return 102+float((Q(4, 5)-q)*1000)

    low, high = calibration(calibration_counts())[0]
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="490" viewBox="0 0 1000 490">'
    yield '<title>A softer damper can start earlier. Three measurements constrain its strength.</title>'
    yield '<rect width="1000" height="490" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" font-size="17" fill="#142d32">'
    yield '<text x="38" y="39" font-size="25" font-weight="bold">When could the damper have touched A?</text>'
    yield '<text x="38" y="70">Each line gives times that fit clip 2. The gold strip adds the evidence from clip 4.</text>'
    yield f'<rect x="170" y="{y(high):.2f}" width="770" height="{y(low)-y(high):.2f}" fill="#f8d394"/>'
    for i in range(8):
        x = 170+i*110
        yield f'<path d="M{x} 93V413" stroke="#b3b9af" stroke-dasharray="4 4"/>'
        yield f'<text x="{x}" y="439" text-anchor="middle">{930+10*i}</text>'
    for k in range(50, 81):
        q = Q(k, 100)
        pos = y(q)
        if k % 5 == 0:
            yield f'<text x="142" y="{pos+6:.0f}" text-anchor="end">{float(q):.2f}</text>'
        colour = "#883a1e" if low <= q <= high else "#00756e"
        for left, right in inner(2, "A", q):
            yield (f'<path d="M{170+1.1*(left-9300):.1f} {pos:.0f} H{170+1.1*(right-9300):.1f}" '
                   f'stroke="{colour}" stroke-width="6"/>')
    yield '<text x="35" y="108">Gentle</text><text x="35" y="408">Firm</text>'
    yield '<text x="77" y="263" font-size="23" font-style="italic" text-anchor="middle">q</text>'
    yield '<text x="555" y="474" text-anchor="middle">Contact time from the start of the note (ms)</text>'
    yield '</g></svg>'


def phase_figure():
    """Boundary of each pair of predictions, projected from its fitted ball."""
    from phase import PARTNER, TARGET, PAIR, fit, row
    from contact import readings
    from dominance import combine, dot, norm

    def x(a):
        return 105+2.52*(a-2350)

    def y(b):
        return 510-1.93*(b-2220)

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="605" viewBox="0 0 1000 605">'
    yield '<title>Two possible readings taken together distinguish a step from a rise</title>'
    yield '<rect width="1000" height="605" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" fill="#142d32" font-size="17">'
    yield '<text x="38" y="45" font-weight="bold" font-size="26">Which pairs of readings can occur together?</text>'
    yield '<text x="38" y="80">Each point in an oval represents a possible fit to the same 49 readings. Units are sample counts.</text>'
    yield '<text x="105" y="123" font-weight="bold">Later reading · frame 23395</text>'
    for value in (2360, 2400, 2440, 2480):
        yield f'<path d="M{x(value):.1f} 141V521" stroke="#d2d4c9"/>'
        yield f'<text x="{x(value):.1f}" y="546" text-anchor="middle">{value}</text>'
    for value in (2220, 2260, 2300, 2340, 2380):
        yield f'<path d="M95 {y(value):.1f}H504" stroke="#d2d4c9"/>'
        yield f'<text x="85" y="{y(value):.1f}" text-anchor="end">{value}</text>'
    yield '<text x="105" y="578" font-weight="bold">Earlier reading · frame 23177</text>'
    yield '<path d="M540 109V564" stroke="#c6c2b7"/>'
    yield '<text x="575" y="144" font-weight="bold" font-size="23">Later minus earlier</text>'
    yield '<text x="575" y="178">Before error on the new readings</text>'
    yield '<text x="575" y="348">With up to 10 counts of error on each</text>'
    yield '<text x="575" y="517">The intervals still miss each other.</text>'
    yield '<text x="575" y="548">A difference of −109 separates them.</text>'
    for rise, label, colour in [(False, "Step", "#00756e"), (True, "Rise", "#a64421")]:
        h = fit(rise, readings(2))
        # Cholesky factor of the 2 x 2 Gram matrix, without
        # subtracting nearly equal squares for the small perpendicular axis.
        a, b = (row(i, rise) for i in (PARTNER, TARGET))
        m, n = dot(a, h.centre), dot(b, h.centre)
        u, v = (combine(h.inverse, r) for r in (a, b))
        length = norm(u)
        axis = [t/length for t in u]
        along = dot(axis, v)
        across = norm([t-along*s for t, s in zip(v, axis)])
        points = []
        for k in range(120):
            p = math.tau*k/120
            dx = h.radius*length*math.cos(p)
            dy = h.radius*(along*math.cos(p)+across*math.sin(p))
            points.append(f"{x(m+dx):.2f},{y(n+dy):.2f}")
        yield (f'<polygon points="{" ".join(points)}" fill="{colour}" '
               f'fill-opacity=".6" stroke="{colour}" stroke-width="1.6"/>')
        tx, ty = (392, 420) if rise else (156, 234)
        yield f'<text x="{tx}" y="{ty}" fill="{colour}" font-weight="bold" font-size="20">{label}</text>'
        for top, allowance in ((218, 0), (388, 20)):
            lo, hi = h.interval(PAIR)
            lo, hi = lo-allowance, hi+allowance
            pos = top+55*rise
            yield (f'<text x="575" y="{pos}" fill="{colour}" font-weight="bold">{label}</text>'
                   f'<text x="945" y="{pos}" text-anchor="end">{lo:.2f} to {hi:.2f}</text>')
            yield (f'<path d="M{575+3.7*(lo+160):.2f} {pos+15}H{575+3.7*(hi+160):.2f}" '
                   f'stroke="{colour}" stroke-width="9"/>')
    yield '</g></svg>'


def detuning_figure():
    """The 440 Hz phase reference and the two frames bracketing its return."""
    from contact import RATE
    from detuning import THREE
    from fractions import Fraction
    last, right, left = THREE
    earlier = last-Fraction(4*RATE, 440)
    part = earlier-left

    def x(frame):
        return 88+828*float(frame-earlier)/(last-float(earlier))

    def y(frame):
        return 169-47*math.cos(math.tau*440*float(frame-last)/RATE)

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="532" viewBox="0 0 1000 532">'
    yield '<title>Four nominal cycles span 218 and two elevenths frames</title>'
    yield '<rect width="1000" height="532" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" fill="#142d32" font-size="18">'
    yield '<text x="42" y="46" font-size="26" font-weight="bold">Where was the string four cycles ago?</text>'
    yield '<text x="42" y="79">Phase reference at 440 Hz, with a crest placed at the later reading</text>'
    yield '<path d="M42 169H958" stroke="#b8c1ba"/>'
    points = [f"{x(i):.2f},{y(i):.2f}" for i in range(left-11, last+11)]
    yield f'<polyline points="{" ".join(points)}" fill="none" stroke="#00756e" stroke-width="3.5"/>'
    yield '<path d="M88 122V247H916V122" stroke="#496868" fill="none" stroke-dasharray="4 4"/>'
    yield '<circle cx="88" cy="122" r="7" fill="#a64421"/><circle cx="916" cy="122" r="7" fill="#142d32"/>'
    yield '<text x="88" y="274" text-anchor="middle" fill="#a64421">Earlier</text>'
    yield f'<text x="916" y="274" text-anchor="middle">{last}</text>'
    yield '<text x="502" y="274" text-anchor="middle" font-weight="bold">218 + 2/11 frames</text>'
    yield '<rect x="41" y="303" width="918" height="194" rx="10" fill="#f3e9d3"/>'
    yield '<text x="78" y="343" font-weight="bold">Zoom in on the earlier frame</text>'
    mark = 96+440*float(part)
    yield '<path d="M96 405H536M96 393V417M536 393V417" stroke="#142d32" stroke-width="3"/>'
    yield f'<path d="M{mark} 379V451" stroke="#a64421" stroke-width="3"/>'
    yield f'<circle cx="{mark}" cy="405" r="7" fill="#a64421"/>'
    yield f'<text x="{mark}" y="374" text-anchor="middle" fill="#a64421">{float(earlier):.3f}</text>'
    for pos, frame in ((96, left), (536, right)):
        yield f'<text x="{pos}" y="446" text-anchor="middle">{frame}</text>'
    yield '<text x="616" y="368" font-weight="bold">Interpolate</text>'
    yield f'<text x="616" y="406">{-THREE[left]}/11 of frame {left}</text>'
    yield f'<text x="616" y="442">+ {-THREE[right]}/11 of frame {right}</text>'
    yield '</g></svg>'


def press_figure():
    """Midpoints left by each pair of readings on the gradual example."""
    from joint_press import EXAMPLE, cover, report, retain, spans

    cells = list(cover())
    values = dict(zip(EXAMPLE, report(True, EXAMPLE)))
    a, b, c = EXAMPLE
    comparisons = (("Middle − early", (a, b)), ("Late − middle", (b, c)),
                   ("Late − early", (a, c)), ("All three", (a, b, c)))

    def x(ms):
        return 229+17*(ms-952)

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="628" viewBox="0 0 1000 628">'
    yield '<title>Testing the three readings from the gradual press</title>'
    yield '<rect width="1000" height="628" rx="14" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" fill="#142d32" font-size="19">'
    yield '<text x="40" y="47" font-size="27" font-weight="bold">Could one press fit all three readings?</text>'
    yield '<text x="40" y="83">Bars show the midpoints left by each subtraction, in milliseconds.</text>'
    for top, rise, title, colour in ((133, False, "Sudden press", "#a64421"),
                                     (377, True, "20 ms rise", "#00756e")):
        yield f'<text x="40" y="{top}" font-size="21" font-weight="bold">{title}</text>'
        for ms in range(955, 992, 5):
            xx = x(ms)
            yield f'<text x="{xx}" y="{top}" text-anchor="middle" font-size="17">{ms}</text>'
            yield f'<path d="M{xx} {top+12}v161" stroke="#c9c4b5"/>'
        for j, (label, frames) in enumerate(comparisons):
            selected = {i: values[i] for i in frames}
            ranges = spans(retain(cells, selected, 10), rise)
            yy = top+36+40*j
            if j == 3:
                yield f'<rect x="26" y="{yy-19}" width="946" height="39" rx="6" fill="#eee4cd"/>'
            yield f'<text x="40" y="{yy+7}">{label}</text>'
            for lo, hi in ranges:
                yield (f'<rect x="{x(lo):.2f}" y="{yy-8}" width="{x(hi)-x(lo):.2f}" '
                       f'height="16" rx="3" fill="{colour}"/>')
            if j == 3:
                result = "No overlap" if not ranges else f"{ranges[0][0]:.2f} to {ranges[0][1]:.2f} ms"
                yield f'<text x="694" y="{yy+7}" fill="{colour}" font-weight="bold">{result}</text>'
    yield '<text x="40" y="599">On the rise, first touch is 10 ms before the midpoint.</text>'
    yield '</g></svg>'


def duration_figure():
    """Two error allowances on the same 26 readings, in milliseconds."""
    from press_duration import CLIPS, ranges

    def x(ms):
        return 190+28*ms

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="554" viewBox="0 0 1000 554">'
    yield '<title>Possible damper durations at two levels of reading error</title>'
    yield '<rect width="1000" height="554" rx="12" fill="#faf6ed"/>'
    yield '<g font-family="DejaVu Sans,sans-serif" fill="#142d32" font-size="20">'
    yield '<text x="40" y="47" font-size="28" font-weight="bold">How long could the press have taken?</text>'
    yield '<text x="40" y="84">Every duration in a bar fits. The dot marks the duration played.</text>'
    for y, noise, label in ((136, 7, "±7 counts"), (353, 1, "±1 count")):
        yield f'<text x="40" y="{y}" font-weight="bold">{label}</text>'
        yield f'<text x="785" y="{y}" font-size="17">Duration in ms</text>'
        for ms in range(0, 21, 5):
            yield f'<text x="{x(ms)}" y="{y}" text-anchor="middle" font-size="17">{ms}</text>'
            yield f'<path d="M{x(ms)} {y+12}v137" stroke="#c2bead"/>'
        for j, clip in enumerate(CLIPS):
            mid = y+35+45*j
            (a, b), _ = ranges(clip, noise)
            yield f'<text x="40" y="{mid+7}">Note {j+1}</text>'
            yield f'<path d="M190 {mid}H750" stroke="#e9e0cc" stroke-width="16"/>'
            yield f'<path d="M{x(a)} {mid}H{x(b)}" stroke="#00756e" stroke-width="16"/>'
            yield f'<circle cx="{x(clip)}" cy="{mid}" r="8" fill="#a64421" stroke="#faf6ed" stroke-width="2"/>'
            yield f'<text x="785" y="{mid+7}" font-weight="bold">{a:g} to {b:g}</text>'
    yield '<text x="40" y="529" font-size="18">Extending either end by 0.1 ms covers every possibility within the 0–20 ms search.</text>'
    yield '</g></svg>'


def main():
    for name, signal in clips():
        with wave.open(str(ROOT/"audio"/(name + ".wav")), "wb") as f:
            f.setparams((1, 2, RATE, 0, "NONE", "PCM"))
            f.writeframes(struct.pack(f"<{len(signal)}h", *signal))
    (ROOT/"figures"/"duration.svg").write_text("\n".join(duration_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"joint-press.svg").write_text("\n".join(press_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"bridge.svg").write_text("\n".join(bridge_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"detuning.svg").write_text("\n".join(detuning_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"phase.svg").write_text("\n".join(phase_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"contact.svg").write_text("\n".join(contact_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"overlap.svg").write_text("\n".join(overlap_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"drift.svg").write_text("\n".join(drift_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"timing.svg").write_text("\n".join(timing_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"beats.svg").write_text("\n".join(beats_figure()) + "\n", encoding="utf-8")
    (ROOT/"figures"/"strings.svg").write_text("\n".join(figure()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
