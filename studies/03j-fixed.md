# Which of the 26 readings could you spare?

[Leave out a reading](../listen.html#fixed) · [Hear the three presses](../audio/03-duration.wav) · [Check the calculation](../fixed_press.py)

We can choose **26 readings in advance** and match the [adaptive rule's](03i-adaptive.md#back-to-seven-counts) guarantee. With seven counts of error on each reading, we can estimate the duration of a damper press to within **8 ms**.

The last reading comes at frame **24213**. Move it one frame earlier, about 42 microseconds, and a sudden press can give the same replies as a rise lasting **16.001 ms**. In this example both dampers reached full strength more than 20 ms before either reading.

* Take away any one of these 26 and the guarantee fails.
* Choose any 24 anywhere on the note and it still fails.
* Could a different choice of 25 succeed?

## Why can that last frame matter?

Give each performance its own initial levels and phases on two strings sounding in unison. Put the sudden press at 980.49701 ms and centre the gradual one at 980.52233 ms. Both fit the same 49 original counts. The [full numbers](../fixed_rivals.js) give these predictions, with each column rounded separately.

| Frame | Sudden | Gradual | Absolute difference |
|---|---:|---:|---:|
| 24213 | 1807.2297 | 1821.4540 | 14.2244 |
| 24212 | 1463.6948 | 1477.2674 | 13.5726 |

The largest difference on the other 25 readings is **13.998 counts**. When the difference is at most 14, the halfway value is within seven counts of either prediction. Move the last reading and we can give exactly the same 26 replies for both performances. The duration error must reach at least **8.0005 ms** on one of them.

After a linear rise the extra loss depends on the midpoint alone for a given vibration. Here the two performances have slightly different midpoints and different starting vibrations. The late reading helps constrain those differences. That can settle a question about what happened earlier.

## Where to read

Use [the same independent strings and error allowances](03h-duration.md#what-the-listener-knows). Each string has components at 440 and 880 Hz. The tuning, free decay rates, final damping strength and clock are given. Only A meets the damper. Its extra damping rate rises linearly to full strength over 0 to 20 ms, with midpoint anywhere from 800 to 1050 ms. The eight starting sine and cosine coefficients are unknown.

Every performance must fit the original 49 signed counts within 25 counts RMS. We can use those counts to choose the extra frames. Each new reply can be any real number within seven counts of the prediction, including rounding. All the errors can work together.

Count frames from zero at 24 kHz. Take the union of these four rows, in any order.

| Where | Frames |
|---|---|
| Before every possible press | 622, 13522 |
| Near a positive peak of the freely ringing A | 22904, 22958, 23013, 23067, 23122, 23176, 23231, 23286, 23340, 23395, 23449, 23504, 23558, 23613, 23667, 23722, 23776 |
| On the opposite swing of A | 23490, 23599, 23653, 23708, 23762 |
| After the rise for every fit to the old counts | 24035, 24213 |

The original counts already [confine the midpoint to 954–992 ms](03i-adaptive.md#nine-readings-to-locate-the-middle-one-to-measure-the-rise). That leaves about 17 cycles to watch. Try one large positive reading per cycle. As the vibration fades it gets harder to distinguish a press halfway between readings. Spend five more readings on the negative swing towards the end of the window. The other four readings help separate changes in the vibration from changes in the press.

## Two tests on the same 26 numbers

Each test uses a [list of weighted sums](../fixed_scores.py). Divide each sum by the sum of the absolute weights. Subtract the ceiling listed for that sum. Take the largest result in the list. **Pass if it exceeds seven counts.**

| Test | Number of sums | Always passes through | Always fails from |
|---|---:|---:|---:|
| First | 32 | 1.5 ms | 16 ms |
| Second | 24 | 4 ms | 17.5 ms |

1. If the first test passes, the duration lies between 0 and 16 ms. Answer **8 ms**.
2. If only the second passes, it lies between 1.5 and 17.5 ms. Answer **9.5 ms**.
3. If both fail, it lies between 4 and 20 ms. Answer **12 ms**.

Every interval has length 16 ms. We never need a definite outcome in the gap between the two limits of a test.

On the middle listening example the two results are **6.445** and **8.377** counts. Only the second passes. The rule gives 9.5 ms for the 10 ms rise. On the two other examples it gives 8 and 12 ms. The aim is to limit the largest possible error, so a clear step can receive the full eight milliseconds of error.

<details>
<summary>Check all timings, durations and starting vibrations</summary>

Normalisation bounds the error in every sum by seven counts even when the errors have the worst possible signs. For every long press in a test, check that **all** true sums stay below their ceilings. For every short press, check that **some** true sum exceeds its ceiling by more than 14. The winning sum can change with the press.

Use [the rectangle calculation](03h-duration.md#how-to-check-the-ranges) on the full 800 to 1050 ms window. In each rectangle of midpoints and durations, bound the gain on A by its values at opposite corners. Enlarge the old error allowance at the centre enough to include every possible fit in the rectangle. Least squares then bounds each weighted sum over all eight coefficients together. Allow for movement of the extra readings away from the centre, reversing the direction of change where A is negative. Discard impossible rectangles and split any that still lack a conclusion.

| Test | Short rectangles | Long rectangles |
|---|---:|---:|
| First | 862 | 9238 |
| Second | 641 | 2760 |

During the search for weights, a fine grid of midpoints helped locate the difficult gaps. Around 980.5 ms it helped to look for a single sum that worked across a short interval of midpoints. The check starts again from the saved integer weights and decimal ceilings. It uses continuous ranges throughout and needs no optimiser.

</details>

## How many would any fixed schedule need?

Take [41 pairs of performances](../fixed_rivals.js), each a step against a rise lasting 16.001 ms. Check all 82 fits to the original data. For each pair mark every frame where the two predictions differ by more than 14 counts. A successful schedule has to touch every marked set. Otherwise the halfway replies work at every chosen frame.

For each of our 26 readings, at least one pair has **only that frame** marked among the 26. [Try dropping one](../listen.html#fixed). This establishes what happens if we remove a reading while keeping all the others in place.

To allow a complete redesign, look at **all 36,000 frames**. Write down which pairs each frame distinguishes. There are 129 distinct lists, including the empty one. If one list is contained in another, we can always take the frame with the larger list. That leaves 44 choices.

The smallest number of choices covering all 41 pairs is **25**. The [code](../fixed_press.py) picks an uncovered pair and tries each remaining choice that covers it. Each time it removes all pairs that choice covers and solves the smaller problem. The empty problem costs zero. Every solution has to cover the chosen pair somehow, so taking the smallest cost over those alternatives gives the exact minimum for this finite family.

This rules out every schedule of 24. Covering the 41 pairs is only a necessary condition for success on all possible performances. This narrows the minimum to **25 or 26**. [The next study](03k-minimum.md) settles the last case by adding more pairs.

## Try it

Run `python3 fixed_press.py` to check both bounds. To use the rule on the middle note alone, run

```python
from fixed_press import FRAMES, estimate
from press_duration import report

print(estimate(report(10, FRAMES)))  # 9.5 ms
```

The covering calculation is discrete. The largest original RMS error among the 82 performances is about 24.999997 counts. Across all 41 pairs and 36,000 frames, the closest difference to 14 counts is more than 0.000037 counts away.

The waveform comparisons, old fits and continuous bounds use floating point without directed rounding. The [tests](../tests/test_fixed_press.py) include a second calculation of the ramp, the example shifted by one frame and the effect of adverse errors. These conclusions concern the specified synthetic unison. The [coupled bridge](02i-sparse.md) has different dynamics.

*Research note developed with OpenAI Codex, including the schedule, counterexamples, checks and interactive exercise. No recorded instrument was tested.*

[Choosing the tenth reading](03i-adaptive.md) · [Can 25 readings ever suffice?](03k-minimum.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
