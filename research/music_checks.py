# SPDX-License-Identifier: GPL-3.0-only
"""Silent checks for the 30 December 2026 review. Run one at a time with -B."""

import argparse
from fractions import Fraction
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]


def press():
    """Three possible times, each with a sudden or gradual press."""
    sys.path.insert(0, str(ROOT))
    from contact import readings
    from press_bounds import check, COUNT_SCALE, ERROR, OLD
    from probe_audit import audit

    coefficients = (8010, -3, 2669, -826, 1613, -5788, 2052, 422)
    frames = [24000, 22998, 23380, 23762]
    names = [str(i) for i in frames]
    old = readings(2)
    cases = []
    for j, midpoint in enumerate(('958', '974.125', '990.25')):
        for width in ('0', '16.001'):
            signal = check((Fraction(midpoint), Fraction(width), coefficients), old)
            err = sum((abs(signal[i] - y * COUNT_SCALE) + ERROR) ** 2
                      for i, y in zip(OLD, old, strict=True))
            rms = (err / (49 * COUNT_SCALE**2))**0.5
            # The extra count in the audit covers rounding and enclosure error.
            row = [round(Fraction(signal[i], COUNT_SCALE)) for i in frames]
            cases.append([midpoint + '/' + width, width, row])
            print(midpoint, width, f'{rms:.4f} RMS', row)
            # On the three early readings, only the matching rise can enter
            # [-1290,-1260]. This gives a decoder even without the tail.
            for k, value in enumerate(row[1:]):
                if k == j and width != '0':
                    assert -1290 <= value - 8 and value + 8 <= -1260
                else:
                    assert value + 8 < -1290 or value - 8 > -1260

    table = dict(columns=names, cases=cases, errors=[8]*4, weights=[1],
                 pilot=names[:1], cuts=[2470, 2550], plans=[[n] for n in names[1:]])
    result = audit(table)
    print(result)
    assert result['conditional_misses'] == 0 and result['fixed_misses'] == [2, 2, 2]
    fixed = audit(dict(table, pilot=names[1:2], cuts=[], plans=[names[2:]]))
    assert fixed['conditional_misses'] == 0


def ringing():
    """Present an optional evidence reader with ideal levels, skipping pitch extraction."""
    import numpy as np

    source = ROOT.parent / 'dobro-transcription/pipeline/src/transcribe/physics/struck_again.py'
    reader = runpy.run_path(str(source))
    hop = 256 / 22050
    t = np.arange(110) * hop
    split = np.linspace(1.5, 2.5, 5)[:, None]
    for spacing, expected in [(0, 'struck'), (.05, 'not struck')]:
        dip = .8 + np.arange(-2, 3)[:, None] * spacing
        envelope = np.exp(-t) * (1 - .8 * np.exp(2j * np.pi * split * (t - dip)))
        db = 20 * np.log10(np.abs(envelope))
        result = reader['read'](db, np.ones_like(db, bool), hop, reader['AgainParams']())
        print(spacing, result)
        assert result.said == expected


def timing():
    """Compare delivery latency with a performer starting late, using events only."""
    sys.path.insert(0, str(ROOT.parent / 'ambient-synth'))
    from ambient.compose import preset
    from ambient.ensemble import ensemble
    from ambient.perform import perform

    state = preset('Cognitive Surrender')
    state['beat']['bass'], state['shape']['swing'] = 'Walking', 0
    drill = dict(key='C', tempo=120, notes=[[i, 1, 60] for i in range(16)], chords='C | C | C | C')
    plan = perform(state, seed=1, fidelity=1, parts=['melody', 'bass'], recordings=False, tune=drill)

    def trial(delay, start=0, allowance=0):
        melody = dict(hears=dict(latency=delay, place=True),
                      waits=dict(bass=dict(after=.1, at=[4])),
                      follows=dict(bass=dict(phase=0, allows=allowance)))
        run = ensemble(plan, seed=1, musicians=dict(melody=melody, bass=dict(begins=start)))
        log = [r for r in run['reactions'] if r['who'] == 'melody']
        times = {n['part']: n['start'] for n in run['notes'] if n['beat'] == 5}
        print(delay, start, allowance, times)
        return log, times

    on_time, late_report = trial(.100), trial(.101)
    late_player, corrected = trial(0, start=.101), trial(.101, allowance=.101)
    assert late_player[0] == late_report[0]
    assert on_time[1] == corrected[1] == dict(bass=2.5, melody=2.5)
    assert late_report[1] == dict(bass=2.5, melody=2.601)
    assert late_player[1] == dict(bass=2.601, melody=2.601)


if __name__ == '__main__':
    checks = dict(press=press, ringing=ringing, timing=timing)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('check', choices=checks)
    if not __debug__:
        parser.error('enable assertions for the checks')
    checks[parser.parse_args().check]()
