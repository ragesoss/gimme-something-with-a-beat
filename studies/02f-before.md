# Choose before the hammer strikes

[Listen to the two performances and their difference](../audio/02-before.wav) · [Ask for any two early readings](../listen.html#hammer) · [Run the check and the reader](../before.py)

Suppose the recorder will miss the moment the pianist stops a string. It will keep twelve readings afterwards. There is room for two more from before the change. We have to choose them **before we hear the hammer strike**.

Try **434.667 and 888.042 ms** into the note. In the experiment below this pair guarantees a midpoint estimate within **82 ms** of the true change. No pair can guarantee less than **80 ms**. Even a listener who gets to see the twelve later readings and the first early answer before choosing the second faces that limit.

The first sound makes the change at 940 ms and the second at 1100 ms. The first press builds over 20 ms. The second comes down all at once. The third sound is their difference, amplified 90 times. There is already a difference before either press. Listen for how it grows and recedes.

## What the guarantee costs

The [previous study](02e-pair.md) took two particular notes and asked what else could explain their samples. Now we want a bound for **every** strike in a specified family, including the most misleading answers the recorder is allowed to give. We give the listener some additional knowledge about how the note starts and which string the player stops.

* **Instrument.** Use either [piano A or B](02a-three-strings.md#give-the-bridge-a-coordinate). Keep the coupling $g$ at $1$ or $\sqrt3$ respectively. Let the half-spread $d$ vary anywhere within $0.004$ of $3$ or $\sqrt3$ respectively. This moves each outer held pitch by about a thousandth of a hertz in either direction. As the spread increases, the low pitch falls and the high one rises. Either [natural loss profile](02d-fading.md#what-is-allowed-to-vary) is possible.
* **Hammer.** Start from rest on a known clock. At time zero give each of the three strings its own positive velocity between 10000 and 18000 in sensor units. All triples in this box are allowed. The bridge starts stationary. We know the gain and read signed bridge velocity.
* **Damper.** The middle string gets extra viscous loss. Its midpoint is somewhere from 900 to 1100 ms. Allow a step or the [20 ms linear rise](02e-pair.md#how-to-check-times-between-samples) centred on that midpoint. We assume a calibration has put the final extra loss between **7.9 and 8.1 per second**. Below we take away that information.
* **Recorder.** At 24 kHz keep frames $24000+2850k$ for $k=1,\ldots,12$. Choose the two early frames among **192 through 21360** inclusive, from 8 through 890 ms. All fourteen errors including rounding share a budget of 25 counts RMS. No independence or distribution is assumed. Frame numbers start at zero. The selected pair is **10432 and 21313**.

These are modelling choices. In particular, a hammer floor prevents silence from deciding the problem. The narrow calibration interval is a condition on the result. We haven't measured it on a piano.

## Can you beat 82 ms?

Take the two performances in the listening example. Both use A with unequal natural losses. The three velocities are in low, middle, high order.

| Performance | $d$ | Initial velocities | Final extra loss | First touch | Midpoint |
|---|---:|---|---:|---:|---:|
| Gradual | 3.004 | 10028.28, 10192.18, 10303.97 | 8.1 | 930 ms | 940 ms |
| Sudden | 3.002 | 10000, 10000, 10280.56 | 7.9 | 1100 ms | 1100 ms |

Here is one possible reply to the twelve late questions, in counts.

```text
2561  -1096  -6325  37  5732  982  -1671  -560  -843  -746  -453  1137
```

For **any** earlier frame, answer with the nearest integer to the mean of the two predictions. For our pair this gives 7884 and 127. Both performances explain all fourteen answers. The RMS errors are about 24.725 and 24.963.

Why does this work for every pair? For each performance separately, sum the squared errors of the twelve late replies. Find the largest absolute error of a common reply over **all 21,169 early frames**. Add twice its square to the first sum. Even this charges less than $14\cdot25^2$ for each performance. The respective RMS bounds are below 24.973 and 24.974. The [player](../listen.html#hammer) lets you try to spend that last fraction of a count.

The replies agree no matter which frame the listener requests next. An estimate made from those replies must miss at least one of the two midpoints by **80 ms**. The first touches are 170 ms apart, so the corresponding limit is **85 ms**.

The WAV plays the two underlying motions, with the difference taken before rounding. The 2.5 s clips have 8 ms edge fades and 200 ms gaps. The common replies are allowed errors in the experiment. The WAV preserves the disagreement so we can hear it.

## What changes the answer?

| Information available | Limit on the worst midpoint error |
|---|---|
| Extra loss anywhere from 4 to 12, any two early frames | Exactly **100 ms** |
| Calibrated, any one early frame | At least **90 ms** |
| Calibrated, the [old 154-cycle pair](02e-pair.md#keep-one-reading-then-move-it) | At least **83.5 ms** |
| Calibrated, best possible choice of two frames | **80 to 82 ms** |

For the first two rows repeat the common-reply construction with the strikes in [the program](../before.py). Use the rounded means for the late replies as well. For one early question use thirteen samples in the RMS.

* **Without calibration**, midpoints at 900 and 1100 ms with strengths 4.8 and 4 both fit every pair, within 22.69 counts RMS. Guessing the beat always gives 100 ms. The two strikes are quite even. The largest kick in either is less than 1.022 times the smallest.
* **With just one early reading**, midpoints at 920 and 1100 ms both fit wherever we put it, within 24.87 counts RMS.
* **With the old pair**, frames 12914 and 21314, a different common reply admits 933 and 1100 ms, within 24.855 counts RMS. That pair worked well for the two observed notes in the previous study. This question asks it to handle a different family of strikes and tunings.

**A lighter strike can hide the change even if we know the entire past.** Lower the hammer floor just for this example. Give all three strings exactly 7500 on A with unequal losses and $d=3$. Compare sudden presses at 900 and 1100 ms with strengths 4.7 and 4. The two histories are identical until 900 ms. Rounding the mean of the twelve late predictions gives total error norms below 89.39 and 88.77 counts, both within $25\sqrt{14}$. Rounding any two early readings adds at most half a count apiece. To reproduce the predictions, scale the responses to three kicks of 10000 by three quarters before rounding.

There is also a simple obstruction if we leave **all eight initial coordinates free**, as in the previous fit. Fix one instrument, one strength and two switch times. Choose the same state after both presses. Propagating back through either history gives a candidate earlier motion. Agreement at two fixed early samples imposes only two homogeneous linear equations on the common eight-dimensional state. At least six dimensions remain, and the state can be scaled. Even a lower bound on its norm leaves this obstruction in place. A positive three-string hammer strike is a much more specific preparation.

## How to guarantee 82 ms

The reader makes only three weighted sums. It starts with a useful shortcut. Restrict the answer to **982 through 1018 ms**. If the true midpoint is anywhere from 936 to 1064 ms, even the worst choice in that short range is already within 82 ms. All the work is at the two ends of the drummer's window.

1. Use the twelve late counts to select A or B, then common or unequal losses. Each decision compares a weighted sum with a threshold. These decisions only have to work on the two end intervals.
2. Pick the corresponding row below. Form a score $s$ on the twelve late and two early counts using the integer weights in `TIME` in [before.py](../before.py), divided by $10^7$.
3. Return $982+(c-s)/k$ milliseconds, clipped to $[982,1018]$.

| Choice | $c$ | $k$ | Smallest checked timing margin before allowances, counts |
|---|---:|---:|---:|
| A, common | −57.50 | 1.28 | 106.914 |
| A, unequal | −50.86 | 1.13 | 94.570 |
| B, common | −93.50 | 2.70 | 183.335 |
| B, unequal | −78.00 | 2.70 | 190.561 |

The margins are rounded down. For $0\le u\le36$, we check that **even after noise** a midpoint at $900+u$ gives $s\ge c-ku$, and one at $1064+u$ gives $s\le c-ku$. The first forces the answer at or below $982+u$. The second forces it at or above $982+u$. This proves the guarantee. On the common reply above the reader returns **1018 ms**. Both 940 and 1100 are within 82 ms.

**To estimate first contact**, subtract 5 ms from the answer. The true correction is either 0 or 10 ms, so the error is at most **87 ms**. Together with the two performances this puts the best first-contact guarantee between **85 and 87 ms**.

### How the pair surfaced

Look again at the difference sound. An early reading where the rivals differ by 90 counts can cost each performance roughly 45 counts of error. Picking a frame where the difference vanishes costs them nothing. The two selected frames sit near different peaks of the disagreement.

We alternated between finding hard rival performances and trying readings near their largest disagreements. For a trial pair, sample the two end intervals, tuning limits, strengths, laws and hammer corners. Seek a direction separating the early and late predictions at matching $u$. One way to do that is to find the point nearest zero in the convex hull of their differences. Its direction gives a separating score when the distance is positive. Round the weights and fit a straight threshold between the two sets of scores. The sampled search suggested the pair and weights. The checks below use neither the optimiser nor a claim that it found the best pair.

<details>
<summary>Checking a continuum of tunings, strikes, strengths and times</summary>

Run `python3 before.py`. The [tests](../tests/test_before.py) also compare individual forward trajectories with the combined scores.

**Separate the hammer.** The score before errors is linear in the three initial velocities. For coefficients $a$ and threshold $q$, the minimum of $a^\top h-q$ on the hammer box is

$$
14000\sum_i a_i - 4000\sum_i |a_i| - q.
$$

Reverse signs for a decision in the other direction. In particular, the worst hammer can be different for every comparison.

**Propagate the scores.** Let $E_0,E_1$ denote the undisturbed and fully damped transitions in [scaled positions and velocities](02c-damper.md#checking-a-continuous-range-of-strengths). Let $J$ insert the three initial velocities and $h_b$ read the bridge velocity. For a late time $t$ and midpoint $\tau$, in seconds, the row of three coefficients is

$$
h_b E_1(t-\tau-0.010)\,U\,E_0(\tau-0.010)J .
$$

For a sudden press $U=E_1(0.010)E_0(0.010)$. For a rise integrate the [linear ramp](02e-pair.md#how-to-check-times-between-samples) forward. Early rows are $h_b E_0(t)J$. The program combines the late sensor rows with their weights first. It advances the right factor from the earliest possible midpoint and the left factor from the latest. All propagation goes forward.

**Bound the interpolant.** Take consecutive time cells of six frames, or 0.25 ms, on each end interval. Interpolate on equally spaced grids of four times, three strengths and four spreads, including endpoints in each variable. Convert each axis to [Bernstein form](03c-contact.md#checking-every-time-between-samples) on its interval. For instance, from four samples $a,b,c,d$ the two inner cubic controls are $(-5a+18b-9c+2d)/6$ and $(2a-9b+18c-5d)/6$. The controls of a straight threshold line are just its values at the four nodes. Every interpolated margin is a convex combination of the resulting controls. Apply the hammer formula separately to each one.

The smallest control over both intervals and both laws exceeds 1340 counts for the piano decision, 255 for the natural loss decision and 94.57 for timing. Three checks per history suffice because we verify the loss and timing decisions on the correct branch of the preceding tests.

**Pay for interpolation.** In energy norm every forward transition contracts. The stiffness eigenvalues divided by $(2\pi\cdot440)^2$ remain in $[0.995,1.005]$ by the [four-frequency formula](02a-three-strings.md#what-the-four-frequencies-give-away). Converting an operator bound to scaled Euclidean norm costs less than 1.01. For any weighted sum use

$$
C=1.01\cdot31200\cdot\sqrt{14}\cdot1.0001 < 118000.
$$

Here 31200 bounds the initial norm, and every normalised weight vector has length below 1.0001, checked by integer squares. The following bounds apply to the unrounded score.

* **Time.** The first midpoint derivative inserts $UG_0-G_1U$ between the outer transitions, where $G_0,G_1$ are their generators. For a step this is the jump in the generator between two contractions. For a rise integrate the derivative of $U(D,s)G(s)U(s,0)$ from $0$ to $D=0.020$. Only the term containing $G'(s)$ remains. Its integral has norm at most $\gamma$ because the damping fraction increases from zero to one. The sign reverses for the displayed insertion. Each further derivative costs at most the sum of generator norms, below 5600 in energy coordinates. The fourth derivative is therefore bounded by $C\cdot8.1\cdot5600^3$.
* **Strength.** Write the additional loss as $\gamma f(t)$ with $0\le f\le1$. In the [forced energy inequality](02c-damper.md#checking-a-continuous-range-of-strengths), use $\sqrt f$ times the touched velocity as output and apply $\sqrt f$ times the input force. The same bounds hold. From unit initial norm the output has time-integrated squared magnitude at most $1/(2\gamma)$. The $k$th strength derivative starts at zero and is driven by $-k$ times the previous weighted output, applied through $\sqrt f$. The gain to the weighted output is at most $1/\gamma$, and to the state at most $1/\sqrt{2\gamma}$. Hence the third derivative of the score is bounded by $3C/7.9^3$.
* **Spread.** Differentiating the generator in $d$ gives two entries of opposite signs and magnitude $\pi$ in different rows and columns. Its energy norm is below $1.01\pi$. Insert this derivative four times at ordered instants along the entire motion. The ordering cancels the factorial from differentiation. Including the last reading at 2.425 s, the fourth derivative bound is $C(1.01\pi\cdot2.425)^4$.

Multiply each derivative bound by the maximum absolute product of distances from its nodes, divided by the factorial of the derivative order. For a cubic on an interval of length $l$ that product is at most $l^4/81$. For the strength quadratic it is at most $0.385(0.1)^3$. With $l=0.00025$ for time and $0.008$ for spread, the errors in counts are below 0.338, 0.047 and 0.001 respectively.

For a joint bound use $I-TGS=(I-T)+T(I-G)+TG(I-S)$ for the three interpolation operators in that order. The row sums of absolute weights converting samples to controls bound the operator norms by $17/3$ for the cubic and 3 for the quadratic. Thus the total is below $0.338+(17/3)(0.047+3\cdot0.001)<0.63$ count.

**Pay for arithmetic and measurement.** The [fixed-point transitions](02d-fading.md#how-can-we-check-every-time) use unit $10^{-30}$, 15 squarings and argument norm below 0.1 before squaring. The initial error below $10^{-24}$ grows by at most a factor four plus $8\cdot10^{-30}$ per squaring, leaving less than $10^{-14}$ per transition. The [64-piece ramp](02e-pair.md#how-to-check-times-between-samples) has the same local series bounds in the forward direction. Each score path has fewer than 1000 transitions. Propagating each local error through the rest of the path costs at most 1.01 in ordinary norm for the exact product. Equivalently in energy norm the total perturbation is bounded by $(1+2\cdot10^{-14})^{1000}-1$ with ample room for matrix rounding. Even after multiplying by $C$ and the three control conversion factors this costs less than 0.001 count. The early-frame counterexamples use fewer than 22000 steps and add 0.001 count to every RMS bound. All control conversions and sign checks use integers.

Allow 0.7 count for interpolation and arithmetic. Measurement errors move a score by at most $1.0001\cdot25\sqrt{14}<93.6$ counts. The combined allowance is below 94.3, within every checked margin.

</details>

## Where should a calibration come from?

A passage on the same instrument might supply a useful tuning interval. The final damping strength may also depend on the player's gesture. How much can we infer about the **next** press if the previous ones tell us only how fast the motion died away, with uncertain hammer strikes each time?

In [Can one press date another?](02g-calibration.md) an earlier note gives a one-sided bound on the strength. Try changing that note while keeping all fourteen disputed readings fixed.

*Research note developed with OpenAI Codex. These are synthetic signals from a four-coordinate model. No recorded piano was tested.*

[Two early readings](02e-pair.md) · [Quarter cycle](03f-bridge-probes.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
