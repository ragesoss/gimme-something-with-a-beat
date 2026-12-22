# Three frames in the tail

[Move the second reading](../listen.html#late) · [Hear notes 2 and 4](../audio/02-calibration.wav) · [Run the checks](../late_pair.py)

How hard did the damper press? We kept fourteen noisy readings of a piano note. [Even a perfect second look at any two of those readings](02j-precision.md#can-better-precision-save-the-third-reading-for-strength) can leave us in doubt. This time the whole waveform is available.

**Two extra readings are enough.** Take the first about a fifth of a second after the last possible damper movement. Take the second with nine milliseconds left in the note.

| Frame from the strike | Time in ms | Note 2 | Note 4 |
|---:|---:|---:|---:|
| 31667 | 1319.458 | −3055.402 | −3030.410 |
| 59785 | 2491.042 | 1561.009 | 1631.549 |

These are signed bridge velocities in counts, displayed to three decimals. Count frames from zero at 24 kHz. Both readings come before the playback fade. We choose the pair in advance.

Keep the same ordinary report at 25 counts root mean square (RMS) error. For each of the [forty performances](02h-variation.md#an-album-we-can-check), read the two exact velocities from **that same motion**. Now try to explain both reports any way the [coupled bridge model](02g-calibration.md#what-goes-from-track-to-track) permits.

| Whose replies? | Final extra damping, per second | Midpoint of press |
|---|---|---|
| L, including note 2 | $4\le\gamma<4.135$ | After 1030 ms through 1100 ms |
| E, including note 4 | $5.035<\gamma<5.29$ | From 900 ms to before 960 ms |

Every compatible performance satisfies both bounds in its row. Estimate 1065 ms for L and 930 ms for E. The worst errors are at most 35 and 30 ms. Even first touch is on the indicated side of the one-second beat.

**One perfect reading can fail anywhere.** The [matching strikes at 999 ms](02i-sparse.md#can-a-single-reading-beat-the-pair) all have strengths of at least 4.2. At each of the 60,000 frames one can match note 2 exactly while fitting the ordinary report. So two is the minimum for these questions.

## The cost of one frame

Keep 31667. Move the second reading through the last two milliseconds before the fade.

| Second frame | Can we identify the damping range? |
|---|---|
| 59760–59783 | No. A different strength can give the very same two answers on note 2. |
| **59784–59786** | **Yes, for all forty performances.** |
| 59787–59807 | No. Again there is an exact match on note 2. |

Step from **59784 to 59783**, just 41.7 microseconds earlier. Note 2 has a sudden press at 1100 ms with strength 4. Try a sudden press at **1087 ms** with strength **4.135**. This is the very first value outside the required range. Increase the half-spread parameter by 0.00025 and strike the three strings with velocities about (10006.6254, 10047.8697, 10151.8005).

| Frame | Note 2 | Rival |
|---:|---:|---:|
| 31667 | −3055.402 | −3055.402 |
| 59783 | 1191.411 | 1191.411 |
| 59785 | 1561.009 | 1567.776 |

The rival fits the ordinary report within 24.88 counts RMS. The displayed strike is rounded. The construction below gives an **exact** match at the first two positions. Two frames farther on, the velocities already differ by nearly seven counts.

With 31667 fixed, a list of just [28 pairs of strikes](../late_strikes.js) rules out **59,856 of the 60,000** choices for the other reading, including zero and a repeat. Every survivor lies between 58284 and 59978. We've settled three of those 144 in favour of the listener. The other 141 are open here. This count includes the entire motion before playback edits.

## Why the two readings work together

Call the two velocities at 31667 and 59785 $x$ and $y$. For our ordinary report, with perfect new readings, try either test.

* If $0.540390x+0.831327y<-351.306$, the strength is below 4.135.
* If $0.584971x+0.804247y>-463.587$, the strength is above 5.035 and below 5.29.

Across the twenty L strikes, $x$ increases by 3.68 counts while $y$ falls by 2.34. The changes nearly cancel in the first sum. It stays between −353.43 and −353.37. Across the twenty E strikes, the second sum stays between −460.87 and −460.24. The ordinary readings enter both thresholds. They do much of the work of restricting what the strings could have been doing.

The hard part is excluding other explanations. We allow either piano, either natural loss profile, a change in half-spread from −0.004 to +0.004 and three independent hammer velocities from 10000 to 18000. The damper acts on the middle string in a step or a 20 ms rise. Its midpoint can be anywhere from 900 to 1100 ms and its strength anywhere from 4 to 12 per second. The two tests have to work against this entire family, including performances outside the forty.

## How accurate must the readings be?

Give the pair its own RMS error allowance, including rounding. Keep 31667 and 59785.

| Second report | What we can guarantee on all forty |
|---|---|
| The rounded velocities, with 1.13 counts RMS allowed | Strength range and side of the beat for the midpoint |
| Any replies within 0.73 counts RMS of the true pair | Strength range and side of the beat for the midpoint |
| Any replies within 0.08 counts RMS of the true pair | Strength range and the tighter timing windows |

In the first row the integers are fixed. In the other rows the answers themselves may vary, and each proposed explanation gets the same allowance. No independence assumption is needed. The last row allows real replies. Ordinary rounding alone can cost more than that.

The audio gives **(−3055, 1561)** on note 2 and **(−3030, 1632)** on note 4. Try those rounded pairs in the reader.

~~~python
from calibration import TARGET
from late_pair import read

for pair in ((-3055, 1561), (-3030, 1632)):
    strength, midpoint = read(TARGET, pair, "1.13")
    print(tuple(map(float, strength)), midpoint)
~~~

At **0.91 counts RMS** a moving reply can defeat this pair. Take L in slot 20. On piano A with the same unequal losses, try a step at 1027.19956 ms, strength 4.1351, half-spread change −0.0000657572 and strike (10000, 10092.658947, 10111.643911). Both fit the ordinary counts. Both can give **(−3053, 1561)**, with errors below 0.908 and 0.768 counts RMS respectively.

This brackets the tolerance of our chosen pair. The best pair for noisy answers remains open. At [five counts RMS](02i-sparse.md), even choosing the second frame after hearing the first can fail to settle strength.

<details>
<summary>How to check a success and construct an exact rival</summary>

Run `python3 calibration.py`, `python3 sparse_reads.py` and `python3 late_pair.py` from the project directory. See [the new checks](../late_pair.py), [strike data](../late_strikes.js) and [tests](../tests/test_late_pair.py). We looked for late frames where weighted sums separated sampled strikes near the strength limits. We chose the examples and scores together. Verification uses the continuous equations.

### Excluding a region

The ordinary PROFILE and CEILING checks already leave only A with unequal losses and $\gamma<5.29$. Let $a$ be the fourteen ordinary replies in [Study 2g order](../calibration.py), $b$ the new pair and $r$ its RMS allowance. Write $w,z$ for the first fourteen and last two weights in each row of [the reader](../late_pair.py), divided by a million. The ideal weighted sum on any compatible motion is at most

$$
w^\top a+z^\top b+25\sqrt{14}\|w\|_2+r\sqrt{2}\|z\|_2.
$$

Compare that bound with the row's cut using [two exact squarings](02i-sparse.md#give-each-report-its-own-error-budget). A smaller value rules out the entire region below. The two tests by hand use $r=0$, move the ordinary terms to the other side and round the thresholds inwards.

| Second frame | Strengths excluded | Midpoints excluded, ms | Cut | Verified minimum exceeds |
|---:|---|---|---:|---:|
| 59784 | 4.135–5.29 | 900–1100 | 122.786 | 122.7861 |
| 59784 | 4–5.035 | 900–1100 | 25.125 | 25.1255 |
| 59785 | 4.135–5.29 | 900–1100 | 241.717 | 241.7174 |
| 59785 | 4–5.035 | 900–1100 | 28.566 | 28.5667 |
| 59786 | 4.135–5.29 | 900–1100 | 218.904 | 218.9049 |
| 59786 | 4–5.035 | 900–1100 | 31.533 | 31.5337 |
| 59785 | 4–4.135 | 900–1030 | 9.473 | 9.4738 |
| 59785 | 5.035–5.29 | 960–1100 | 10.319 | 10.3198 |

Each row covers the product of its two closed intervals. Use the last two rows only after obtaining the corresponding strength bound. When only strength is settled, the LATER and EARLIER checks from [Study 2g](02g-calibration.md) still put the midpoint on the right side of the beat.

For each row, [propagate the extra observations](../before.py) from the first tail frame, splitting delays longer than 26400 frames. Use [cubic interpolation in strength, midpoint and spread](02g-calibration.md), minimise each Bernstein control over the hammer box for each law, and pay the same error allowances. Two details change with the longer observation window.

1. With sixteen weights we check their absolute sum directly. It is at most 3.74, so $1.01\cdot31200\cdot3.74<118000$ still covers the score. The spread interpolation error through 2.5 seconds is at most $118000(1.01\pi\cdot2.5\cdot0.008)^4/(24\cdot81)<0.001$.
2. Split the finest time grids so each path uses at most 2400 grid increments and fewer than 3000 transitions in all. The arithmetic allowance remains 0.01 count.

For the moving guarantees, centre the check on the computed true pair and allow $2r+0.001$. One radius pays for the reply, another for a fit to that reply. This works even for strikes **continuously interpolated between the first and last slots** within either family. At fixed press, tuning and losses, the predictions are linear in the strike. The ordinary error ball is convex and the upper bound for each score is affine in the true pair. Checking the endpoints therefore suffices for these guarantees. The fixed rounded replies are checked separately on all forty.

### Constructing the matching strike

Start with note 2. For each line of the strike data, use two step performances with the same midpoint, tuning and strength 4.135. For each strike independently, shift the low string's velocity by $\pm0.000020$. Both ends fit the ordinary report with the 0.001 RMS arithmetic padding. At 31667 they straddle note 2's velocity by more than 0.000002 count on each side. Linearity gives an intermediate strike matching the first velocity exactly. Convexity keeps that strike inside the hammer box and the ordinary error ball.

The correction changes any other velocity by at most $1.01\cdot0.000020$ by energy contraction. Each [fixed-point trace](02i-sparse.md) costs less than $10^{-6}$ count per prediction, for both rival and target. So if the two uncorrected predictions straddle the second target by more than 0.000025 count on both sides, the corrected pair still straddles it. Mix the **two corrected strikes** until the second reading agrees too. This preserves the first match, the press and the ordinary fit. Frame zero and a repeat need only the first correction.

The browser reconstructs the strikes in floating point for display. The proof checks the strict brackets independently, before any display rounding.

</details>

## Where would you look next?

In the [three-strings duration experiment](03l-choosing.md), using two replies to choose eight more saves sixteen readings over [a fixed schedule](03k-minimum.md) at seven counts of error per reading. Here the two probes already settle the exact question. With noise, how much could we gain by letting the first velocity choose the second frame?

[Read the tail first](02l-look-back.md) shows a gain of at least 0.14 counts RMS over every fixed pair for strength. For duration, the [eight-reading listener](03n-eight.md) now saves eighteen readings.

*Research note developed with OpenAI Codex. All motions and reports are synthetic. The recording is reused from Study 2g.*

[When three readings beat fourteen](02j-precision.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
