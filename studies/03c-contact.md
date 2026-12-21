# When did the damper touch?

[Play four unisons](../audio/03-contact.wav). Each lasts a second and a half. Listen near one second in the first three. Did one string suddenly start dying away faster? Which string? Could you put your finger on the time, give or take 25 milliseconds?

Suppose the drummer has narrowed the search to 800–1050 ms. The fourth unison comes from another performance. There the player deliberately damps string A early while B keeps ringing. **What would you borrow from that performance?**

[Try placing the contact](../listen.html#t22) · [Run the calculation](../contact.py) · [Check the examples](../tests/test_contact.py)

## Four performances, two questions

In clips 1 and 2 the damper touches A at **975 ms**. Clip 1 has two voices at 440 Hz. Clip 2 gives each string a second partial at 880 Hz. Both partials of A respond to the same touch. Clip 3 repeats the second performance with both strings left to ring.

You get just **49 signed samples of one mixture** in each puzzle. The two pitches in clip 2 have to share those same 49 readings. The ear gets the whole WAV file.

| Clip | Best uninterrupted fit, RMS counts | Possible times on A, ms | Possible times on B, ms |
|---|---:|---:|---:|
| 1 · 440 Hz | 18.99 | 864.7–1050 | 1025.6–1050 |
| 2 · 440 and 880 Hz | 82.92 | 934.4–999.1 | none |
| 3 · ringing control | 0.28 | 1005.6–1050 | 1041.9–1050 |

Allow 25 counts RMS of error. Every time in a listed interval works for some strength. Widen each end by 0.1 ms, staying inside the search window, and every excluded time is impossible in the model below. “None” rules out the whole window. At the start of clip 1, A is loud. By the time the damper touches it, enough of its sound has already gone that **even doing nothing fits**. In clip 3 a late touch can pass for ringing.

Only clip 2 forces a touch and identifies the string. Can we also date it?

![Earlier, gentler damping can fit the same readings as later, firmer damping. The gold band gives the strengths compatible with three readings of clip 4.](../figures/contact.svg)

## How the other performance helps

Call the extra amplitude multiplier per 1/48 second $q$. The stronger the damping, the smaller $q$. Allow anything from 0.50 to 0.80. In the picture each horizontal line shows an interval of possible times for one value of $q$. Most lines overlap. An uncertain strength costs us precision even after we know which string was touched.

Here are the results for **clip 2**. For now assume the extra damping rate switches on instantly. Drift means the absolute difference between the two performances' multipliers. Each row uses the same 49 target readings.

| What we know about $q$ | Times that all fit, ms | Report this time, ms | Best possible worst error, ms |
|---|---:|---:|---:|
| Only the original range | 934.4–999.1 | 966.75 | 32.35–32.45 |
| Three readings from clip 4, drift at most 0.03 | 945.2–995.3 | 970.25 | 25.05–25.15 |
| Same, drift at most 0.02 | 947.0–994.8 | 970.90 | 23.90–24.00 |
| Same, no drift | 950.2–993.6 | 971.90 | 21.70–21.80 |
| Given the exact value $2/3$ | 954.4–991.5 | 972.95 | 18.55–18.65 |

Take the extremes of the feasible times. Any single answer is at least half their separation away from one of them. Their midpoint attains this bound, even if the set has holes. Use the proven inner interval for the lower bound and the widened interval for the upper bound. The reported midpoint is safe to the upper bound. These are guarantees for **this observation** under a bounded error, with no probability distribution on performances.

So a reader who wants a 25 ms guarantee can afford a drift of 0.02. At 0.03 even the best reader can fail. The two tolerances of 25 have different jobs. One is an assumed error budget in recorded amplitude. The other is a question about musical timing.

## What the listener knows

Time is in seconds from the start of each note. At $t_k=0.05+k/48$, $k=0,\ldots,48$, take the signed 16-bit count from a mono 24 kHz recording. That is frame 1200 and every 500th frame thereafter. The listener knows the following free amplitude multipliers per step.

| String | 440 Hz | 880 Hz, when present |
|---|---:|---:|
| A | 0.92 | 0.96 |
| B | 0.98 | 0.99 |

For harmonic $h$ on string $s$ the contribution is

$$
r_{sh}^k \left(a_{sh}\cos(2\pi hk/6)+b_{sh}\sin(2\pi hk/6)\right)D_s(t_k).
$$

The fundamental advances $9+1/6$ cycles per step. Initial phase and level are free for every component, separately in every recording. Either $D_s=1$ throughout for both strings or one string changes at a time $\tau$ in the window. For that string alone,

$$
D_s(t)=q^{48\max(0,t-\tau)}.
$$

The sound is continuous. Its decay rate jumps. The time we seek is the start of that change. The string may remain audible much longer. The model supplies the pitches, labels and natural rates. It assumes independent strings, one possible intervention, a common extra rate across orders and no other source of sound beyond the error allowance.

The [generator](../render.py) uses $q=2/3$ and rounds to the nearest count. An 8 ms fade at either end stays outside the measurements. There is no added random noise. The allowance is deliberately larger than rounding. In clip 1 the initial amplitudes are 10000 and 3500. In clip 2 each is split in proportions 0.8 and 0.6 between the orders. This keeps the sum of squared starting amplitudes per string fixed. Recorded energy can change because the upper modes last longer and have their own phases. This example shows what one informative partial can do. Adding a partial need not help in general.

## Three readings that cancel the other string

In clip 4 we know that A has reached its final damping rate and B still rings freely. The 440 Hz pair is all we hear in this performance. Take the counts at 175, 237.5 and 300 ms. They are

$$
y=(5873,-3360,2662).
$$

The spacing of three steps is 27½ cycles. Each voice reverses sign and scales by a constant. Write $z=(0.92q)^3$ and $s=0.98^3$. Regardless of the two phases, levels and earlier contact time, the noiseless readings have the form

$$
y_i=a(-z)^i+b(-s)^i,\qquad i=0,1,2.
$$

Any two consecutive readings fit every allowed $q$ because the two ratios differ. With three, first form $y_{i+1}+s y_i$. B disappears. In perfect data the two differences have ratio $-z$ unless the remaining voice vanishes at these phases.

With errors, avoid dividing by a possibly small number. The two geometric sequences span the plane perpendicular to $n=(sz,s+z,1)$. Distance to that plane gives the exact test for a separate 25-count RMS allowance across the three readings,

$$
(n^\top y)^2\le 3\cdot25^2\,n^\top n.
$$

This is quadratic in $z$. Subtraction of the right side gives a positive value at both ends of the allowed range and a negative value inside. Bisection encloses the two crossings. Every $q$ in $[0.635980,0.695969]$ works and none outside $[0.635979,0.695970]$ works. Enlarge both intervals by the permitted drift and intersect with the original range before fitting clip 2. The only quantity carried between performances is a constraint on $q$.

## What if the damper takes time to press down?

Allow the extra decay **rate** to rise linearly from zero to its final value over $w$ steps. After $x$ steps since first touch, the accumulated loss in the exponent of $q$ is

$$
L_w(x)=\begin{cases}
0 & x\le 0,\\
x^2/(2w) & 0<x<w,\\
x-w/2 & x\ge w.
\end{cases}
$$

Integrate the ramp to get the middle expression. Once the rate has settled, this is exactly the loss from an instantaneous change **halfway through the press**. If no observation falls inside the ramp, no number of later readings can distinguish those histories with the same levels and phases. This remains true across any number of partials sharing that law.

For clip 2 even **zero drift** now leaves two feasible histories more than 52 ms apart.

* A 1 ms rise from 993 to 994 ms contains no reading. Use the instantaneous solution at 993.5 ms with $q=0.635980$.
* A 20 ms rise starts at $940+5/6$ ms with $q=(275/276)^{100}$. There is a reading during the rise. The explicit waveform below misses by only 24.17 counts RMS.

Both multipliers fit clip 4. They differ between explanations, and each explanation uses one multiplier for both performances. The early calibration touch at 150 ms can finish either rise before 175 ms. The resulting level at the first calibration sample is free.

To reproduce the second witness use the quadratures $2\cos$ and $2\sin/\sqrt{3}$ in place of cosine and sine. In order A1, B1, A2, B2 use coefficient pairs $(3272,-32)$, $(1275,-663)$, $(724,-4457)$ and $(1007,295)$. At sample 43 the rise is 0.24 steps old and lasts 0.96 steps in total. The exponent there is 0.03. At subsequent samples it is $k-43-0.24$. This gives integer exponents on the base $275/276$, so `ramp_witness` checks the error with rational arithmetic.

The first touches differ by $52+1/6$ ms. Even their midpoint misses each by $26+1/12$ ms. No estimate can guarantee 25 ms accuracy for **first touch** in this larger model. A transcriber may want the effective change time, first touch, key release or an audible ending. Those are four different targets.

## Where would you take one more reading?

Try a separate [measurement choice](06-design.md). Give the listener the exact levels, phases and $q=2/3$ of clip 2. Compare the recorded step at 975 ms with a 20 ms rise from 965 to 985 ms. Both have the same effective change time. Which single sample best distinguishes the two?

Measure $u$ in steps from the midpoint, set $w=0.96$ steps and write $x_+=\max(x,0)$. Subtract the step's loss from the ramp's. The extra exponent is

$$
L_w(u+w/2)-u_+=\frac{(w-2|u|)_+^2}{8w}.
$$

The extra exponent $E$ peaks at the midpoint. But the difference in the **mixture** also depends on where A is in its vibration. Multiply A's freely ringing sample by $q^{u_+}(1-q^E)$. B cancels. Scanning the 481 frames from first touch through the end of the rise gives these absolute differences before rounding.

| Reading | Frame in clip 2 | Time, ms | Difference, counts |
|---|---:|---:|---:|
| Only one of the original 49 inside the rise | 23200 | 966.667 | 0.742 |
| Best on the 24 kHz grid | 23395 | 974.792 | 46.231 |
| Midpoint | 23400 | 975.000 | 18.955 |

With a separate error allowance of **20 counts** on one real reading, frame 23395 guarantees a decision. The two predictions are more than 40 counts apart. The midpoint fails that test. This is a choice between two fixed waveforms, with a different error rule from the 49-sample fit.

**Even between frames**, a 25-count allowance per reading can hide the entire difference. Before 965 ms and after 985 ms the sounds agree. During the rise the free amplitudes of A sum to at most $8000(0.92)^{48t}+6000(0.96)^{48t}$, decreasing with time $t$ in seconds. Split the rise at 974.5 ms.

* Up to the split the sum is below 1075 counts and the extra exponent at most $0.1083$. The difference is below $1075(1-q^{0.1083})<50$ counts.
* From the split the sum is below 1051 and the extra exponent at most $w/8=0.12$. Even $1051(1-q^{0.12})<50$ counts.

The pointwise average of the two waveforms is therefore a possible observation of either, however many readings we take. The [tests](../tests/test_contact.py) check these inequalities by raising rational numbers to integer powers. The frame comparison uses floating point and checks the rounded step against the WAV.

### How short a press can one reading detect?

Keep the known phases, levels, multiplier and midpoint. Now the rise could last **any duration up to 20 ms**. We have to pick one frame before we know that duration. Can we still tell the rise from a step?

At offset $u$, let $M$ be the absolute contribution of A under the step. With error at most $\epsilon$ counts on the reading, the two predictions need to differ by **more than** $2\epsilon$. At equality their average fits both. If $M\le 2\epsilon$, skip this frame. Otherwise the test is

$$
M(1-q^E)>2\epsilon
\quad\Longleftrightarrow\quad
E>e=\frac{\log(1-2\epsilon/M)}{\log q}.
$$

Write $d=|u|$. For $w\le 2d$ the frame misses the rise. Beyond that, $E=(w-2d)^2/(8w)$ increases with $w$. Solving the quadratic and taking the root at or above $2d$ gives a threshold in steps,

$$
w>2d+4e+4\sqrt{e(e+d)}.
$$

Choose the frame with the smallest threshold. **That same frame works for every longer rise** in the allowed range. In the ideal case of a noiseless reading at the midpoint, dividing A's observed contribution by its nonzero step prediction gives $R=q^{w/8}$. Then $w=8\log(R)/\log(q)$ even recovers the duration.

For $\epsilon=20$ counts, the numerical minimum over the 481 frames is about **17.3615 ms** at frame **23395**. The [tests](../tests/test_contact.py) also compare the waveforms directly. At 17.3 ms the largest gap is 39.854 counts, too small at every frame. At 17.4 ms the gap at the chosen frame reaches 40.091 counts. This calculation relies on the known waveform of A. The 49-reading listener has to infer its phases and levels.

## Checking every time between samples

Fix a string and a gap $t_j\le\tau\le t_{j+1}$, for $j=36,\ldots,47$. Set

$$
v=q^{48(t_{j+1}-\tau)},\qquad q\le v\le 1.
$$

The first affected reading has multiplier $v$, then $vq,vq^2,\ldots$. In the final gap only $v$ is observed. An entire curve of strengths and times therefore gives identical readings even with perfect data. Contact at the last sample always agrees with uninterrupted ringing.

For fixed $(q,v)$ collect the columns for the unknown amplitudes into $X$. The rows before the change already have full column rank, checked by their Gram determinant. For $N=49$ readings and allowance $\sigma$, form

$$
P(q,v)=\det\begin{pmatrix}
X^\top X & X^\top y\\
y^\top X & y^\top y-N\sigma^2
\end{pmatrix}.
$$

Eliminating the last row against the preceding rows gives

$$
P=\det(X^\top X)\left(\min_c\|Xc-y\|^2-N\sigma^2\right).
$$

Thus **some** choice of levels and phases fits exactly when $P\le 0$. This elimination is the idea behind [variable projection](https://doi.org/10.1088/0266-5611/19/2/201). Here it gives a polynomial sign test.

**Degree bound.** Suppose $m=48-j$ rows follow the gap's left endpoint. Let $d$ be the smaller of $m$ and the number of columns on the affected string. Then

$$
\deg_v P\le 2d,\qquad \deg_q P\le d(2m-d-1).
$$

Expand $P$ as the Gram determinant of $[X\ y]$ minus $N\sigma^2$ times that of $X$. By Cauchy–Binet each Gram determinant is a sum of squared minors. In one term of a minor at most $d$ moving columns can contribute factors from distinct affected rows. Each such factor supplies one $v$. Their largest possible total power of $q$ is $(m-1)+\cdots+(m-d)$. Squaring doubles both bounds.

With strength known, continuous timing in a gap costs at most a quartic for one affected frequency and degree eight for two, however many unaffected voices are fitted alongside them. Full rank and the specified damping law matter here.

### How to audit the bounds

Run `python3 contact.py` from the project root. The [program](../contact.py) reads the WAV counts. The [tests](../tests/test_contact.py) independently fit ordinary trigonometric columns by QR at selected points.

1. Scale the two quadratures as in the ramp witness. Their samples repeat integer patterns. Clear the free decay denominators by scaling whole columns. This changes the determinant by a positive factor. Evaluate at enough integer arguments to interpolate the polynomial exactly using the degree bounds. These arguments need not be physical damping strengths.
2. In each gap convert the polynomial to [Bernstein form](https://interval.louisiana.edu/reliable-computing-journal/volume-14/reliable-computing-14-pp-117-137.pdf#page=6). The basis functions are nonnegative and sum to one, so their coefficients bound the values throughout a rectangle. Subdivide to refine the bounds.
3. For the **inner** intervals fix a few admissible strengths. Keep stretches where every coefficient is nonpositive. Convert to times, round inwards to tenths of a millisecond and take the union. Every time retained has a witness. The strength may vary with time.
4. For the **outer** intervals widen each end by one tick and check the entire continuous domain. Discard rectangles below $v=q$, rectangles with all coefficients positive and rectangles whose physical times already lie in the outer intervals. Otherwise bisect. If a region cannot be settled the program raises an error. An isolated zero missed by the inner procedure cannot silently become a proof of impossibility.

The clock $\tau=t_{j+1}-\log(v)/(48\log(q))$ increases with $v$ and decreases with $q$. Corners and the diagonal therefore bound the times in each rectangle. For a rational tick $T$ in the gap write $48(t_{j+1}-T)=a/b$. Compare $v^b$ with $q^a$ exactly. Floating point logarithms only suggest a starting tick. The thin strips between inner and outer bounds are left undecided.

## What if we have to infer the phases?

[Which two samples would you keep?](03d-phase.md) takes away knowledge of the phases and levels. Try subtracting the mixture four cycles earlier.

## When damping A also changes B

In [the coupled experiment](02c-damper.md) the strings share a moving bridge. Damping one string changes every mode. There we supply the contact time and ask which string was touched, and on which instrument.

## Where the model might break

* A small pitch error spoils exact sign reversal. How many nearby samples would let us bound the leftover contribution of B without a prior bound on its level?
* What can an earlier passage tell us about the shape of the press as well as the final rate? A measurement during the rise has a different job from a better measurement of the tail.
* Can a drummer's timing constraint distinguish two physical histories if both put the effective change on the beat? Which event would an independent listener mark?

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Fading unison](03b-overlap.md) · [Album constraints](05b-joint.md) · [Index](../README.md)
