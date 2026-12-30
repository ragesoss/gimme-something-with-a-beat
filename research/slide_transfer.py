# SPDX-License-Identifier: GPL-3.0-only
"""A conditional waveform comparison on synthetic dobro partials. Study 3s.

Run with OPENBLAS_NUM_THREADS=1 python3 research/slide_transfer.py.
All sound is generated in arrays. No recordings, files or playback.
"""
from functools import lru_cache
from itertools import product

import numpy as np

RATE = 24000
TIME = np.arange(210*24)/RATE
PILOT = TIME < .090
EVENT = .120
NAMES = ('slide', 'hammer', 'upper pick', 'low pick')
PROFILES = tuple(product((-1, 1), repeat=3))
CENTRE = (0, 0, 0)
STATES = 32


def ramp(s):
    x = np.clip(s, 0, 1)
    return x*x*(3-2*x)


def voice(profile, high, hammer=None):
    """Column pair for each damped mode, with phase continuously integrated."""
    tuning, stiffness, decay = profile[:3]
    reference = profile[3] if len(profile) == 4 else 0.
    j = np.arange(1, 6 if high else 11)
    hz = 440*2**((-7 if high else -19)/12)
    sign = 1 if high else -1
    bend = 0.
    if high:
        bend = -200*(1-ramp((TIME-.065)/.090))
        if hammer is not None:
            bend *= 1-ramp((TIME-hammer)/.002)
    f = hz*2**((2*sign*tuning+2*reference+bend)/1200)
    b = (1.4e-4 if high else 4e-5)*(1+sign*.3*stiffness)
    modes = j*np.sqrt((1+b*j*j)/(1+b))
    clock = np.broadcast_to(f, TIME.shape)
    angles = np.pi*np.cumsum(clock[:-1]+clock[1:])/RATE
    phase = np.outer(np.r_[0., angles], modes)
    rates = (2.+.35*j)*(1+sign*.2*decay)
    return phase, rates


def columns(voice, onset):
    phase, rates = voice
    i = round(onset*RATE)
    time = TIME[:, None]-onset
    env = ramp(time/.002)*np.exp(-time*rates)
    return np.hstack((env*np.cos(phase-phase[i]), env*np.sin(phase-phase[i])))


def amplitudes(n):
    return np.arange(1., n+1)**(-.85)


def pick(voice, onset, position):
    """A model attack adds a damped set of modes with a common phase origin."""
    n = len(voice[1])
    profile = np.sin(np.pi*position*np.arange(1, n+1))*amplitudes(n)
    return columns(voice, onset)[:, n:] @ (.65*profile)


def model(profile, event=EVENT, position=.22):
    low = voice(profile, False)
    high = voice(profile, True)
    change = voice(profile, True, event)
    baseline = np.column_stack((columns(low, 0.), columns(high, .030)))
    # The hammer changes pitch and preserves accumulated phase. A new pick
    # injects a separately timed oscillation. All pre-existing modes continue.
    hammer = columns(change, .030) - baseline[:, 20:]
    attacks = np.stack((pick(high, event, position), pick(low, event, position)))
    return baseline, hammer, attacks


def states(rng, n):
    pairs = []
    for size in (10, 5):
        phase = rng.uniform(0, 2*np.pi, (n, size))
        for fn in (np.cos, np.sin):
            pairs.append(fn(phase)*amplitudes(size))
    return np.hstack(pairs)


def differences(hammer, attacks, coeff):
    return np.stack((coeff[:, 20:] @ hammer.T,
                     *[np.broadcast_to(row, (len(coeff), len(row))) for row in attacks]), axis=1)


def predictions(obs, baseline, delta, basis=None):
    """Three correlations for each candidate event time."""
    if basis is not None:
        obs = obs @ basis
        baseline = baseline @ basis
        delta = delta @ basis
    gain = np.einsum('nt,njt->nj', obs-baseline, delta)*2
    gain -= np.einsum('njt,njt->nj', delta, delta)
    return np.argmax(np.column_stack((np.zeros(len(obs)), gain)), axis=1)


