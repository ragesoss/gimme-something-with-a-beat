# SPDX-License-Identifier: GPL-3.0-only
"""Integer enclosures for Study 3r. Run with python3 buffer_bounds.py.

Use exact integer waveform approximations and outward-rounded intervals for
small Gram matrices. The executable listener in buffer.py is independent.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from math import isqrt

import bend as b
from ringing import KEEP, SLOPES

F2 = 1176016875189433668140874784
FREQ = b.F0, b.F1, F2
SCALE = 10**36
PAD = SCALE//10**18  # bound on the error in a mean product
N = b.N
HISTORY = 1430
PILOT = 840  # samples from 30 ms up to 65 ms
BASE = (1, 0, 30, 180)
RIVAL = (2, 'bend', 30, 210)
MENU = tuple(product(range(3), (*SLOPES, 'bend'), (30, 60), (180, 210)))
BANK = tuple((1, *note) for note in KEEP)
EARLY = tuple(h for h in BANK if h[3] == 180)


@dataclass(frozen=True)
class Interval:
    """Closed interval with integer endpoints in units of 1/SCALE."""
    lo: int
    hi: int

    def __add__(self, other):
        return Interval(self.lo+other.lo, self.hi+other.hi)

    def __sub__(self, other):
        return Interval(self.lo-other.hi, self.hi-other.lo)

    def __mul__(self, other):
        v = [x*y for x in (self.lo, self.hi) for y in (other.lo, other.hi)]
        return Interval(min(v)//SCALE, -((-max(v))//SCALE))

    def __truediv__(self, other):
        if other.lo <= 0:
            raise ArithmeticError("need a positive divisor")
        return self * Interval(SCALE**2//other.hi, -((-SCALE**2)//other.lo))

    def sqrt(self):
        return Interval(isqrt(self.lo*SCALE), isqrt(self.hi*SCALE)+1)

    def __lt__(self, other):
        return self.hi < other.lo

    def display(self):
        """Round outwards even for the printed enclosures."""
        unit = SCALE//10**12
        values = (self.lo//unit, -((-self.hi)//unit))
        return '['+', '.join(f'{v//10**12}.{v%10**12:012d}' for v in values)+']'


def number(num, den=1):
    return Interval(num*SCALE//den, -((-num*SCALE)//den))


ZERO, ONE, TWO = map(number, range(3))
A, RHO, EPS, MARGIN = number(241, 1000), number(3, 1000), number(11, 100), number(1, 10000)


def transpose(m):
    return list(zip(*m))


def multiply(x, y):
    return [[sum((a*b for a, b in zip(row, col, strict=True)), ZERO)
             for col in transpose(y)] for row in x]


def sandwich(q, m):
    return multiply(transpose(q), multiply(m, q))


def subtract(x, y):
    return [[a-b for a, b in zip(u, v, strict=True)] for u, v in zip(x, y, strict=True)]


def scalar(x):
    return [[x, ZERO], [ZERO, x]]


def positive(m):
    return ZERO < m[0][0] and m[0][1]*m[1][0] < m[0][0]*m[1][1]


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


@lru_cache(None)
def tone(cents, path):
    result = []
    for i in b.FRAMES:
        phase = b.nominal(i, FREQ[cents], 0 if path == 'bend' else path)
        if path == 'bend':
            phase += b.smooth_phase(i)
        result.append(b.waves(phase))
    return result


@lru_cache(None)
def column(key, axis):
    c, p, start, stop = key or (0, 0, None, None)
    values = []
    for i, pair in zip(b.FRAMES, tone(c, p)):
        gate = 120 if key is None else b.gate(i, start*24, stop*24)
        values.append(b.decay(i)*gate*pair[axis]//(b.T*120))
    return values


@lru_cache(None)
def inner(x, y, count=N):
    a, d = column(*x), column(*y)
    total = sum(a[i]*d[i] for i in range(count))
    # A prefix has zeros on the suffix. Keep N in every denominator.
    centre = number(total, N*b.T*b.T)
    return Interval(centre.lo-PAD, centre.hi+PAD)


def gram(keys, count=N):
    cols = list(product(keys, (0, 1)))
    return [[inner(cols[min(i, j)], cols[max(i, j)], count)
             for i in range(len(cols))] for j in range(len(cols))]


def remove(m, k):
    """Eliminate the first k columns by successive Schur complements."""
    for _ in range(k):
        require(ZERO < m[0][0], "unresolved rank")
        first = [v/m[0][0] for v in m[0][1:]]
        m = [[x-row[0]*v for x, v in zip(row[1:], first)] for row in m[1:]]
    return m


def normalize(m):
    """Coordinates of the orthonormal pair obtained in cosine, sine order."""
    ratio = m[0][1]/m[0][0]
    size = (m[1][1]-ratio*m[0][1]).sqrt()
    return [[ONE/m[0][0].sqrt(), (ZERO-ratio)/size], [ZERO, ONE/size]]


def overlaps(key):
    """Return U' H and the normalizer for U. First remove the low string."""
    g = remove(gram([None, key, BASE]), 2)
    u = normalize([row[:2] for row in g[:2]])
    h = normalize([row[2:] for row in g[2:]])
    cross = [row[2:] for row in g[:2]]
    return multiply(transpose(u), multiply(cross, h)), u


