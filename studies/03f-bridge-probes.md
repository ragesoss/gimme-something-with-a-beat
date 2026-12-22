# What can a quarter of a cycle tell us?

Two readings less than a millisecond apart can narrow a **200 ms** window for damper contact. On the first of these notes either reading by itself leaves the whole span possible.

[Listen to the two notes](../audio/02-fading.wav) · [Change the number of readings](../listen.html#fading) · [Run this calculation](../bridge_probes.py)

There are two ways of asking what the damper did. In [the four-cycle experiment](03e-detuning.md) we knew the effective time and wanted to distinguish a step from a rise. Here we know there was a step and want to locate it. We also have a moving bridge. A change to one string affects the motion of the others.

## Two places to borrow an idea

[The experiment on fading unisons](02d-fading.md) gives us two synthetic notes, a beat at 1000 ms and a possible contact anywhere from 900 to 1100 ms. One reading before the window and twelve afterwards identify the middle string of instrument B. Both ends of the window still fit. With complete complex spectra before and after contact the same study can [recover the instrument](02d-fading.md#what-two-spectra-can-teach-us) under additional assumptions. Our thirteen readings give us much less information.

Keep those thirteen counts with their total squared error allowance of $13\cdot25^2$. Keep the eight free state coordinates, both natural loss profiles and the whole extra damping range $4\le\gamma\le12$ per second. We can now ask for individual readings of bridge velocity inside the window. Allow each one ten counts of error including rounding. We use the actual signed counts from each clip and judge the two clips separately.

**Try the three readings from the independent strings.** Give the listener frames 23395, 23177 and 23176, measured from the beginning of the clip at 24 kHz. Even with all three values in hand, the first note admits both of these histories.

| Contact | Extra loss per second | Old RMS error | Largest new error |
|---:|---:|---:|---:|
| 900 ms | 7 | < 21.87 | < 8.01 |
| 1100 ms | 10 | < 23.18 | < 8.01 |

**Try a closer pair.** In the bridge experiment, [moving an early reading by 14 frames](02d-fading.md#one-reading-in-the-past) helped separate two instruments. The [five-reading solution](03d-phase.md#five-readings-against-all-480) also contains two frames 14 apart. Keep 23395, then go back 14 frames, about a quarter cycle at 440 Hz. This samples two different parts of the oscillation.

| Clip | Frame 23381 at 974.208… ms | Frame 23395 at 974.791… ms |
|---|---:|---:|
| Common loss | 3537 | 2395 |
| Unequal losses | 3273 | 3262 |

On the first clip frame 23395 alone still admits the two histories in the first table. Frame 23381 alone admits another pair at the same times, with extra losses 7 and 10.25. Both miss the new count by less than 0.001 and the old counts by less than 22.81 RMS.

**Together the pair puts contact strictly between 945 and 1075 ms on both clips.** All fifteen readings have to belong to the same motion. The state that explains one extra reading can fail badly on the other.

## How close can we come?

Guess **1010 ms**, the centre of the remaining interval. The worst error is at most 65 ms, down from 100 ms with the original readings. Even a listener who knows the exact added loss of 8 but has only the original readings faces [at least 79 ms](02d-fading.md#the-timing-trade) of worst-case error.

The pair leaves substantial uncertainty. Here are four fits with the matching natural losses. All new errors are below 9.901 counts and all original RMS errors are below 24.35.

| Clip | Contact | Extra loss per second | Old RMS error, rounded |
|---|---:|---:|---:|
| Common | 955 ms | 7.125 | 23.56 |
| Common | 1055 ms | 9.5 | 22.78 |
| Unequal | 955 ms | 7.25 | 23.83 |
| Unequal | 1055 ms | 9.25 | 24.35 |

On each note these two possible contacts are 100 ms apart, so any guess can miss by **at least 50 ms**. For our particular guess of 1010 ms the 955 ms fit already costs 55 ms. The true generator setting of 1000 ms and strength 8 also fits both notes. We have bounded the best worst-case error between **50 and 65 ms**. We have not classified every time inside the interval.

We tried placements on these generated notes. This is a result for the two observed sets of counts. A guarantee for a new performance would have to consider the readings it might give us, as we did for the two laws on the independent strings.

<details>
<summary>How to check both continuous intervals of excluded times</summary>

Run `python3 bridge_probes.py`. [The code](../bridge_probes.py) gives explicit states for the fits, in the [coordinates of the fading bridge](02d-fading.md#how-can-we-check-every-time). The state $x$ describes the motion after contact extrapolated back to 900 ms. For a proposed contact at $u$ seconds from 900 ms, a reading at relative time $t$ has row

$$
r(t,u)=
\begin{cases}
hE_0(t-u)E_1(u) & t<u,\\
hE_1(t) & t\ge u.
\end{cases}
$$

Here $h$ reads bridge velocity and $E_0,E_1$ propagate the undisturbed and damped motions. Stack the original rows and then the two new rows to get $M$. Call the corresponding 15 counts $y$.

**A necessary inequality.** On a strength interval $[a,b]$ the twelve late readings alone [bound the norm of every feasible state](02d-fading.md#how-can-we-check-every-time) by a number $B$, or rule out the interval. If the state bound is unresolved, split the interval. For any 15 weights $w$, a feasible state requires

$$
|w^\top y|\le25\sqrt{13}\,\|w_{\rm old}\|_2
+10(|w_{14}|+|w_{15}|)+B\|w^\top M\|_2.
$$

This follows by writing $y=Mx+e$ and bounding the three contributions. For a useful direction, choose a representative contact time and average the endpoint matrices in strength. Fit by least squares after multiplying both new rows and their counts by two. Take the residual, multiply its last two entries by two again to return to the original coordinates, then scale and round. Any weights giving a strict violation work. All decisions use the original error allowances.

**Cover a rectangle.** For a fixed time cell test both strength endpoints at the cell midpoint. To the larger of the two computed values of $\|w^\top M\|$ add

$$
\|w\|\left(5\,\frac{(b-a)^2}{8a^2}+2\cdot10^{-8}\right)
+2b\,\Delta t \sum_{j\ \text{before contact}} |w_j|.
$$

The result bounds the norm throughout that rectangle.

* For the strength interpolation, use the [energy bounds](02d-fading.md#how-can-we-check-every-time). The second derivative norms are at most $1.01/a^2$ on each of the twelve late rows and $2/a^2$ on the remaining three. The Frobenius factor is $\sqrt{12(1.01)^2+3(2)^2}<5$.
* The half-width $\Delta t$ is in seconds. Each pre-contact row has time derivative bounded by $2b$ because the common motion cancels on differentiating the two propagators. After contact the rows are constant in $u$. From 900 through 945 ms the two probes both follow contact. From 1075 through 1100 ms both precede it. Use 540 cells of two frames each for the first interval and 600 cells of one frame each for the second.
* The rounding allowance uses the same fixed-point propagators as Study 2d. The two factors for pre-contact rows advance separately by at most 600 small steps. The accumulated error can be bounded by propagating each local error through the remaining **whole** time span. Over at most 45 ms each partial product has true norm below $1.01e^{1.5\cdot0.045}<1.09$. With transition errors below $10^{-16}$ and factor norms below 2, summing the propagated errors costs less than $10^{-12}$ per factor. Rounding entries onto the $10^{-10}$ grid fits inside the displayed matrix allowance.

The calculation shares weights across groups of cells, subdividing in time or strength when needed. It checks both clips against both loss profiles. An undecided strength interval at the depth limit raises an error. [The tests](../tests/test_bridge_probes.py) also compare successive steps with direct propagation and fit selected cases in coordinates at contact.

</details>

## A question for the next note

[Move the same pair 88 cycles earlier](02e-pair.md#move-just-the-pair-keeping-the-other-experiments-rules). Keep the error allowances and the original thirteen readings. Both ends of the window fit again.

What if the listener must choose the pair before hearing any part of the next note? We would need to say how strongly the hammer excites the touched string. With silence allowed every contact time can sound identical.

[Try a family of hammer strikes](02f-before.md) with the two probes placed before the change. The listener can still learn something even with uncertain tuning.

*Research note developed with OpenAI Codex. The examples, calculations and checks use synthetic bridge motion.*

[Which string, and when?](02d-fading.md) · [Uncertain tuning](03e-detuning.md) · [Index](../README.md)
