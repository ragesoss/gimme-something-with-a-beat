# Two readings for the beat, three for the damper

[Place any two readings](../listen.html#sparse) · [Hear the notes](../audio/02-calibration.wav) · [Run the proof](../sparse_reads.py)

The recorder kept fourteen rather uncertain readings of a piano note. It can go back for a cleaner copy of a few of them. How many should we ask for?

**Two are enough to put the press on the right side of the beat. Three are enough to recover the damping ranges.** On the [twenty-note album](02h-variation.md#an-album-we-can-check) both numbers are the smallest possible for those tasks, even if the listener can move the probes anywhere in the note and choose the next position after hearing the previous answer.

Listen to notes **2 and 4** in the file. The first of these softer notes gets a late press with a weak damper. The second gets an early press with a stronger one. Both can produce exactly the same ordinary report. Here is what to ask for in the cleaner copy, counting from the strike at 24 kHz.

| Frame | Time, ms | Ordinary report | Cleaner note 2 | Cleaner note 4 |
|---:|---:|---:|---:|---:|
| 10432 | 434.667 | 7867 | 7811 | 7922 |
| 32550 | 1356.250 | −6320 | −6361 | −6279 |
| 55350 | 2306.250 | −2 | 43 | −47 |

Notice the first reading. It comes nearly half a second before the damper can touch anything. It helps constrain how the hammer set the strings in motion. On note 2 the first two corrections to the ordinary report are −56 and −41. On note 4 they are +55 and +41. In each case the third correction runs the other way.

## What we can tell from the replies

Keep the fourteen ordinary counts with their allowance of 25 counts RMS. Give the cleaner readings their own **five counts RMS**, including rounding, shared across however many we request. Both reports must come from the very same performance. The errors can conspire. No averaging or independence is assumed.

Use the [full bridge model](02g-calibration.md#what-goes-from-track-to-track). The listener can choose either instrument, vary the tuning within the stated limits, take either natural loss profile and strike the three strings independently with initial velocities between 10000 and 18000. The middle string meets the damper in a step or a 20 ms rise. Its midpoint is anywhere from 900 to 1100 ms and its final extra loss $\gamma$ anywhere from 4 to 12 per second.

Take each of [the forty generated performances](02h-variation.md#an-album-we-can-check), two alternatives in each of twenty slots. Use the cleaner answers obtained by rounding its own bridge velocity. Allow **every** history fitting the ordinary report and those cleaner answers, including histories outside the forty examples.

| Replies | First two cleaner readings give | With the third we also get |
|---|---|---|
| L, including note 2 | Midpoint after 1030 ms, up to 1100 ms | $4\le\gamma<4.135$ |
| E, including note 4 | Midpoint from 900 ms to before 960 ms | $5.035<\gamma<5.29$ |

Guess **1065 ms** for L and **930 ms** for E. The corresponding worst errors are at most 35 and 30 ms. Both first touch and midpoint are on the indicated side of the beat. The midpoint bounds hold with the pair alone and with the three readings sharing the larger total squared error budget.

These conclusions concern the indicated reports. Another allowed error pattern might leave the reader undecided. The same results hold if each cleaner reading has its own absolute five-count limit. That rule implies the RMS limit, and the counterexamples below meet the individual limits too.

### Try it by hand

For these ordinary counts only, subtract 7867 and −6320 from the two cleaner answers, respectively. Call the corrections $x$ and $y$. With just the pair we can use the following sufficient tests.

* If $0.795451x+0.898250y<-77.82$, the midpoint is later than 1030 ms.
* If $0.715259x+0.892530y>68.64$, the midpoint is earlier than 960 ms.

For example note 2 scores about −81.37 on the first test. The inequalities use the whole ordinary report through their thresholds. The derivation below also checks the third reading, where one of the margins is particularly close.

Try the full reader from the project directory.

~~~python
from calibration import TARGET
from sparse_reads import read

for answers in ((7811, -6361, 43), (7922, -6279, -47)):
    print(read(TARGET, answers[:2]))
    print(read(TARGET, answers))
~~~

The result gives two enclosures, first the midpoint in milliseconds, then the extra loss per second. A tightened endpoint is excluded. The ordinary report already rules out strengths at or above 5.29. On unfamiliar data these tests can return wide intervals. A fit still has to exist.

## Can a single reading beat the pair?

Offer the listener an even better bargain. Name any one of the **60,000 frames** of the 2.5 second note, including the moment the string meets the damper. Get the **exact, unrounded** bridge velocity before any playback fades.

Take note 2. For every choice of frame there is a performance with a sudden press at **999 ms** that agrees exactly there and fits the fourteen ordinary counts. The original has a sudden press at **1100 ms**. One perfect reading can leave the side of the beat in doubt and force at least **50.5 ms** of worst-case error.

How can so many different questions have convincing wrong answers? Use eight pairs of hammer strikes. Within each pair the instrument, tuning, damper strength and press time are fixed. Both strikes fit the ordinary report. If the two predictions bracket the answer at the chosen frame, interpolate the three hammer velocities by the same fraction. The whole motion is linear in those velocities. The hammer box and the ordinary error ball are convex, so the interpolated strike still fits.

After checking the eight pairs in [the program](../sparse_reads.py), the numbers of frames still waiting for a bracket are

~~~text
18816   5437   2421   768   315   20   1   0
~~~

Frame zero always gives zero. The rival is allowed to depend on which frame was requested. A second question can catch a rival that would have been perfect for the first.

## Can a better pair also settle the strength?

[Try any pair against the rivals](../listen.html#sparse). Begin with frames 10432 and 32550 on note 2. The nearest of the 67 rivals in the exercise presses at 1090 ms with strength **4.14**, just outside the L range. Its predictions are about 7810.60 and −6361.12. They miss the cleaner replies by only 0.30 counts RMS. The timing conclusion stands.

Now add frame 55350. This rival predicts about 14.13 where we got 43. The closest rival among the 67 changes, but even that one misses by more than **10.37 counts RMS** across the three. The continuous calculation below excludes *all* rivals at or above 4.135 for this triple.

What if we had placed the first two readings differently? Keep note 2 and return its nearest whole count wherever the listener asks. Every ordered pair of frames admits at least one of those 67 performances. Each fits the ordinary report and matches **both** cleaner answers to within five counts apiece. This covers repeated frames and questions inside the press as well.

There is a short way to check all **3,600,000,000** ordered pairs. For each rival mark the frames where its raw prediction differs from the original by less than 4.49 counts. For each possible first frame, keep just the rivals marked there. Take the union of their marks. The program checks that the union contains every possible second frame. Each set of marks takes 60,000 bits. Rounding the original costs at most half a count, leaving room for arithmetic error.

The [other three-strings experiment](03i-adaptive.md) gained a great deal by letting the first answers guide the last question. Here the first reply is fixed by the original motion. Whichever second frame that reply leads to, a single rival explains both answers. A listener cannot escape the bound by choosing adaptively.

## What it costs to check the album

Under the [twelve-check rule](02h-variation.md#when-twelve-checks-suffice), the ordinary fourteen counts on each note are already in hand. To check the **side of the beat**, make the claim only if the twelve inspected notes all give the same side. To check the **strength range**, require all twelve to be in the same band as before.

| Claim about at least eighteen of twenty notes | Additional cleaner counts per inspected note | Total for twelve |
|---|---:|---:|
| Same side of the beat | 2 | 24 |
| Same strength band | 3 | 36 |
| Previous full cleaner copy | 14 | 168 |

The same random sampling argument applies to either pair of disjoint classes. With a uniform sample of twelve distinct notes chosen once, the chance of issuing a false claim is at most $14/285$, about 4.91%, including draws on which we withhold judgement. The single-note lower bounds above concern classifying a note by itself. The totals describe this particular album procedure. We haven't optimised every possible way of sharing measurements across notes.

<details>
<summary>How to verify the continuous exclusions</summary>

Run `python3 calibration.py` to verify the ordinary PROFILE cut, then `python3 sparse_reads.py`. See [the reader and checks](../sparse_reads.py), [the numerical rival list](../sparse_fits.js) and [the tests](../tests/test_sparse_reads.py).

### Give each report its own error budget

Let $p$ be the fourteen ideal predictions. The ordinary counts are $a$ and the cleaner counts are $b$ at $m$ positions selected by a matrix $P$. Then

$$
\|a-p\|_2\le25\sqrt{14},\qquad
\|b-Pp\|_2\le5\sqrt m.
$$

For any two weight vectors $w,z$ the underlying score $(w+P^\top z)^\top p$ is at most

$$
w^\top a+z^\top b+25\sqrt{14}\,\|w\|_2+5\sqrt m\,\|z\|_2.
$$

Look for a region where the underlying score must exceed a fixed cut. If this measured upper bound is smaller, the whole region is impossible. The two error terms add even though some frames occur in both reports. When using the timing scores on a triple the third cleaner weight is zero, but $m$ is still three.

The code stores $w+P^\top z$ and $z$, each scaled by a million. Subtract the cleaner weights at their positions to recover $w$. If the gap to the cut is $g$ and the squared error allowances in the score are $X,Y$, check $g>0$, $g^2>X+Y$ and $(g^2-X-Y)^2>4XY$. These are exact rational comparisons.

For the by-hand test write $b=Pa+(x,y)^\top$. Move the combined score on $a$ and both error allowances to the other side of the cut. For LATE this gives a threshold of about $-77.81712$ on the weighted corrections. For EARLY reverse the sign to get about $68.63555$. The two displayed thresholds above round inwards.

### What each row rules out

The score search used distances to convex hulls of sampled predictions, varying the relative weight of the two error budgets. Integer weights from that search are checked independently over the continuous model. The published examples and the weights were developed together.

PROFILE on the ordinary counts excludes both loss profiles on B and common loss on A. All rows below cover A with unequal losses, both press shapes, the entire hammer box and the full tuning interval unless further limited. Strengths are in inverse seconds, midpoints in milliseconds. Values in the last column are rounded down.

| Score | Strengths | Midpoints | Spread deviation | Cut | Lower bound on noiseless score |
|---|---|---|---|---:|---:|
| CEILING | 5.29–12 | 900–1100 | All | 7 | 7.147 |
| LATE | 4–5.29 | 900–1030 | All | 77.2 | 77.261 |
| EARLY | 4–5.29 | 960–1100 | All | 27 | 27.165 |
| LIGHT | 4.135–5.29 | 900–1100 | All | 1014 | 1014.648 |
| LONG | 4–5.035 | 910–1100 | All | 2 | 2.489 |
| SHORT | 4–4.98 | 900–910 | All | 3 | 3.782 |
| LOW | 4.98–5.035 | 900–910 | −0.004 to 0.001 | 1.7 | 1.817 |
| MIDDLE | 4.98–5.035 | 900–910 | 0.001 to 0.002 | 1.25 | 1.257 |
| HIGH | 4.98–5.035 | 900–910 | 0.002 to 0.004 | 0 | 0.209 |

CEILING uses only the ordinary readings. LATE and EARLY use the first two cleaner counts as well. LIGHT excludes the rest of the unwanted strengths for L. The final five rows together exclude the low strengths for E. MIDDLE needs the closest check. Over all twenty E triples the largest measured upper bound there is below 1.240.

Use the [three cubic interpolations and error bounds](02g-calibration.md) on strength, midpoint and spread. In each region form the combined score on the exact motion and convert to Bernstein controls. Minimise each control over the hammer box and pay for interpolation and arithmetic before comparing to the cut. On a smaller spread interval the old allowance for the whole spread is conservative. MIDDLE uses a half-frame step between interpolation nodes over ten milliseconds. These fractional positions are possible press times, never extra observations. Each computation still has fewer than 3000 propagation steps.

### Arithmetic for the counterexamples

For each constant-motion segment form blocks of 240 consecutive sensor rows. Advance the state by a whole block at a time and use the corresponding shorter step at the end of a segment. No block crosses a press. This keeps each prediction path below 500 fixed-point transitions. The [transition error bounds](02f-before.md#how-to-guarantee-82-ms) give less than $10^{-6}$ count per prediction, since $1.01\cdot31200((1+2\cdot10^{-14})^{500}-1)<10^{-6}$. The one-reading check requires a bracket with at least 0.0001 count to spare on each side. The two-reading check allows 0.01 count for numerical error. Each alternative also passes the ordinary RMS test with its own 0.001 count padding.

The candidate list came from searching for strikes that fit the ordinary answers, then adding fits for pairs that still lacked a rival. There is no claim that 67 is the shortest list. The browser evaluates the motions separately using floating point. The fixed-point verification reads the same integer data.

</details>

## What could change the count?

A pair can certify timing while leaving a rival just above the required strength limit. Would a little more precision on two readings buy back the third? Or could we widen the two strength bands a little and still give the listener useful bounds on variation across the album?

[When three readings beat fourteen](02j-precision.md) checks every subset of the original fourteen positions. Even two exact readings there can leave strength in doubt. Three, five and six readings tolerate the most error for three different questions.

*Research note developed with OpenAI Codex. The bridge motions and recording errors are synthetic. The listening example is reused from Study 2g.*

[The twenty-note album](02h-variation.md) · [Choosing a later reading](03i-adaptive.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
