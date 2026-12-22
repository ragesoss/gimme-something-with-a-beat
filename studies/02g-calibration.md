# Can one press date another?

[Listen to the two pairs](../audio/02-calibration.wav) · [Swap the earlier note](../listen.html#calibration) · [Run the calculation](../calibration.py)

A pianist plays a note and stops its middle string somewhere near the beat. Fourteen readings of the bridge survive. They fit a press **100 ms early** and a press **100 ms late**. Put another track from the album in front of this one.

* With the first track, the disputed press must come **after** the beat.
* With the second, it must come **before** the beat.
* With a third, both extremes still fit. We could collect as many tracks of that kind as we like.

The fourteen disputed readings stay exactly the same. The listener gets no timings or hammer strengths from the score. The link we try is a limit on the change in **final damping strength** between the two performances.

This is a synthetic example. The bound on change is an assumption. We can calculate how much of it we need.

## Listen for the reversal

The WAV plays two possible albums of two notes each. In each pair the first note is the reference. Listen for the softer strike that follows. Try singing the beat one second into each sound. Which way did the damper move relative to that beat?

| Pair | Reference we played | Disputed note we played | Where every fitting disputed midpoint lies |
|---|---:|---:|---|
| First | 900 ms | 1100 ms | Later than 1010 ms, up to 1100 ms |
| Second | 1100 ms | 900 ms | From 900 ms to earlier than 990 ms |

For this table allow a change of at most **0.05 per second** in the extra loss coefficient. Allow five counts RMS of error on the reference and 25 on the disputed note. Even if the damper comes down gradually over 20 ms, **first touch** is on the indicated side of the beat. It can precede the midpoint by at most 10 ms.

Copying the first note's timing would get both answers wrong. A listener estimating the disputed midpoint can say **1055 ms** in the first case or **945 ms** in the second. Either estimate is within **45 ms** of every compatible midpoint. The disputed counts alone give an exact worst error of **100 ms** for the best estimate.

Each sound lasts 2.5 seconds with 8 ms edge fades and 200 ms between sounds. The WAV plays the underlying motions. The two softer sounds differ. The common readings below are one permitted report from either motion.

## What goes from track to track?

Use the [three strings and moving bridge](02a-three-strings.md#give-the-bridge-a-coordinate) and the [hammer experiment](02f-before.md#what-the-guarantee-costs). Give **each note independently** all of these freedoms.

* Choose A or B, either of the [two natural loss profiles](02d-fading.md#what-is-allowed-to-vary) and any deviation of the half-spread $d$ within $\pm0.004$ of its nominal value. Start from rest on a known clock. At time zero give each string its own velocity from 10000 through 18000 in sensor units. Keep the bridge initially stationary.
* Add extra viscous loss to the middle string. Allow any final strength $4\le\gamma\le12$ per second, either a sudden step or a linear rise over 20 ms, with midpoint anywhere from 900 through 1100 ms.
* Read signed bridge velocity with known gain at 24 kHz. In the order used here take frames $24000+2850k$ for $k=1,\ldots,12$, then frames 10432 and 21313. Frame zero is the strike. All fourteen errors on one note, including rounding, share its RMS allowance. Errors can conspire across notes.

Give the listener just one extra inequality,

$$
|\gamma_{\rm disputed}-\gamma_{\rm reference}|\le\delta.
$$

This even lets the tuning, natural losses and choice of instrument vary between tracks. The actual examples in the listening file all use A at $d=3$ with unequal natural losses. Imposing the same piano and tuning on both notes would still admit those examples. A shared piano alone says nothing here about whether the player applies the same damping.

### Three lines of evidence

Here are the two possible references and the single disputed report, in that order. The last two numbers on each line come from before the damper moves.

~~~text
4493  -2012  -11188  26   9974  1894  -2357  -1124  -2472  -1303   262  2036  14043  211
4628  -2035  -11430  68  10265  1833  -2760  -1063  -1949  -1343  -293  2062  14043  211
2541  -1127   -6320  24   5659  1043  -1426   -613  -1246   -738    -2  1144   7867  123
~~~

The two references have identical readings before the window. Now look at the eleventh count, 2.30625 seconds after the strike. It swings from +262 to −293. The disputed recorder gives us −2. A small late reading could come from a lighter hammer, from damping or from the strings cancelling one another. We need the pattern across the note to tell us what that −2 can mean.

Here are complete fits in playback order, all steps. Velocities are in low, middle, high order.

| Note | Initial velocities | Extra loss per second | Midpoint, ms | RMS error below |
|---|---|---:|---:|---:|
| First reference | 18000, 18000, 18000 | 4 | 900 | 0.31 |
| First disputed performance | 10000, 10000, 10065 | 4 | 1100 | 24.87 |
| Second reference | 18000, 18000, 18000 | 5.18 | 1100 | 0.35 |
| Second disputed performance | 10149, 10157, 10152 | 5.18 | 900 | 24.79 |

Round each reference prediction to the nearest count. For the disputed line round the mean of the two predictions at each frame. Both explanations fit the disputed line on **the very same instrument**. Give us the exact tuning and the same ambiguity remains.

### Carry one inequality

Read the reference by itself. The first line requires $\gamma<4.045$. The second requires $\gamma>5.125$. In particular we can make a decision with the second line while still allowing strengths all the way up to 12 in our summary.

Now read the disputed line. Every explanation must pass these four implications.

| If the strength on this note is | Its midpoint must be |
|---|---|
| At most 4.095 | Later than 1010 ms |
| At most 4.135 | Later than 1000 ms |
| At least 4.985 | Earlier than 1000 ms |
| At least 5.075 | Earlier than 990 ms |

Add 0.05 to the first reference bound or subtract it from the second. This gives the first and last rows. The [earlier guarantee](02f-before.md) asked for a narrow interval around 8 to handle every possible future note. Here a one-sided bound suffices for **these particular disputed readings**. We chose the examples and the tests together. The computation keeps the reference and target separate when applying those tests.

Try the reader with Python 3 from the project directory.

~~~python
from calibration import WEAK, STRONG, TARGET, learn, locate

for note in (WEAK, STRONG):
    strength = learn(note, rms=5)
    print(locate(TARGET, strength, drift="0.05"))
~~~

The output encloses all compatible midpoints. A tightened endpoint is excluded. For new data, a returned interval can contain impossible times. One still needs a fit to establish that the assumptions are consistent.

## How stable would the press have to be?

The two middle rows let us push the change allowance until the side of the beat is in doubt. Now ask about the **midpoint** only.

| Reference at five counts RMS | Side proved through this $\delta$ | The beat and both sides fit at this $\delta$ |
|---|---:|---:|
| First | 0.09 | 0.10 |
| Second | 0.14 | 0.16 |

The thresholds for losing the decision are bracketed, with gaps of 0.01 and 0.02 per second respectively. The second calculation leaves 0.15 open. To check the right column, keep exactly the same counts and use the following alternatives, all sudden presses on A with unequal losses.

| Pair | Midpoint, ms | Extra loss | $d$ | Initial velocities | RMS error below |
|---|---:|---:|---:|---|---:|
| First reference | 900 | 4.041 | 2.9999 | 18000, 17998, 18000 | 4.95 |
| First target | 1000 | 4.141 | 2.9994 | 10019, 10076, 10078 | 24.99 |
| Second reference | 1100 | 5.13 | 3 | 17992, 18000, 17991 | 4.93 |
| Second target | 1000 | 4.97 | 3 | 10109, 10046, 10170 | 24.96 |

Move the first target to 999.99 ms or the second to 1000.01 ms. Both still fit within 25 counts RMS. The original pairs continue to fit for any nonnegative allowance. The first alternative uses the freedom to vary the tuning slightly.

## What if every track gets 25 counts?

**Loosen the error allowance on the same two references.** Now a press on the beat can explain the disputed line even with $\delta=0$. Keep the original reference times and velocities. On the first pair use strength 4.15 throughout and disputed velocities $(10024,10074,10084)$. On the second use 4.96 throughout and $(10108,10046,10169)$. Use steps, the original instrument and a disputed time of 1000 ms. Each reference misses by less than 24 counts RMS and each target by less than 24.54.

**Change the answers the recorder gives.** There are informative references even at this error allowance. Add the following counts to the first reference or subtract them from the second.

~~~text
16  0  -16  0  0  0  32  0  -48  0  64  0  0  0
~~~

The original performances still fit within 24 counts RMS. The same two reference inequalities hold, restoring the 45 ms guarantee at $\delta=0.05$. These are deliberately constructed errors. They move the observations away from the competing explanations while keeping the true one just inside the error ball. We make no claim about how often this happens.

**Collect more tracks.** Consider a different reference on the original instrument. Round the mean predictions of these two steps.

| Time, ms | Strength | Initial velocities | RMS error below |
|---:|---:|---|---:|
| 1100 | 4 | 16480, 10000, 16280 | 22.45 |
| 980 | 5.18 | 16645, 10123, 16364 | 22.18 |

Either strength fits this one report. Pair the first explanation with the late disputed performance and the second with the early one. Both albums have constant strength and tuning. The full 200 ms ambiguity survives.

Keep this common report and vary the low-string velocity in each fit by less than one count. By energy contraction this moves a prediction by less than 1.01 counts. Any finite number of **distinct performances** can therefore leave the same ambiguity when the recorder is allowed to give the same answers each time.

<details>
<summary>How to rule out a continuum of other hammer strikes, times and strengths</summary>

Run `python3 calibration.py`. Seven rows of integer weights do the work. Each gives a score $s(y)=w^\top y/10^6$. The search for useful directions used distances from the observations to convex hulls of sampled predictions at the eight hammer corners. A separating direction from a finite search is only a proposal. The following verification uses the published integers directly.

For each row the program proves that the score on **noiseless** predictions throughout the indicated region exceeds a cut. The observation rules out the whole region if

$$
s(y)+r\sqrt{14}\,\|w\|_2/10^6 < \text{cut},
$$

where $r$ is the RMS allowance. Check the sign of the gap first, then square and use integers. For example the second reference gives a HIGH score of about $-4375.883$. Even adding 18.709 counts leaves it below $-4357$. That eliminates every strength up to 5.125.

| Row | Strength region | Midpoints, ms | Cut | Checked lower bound, rounded |
|---|---|---|---:|---:|
| PROFILE | All, on A common or either B | 900–1100 | 1000 | 1027.525 |
| LOW | 4.045–12 | 900–1100 | −4833 | −4832.525 |
| HIGH | 4–5.125 | 900–1100 | −4357 | −4356.364 |
| AFTER | 4–4.095 | 900–1010 | 7 | 7.450 |
| LATER | 4–4.135 | 900–1000 | 6 | 6.593 |
| BEFORE | 5.075–12 | 990–1100 | 1 | 1.398 |
| EARLIER | 4.985–12 | 1000–1100 | 3 | 3.592 |

Apply PROFILE separately to each note. All three original lines exclude those alternatives. The other rows only need to cover A with unequal losses. LOW and HIGH deal with the reference alone. The last four rows use just the disputed counts and a bound on their strength. Each rejected region includes its boundary. All checks allow both laws and the full spread range.

**Cover each region.** Use the [forward propagation from the hammer experiment](02f-before.md#how-to-guarantee-82-ms). The new function `weighted_series` in [before.py](../before.py) can propagate any of these scores, retaining the three separate coefficients of the hammer velocities. Interpolate on equally spaced nodes including both endpoints, now with a cubic in each of strength, time and spread. In `checks` each consecutive pair of strength entries specifies an interval in thousandths per second. The step attached to its left endpoint gives the spacing of successive time nodes in frames. One time cell spans three steps. Interpolate once over the full spread interval.

Convert to Bernstein form in all three variables. The resulting controls bound every interpolated score by convexity. For each control with three coefficients $u_i$, minimise over hammer velocities exactly by taking

$$
14000\sum_i u_i - 4000\sum_i |u_i|.
$$

This permits a different hammer at every control. Retain the smallest value for either press law and subtract the allowances below.

**Allow for interpolation.** As in [the previous calculation](02f-before.md#how-to-guarantee-82-ms), $C=118000$ covers the energy norm conversion, the initial state and all fourteen score weights. Each weight vector after scaling has norm at most 1.0001. All motions are forward contractions in energy coordinates. In a strength cell $[a,b]$ expressed in inverse seconds and a time cell of length $l$ seconds, use these bounds in counts.

| Variable | Fourth derivative bound | Cubic error bound |
|---|---|---|
| Strength | $12C/a^4$ | $C((b-a)/a)^4/162$ |
| Midpoint | $Cb\,5600^3$ | $Cb\,5600^3 l^4/(24\cdot81)$ |
| Half-spread | $C(1.01\pi\cdot 2.425)^4$ | $0.001$ |

For strength, repeat the previous [forced energy estimate](02c-damper.md#checking-a-continuous-range-of-strengths) once more. The fourth derivative has the gain factor $4!/(2a^4)$ from the chain of four forced solutions. The midpoint bound still holds up to $b=12$, since the sum of the two generator norms remains below 5600. Each cubic remainder uses the bound $1/81$ on the product of the four node distances on a unit interval, divided by $4!$ and scaled by the fourth power of the width.

For joint interpolation we use the norm of interpolation **at a point**. Each cubic operator has supremum norm below 2. To see this label its nodes $0,1,2,3$. On $[0,1]$ the only potentially negative basis weight is that of node 2, with magnitude $x(1-x)(3-x)/2\le3/8$. On $[1,2]$ both end weights can be negative, with combined magnitude $(x-1)(2-x)/2\le1/8$. Use symmetry for the last interval. The signed weights sum to one. Hence the sum of absolute weights never exceeds $1+2(3/8)$. Telescoping in table order bounds the joint error by the first error plus twice the second plus four times the third.

**Allow for arithmetic.** Each fixed-point transition has error below $10^{-14}$ as in [Study 2f](02f-before.md#how-to-guarantee-82-ms). A score path here uses fewer than 3000 steps, including the ramp. Even after multiplying $(1+2\cdot10^{-14})^{3000}-1$ by $C$ and the three control conversion factors $(17/3)^3$, the error costs less than 0.01 count. We charge that amount in every cell. The fits use the earlier 0.001 count RMS padding. The [tests](../tests/test_calibration.py) also compare the weighted propagation with individual trajectories and check the fourteen sample positions in each sound.

</details>

## What could test the link itself?

Try collecting two references with the first and second lines of counts at five counts RMS. They separately require strengths below 4.045 and above 5.125. If each were within 0.05 of the same disputed press, their strengths could differ by at most 0.10. The observations would reject the proposed link **before we played the disputed note**.

The [three-reading experiment](03g-joint-press.md) uses readings close to the change to learn its timing and shape at a given strength. Could a few such readings on ordinary earlier notes let us measure the variation in strength separately from the player's timing?

[How steady was the damper?](02h-variation.md) bounds the actual variation between these two references and asks what a random check of earlier performances buys us.

*Research note developed with OpenAI Codex. All motions and error examples are synthetic. No recorded piano was tested.*

[Choose before the hammer strikes](02f-before.md) · [Album problem](05-album.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