def missing(u, count=N):
    """Gram of the part of U outside the original columns, on a prefix."""
    # The two end times give identical columns up to 175 ms.
    if count < N and b.FRAMES[count-1] > 4200:
        raise ValueError("prefix includes an end ramp")
    bank = BANK if count == N else EARLY
    g = gram([None, *bank, RIVAL], count)
    return sandwich(u, remove(g, len(g)-2))


def check_ring_correction():
    """Two original columns supported in the tail can cancel any old ring."""
    extended = (1, 0, 30, 210)
    g = gram([None, extended, BASE])
    a, d = subtract([row[2:4] for row in g[:2]], [row[4:6] for row in g[:2]])
    require(a[1]*d[0] < a[0]*d[1], "cannot cancel the low pair")


def determinant(m):
    if len(m) == 1:
        return m[0][0]
    total = ZERO
    for j, x in enumerate(m[0]):
        term = x*determinant([r[:j]+r[j+1:] for r in m[1:]])
        total = total-term if j % 2 else total+term
    return total


def check_early_readings():
    """The start differences die at 65 ms. Can they recover both pairs?"""
    early = [(1, p, a, 180) for p in (-170, 0) for a in (30, 60)]
    g = gram([None, *early])
    rows = [r[:2]+r[6:8] for r in g]
    response = subtract(rows[2:4]+rows[6:8], rows[4:6]+rows[8:])
    require(number(3, 10**7) < determinant(response), "unresolved initial phase")


def check_bank(g, u, full, error):
    """Sixteen projection directions suffice. Every menu of 15 misses a pair."""
    check_early_readings()
    early = sandwich(g, missing(u, PILOT))
    small, large = number(68, 100000), number(15406, 100000)
    require(positive(subtract(scalar(small*small), early)), "early loss")
    require(positive(subtract(scalar(large*large), full)), "gain upper bound")
    # Bound sin(pi/32) from above and sin(pi/30) from below using Taylor.
    x, y = number(b.TURN+1, 64*b.T), number(b.TURN, 60*b.T)
    upper_sin, lower_sin = number(9802, 100000), number(10452, 100000)
    require(x-x*x*x/number(6)+x*x*x*x*x/number(120) < upper_sin, "upper angle")
    require(lower_sin < y-y*y*y/number(6), "lower angle")
    half = number(15, 1000)*RHO*RHO
    slack = TWO*A*RHO*(small*small+large*large*upper_sin*upper_sin).sqrt()+half
    require(slack < TWO*EPS*MARGIN, "sixteen directions need a tighter bound")

    # The no-reading centre is within offset of the squared decision midpoint.
    offset = number(52, 10**6)
    middle = EPS*EPS+MARGIN*MARGIN-RHO*RHO+half
    require(positive(subtract(error, scalar((middle-offset)/(A*A)))), "centre low")
    require(positive(subtract(scalar((middle+offset)/(A*A)), error)), "centre high")
    size = TWO*A*RHO*number(153, 1000)
    cutoff = number(9, 10)
    cost = TWO*EPS*MARGIN+half
    require(cost+offset < size*(ONE-cutoff*cutoff).sqrt(), "wide blind angle")
    shift = offset/(size*cutoff)
    require(cost < size*lower_sin*(ONE-shift*shift).sqrt(), "narrow blind angle")
    return slack


