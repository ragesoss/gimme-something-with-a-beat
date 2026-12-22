# Which two moments before the press?

[Listen to an abrupt press](../audio/02-fading.wav) · [Listen to a 20 ms press](../audio/02-press.wav) · [Move the two readings](../listen.html#paired)

The drummer knows roughly when the pianist stopped a string. The recorder missed the entire change. It kept twelve readings after the press and can recover **two** from before it. Which would you take?

On these notes, try **538.083… and 888.083… ms**. They are exactly 154 cycles of 440 Hz apart. We can place the midpoint of the press within **67 ms** on either note, even if we don't know how abruptly the pianist pressed down.

Move both readings just 14 frames earlier. Now a change at **900 ms** and one at **1100 ms** both fit again. The guaranteed error goes back to 100 ms.

## A way to hear the problem

Play the first note of each pair. The same hammer sets the same three strings ringing on a [moving bridge](02c-damper.md#why-the-other-strings-tell-us-anything). At the one-second beat the middle string in the second recording has already spent 10 ms feeling the damper. At that instant the string's velocity differs by about 25 counts at the playback gain. The bridge velocity differs by less than **0.02** count. Over the entire recording the rounded bridge signals never differ by more than **one count**. The same comparisons hold on the second note, which has unequal losses.

Why so little at the bridge? The damper acts directly on the string's velocity. The bridge feels the string through its displacement. At an abrupt contact the string's acceleration can jump. Position and velocity stay continuous, so the force on the bridge stays continuous too. The [tests](../tests/test_paired.py) integrate the motion independently through the press and compare the two sensors. The small numbers here depend on the instrument and the hammer strike.

## Give the listener the same note four ways

Use the [fading unison](02d-fading.md#what-is-allowed-to-vary) with its two candidate pianos A and B. Each has three strings and a bridge. The listener gets signed bridge velocity at a fixed gain. Each clip is a separate puzzle.

* The two natural loss profiles in inverse seconds are $(1,1,1,1)$ and $(0.5,1,1.5,0.8)$ in low, middle, high, bridge order. The listener must consider both. All eight initial displacements and velocities are free.
* Allow uninterrupted ringing or extra damping on any one string or the bridge. The final added loss $\gamma$ can be anywhere from 4 to 12 per second. It either switches on at $\tau$ or increases linearly from zero at $\tau-10$ ms to its final value at $\tau+10$ ms. Allow every **midpoint** $\tau$ from 900 to 1100 ms. No new impulse is allowed.
* Keep the twelve samples at frames $24000+2850k$ for $k=1,\ldots,12$ at 24 kHz. The first is at 1118.75 ms. Add two samples before 890 ms. All fourteen share a budget of 25 counts RMS, including rounding. Errors can conspire.
* The [generator](../render.py) uses the same strike on instrument B in every clip, with extra damping 8 on the middle string and midpoint 1000 ms. Each file contains the common losses followed by the unequal losses. The two 2.5 s notes have 8 ms edge fades outside the readings and 200 ms of silence between them.

We tried placements on these synthetic examples. The numbers describe what a listener can conclude **given these counts**. Another strike could give different answers. We make no claim that the pair is optimal.

## Keep one reading, then move it

In [the previous experiment](02d-fading.md#the-timing-trade) the only early reading came 5686 frames before the beat. Keep it and add one 5400 frames further back, exactly **99 cycles** at 440 Hz. Then try moving the old reading 3000 frames later. This gives **154 cycles**. Both designs still identify B's middle string. They also settle which natural loss profile was used, including on the first note where one earlier reading left both possible.

| Early frames from note start | Natural losses | Two midpoints that fit, ms | Every fit lies between, ms | Best worst-case error, ms |
|---|---|---|---|---|
| 12914 and 18314 | Common | 930 and 1085 | 924 and 1092 | 77.5–84 |
| 12914 and 18314 | Unequal | 927 and 1088 | 924 and 1092 | 80.5–84 |
| 12914 and 21314 | Common | 946 and 1070 | 944 and 1074 | **62–65** |
| 12914 and 21314 | Unequal | 944 and 1074 | 943 and 1077 | **65–67** |

Each row applies to **both recordings** of that note. For every listed midpoint, **either damping law** fits each recording. The added strengths for the two witnesses are respectively $(7.67,9.91)$, $(7.64,9.80)$, $(7.66,9.40)$ and $(7.65,9.42)$. Refit the eight coordinates separately for each history. The largest of the 32 RMS errors is below 24.91.

The lower limit on the best error is half the distance between the two possible times. The upper limit is half the width of the enclosing interval. For instance the last row forces at least 65 ms of error. Guessing **1010 ms** guarantees at most 67 ms. We haven't decided every time inside.

**When did the damper first touch?** The drummer's initial window for first contact is 890–1100 ms. In every row, take the earlier witness with the gradual press and the later one with the abrupt press. That adds 10 ms to their separation. The outer interval also extends 10 ms to the left. So add **5 ms to both error bounds** and shift the estimate 5 ms earlier. For the last row, guessing 1005 ms guarantees at most 72 ms and no guess can guarantee less than 70 ms.

## The gap alone can mislead

The 154-cycle pair reads $(-4628,5224)$ on the first clip. The fast 440 Hz oscillation returns to the same phase. The four coupled frequencies have meanwhile moved relative to one another. A history invented to explain one large swing of the bridge must also explain a large swing the other way.

Here are three placements where **both ends of the drummer's window still fit**, under either law, on all four clips. The last column gives upper bounds on the largest RMS error among the eight fits in each row.

| Early frames | Spacing | First clip's counts | Strengths at 900 and 1100 ms | RMS below |
|---|---|---|---|---:|
| 12900 and 21300 | 154 cycles | 7 and −32 | 8 and 8 | 3.59 |
| 21096 and 21314 | About four cycles | 5228 and 5224 | 7.5 and 10 | 20.63 |
| 21300 and 21314 | About a quarter cycle | −32 and 5224 | 7.5 and 9.8 | 20.61 |

In the first row, even knowing the **exact strength** does nothing for timing. The other two spacings come from attempts to distinguish [two shapes of a press](03d-phase.md) and to [locate a sudden change](03f-bridge-probes.md). Those experiments used readings inside the window.

### Move just the pair, keeping the other experiment's rules

In [the quarter-cycle experiment](03f-bridge-probes.md) the listener keeps the original thirteen readings at 25 counts RMS and adds two, each with ten counts of error. The press is abrupt. Frames 23381 and 23395 put contact strictly between 945 and 1075 ms on both clips.

Repeat **that** test with the extra pair 200 ms earlier, at frames **18581 and 18595**. Keep all thirteen original readings. The shift is exactly 88 nominal cycles, so the gap and the nominal phases survive. The timing improvement disappears.

| Losses | Contact, ms | Added loss | Original RMS below | Each new error below |
|---|---:|---:|---:|---:|
| Common | 900 | 7.09 | 11.34 | 0.10 |
| Common | 1100 | 10.33 | 21.85 | 0.03 |
| Unequal | 900 | 7.24 | 11.86 | 0.08 |
| Unequal | 1100 | 10.05 | 24.70 | 0.07 |

The function `shifted_quarter` in [paired.py](../paired.py) chooses a trial state by multiplying both new equations by ten before least squares, then checks every error in the original units. This control also explains why we wanted a long gap. Both new readings now fall within 12 ms of the old early sample.

## How to check times between samples

Run `python3 paired.py`. The fits above give explicit times and strengths. To rule a history out, we must cover **every** time and strength in the rejected region. The program raises an error if subdivision leaves any cell unresolved.

As in [the one-reading calculation](02d-fading.md#how-can-we-check-every-time), set the clock to zero at 900 ms. Let $x$ be the state of the final motion extrapolated back to that instant. Write $E_0$ and $E_1$ for propagation before and after the change, and $h$ for the bridge velocity sensor. With $u$ the midpoint and $p$ the time of an early reading, its row is

$$
h E_0(p-u) K E_1(u).
$$

For a step, $K=I$. For a rise of duration $D=0.020$ seconds, let $U$ carry the state from the beginning to the end of that rise. Then

$$
K=E_0(D/2)\,U^{-1}\,E_1(D/2).
$$

Read the product from right to left. Run the final motion to the end of the rise, go backwards through the changing damping and continue back to the early reading. The twelve late rows $hE_1(t_k)$ are common to both laws. This works because the state can be refitted and the entire press lies between the two groups of readings.

<details>
<summary>Checking a rectangle of times and strengths</summary>

Stack the twelve late and two early rows into $M$, in that order. A fit needs $y=Mx+e$ with $\|e\|\le25\sqrt{14}<94=\epsilon$. Use Euclidean norms and their induced matrix norms, bounded by Frobenius norms where convenient.

**First reduce the list of possible instruments.** The two versions of each note differ by less than two counts in norm on the twelve late samples. Give a rival 96 counts on the abrupt recording's tail alone. The [earlier interval test](02d-fading.md#how-can-we-check-every-time) excludes free motion and every intervention except B's middle string and A's bridge. This covers both recordings. The remaining checks use the actual fourteen counts of each recording, allowing each its own state.

**Bound the state.** In a strength interval $[a,b]$, write $J=(b-a)^2/(8a^2)$ and $\rho=10^{-8}$. Take $P$ to be a rounded left inverse of the average late matrix at the two endpoints, with two zero columns appended. It need not be an exact inverse. Bound $\|I-PM\|$ by

$$
F=\max_{g=a,b}\|I-PM_g\|_F+\|P\|_F(4J+\rho).
$$

Here $M_g$ uses computed endpoint rows. The zero columns make this bound independent of the early readings. If $F\ge1$, split the interval. Otherwise $x=Py-Pe+(I-PM)x$ implies

$$
\|x\|\le B=\frac{\max_y\|Py\|+\epsilon\|P\|_F}{1-F}.
$$

The maximum covers both recordings of the note.

**Choose a combination of readings.** For any weights $w$, suppose a row $r$ approximates $w^\top M$ within $\eta$. Set $v^\top=w^\top-rP$. Since $v^\top M=(w^\top M-r)+r(I-PM)$, a fit requires

$$
v^\top y-\epsilon\|v\|-FB\|r\| \le B\eta.
$$

At the time cell's centre compute $r=w^\top M_g$ at both strength endpoints for both laws. For intermediate strengths use linear interpolation. The left side is concave in $r$, so if **each endpoint** strictly violates the inequality with the same $\eta$, the whole segment does. This is the reason for subtracting $rP$. It lets the test adjust to changing strengths while using just one initial set of weights. The weights are a rounded residual at a representative matrix, computed by updating the late least squares fit with two more rows. Any weights passing the test suffice.

**Interpolate in strength.** For the twelve late rows use the [energy estimates](02c-damper.md#checking-a-continuous-range-of-strengths) as in Study 2d. Their combined interpolation error is at most $4J$. For either early row we also have a bound of $4J$ individually. To see it, write the product as $hE_0(p-u+D/2)U^{-1}E_1(u+D/2)$ with $D=0$ allowed. The two backward factors together cost at most $e^{1.5(0.573)+0.12}$ in energy norm. The exponent allows natural losses throughout and extra loss of integral at most $12D/2$. For $U^{-1}$ each strength derivative adds a factor at most $D/2$ to its propagation bound. Differentiate the evolution equation and insert the velocity projection at ordered times. The integral of the linear ramp fraction is $D/2$, and ordering cancels the factorial from differentiation. For $E_1$ the first and second derivatives are bounded by $1/(2\gamma)$ and $1/\gamma^2$. By the product rule the early second derivative in ordinary norm is bounded by

$$
1.01 e^{1.5(0.573)+0.12}
\big(1+0.12+0.12^2\big)/\gamma^2 < 4/\gamma^2.
$$

The factor 1.01 converts from the energy norm. The strength and rounding part of $\eta$ is therefore $(4J+\rho)(\|w_{\rm late}\|_2+\|w_{\rm early}\|_1)$.

**Move the press in time.** Let $m$ be the cell centre, $l$ its maximum distance from either edge in seconds, $H=l+0.010$, and

$$
z=\sum_{i=1}^2 w_{12+i} hE_0(p_i-m).
$$

Let $\Pi$ select the scaled position and velocity at the damped site. Add the following to $\eta$,

$$
1.4\, b\,l\big(\|z\Pi\|+7H\|z\|\big).
$$

Here is a derivation. In the undisturbed first-order generator $G_0$, the two columns for this site are a rotation at $2\pi\cdot440$ plus a perturbation of norm below 5.5. Both surviving sites have the central held pitch. The coupling column has length $\pi\sqrt3$ and the velocity column has loss at most 1.5, in orthogonal directions. Integrating the projected row relative to that rotation gives

$$
\|z E_0(m-s)\Pi\| \le \|z\Pi\| + 7H\|z\|
$$

for $|s-m|\le H$, since $5.5\cdot1.01e^{1.5H}<7$ for $H\le0.11$.

During the rise let $Z(s)$ carry a state at time $s$ backwards to the weighted early reading. Compared with the undisturbed row, variation of constants adds an integral of the touched velocity projection times the extra damping rate. The free propagator in this integral has norm at most $1.01e^{1.5D}<1.05$. The bound on $\|Z(s)\Pi\|$ thus grows by at most $e^{1.05\cdot0.12}$ by the integral inequality for exponential growth.

Translating the rise differentiates the damping rate into a constant of magnitude $\gamma/D$ across the rise. The ends produce no jumps in the rate. Variation of constants sandwiches the velocity projection between $Z(s)$ and propagation from the final motion back to $s$. The latter has norm at most $1.01e^{0.15}$. Integrating over $D$ gives the derivative bound with $1.01e^{0.15+1.05\cdot0.12}<1.4$. The [step derivative](02d-fading.md#how-can-we-check-every-time) obeys the same bound. The rapid rotation contributes through the projection, so the estimate stays useful even at 440 Hz.

</details>

<details>
<summary>Numerical allowances and independent checks</summary>

**Integrating the rise.** The [code](../paired.py) uses 64 equal pieces for the backwards map. In local time $s$ from 0 to 1 the equation on each piece is $X'=(A+sB)X$. The coefficients of its power series obey

$$
(k+1)X_{k+1}=A X_k+B X_{k-1},\qquad X_{-1}=0.
$$

Here $\|A\|<0.88$ and $\|B\|<0.00006$. For unit initial norm, the sum of coefficient norms weighted by $10^k$ is at most $e^{10(0.88)+50(0.00006)}$ by comparison with the scalar recurrence. Truncating after degree 24 costs less than $10^{-21}$ per unit input. Fixed-point arithmetic uses unit $10^{-30}$. The rounded local matrices differ by less than $10^{-25}$ in norm, including the accumulated slope. For the propagated inputs of norm below 2, coefficient norms stay below 2 by the recurrence. Each coefficient error is bounded by $0.881$ times the larger of the previous two errors plus $10^{-24}$, relative to an exact step with the same input. Summing over the 24 terms costs less than $10^{-21}$. Propagation of each local error through the remaining rise costs less than 1.2. The total error in the backwards map is below $10^{-17}$.

**Reusing the map.** Interpolate $K$ in strength at $4,5,6,8,10,11,12$. Its seventh derivative has norm at most $1.01e^{0.15}(0.02)^7$ by the ordered-integral argument above, allowing 10 ms for each of the two strength-dependent factors. With $x=\gamma-8$, the node product $|x(x^2-16)(x^2-9)(x^2-4)|$ is at most $4\cdot16\cdot9\cdot12$. Divide the product times the derivative bound by $7!$ to get an error below $3\cdot10^{-12}$. Each interpolation weight is at most $8^6$ divided by the product of distances from its node to the other nodes, which is at least 144. The [fixed-point exponential](02d-fading.md#how-can-we-check-every-time) has error below $10^{-16}$ per step. Including both exponentials around the backwards map gives node errors below $10^{-15}$. Even the coarse weight bound keeps the interpolated error below $2\cdot10^{-11}$.

Each time on the subdivision grid uses at most twenty binary steps per direction. As in [the preceding calculation](02d-fading.md#how-can-we-check-every-time), full propagation through the remaining time bounds accumulated local errors. The natural backward row before rounding is accurate to $10^{-12}$ in norm. In the time bound its two weights have combined Euclidean norm below 2. Rounding the weighted row down to the $10^{-10}$ grid costs less than four grid units including propagation error. For the observation matrices, the row errors, interpolation of $K$ and final grid rounding over 112 entries fit inside $\rho$.

The search uses floating point to propose weights and an approximate left inverse. It checks the inequalities with integers, rounding upper bounds outwards. Fixed-parameter witnesses use [rational least squares](../damped.py). The [tests](../tests/test_paired.py) also integrate the changing system forwards by fourth-order Runge–Kutta, check the sensor values and refit one near-boundary history starting at the **beginning** of the rise.

</details>

## What would make a good pair on another note?

A moving bridge offers two clocks. The fast oscillation tells us how much a 14-frame shift can matter. The slow beating tells us why two readings at the same nominal phase can see very different motion. If an earlier passage gives us uncertain estimates of the four resonances, which spacings still give useful timing information across all those tunings?

[Choose before the hammer strikes](02f-before.md) takes up this question with two ranges of tunings, a positive hammer strike and a calibration of the extra loss.

*Research note developed with OpenAI Codex. All sounds are synthetic. No piano recording was used.*

[One early reading](02d-fading.md) · [A quarter cycle](03f-bridge-probes.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
