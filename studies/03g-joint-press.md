# When and how did the damper come down?

[Listen to two presses and their difference](../audio/03-press.wav) · [Try the readings](../listen.html#joint) · [Run the calculation](../joint_press.py)

Two strings sound concert A. One keeps ringing. The other meets a damper, either all at once or gradually over 20 ms. The drummer puts the middle of the change somewhere between 800 and 1050 ms. **Can we tell which kind of press it was and when it started?**

The first two notes in the file give us exactly the same 49 rounded readings. With up to ten counts of error per extra reading, three more readings identify the press and place first touch within two milliseconds on these notes. Yet for another two performances that fit those same 49 counts, **even the entire note can leave the shape ambiguous**.

What would it take to make that decision reliable? Tighten the error allowance to seven counts per extra reading. Then a fixed set of 26 suffices for **every** performance fitting the original counts. We can identify the shape and date first touch within **1.35 ms**.

## Three readings by ear and by hand

The listening file gives the sudden press first, then the gradual press. The third sound isolates the difference between them before rounding, amplified 200 times. Each note lasts 1.5 seconds with 8 ms edge fades. In both notes the effective change happens at 975 ms. First touch is at 975 ms on the step and 965 ms on the rise.

Take three readings from each note, counting frames from zero at 24 kHz. Go five cycles of 440 Hz back from the middle reading and four cycles forward, rounding to the nearest frame. At each instant the two harmonics return close to the same phase. Differences between readings tell us about the decay.

| Note | Early · 23122 | Middle · 23395 | Late · 23613 | Middle minus early | Late minus middle |
|---|---:|---:|---:|---:|---:|
| First | 2298 | 2346 | 2100 | +48 | −246 |
| Second | 2298 | 2300 | 2099 | +2 | −201 |

On the second note the earlier difference allows a sudden press only between **971.08 and 973.62 ms**. The later difference allows one between **954.30 and 967.82 ms** or between **976.20 and 979.08 ms**. There is no time in common. The gradual press survives both tests.

![On the second note every pair leaves room for a sudden press, but their time ranges have no common point. The gradual press leaves a common interval.](../figures/joint-press.svg)

Include the difference between the outer readings too. Each subtraction can err by 20 counts because each reading can err by ten. We get these enclosing intervals for **all** explanations of the observed triples.

| Note | Only remaining law | Effective midpoint, ms | First touch, ms |
|---|---|---:|---:|
| First | Step | 973.56–976.50 | 973.56–976.50 |
| Second | 20 ms rise | 973.26–976.62 | 963.26–966.62 |

A time inside a bar still has to satisfy the other measurements. To check that each pair really can be fooled on the second note, here are explicit fits to its counts using a step.

| Keep only | Step time, ms | Original RMS below | Both new errors below |
|---|---:|---:|---:|
| Early and middle | 972.5 | 3.36 | 2.22 |
| Early and late | 975 | 0.31 | 1.31 |
| Middle and late | 977.5 | 18.08 | 5.30 |

For each row, start with the least squares fit to the 49 readings at that step time. Change the coefficients just enough in the old prediction norm to match the first retained count exactly. Check the other reading. The function `pair_fits` gives the construction. This tests all pairs **from this triple**. There could be a better pair elsewhere.

## What do we know before choosing the readings?

Use the same independent strings as [the phase experiment](03d-phase.md). A and B each have a 440 Hz component and its exact octave. The respective free amplitude multipliers per 1/48 second are 0.92 and 0.96 on A, 0.98 and 0.99 on B. Only A receives extra damping, at full strength a multiplier of $2/3$ per 1/48 second. Each harmonic has its own unknown starting phase and level. The pitches, string labels, strength, clock and two candidate shapes are given.

Time in this study is in milliseconds. At time $t$ write $u=t-\tau$ where $\tau$ is the unknown effective midpoint. The extra amplitude multiplier on A is $(2/3)^{0.048 L(u)}$. On a step $L(u)=\max(0,u)$. On a rise the extra **rate** increases linearly from zero to full strength over 20 ms, giving

$$
L(u)=
\begin{cases}
0 & u\le-10,\\
(u+10)^2/40 & -10<u<10,\\
u & u\ge10.
\end{cases}
$$

The first 49 measurements are [clip 2 of the contact study](03c-contact.md) at frames $1200+500k$, $k=0,\ldots,48$. Use a total error norm of at most 175 counts, or 25 RMS. Only one of these readings falls inside the illustrated rise. The small change there happens to leave the rounded count unchanged.

Each extra reading is real valued with its own absolute error allowance, including rounding. Errors can be coordinated. A single choice of coefficients, law and midpoint must explain all the readings. We want a decision even if another performance could have produced the original 49 counts and even if the new readings have the most misleading errors allowed.

### Choosing a reference without seeing the extra counts

Fit a step to the 49 readings at every whole millisecond in the window. The smallest residual is at 975 ms. Take its fitted levels and phases, and ask where replacing the step by a rise centred there would change the sound most. This picks **frame 23395**. We have recovered the [phase experiment’s choice](03d-phase.md) from the original counts alone. The integer search just suggests a placement. Every conclusion below allows continuous time and both shapes across the entire original window.

Use one reading per nominal cycle around this reference. At each integer $j$ from $-13$ through $12$, take frame

$$
23395+\operatorname{round}(600j/11).
$$

These 26 readings run from 945.25 to 1002.083… ms. They include the three readings above at $j=-5,0,4$. The original counts alone restrict the possible midpoints to 954.28–991.54 ms. That is why a short stretch can cover the action even with the drummer's 250 ms window.

## What can we guarantee before the extra readings arrive?

Compare all pairs whose cycle indices differ by **four, five or nine**. For each pair subtract the earlier count from the later one and divide by two. The error on this score is bounded by the allowance on one reading. Nine cycles span about 20.45 ms. Shorter spacings let us check how the loss is divided across the press.

| Error per new reading | Shape | Midpoint error at most | First touch error at most |
|---|---|---:|---:|
| 7 counts | Always determined | 1.35 ms | 1.35 ms |
| 10 counts | Can remain ambiguous | 1.75 ms | 5.43 ms |

The guarantees apply **after those 49 observations**, for all possible new reports in the model. For a different set of initial readings the reference, useful frames and margins may all change. Neither row claims the smallest possible number of measurements. The exact error threshold for the shape decision remains open. The checks below cover the continuous timing range using numerical bounds.

To make an estimate, keep every time cell and law whose predicted ranges meet each reported difference within its allowance. For first touch shift the surviving rise cells 10 ms earlier. Take the middle of the span from the earliest remaining endpoint to the latest. Use the unshifted cells for the midpoint estimate. The middle of the span need not itself be a possible time.

```python
from joint_press import FRAMES, cover, extent, report, retain

cells = list(cover())
counts = dict(zip(FRAMES, report(True, FRAMES)))  # second listening example
left = retain(cells, counts, noise=7)
print({"rise" if c.rise else "step" for c in left})
lo, hi = extent(left, first=True)
print(lo, hi, (lo+hi)/2)
```

This leaves only a rise. First touch lies between 963.66 and 966.22 ms. The resulting estimate is 964.94 ms.

### Why ten counts can hide the whole difference

Give both explanations the **same midpoint of 978 ms**. Let the step and the rise use different phases and levels. The two coefficient lists `RIVALS` in [joint_press.py](../joint_press.py) each miss the original observations by less than 24.976 counts RMS. Over **all 36,000 sample positions** in the note their predictions differ by less than 19.873 counts. The fades can only decrease this difference.

At each extra reading reply with the mean of the two predictions. Each error is below ten counts. This works even if the listener chooses the next frame in response to the previous answer. The means can contain fractions of a count. Requiring an integer reply would need a separate check.

The gradual press first touches at **968 ms**, the sudden one at **978 ms**. Any estimate can miss by at least 5 ms. So, given the original observations and ten counts per extra reading, the best possible worst error for first touch lies **between 5 and 5.43 ms**, even if the listener can request the entire note. The upper bound takes just 26 readings.

To find the pair, start with the two least squares fits and minimise the largest sample discrepancy on a few frames subject to the two original error budgets. Add a frame with the largest remaining discrepancy and repeat, as in [the earlier separation test](03d-phase.md#five-readings-against-all-480). Move both solutions slightly back towards their least squares fits before rounding the coefficients. Checking the two lists requires no optimiser.

## How to cover every time and every possible reply

<details>
<summary>Enclose the score of a pair throughout one time cell</summary>

At a fixed law and midpoint write the old predictions as $Xc$, one sine and one cosine coefficient for each harmonic on each string. Let $y$ be the old counts, $\hat c=X^+y$ the least squares solution and $X^+$ the pseudoinverse. Under a total error allowance $B$, a linear prediction $v^\top c$ lies in

$$
v^\top\hat c\ \pm\ \sqrt{B^2-\|X\hat c-y\|^2}\,\|(X^+)^\top v\|.
$$

If the square root is imaginary, no fit exists. Otherwise use orthogonality of the residual and the [fixed-design interval argument](03d-phase.md#how-to-choose-readings-with-unknown-phases). The first 36 rows, before even the earliest possible touch, already have full column rank.

First fit just those 36 rows with the **whole** budget of 175. For any frame $i$ take $v$ to be the undamped contribution of A alone. Use the larger absolute endpoint to bound its magnitude by $M_i$. This bound holds for all the fits we will consider.

Take a cell $[a,b]$ with centre $m$. At any fixed frame the extra gain $D_i$ increases or stays constant as we move the midpoint later. So a fit anywhere in the cell, moved to the centre without changing its coefficients, changes its prediction by at most

$$
d_i=M_i\max\{D_i(m)-D_i(a),\,D_i(b)-D_i(m)\}.
$$

Use the centre design with $B=175+\|d_{\rm old}\|$. This can admit additional fits and preserves every possible one. Apply the interval formula to half the difference of the two centre rows for frames $i,j$, then enlarge each end by $(d_i+d_j)/2$. This last term covers movement of the **new** readings. Noise on their reports is still to come.

The code tries whole milliseconds first, discarding only those with no possible fit. It subdivides surviving milliseconds into 50 closed cells each. The intervals include the motion between grid points, even across the start or end of the rise.

</details>

<details>
<summary>Check the two timing guarantees and the shape decision</summary>

We have 60 scores, 17 of them at the nine-cycle spacing. Two cells cannot share a report if one score has a gap greater than twice the new error allowance. The score that separates them can depend on the two cells.

**Midpoint.** For each earlier cell, consider all cells whose left endpoints are at least 2.7 ms later, allowing either law. For each nine-cycle score take the smallest lower endpoint over those later cells and subtract the earlier cell's upper endpoint. The best of the 17 differences exceeds **14.54 counts** for every earlier cell. Repeat at 3.5 ms and it exceeds **20.33 counts**. The code keeps running minima from right to left.

Cell width is 0.02 ms. A pair of cells whose left endpoints differ by less than 2.7 ms spans at most 2.7 ms, since the largest smaller grid separation is 2.68 ms. The same reasoning applies at 3.5 ms. Halving these widths gives the two midpoint guarantees.

**Shape.** Only nearby step and rise cells still need comparison. For each pair of such cells within 3.5 ms in left endpoints, check the gaps in both directions for all 60 scores, stopping early if a gap exceeds 20. There is always a gap above **14.53 counts**. Thus at seven counts the two laws cannot both survive. The first touch and midpoint errors are then the same.

**First touch at ten counts.** Among nearby mixed pairs with no gap above 20, the upper endpoint of the step cell exceeds the lower endpoint of the rise cell by **at most 0.86 ms**. The step's first touch must be later than the gradual press's first touch since their midpoints are at most 3.5 ms apart. Shift the rise back by 10 ms. Any two surviving first touches are at most $10+0.86=10.86$ ms apart. Halve this for the 5.43 ms bound.

The interval arguments use exact arithmetic on paper. The reported margins are numerical checks in floating point without directed rounding. [The tests](../tests/test_joint_press.py) rebuild the physical sinusoids, integrate the ramp as a difference of two squared hinges, compare the full 49-dimensional score calculations at selected times with the cell enclosures, and check the ambiguous waveforms at every frame.

</details>

## What if we hear only the bridge?

On the [two coupled notes](02e-pair.md#a-way-to-hear-the-problem), switching between a sudden press and a 20 ms rise changes the rounded bridge velocity by **at most one count** at any frame. Even the illustrated performances can hide the shape at seven counts per reading. The damper acts directly on a string's velocity. The bridge feels that string through its displacement.

The [experiment that chooses before the strike](02f-before.md) also varies the hammer and tuning. Here we chose our reference after hearing 49 counts. Could a second sensor near the string supply just enough information about the shape to make the bridge timing useful for first touch?

Or keep the two independent strings and [allow any duration from 0 to 20 ms](03h-duration.md). Can we recognise a press that takes 10 ms?

*Research note developed with OpenAI Codex. The two notes and their difference are synthetic. No recorded instrument was tested.*

[Choosing a pair](03f-bridge-probes.md) · [Tuning uncertainty](03e-detuning.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
