# When three readings beat fourteen

[Change the error allowance](../listen.html#precision) · [Hear notes 2 and 4](../audio/02-calibration.wav) · [Run the checks](../precision.py)

A second copy of a piano note has turned up. It can give us the bridge velocity again at any of the fourteen instants on our first copy. Which readings should we ask for? How accurate must they be?

**For the side of the beat, ask for three readings. For a narrower time window, ask for five. For the strength of the damper, ask for six.** These counts tolerate the largest error in the second report among all fixed subsets of the fourteen positions. The exact tolerances are still open, within the intervals below.

| What we want to know | Best count | One choice works at | Every choice can fail at |
|---|---:|---:|---:|
| Was the midpoint before or after the one-second beat? | 3 | 26.73 | 27.54 |
| Was it before 960 ms or after 1030 ms? | 5 | 16.54 | 17.24 |
| Which of the two damping ranges contains the strength? | 6 | 7.47 | 7.58 |

Errors are in counts RMS, including rounding. This table keeps the rounded answers fixed. [Allowing the answers themselves to move](02j-precision.md#what-if-the-answers-can-move) gives the same three winning counts at about half the error allowance. Each row asks **one** question. The three measurements in the first row and the three used to measure strength in [Study 2i](02i-sparse.md) differ by just one position.

## Which frames?

Count from zero at the strike, at 24 kHz.

| Question | Frames in time order | Times in ms, rounded |
|---|---|---|
| Side | 10432, 32550, 38250 | 434.667, 1356.250, 1593.750 |
| Narrower time | 10432, 21313, 32550, 38250, 52500 | 434.667, 888.042, 1356.250, 1593.750, 2187.500 |
| Strength | 10432, 26850, 32550, 49650, 55350, 58200 | 434.667, 1118.750, 1356.250, 2068.750, 2306.250, 2425.000 |

The first reading is common to all three. It helps pin down the hammer strike well before the damper moves. For strength we spend half the readings more than two seconds into the decay.

Use the same [forty performances](02h-variation.md#an-album-we-can-check), one late (L) and one early (E) for each of twenty slots. The original fourteen counts are identical in every case, with an allowance of 25 counts RMS. Take the second report from **the same motion**, rounding the selected bridge velocities. Keep those replies fixed while changing the allowed error. A second report at 25 counts RMS can give very different answers from the first.

For each successful choice we require *all* compatible performances to satisfy the stated inequality. The [bridge model](02g-calibration.md) allows either instrument, either natural loss profile, the full tuning and hammer ranges, and a step or 20 ms rise on the middle string. Its midpoint can fall anywhere from 900 to 1100 ms, its final extra loss anywhere from 4 to 12 per second. In the strength question L requires $4\le\gamma<4.135$ and E requires $5.035<\gamma<5.29$. In the narrower timing question the estimates 1065 and 930 ms have worst errors at most 35 and 30 ms respectively. That question also settles which side of the beat first touch falls on. The side question alone concerns the midpoint.

So far the guarantees concern the indicated replies. Another error pattern, even on the same forty performances, could make the answer undecidable. We choose a fixed set before seeing the second report. The [adaptive listener](03i-adaptive.md) suggests a different experiment.

## A rival you can check

Take L in slot 20. The damper comes down at 1100 ms. Try to explain the same reports with a step **on the beat**, extra loss 4.312646 per second, change −0.00038778 in the half-spread parameter and initial velocities (10041.721, 10070.325, 10115.110). It fits the original fourteen counts within 14.71 counts RMS.

| Second reading at frame | 10432 | 32550 | 38250 |
|---|---:|---:|---:|
| Rounded answer | 7814 | −6362 | 5683 |
| Rival minus answer, approximately | +45.31 | +32.44 | −26.60 |

On those three readings the rival misses by **35.65 counts RMS**. Across all fourteen it misses by only **17.74 counts RMS**, both figures rounded. At 25 counts RMS the three readings exclude this rival and every other press on or before the beat. The fourteen let this one back in.

Why can't we just ignore the other eleven? An allowance of $r$ counts RMS on $m$ readings gives the rival a total squared error budget of $mr^2$. With fourteen readings, even the three we care about could miss by as much as $r\sqrt{14/3}$ RMS between them. The guarantee on a separate three-reading report is stronger. With a separate absolute error limit on each reading, or a fixed total error budget, extra readings could always be ignored without cost.

## Can better precision save the third reading for strength?

**Even two perfect readings can fail.** Take note 2, the late example in slot 11, with strength 4. For each of the 91 pairs of positions there is a strike outside the weak band that fits the original report and matches both bridge velocities **exactly**, before rounding. We can also match the rounded pair exactly, possibly with a different strike.

For example, at frames 10432 and 32550 take a step at 1065 ms with strength 4.14 and change +0.003 in the half-spread parameter. The matching strike has velocities approximately (10017.6558, 10011.6126, 10065.5477). The exact strike is a convex combination of three strikes in the [data](../precision_data.py). The triangle test below proves its existence.

This obstruction survives choosing the second position after seeing the first. Follow the choices made on note 2. A rival for that resulting pair would give the same first answer, hence the same choice of second position. The exact result is for the fourteen positions. [Study 2i](02i-sparse.md) covers all 60,000 frames at five counts RMS.

## The whole tradeoff

Read each cell as **works through / can fail from** in counts RMS. The first number is attained by one schedule on all forty reports. At the second number, every fixed schedule of that size admits a rival for at least one report. The rival and report can depend on the schedule. The gap is unresolved.

| Second readings | Side | Narrower time | Strength |
|---:|---:|---:|---:|
| 1 | Can fail even if exact | Can fail even if exact | Can fail even if exact |
| 2 | 22.72 / 23.57 | 9.31 / 10.09 | Can fail even if exact |
| 3 | **26.73 / 27.54** | 15.26 / 15.86 | 5.00 / 5.03 |
| 4 | 25.03 / 25.77 | 15.31 / 15.83 | 6.68 / 7.00 |
| 5 | 25.59 / 26.09 | **16.54 / 17.24** | 6.01 / 6.49 |
| 6 | 23.36 / 24.40 | 15.10 / 16.10 | **7.47 / 7.58** |
| 7 | 23.90 / 24.49 | 15.78 / 16.24 | 7.36 / 7.43 |
| 8 | 22.36 / 23.26 | 14.76 / 15.43 | 6.89 / 7.10 |
| 9 | 21.08 / 22.02 | 13.91 / 14.59 | 6.49 / 6.82 |
| 10 | 20.00 / 20.95 | 13.20 / 13.88 | 6.16 / 6.53 |
| 11 | 19.07 / 19.99 | 12.58 / 13.27 | 5.87 / 6.26 |
| 12 | 18.26 / 19.15 | 12.05 / 12.73 | 5.62 / 6.00 |
| 13 | 17.54 / 18.41 | 11.57 / 12.24 | 5.40 / 5.76 |
| 14 | 16.90 / 17.75 | 11.15 / 11.81 | 5.20 / 5.55 |

The **counts** are settled because the largest lower bound in each column beats every upper bound at every other size. For strength the closest contest is six against seven, decided by just 0.04 count. For the side of the beat the **positions** are settled too. Excluding our triple, all other triples can fail at 23.39, and every other subset can fail at 26.09.

If precision is fixed and readings cost money, look for the **first** row that works. At five counts RMS, two readings suffice for timing and three for strength. At seven, strength takes six. At 25, three suffice for the side of the beat and no subset guarantees either of the other two answers. For the [twelve inspections](02h-variation.md) of the album, six per note would mean 72 additional readings. The sampling argument is unchanged.

## What if the answers can move?

The first table describes a recording we already have. Before we get that second recording, we might want a guarantee for **every** answer it could give within its error allowance. Keep the ordinary counts and the same forty possible true performances. Now allow the second replies to move, with the same RMS allowance for the true performance and every proposed fit.

| Question | Best count | Works for every allowed reply through | Every choice can fail from | Every other size can fail by |
|---|---:|---:|---:|---:|
| Side | 3 | 13.357 | 13.838 | 13.220 |
| Narrower time | 5 | 8.366 | 8.770 | 8.333 |
| Strength | 6 | 3.844 | 3.907 | 3.840 |

Use the same frames given at the start. Even the closest contest, six against seven for strength, is settled. These are bounds on a mathematical model. The thousandths are here to distinguish the bounds.

Try five counts RMS in the [listening room](../listen.html#precision). For the rounded answers, three readings suffice for damping strength. If the answers can move, **every fixed subset can fail at five**, even all fourteen. The side of the beat and the narrower windows still have guarantees at five.

For example, take the six strength readings on L in slot 1. The true step is at 1100 ms with strength 4. The first line below certifies the weak band at five counts RMS. The second line fits both the true step and one right on the excluded boundary of 4.135.

| Report | 10432 | 26850 | 32550 | 49650 | 55350 | 58200 |
|---|---:|---:|---:|---:|---:|---:|
| Rounded | 7808 | 2566 | −6360 | −1265 | 42 | 1134 |
| Shared | 7813 | 2566 | −6354 | −1264 | 37 | 1136 |

The rival steps at 1066.474 ms with a change of +0.00023982 in the half-spread parameter and velocities (10019.920, 10010.959, 10051.869). Both fits miss the shared replies by less than 3.898 counts RMS.

The factor of roughly two has a simple explanation. A report halfway between two performances need only travel half the distance from each. The [three-strings experiment with 26 fixed readings](03j-fixed.md) also uses halfway replies. Here the answers witnessing failure are integers and we check both distances under one RMS limit per performance.

<details>
<summary>Why the bounds cover continuous fits and all 16,383 nonempty subsets</summary>

Run the prior checks with `python3 calibration.py` and `python3 sparse_reads.py`, then run `python3 precision.py`. The last prints the fixed-answer bounds in hundredths, the moving-answer bounds in thousandths and the schedules in chronological order. See [the code](../precision.py), [integer data](../precision_data.py) and [tests](../tests/test_precision.py).

~~~python
from calibration import TARGET
from precision import schedule, read

print(schedule("side", 3))                        # (10432, 32550, 38250)
print(read("side", TARGET, (7811, -6361, 5682), 25))  # L
~~~

**One schedule works.** Write $a$ for the ordinary counts, $b$ for the second report, $p$ for an ideal prediction and $P$ for selection of the requested frames. The two constraints are

$$
\|a-p\|_2\le 25\sqrt{14},\qquad \|b-Pp\|_2\le r\sqrt m.
$$

For weights $w,z$ the ideal score $(w+P^\top z)^\top p$ cannot exceed

$$
w^\top a + z^\top b + 25\sqrt{14}\|w\|_2 + r\sqrt m\|z\|_2.
$$

The errors may conspire. If the displayed bound falls below a verified lower bound on the score in an unwanted region, no fit lies in that region. As in [Study 2i](02i-sparse.md), first use PROFILE and CEILING on the ordinary counts to leave only A with unequal losses and strength below 5.29. For the strength triple reuse the same LIGHT and five firm tests. For the other schedules the new rows in `SCORES` give the cut in thousandths and the combined and second weights in millionths. The indices are in [ordinary report order](../before.py). The reader takes second replies in chronological order and rearranges them.

For the two timing questions, rule out the closed interval on the wrong side of each specified boundary for strengths 4 through 5.29. For strength, exclude 4.135 through 5.29 for L and 4 through 5.035 for E. With six or seven readings split the L exclusion at 1050 ms and the E exclusion at 925 ms, using a different score on each piece. The function `regions` gives the exact grids. All cells cover the entire spread interval, both press laws and the whole hammer box. Each score uses [the cubic Bernstein lower bound and allowances](02g-calibration.md). The finest grid uses a half-frame step over 50 ms. It has 2400 increments, as many as the longest two-frame grids. These are possible press times, never extra readings. The arithmetic allowance still covers the propagation paths.

Compare the two square roots by exact squaring with sign checks. Search in hundredths over the forty rounded reports. For six timing readings extend the five-reading test and above seven extend the seven-reading test for all questions. The extra weights are zero, but the error term still uses the full $m$. These choices give conservative lower bounds. Scores and examples were developed together.

**Every schedule of a given size can fail.** The 66 rows in `RIVALS` each specify one of the forty reports and an alternative history. Check its parameter ranges, its violation of the required conclusion and its fit to the ordinary report. For each row square its fourteen differences from that report's second, rounded answers. Starting from a list containing zero, for each squared difference append a copy of the list with that difference added. The resulting 16,384 entries give the squared costs of all subsets, including the empty one.

Take the smallest cost across eligible rivals for each nonempty subset. Take the largest of these minima among subsets of a given size, divide by the size and take the square root. Allow 0.001 count for propagation and round up to hundredths. A larger collection of rivals might lower the upper bounds. No search for rivals is needed to verify them.

**Changing the replies.** To repeat the calculation for any allowed second report, call `tolerance` and `ceilings` with `moving=True`. For the lower bounds use the fixed-point predictions for the true motion as the centre and test twice the proposed allowance plus 0.001 count. A reply at distance at most $r$ can increase any second-report score by at most $r\sqrt m\|z\|_2$. The same amount covers the distance from the reply to the rival. The extra 0.001 covers propagation. Thus the very same reader run on the actual replies with budget $r$ will certify the answer. The original report and its allowance are unchanged.

For the upper bounds put a common integer answer at each frame by rounding the mean of the two fixed-point predictions. Sum squares separately for each fit on each subset and take the **larger** of the two costs. From there use the same minimum over rivals and maximum over subsets. Add the ten `EXTRA` alternatives for strength. The common answer can be any integer that works, so checking the distances suffices even near a rounding tie. The original forty rounded reports themselves stay more than 0.0001 count from any tie in the fixed-point calculation. A true step here needs fewer than 20 transitions for any one prediction, with arithmetic error below 0.000001 count by [the transition bound](02f-before.md#how-to-guarantee-82-ms).

**Perfect pairs.** In each group of `GROUPS` keep the instrument, tuning, press and strength fixed. Only the hammer velocities vary. All listed strikes fit the original report. By linearity and convexity, every convex combination of their velocities also fits. For the selected pair subtract the target from each strike's two predictions. If three resulting vectors surround zero, their triangle supplies a strike giving exactly the target.

For vectors $u,v,w$, require the three determinants of consecutive vectors in cyclic order to have the same strict sign. The three weights are proportional to $\det(v,w),\det(w,u),\det(u,v)$. Allow $e=0.002$ count in each coordinate difference. A determinant can change by at most $e(\|u\|_1+\|v\|_1)+2e^2$. The signs survive that allowance for at least one triangle per pair, both with the unrounded and rounded targets. The one-reading timing obstruction is the [earlier exact bracket](02i-sparse.md#can-a-single-reading-beat-the-pair).

</details>

## What would change if we could move the probes?

The first copy fixes fourteen positions. A recorder with access to the whole waveform could put two probes at any pair of frames. Can it beat the exact-pair obstruction for strength? And how much can a third probe gain by waiting to see the first two answers?

[Three frames in the tail](02k-late-pair.md) answers the first question. Two late readings can recover both strength and timing. Moving the second by one frame can let an exact rival back in.

*Research note developed with OpenAI Codex. All motions and reports are synthetic. The clip is reused from Study 2g.*

[Two readings for the beat, three for the damper](02i-sparse.md) · [Choosing a later reading](03i-adaptive.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
