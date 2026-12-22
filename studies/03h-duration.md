# How long did the damper take?

[Hear three presses and two differences](../audio/03-duration.wav) · [Try a rival duration](../listen.html#duration) · [Run the calculation](../press_duration.py)

Two strings are ringing in unison. The player damps one. [Last time](03g-joint-press.md) we could always tell a sudden press from a 20 ms rise using 26 extra readings, each accurate to seven counts. What happens if the player can take **any length of time from 0 to 20 ms** to reach full strength?

A sudden press and a **16.96 ms** rise can give the same answers. The best possible worst error in estimating duration lies between **8.48 and 8.50 ms**. Yet on some notes those same readings rule out both a sudden press and a slow one.

## Listen for the middle note

The three changes are centred on 975 ms. The first is sudden. The second takes 10 ms, the third 20 ms. The player first touches the string at 975, 970 and 965 ms respectively. Everything else about the performances stays the same.

Each note lasts 1.5 seconds. The two short sounds that follow are the first note minus the second, then the second minus the third. Each subtraction uses the 200 ms around the change, amplified 400 times before rounding. The notes have 8 ms fades at both ends, well away from the readings.

Take the three readings from [the previous puzzle](03g-joint-press.md#three-readings-by-ear-and-by-hand). The central reading moves by 22 counts, then another 24. The other two barely change.

| Note | Frame 23122 | Frame 23395 | Frame 23613 |
|---|---:|---:|---:|
| First | 2298 | 2346 | 2100 |
| Second | 2298 | 2324 | 2100 |
| Third | 2298 | 2300 | 2099 |

It looks as though we could read the duration straight off that middle column. But the listener doesn't know where the middle of the press falls, or how strongly each string is vibrating when it happens.

## How fast or slow could each press have been?

Keep the same 49 original readings and use all 26 extra readings from the chosen note. Let the other performance change its timing, starting levels and phases. Try a **5 ms** rise against the second note. At seven counts of error per extra reading it fits. At one count it is impossible.

![Possible durations for the three notes at seven counts and one count of error. The 10 ms press allows a much broader range at seven counts.](../figures/duration.svg)

Here are the limits in milliseconds. Every duration in the third column has a fitting performance. Every fit lies inside the last column. A square bracket includes the endpoint and a round bracket excludes it. The gaps of 0.1 ms between the two columns remain unresolved.

| Duration played | Error per extra reading | Every duration here fits | All fits lie here |
|---|---:|---:|---:|
| 0 | 7 counts | [0, 6.5] | [0, 6.6) |
| 10 | 7 counts | [4.1, 15.9] | (4, 16) |
| 20 | 7 counts | [13.5, 20] | (13.4, 20] |
| 0 | 1 count | [0, 1.5] | [0, 1.6) |
| 10 | 1 count | [9.2, 10.7] | (9.1, 10.8) |
| 20 | 1 count | [19.1, 20] | (19, 20] |

On the middle note at seven counts, answering **10 ms** puts us within 6 ms of any possible duration. No answer can guarantee better than 5.9 ms because both 4.1 and 15.9 fit. At one count, answering **9.95 ms** puts us within 0.85 ms. The two surviving durations 9.2 and 10.7 set a lower limit of 0.75 ms.

These are conclusions after seeing the extra readings. How well can we promise to do **before** they come in?

## What the listener knows

Use the independent strings from [the timing study](03g-joint-press.md#what-do-we-know-before-choosing-the-readings). Each has a 440 Hz component and an 880 Hz component. In each 1/48 second their free amplitudes fall by factors 0.92 and 0.96 on A, 0.98 and 0.99 on B. At full strength the damper multiplies both components on A by a further $2/3$ per 1/48 second. B keeps ringing freely. The string identities, frequencies, decay rates, final strength and clock are given.

We have the signed counts from [the second contact example](03c-contact.md) at frames $1200+500k$ for $k=0,\ldots,48$, counting from zero at 24 kHz. Allow up to 25 counts RMS on these 49 readings, a total Euclidean error of 175. Use the same [26 extra frames](03g-joint-press.md#choosing-a-reference-without-seeing-the-extra-counts) selected from those counts alone,

$$
23395+\operatorname{round}(600j/11),\qquad j=-13,\ldots,12.
$$

Each new report can be any real number within the specified error of the prediction. This allowance includes rounding. The errors can work together. Each proposed performance must use one midpoint, one duration and one set of eight sine and cosine coefficients throughout.

### Where is the information about duration?

Write time in milliseconds. The effective midpoint $\tau$ can be anywhere from 800 to 1050. The extra damping **rate** rises linearly from zero to full strength in $w$ ms, beginning at $\tau-w/2$. Write $u=t-\tau$ and $x_+=\max(0,x)$. The extra multiplier on A is $(2/3)^{0.048 L_w(u)}$ where

$$
L_0(u)=u_+,\qquad
L_w(u)=u_++\frac{(w/2-|u|)_+^2}{2w}\quad(w>0).
$$

Inside the rise this is the area of a triangle, $(u+w/2)^2/(2w)$. The greatest excess over a sudden press is $w/8$ at the midpoint. **Outside the rise, both presses have accumulated exactly the same damping.**

Only frame 23200 of the original 49 falls inside the widest rise on the three notes. The prediction changes from about −1127.64 to −1128.38 counts. Both round to −1128. The prediction moves monotonically between them, so **every intermediate duration** gives the same 49 rounded readings even with the levels, phases and midpoint held fixed.

There is a gap even perfect extra readings cannot close. Put the midpoint halfway between frames 23395 and 23450, at 975.9375 ms. With the same starting coefficients, the original RMS error stays below 1.363 counts. There are no readings strictly between these frames. Every duration from zero through $55/24$ ms gives identical predictions at all 75 positions. Even noiseless extra readings therefore leave a worst error of at least $55/48$ ms.

## What can we guarantee at seven counts?

### Two different presses that give the same answers

Take a sudden press at 976.108 ms and a **16.96 ms** rise centred at 976.6965 ms. Use the two sets of starting coefficients called `RIVALS` in [the numerical examples](../duration_fits.py). Each fits the original counts to better than 24.993 RMS. At the 26 extra frames the predictions differ by less than 13.997 counts.

Reply with the mean of the two predictions each time. Either performance can explain every answer within seven counts. Whatever duration we announce, one of the two errors must be at least half of 16.96 ms. That gives the **8.48 ms** lower bound.

### A rule that comes within 0.02 ms of that limit

Give the 26 readings indices 0 to 25. Form 30 weighted sums of the readings, each with absolute weights summing to one. Each sum can be wrong by at most seven counts. For example, the first sum is

$$
-0.201912\,z_0 + 0.507290\,z_6 - 0.290798\,z_{10}.
$$

For a press taking at least 17 ms the true value of this sum is at most 61.174476 counts. A reported value above 68.174476 therefore rules out every such press. Different sums catch short presses at different times.

Each row of `RULES` in [the numerical examples](../duration_fits.py) gives weights and two ceilings. Use the first ceiling for test 1 and the second for test 2. In each test the following statements hold over the entire original timing window and every fit to the 49 readings.

| Test | At least one true sum exceeds its ceiling by more than 14 counts | Every true sum is at or below its ceiling |
|---|---|---|
| 1 | Duration at most 2 ms | Duration at least 17 ms |
| 2 | Duration at most 3 ms | Duration at least 19 ms |

A test passes if **any** reported sum exceeds its ceiling by more than seven counts. Passing excludes the long durations in that row. Failing excludes the short ones.

1. If test 1 passes, the duration lies between 0 and 17 ms. Answer **8.5 ms**.
2. Otherwise the duration exceeds 2 ms. If test 2 passes, it is below 19 ms. Answer **10.5 ms**.
3. If both fail, the duration lies between 3 and 20 ms. Answer **11.5 ms**.

Each span is at most 17 ms wide. This gives a worst error of at most **8.50 ms**. The rule deliberately has just three answers. For a particular set of readings, the narrower intervals at the start of this study can be much more useful.

### Would it help to measure the whole note?

Try the second pair, `WHOLE`. One press is sudden at 982.52 ms. The other takes 15 ms and is centred at 982.58 ms. Each fits the original counts to better than 24.995 RMS. Their predictions differ by less than 13.923 counts at **all 36,000 frames** of the note, even before the fades.

The same trick of reporting the mean works however we choose the next frame. So even measuring the entire note leaves a worst error of at least **7.5 ms**. At seven counts, adding more frames can improve the 26-reading guarantee by at most **1 ms**.

At ten counts [the earlier pair](03g-joint-press.md#why-ten-counts-can-hide-the-whole-difference) already covers both extremes over the entire note. The best possible worst error is exactly **10 ms**, achieved by always answering 10. These examples allow replies containing fractions of a count. Requiring integer replies would need a separate check.

## How to check the ranges

Run `python3 press_duration.py` from the project directory. It reads the generated notes, checks both sides of the six intervals, evaluates the pairs of rival performances and checks the two tests. To try the rule on one possible report, use

```python
from press_duration import RIVALS, common_report, errors, estimate

z = common_report()
print(estimate(z))  # 8.5 ms
for t, w, c in RIVALS:
    print(w, errors(t, w, c, z))  # duration, then original RMS and largest extra error
```

<details>
<summary>Why checking the ends of a fitting interval works</summary>

For fixed midpoint and coefficients each prediction moves monotonically with duration. Inside the rise the derivative of $L_w(u)$ with respect to $w$ is $1/8-u^2/(2w^2)$, which is nonnegative. Outside the rise the derivative is zero. The gain can only decrease as the rise gets longer. The sign of A at the frame determines which way the prediction moves.

For each subinterval in `FITS`, hold the listed midpoint and coefficients fixed. At each frame take the larger absolute residual at the two endpoints. The norm of these 49 maxima stays below 175 and every extra maximum is below the allowed error. This works even if different frames have their worst errors at opposite ends. The subintervals meet without gaps.

</details>

<details>
<summary>How to rule out an entire rectangle of midpoints and durations</summary>

At a given frame the gain increases or stays constant as the midpoint moves later. It decreases or stays constant as the duration grows. On a rectangle $[a,b]\times[l,h]$ the lowest gain is therefore at $(a,h)$ and the highest at $(b,l)$.

Use the first 36 original readings, all before the earliest possible touch. Their undamped design matrix $F$ has full column rank. Let $\hat c_0$ be its least squares fit. For each frame $i$ let $v_i^\top c$ be the freely ringing contribution of A alone. An upper bound on its magnitude is

$$
M_i=|v_i^\top\hat c_0|+175\,\|(F^+)^\top v_i\|.
$$

The corresponding lower bound on the signed value, $v_i^\top\hat c_0-175\,\|(F^+)^\top v_i\|$, exceeds 902 counts at every extra frame. The sign lets us keep separate bounds for decreases and increases there.

Write $D_i$ for the gain at the centre of the rectangle. Set

$$
d_i^- = M_i(D_i-D_{i,\min}),\qquad
d_i^+ = M_i(D_{i,\max}-D_i).
$$

At the original frames either sign is possible. Moving a fit to the centre changes each old prediction by at most $d_i=\max(d_i^-,d_i^+)$. Use the enlarged budget $B=175+\|d_{\rm old}\|$ at the centre. Let $X,Z$ be the centre designs for the original and extra readings, $y$ the original counts and $\hat c=X^+y$. If the least squares residual norm exceeds $B$, discard the rectangle.

Otherwise take a sum with weights $\alpha$ and put $v=Z^\top\alpha$. By [orthogonality of the residual](03g-joint-press.md#how-to-cover-every-time-and-every-possible-reply), a lower bound on the sum throughout the rectangle is

$$
v^\top\hat c -
\sqrt{B^2-\|X\hat c-y\|^2}\,\|(X^+)^\top v\|
-\sum_{\alpha_i>0}\alpha_i d_i^-
-\sum_{\alpha_i<0}|\alpha_i|d_i^+.
$$

The last two terms cover movement from the centre to the true parameters at the extra frames. Negate the weights for an upper bound.

For the listening notes, `EXCLUDE` supplies sums for each band to rule out. If any lower bound exceeds the corresponding reported sum plus its error allowance, the whole rectangle is impossible. For the two tests, use the same calculation to check at least one strict lower inequality for short durations and all the upper inequalities for long ones. Subdivide unresolved rectangles in midpoint or duration and repeat. Hitting the depth limit raises an error.

The searches for useful weights and rival waveforms used numerical optimisation. For example, minimise the largest discrepancy between two performances on a few frames, add a frame where they still disagree most, and repeat. For weights, fix a short press time and look for a sum separating it from a collection of long presses. Add the performances that come closest to defeating the sum, then try another short press time. The checks on the saved numbers need only the Python standard library.

These are numerical enclosures in floating point without directed rounding. The score checks require a margin above one millionth of a count. [The tests](../tests/test_press_duration.py) independently integrate the rate, rebuild the sinusoids, compare selected points with the rectangle bounds and check both ambiguous pairs in the time domain.

</details>

## What would you measure next?

[The coupled bridge experiment](02g-calibration.md) uses an earlier note to learn about final damping strength. Here the two ambiguous performances already have exactly the same final strength. Even knowing it perfectly leaves the 16.96 ms gap in duration.

On the middle note a more precise reading helped. Yet even perfect readings miss a short rise between samples. Could a few readings placed **after estimating the midpoint** narrow that gap while keeping the same total of 26?

[Choose the tenth reading after the first nine](03i-adaptive.md) and see what a gap of one frame can hide.

*Research note developed with OpenAI Codex, including the synthetic examples, analysis and numerical checks. No recorded instrument was tested.*

[When and how did the damper come down?](03g-joint-press.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