def twin_errors(g, f, prefix):
    """Squared errors of the two completions with identical last 1429 samples."""
    d = [[number(6)/number(37).sqrt()], [(ZERO-ONE)/number(37).sqrt()]]
    z = multiply(g, d)
    x = number(-1, 6)
    y = (ONE-x*x).sqrt()

    def response(m):
        length = sandwich(z, m)[0][0].sqrt()
        return [v[0]/length for v in multiply(m, z)]

    common = response(subtract(f, prefix))
    hidden = response(prefix)
    scores = []
    for sign in (ONE, ZERO-ONE):
        square = A*A+RHO*RHO
        for (v,), c, h in zip(z, common, hidden):
            coeff = A*v+RHO*(x*c+sign*y*h)
            square = square-coeff*coeff
        scores.append(square)
    return scores


def check():
    b.check_constants()
    require(F2**1200 < (440*b.T)**1200*2**1702 < (F2+1)**1200, "bad tuning")
    check_ring_correction()
    limit = number(1145, 10000)+RHO
    others = [k for k in MENU if k[3]-k[2] != 150 and k != RIVAL]
    for key in others:
        g, _ = overlaps(key)
        require(positive(subtract(scalar(ONE-limit*limit/(A*A)),
                                  multiply(transpose(g), g))), f"unresolved rival {key}")
    g, u = overlaps(RIVAL)
    f = missing(u)
    require(positive(subtract(scalar(number(3, 100)), f)), "missing energy bound")
    lost = missing(u, N-HISTORY)
    bound = number(1481, 100000)
    require(positive(subtract(scalar(bound*bound), sandwich(g, lost))), "tail bound")
    slack = TWO*RHO*A*bound + number(15, 1000)*RHO*RHO
    require(slack < TWO*EPS*MARGIN, "interval too wide")
    yes, no = twin_errors(g, f, missing(u, N-HISTORY+1))
    require(yes < (EPS-MARGIN)*(EPS-MARGIN), "long note needs to fit")
    require((EPS+MARGIN)*(EPS+MARGIN) < no, "long note needs to fail")

    # For any fixed measurement choose d in the kernel of its response to T.
    gain = number(153, 1000)
    full = sandwich(g, f)
    require(positive(subtract(full, scalar(gain*gain))), "phase rank")
    error = subtract(scalar(ONE), multiply(transpose(g), g))
    shift = TWO*A*RHO*gain
    upper = ((EPS-MARGIN)*(EPS-MARGIN)+shift-RHO*RHO)/(A*A)
    lower = ((EPS+MARGIN)*(EPS+MARGIN)-shift)/(A*A)
    require(positive(subtract(scalar(upper), error)), "fixed reading fit")
    require(positive(subtract(error, scalar(lower))), "fixed reading miss")
    return len(others), slack, yes.sqrt(), no.sqrt(), check_bank(g, u, full, error)


if __name__ == '__main__':
    count, slack, yes, no, live = check()
    print(count, "other wrong-duration candidates above 0.1145 RMS")
    print("One fixed reading fails for some phase")
    print("1430 samples, squared error within", slack.display(), "of the estimate")
    print("1429 samples, indistinguishable RMS errors", yes.display(), no.display())
    print("16 choices at 65 ms, squared error within", live.display(), "of the estimate")
    print("Every bank of 15 fixed rows chosen from the report misses a pair")