def generate(shifts, scale, common=0.):
    """Balance time and pick location. Pair all four actions and all trials."""
    for i, signs in enumerate(PROFILES):
        profile = tuple(x*s for x, s in zip(signs, np.broadcast_to(scale, 3)))
        if common:
            profile += (common/2,)
        rng = np.random.default_rng(800+i)
        coeff = states(rng, STATES)
        cases = tuple(product(shifts, (.205, .235)))
        if STATES % len(cases):
            raise ValueError("unbalanced time and pick combinations")
        offsets = np.empty(STATES, dtype=int)
        signal = np.empty((STATES, 4, len(TIME)))
        for j, (offset, position) in enumerate(cases):
            rows = slice(j, None, len(cases))
            base, hammer, attacks = model(profile, EVENT+offset/RATE, position)
            offsets[rows] = offset
            start = coeff[rows] @ base.T
            signal[rows, 0] = start
            signal[rows, 1:] = start[:, None]+differences(hammer, attacks, coeff[rows])
        signal += rng.normal(0, .015, (STATES, 1, len(TIME)))
        if np.any(signal[:, :, PILOT] != signal[:, :1, PILOT]):
            raise ArithmeticError("label leaks into the initial sound")
        yield profile, offsets, signal


@lru_cache(None)
def instrument_bank():
    return [np.linalg.qr(model(profile)[0][PILOT])[0] for profile in PROFILES]


def infer_profile(samples):
    """Least initial residual on eight instrument profiles, from the prefix alone."""
    score = np.array([np.sum((samples @ q)**2, axis=1) for q in instrument_bank()])
    return np.argmax(score, axis=0)


@lru_cache(None)
def tangent():
    """Centre model and derivatives. The pilot ends before any intervention."""
    base = model(CENTRE)[0][PILOT]
    steps = .01*np.eye(4)
    changes = [(model(d)[0][PILOT]-model(-d)[0][PILOT])/.02 for d in steps]
    return base, np.linalg.qr(base)[0], changes


def refine(samples, with_reference=False):
    """One linearized fit of tuning, stiffness and decay after refitting amplitudes."""
    base, q, changes = tangent()
    coeff = np.linalg.lstsq(base, samples.T, rcond=None)[0]
    residual = samples.T-base @ coeff
    directions = []
    for derivative in changes[:4 if with_reference else 3]:
        motion = derivative @ coeff
        directions.append(motion-q @ (q.T @ motion))
    designs = np.stack(directions, axis=2).transpose(1, 0, 2)
    updates = [np.linalg.lstsq(design, y, rcond=None)[0]
               for design, y in zip(designs, residual.T)]
    return np.clip(updates, -1, 1)


@lru_cache(10)
def templates(profile, start, offsets):
    post = TIME >= start/1000
    options = [model(profile, EVENT+j/RATE) for j in offsets]
    base = options[0][0]
    changes = [(h[post], p[:, post]) for _, h, p in options]
    # Leading components under independent uniform phases, with equal
    # weight for each change and time. No test sound enters the basis.
    scale = np.tile(amplitudes(5), 2)/np.sqrt(2)
    bank = np.column_stack([np.column_stack((h*scale, p.T)) for h, p in changes])
    basis, sing, _ = np.linalg.svd(bank, full_matrices=False)
    rank = int(np.count_nonzero(sing > sing[0]*1e-10))
    return base[PILOT], base[post], changes, basis[:, :3*len(offsets)], rank


def compare(signal, profile, start, offsets):
    early, late, changes, basis, rank = templates(profile, start, offsets)
    fit = np.linalg.lstsq(early, signal[:, 0, PILOT].T, rcond=None)[0].T
    baseline = np.repeat(fit @ late.T, 4, axis=0)
    delta = np.repeat(np.concatenate([differences(h, p, fit) for h, p in changes], axis=1),
                      4, axis=0)
    obs = signal[:, :, TIME >= start/1000].reshape(len(fit)*4, -1)
    adaptive = predictions(obs, baseline, delta)
    # Independent full time-domain comparison. Test every relative score.
    residual = obs-baseline
    distances = [np.sum(residual**2, axis=1)]
    for row in delta.transpose(1, 0, 2):
        gain = 2*np.sum(residual*row, axis=1)-np.sum(row*row, axis=1)
        distances.append(np.sum((residual-row)**2, axis=1))
        direct = distances[0]-distances[-1]
        if not np.allclose(gain, direct, atol=1e-9, rtol=1e-12):
            raise ArithmeticError("correlations and full waveform scores disagree")
    if not np.array_equal(adaptive, np.argmin(distances, axis=0)):
        raise ArithmeticError("decision differs from full waveform fit")
    fixed = predictions(obs, baseline, delta, basis)
    return adaptive, fixed, rank


def tally(result, offsets, times):
    truth = np.tile(np.arange(4), len(times))
    predicted = np.array([0]+[1, 2, 3]*len(offsets))[result]
    when = np.array([0]+list(np.repeat(offsets, 3)))[result]
    timely = (truth == 0) | (np.abs(when-np.repeat(times, 4)) <= 6)
    joint = np.bincount(truth[timely & (predicted == truth)], minlength=4)
    matrix = np.bincount(truth*4+predicted, minlength=16).reshape(4, 4)
    return matrix, joint


def trial(shifts, offsets, calibration, start=120, scale=1, common=0.):
    """Shifts and offsets in samples. Each report gives a confusion matrix
    and the number with both correct action and time within 0.25 ms.
    """
    counts = np.zeros((2, 4, 4), dtype=int)
    joint = np.zeros((2, 4), dtype=int)
    matched, ranks = 0, set()
    for truth, times, signal in generate(shifts, scale, common):
        if calibration in ('refine', 'reference'):
            settings = refine(signal[:, 0, PILOT], calibration == 'reference')
            guesses = np.arange(len(settings))
        elif calibration == 'prefix':
            guesses = infer_profile(signal[:, 0, PILOT])
        elif calibration in ('known', 'centre'):
            guesses = np.zeros(len(times), dtype=int)
        else:
            raise ValueError("unknown calibration")
        for index in np.unique(guesses):
            rows = guesses == index
            if calibration in ('refine', 'reference'):
                profile = tuple(settings[index])
            elif calibration == 'prefix':
                profile = PROFILES[index]
            else:
                profile = truth if calibration == 'known' else CENTRE
            if profile == truth:
                matched += int(rows.sum())
            a, f, rank = compare(signal[rows], profile, start, offsets)
            ranks.add(rank)
            for i, result in enumerate((a, f)):
                matrix, good = tally(result, offsets, times[rows])
                counts[i] += matrix
                joint[i] += good
    return counts, joint, matched, ranks


ON_TIME = (0,)
LATE_EARLY = (-24, 24)
BETWEEN = (-18, -6, 6, 18)
THREE = (-24, 0, 24)
FIVE = (-24, -12, 0, 12, 24)

if __name__ == '__main__':
    print("Scale | actual offsets | proposed count | calibration | matches | rank | action | with time")
    for scale, shifts, offsets in ((1, ON_TIME, ON_TIME), (1, LATE_EARLY, ON_TIME),
                                   (1, LATE_EARLY, THREE), (1, BETWEEN, THREE),
                                   (1, BETWEEN, FIVE), (.5, BETWEEN, THREE), (.5, BETWEEN, FIVE)):
        for mode in ('known', 'centre', 'prefix'):
            matrices, joint, matched, ranks = trial(shifts, offsets, mode, scale=scale)
            print(scale, shifts, len(offsets), mode, matched, sorted(ranks),
                  [int(x.trace()) for x in matrices], joint.sum(axis=1).tolist(), flush=True)
            if shifts == BETWEEN or mode == 'known':
                print(matrices[0], matrices[1], joint)
    for scale in ((.5, 0, 0), (0, .5, 0), (0, 0, .5)):
        matrices, joint, _, _ = trial(BETWEEN, FIVE, 'centre', scale=scale)
        print(scale, [int(x.trace()) for x in matrices], joint)
    for common, mode in ((0, 'refine'), (1, 'refine'), (1, 'reference')):
        matrices, joint, _, _ = trial(BETWEEN, FIVE, mode, scale=.5, common=common)
        print('Common cents', common, mode, [int(x.trace()) for x in matrices],
              joint.sum(axis=1).tolist(), joint, flush=True)
