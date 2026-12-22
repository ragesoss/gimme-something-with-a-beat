# Which string, and when?

[Play the two notes](../audio/02-fading.wav). A damper touches something near the one-second beat. This time every string and the bridge have been losing energy since the hammer struck. The drummer gives us a window from **900 to 1100 ms**.

Can we tell which string the player damped? Can we narrow down the time?

**Thirteen readings settle the first question. They buy us no improvement in worst-case timing.** In both clips the only possible site is the middle string of instrument B. A touch at 900 ms and a touch at 1100 ms both fit. Even if another experiment gives us the exact strength of the damper, the best worst-case timing error is still between 79 and 80 ms.

[Try your own estimate](../listen.html#t24) · [Run the recording test](../fading.py) · [Recover a model from two spectra](../spectra.py)

## One reading in the past

In [the previous study](02c-damper.md#the-past-of-the-fifth-note) a damper on the bridge of A could imitate one on the middle string of B. We knew exactly when the damper came down. A single earlier sample gave us a way to distinguish the instruments.

Repeat clip 5 of that study with the same two candidate pianos and hammer preparation. Give the listener twelve readings, all safely **after** the drummer's window. Spend one more reading **before** it.

| Readings on the first clip | Allowed contact time | Does the bridge of A still fit? |
|---|---|---|
| Twelve later samples | 900–1100 ms | Yes |
| Add a sample at 881.25 ms | Exactly 1000 ms | No |
| Keep those same thirteen samples | 900–1100 ms | Yes, at 900 ms |
| Move the early sample to 763.0833… ms | 900–1100 ms | No |

The two middle rows use the common natural loss specified below. At 900 ms the bridge rival fits to within 12.57 counts RMS, comfortably inside the allowance of 25. Giving the listener an uncertain beat really can bring a rejected instrument back.

The last row works for **both clips**, even when the listener has to consider both natural loss profiles. The early sample is 5686 frames before the beat. Start at 5700 frames, where the [two earlier predictions nearly vanished together](02c-damper.md#the-past-of-the-fifth-note), and move 14 frames towards the beat, about a quarter cycle of 440 Hz. We tried several placements on these generated sounds. This is a worked example of a useful placement. It carries no claim of optimality or generalisation to other notes.

## What is allowed to vary?

Keep the [moving bridge](02c-damper.md#why-the-other-strings-tell-us-anything) and write $K$ for its stiffness matrix in angular units. With $e_d$ selecting the touched coordinate, the equation is

$$
\ddot q + \left(C+\mathbf 1_{t\ge\tau}\gamma e_de_d^\top\right)\dot q + Kq=0.
$$

The diagonal entries of $C$ are natural viscous coefficients in inverse seconds. We choose two examples, in order of low, middle, high held pitch and then bridge.

| Profile | Low | Middle | High | Bridge |
|---|---:|---:|---:|---:|
| Common | 1 | 1 | 1 | 1 |
| Unequal | 0.5 | 1 | 1.5 | 0.8 |

These are coefficients on velocities. Even an isolated underdamped oscillator with coefficient 1 has an amplitude envelope proportional to $e^{-t/2}$. On a coupled instrument the modes share the losses.

* The listener gets A and B, both profiles, the sampling clock and signed bridge velocity at one fixed gain. All eight state coordinates are free. The two recordings are judged separately.
* Allow no intervention or one abrupt addition at any string or the bridge. Search the entire time window and $4\le\gamma\le12$ per second. Position and velocity stay continuous. There is no fresh kick.
* Allow a total squared error of $13\cdot25^2$ for thirteen samples. For twelve alone use $12\cdot25^2$. Errors can be coordinated.
* Read at frame $24000-5686$ and at frames $24000+2850k$, $k=1,\ldots,12$, relative to each clip. The rate is 24 kHz. The first later reading is at 1118.75 ms. Unlike the earlier study we spend no sample on the nominal beat.

The [generator](../render.py) uses B, its matching kick from the [seven notes](02c-damper.md#what-the-listener-gets), and a touch on the middle string at 1000 ms with $\gamma=8$. The first clip uses common loss and the second unequal loss. Each lasts 2.5 seconds with a 0.2 second gap between them. The 8 ms edge fades avoid the measurements. The generator rounds to 16-bit counts without adding noise.

## The timing trade

Here are the readings. The first entry in each row is the earlier sample.

```text
3872   -709      6  -5262   -34   5441   17  -1123    20  -1926   -30  1066    3
4020   -856  -1022  -5527   182   5835  675  -1181  -589  -2223  -226  1287  701
```

For clip 1 either profile works on B's middle string. Even the unequal profile fits within 24.26 counts RMS at the beat with $\gamma=7.5$. For clip 2 only the unequal profile works. Neither clip admits any other site, instrument or uninterrupted ringing. **The first clip identifies the site even while leaving the natural decay uncertain.**

Give each clip its actual profile and refit the initial motion at every proposed touch. These are sufficient witnesses, with RMS errors rounded to two decimals.

| Touch, ms | Added loss per second | Clip 1 | Clip 2 |
|---:|---:|---:|---:|
| 900 | 7 | 10.92 | 11.56 |
| 1000 | 8 | 0.20 | 0.28 |
| 1100 | 10 | 22.53 | 23.91 |
| 900 | 8 | 19.49 | 19.37 |
| 1058 | 8 | 24.16 | 24.84 |

A gentler early touch and a firmer late touch can trade places. No single time estimate can be within less than 100 ms of both ends. Guessing the beat attains that bound. This argument needs only the endpoints. It makes no assumption about holes in the set of feasible times.

Why is the time so hard to pin down? Imagine that we know the entire motion after 1100 ms. For any proposed touch in the window we can rewind that motion with the damper on until the proposed time, then keep rewinding with it off. Each choice gives a possible hammer preparation under our free initial state assumption. Only the one early reading checks the history we just invented.

**If another measurement supplies $\gamma=8$ exactly**, the last two rows force a worst error of at least 79 ms. Checking all surviving profiles excludes every time from 1060 to 1100 ms. Reporting 980 ms therefore guarantees at most 80 ms of error. This estimate deliberately favours the early side, even though we generated the touch on the beat.

## What two spectra can teach us

Now ask the original tuning question. Leave all natural losses, held pitches, couplings and the bridge stiffness unknown. Suppose we know a **string** was damped. In place of the thirteen rounded counts give the listener the complete complex rates of the coupled motion on each side of the window. We can recover the instrument even if we lose the whole window to noise.

For coordinate $j$ write $D_j(s)=s^2+a_js+k_j$, with natural loss $a_j$ and stiffness diagonal $k_j$. Write $b$ for the bridge, $d$ for the touched string and $-c_i$ for the coupling between string $i$ and the bridge, $c_i>0$. Masses are one. The two monic characteristic polynomials are $P$ before and $F$ after. Each has the rates as its roots.

The only change is in one diagonal entry. Expanding the determinant there gives

$$
F(s)-P(s)=\gamma s R(s),
$$

where $R$ deletes the touched coordinate from the original determinant. For three strings and one bridge, the coefficient of $s^7$ in the difference gives $\gamma$. This also explains why a tail alone can lose information. Its touched diagonal contains only $a_d+\gamma$. Moving loss between the two summands can leave the entire tail unchanged.

Put $U=\prod_{j\ne d}D_j$ over the untouched strings. Expand first at the touched string and then at the bridge,

$$
P=D_d R-c_d^2 U,\qquad
\frac{R}{U}=D_b-\sum_{j\ne d}\frac{c_j^2}{D_j}.
$$

1. Divide $P$ by $R$. Read $D_d$ from the quotient, $c_d^2$ from the leading coefficient of the negative remainder and $U$ by normalising that remainder.
2. Divide $R$ by $U$ to get $D_b$. If the untouched string quadratics have distinct nonreal roots, conjugate pairs give the individual real quadratics. Each yields a natural loss and a held pitch $\sqrt{k_j}/(2\pi)$ Hz.
3. At a root $r$ of $D_j$, compute $c_j^2=-R(r)D_j'(r)/U'(r)$. Both conjugates must give the same positive real answer.

The result holds for any number of strings under these conditions, up to exchanging untouched labels. Repeated partner quadratics can hide how the coupling is divided. Real roots need a separate pairing argument. A change of stiffness or a second contact can invalidate the subtraction. Damping the bridge instead requires a different expansion, as the [exact collision](02c-damper.md#how-the-wrong-bridge-can-sing-the-entire-tail) warns.

For a small exact example run `python3 spectra.py`. The program is given two polynomials only. It factors the partner quartic using the additional restriction that the two partner stiffnesses are distinct positive integers. The negative remainder of the first division is $4(s^2+s+7)(s^2+3s+13)$. The recovered touched string has natural loss 2, stiffness 11 and coupling 2. Its loss increases by 2. The [tests](../tests/test_fading.py) reconstruct both determinants independently.

For simple, excited and visible modes with no sampling aliases, [sixteen exact readings](02c-damper.md#an-inverse-result-from-a-single-tail) on **each** side suffice in this four-coordinate case. Time offsets change the modal amplitudes. They leave the rates alone. A different recording of the unaltered instrument could supply the before spectrum if its settings really persisted. Estimating those rates reliably from a dying sound is a further problem.

For related systems see [Gladwell on reconstruction from two complex spectra](https://doi.org/10.1006/jsvi.2000.3213) and [Boyko and Pivovarchik on a damped Stieltjes string](https://www.opuscula.agh.edu.pl/om-vol35iss2art1). Here we put natural losses directly on coordinates and change exactly one of them.

## How can we check every time?

Use time relative to 900 ms. Let $G_0$ and $G_1$ be the first-order matrices before and after contact in the [scaled coordinates of Study 2c](02c-damper.md#checking-a-continuous-range-of-strengths). Write $E_i(t)=\exp(tG_i)$ and let $h$ read the bridge velocity.

Take the motion **after** contact and extrapolate it back to time zero. Call that hypothetical state $x$. For any proposed contact at $u$ between 0 and 0.2 seconds the real state at contact is $E_1(u)x$. This change of variables is invertible. The twelve later rows $hE_1(t_k)$ form a matrix $X$ independent of $u$. Only the earlier row at time $p<0$ depends on the switch,

$$
r(u)=h E_0(p-u) E_1(u).
$$

Its derivative is particularly useful. Write $v_d$ for the unit vector selecting velocity at the damped site.

$$
r'(u)=h E_0(p-u)(G_1-G_0)E_1(u)
=-\gamma\,(hE_0(p-u)v_d)\,v_d^\top E_1(u).
$$

**The fast common oscillation cancels out of the derivative bound.** The cost of moving the switch depends on the extra damping, how the touched velocity influences the earlier reading and the motion at contact. Simply differentiating the two propagation factors and bounding them separately would charge us for a 440 Hz oscillation twice.

<details>
<summary>How the exclusions and error bounds work</summary>

Run `python3 fading.py`. Call the twelve later counts $y$, the early count $z$ and the total error allowance $\epsilon=25\sqrt{13}$. The code checks candidate fits at explicit strengths and times. When that fails it must exclude the entire candidate or raise an error. The following steps justify the exclusions.

**Energy bounds.** The [energy argument in Study 2c](02c-damper.md#checking-a-continuous-range-of-strengths) still holds. The additional nonnegative loss terms can only strengthen the forced-response inequalities. In the energy norm the forward operator has norm at most 1 and second strength derivative at most $1/\gamma^2$. Going backwards through natural damping costs at most $e^{1.5|p-u|}$ by the energy identity. Here $|p-u|\le0.3375$ seconds. Including the factor 1.01 to convert norms, the early row therefore has time derivative bounded by $2\gamma$ and second strength derivative bounded by $2/\gamma^2$.

**The tail.** On a strength interval $[a,b]$ put $J=(b-a)^2/(8a^2)$. The centre $M$ is the average of the two computed endpoint matrices for the later readings. Linear interpolation gives

$$
\|X-M\|\le D=\tfrac12\|X_b-X_a\|_F+4J+\rho,\qquad\rho=10^{-8}.
$$

Here $4>1.01\sqrt{12}$ and $\rho$ covers numerical rounding. Apply the [previous least squares bound](02c-damper.md#checking-a-continuous-range-of-strengths) to reject candidates even when all thirteen samples' error goes to these twelve. Otherwise with $L=\|M^+\|_F$ and $DL<1$, every feasible state satisfies

$$
\|x\|\le B=\frac{\|M^+ y\|+L\epsilon}{1-DL}.
$$

This follows by applying $M^+$ to $y=Mx+(X-M)x+e$.

**The early reading.** For any vector $w$ of twelve weights a necessary condition is

$$
|z-w^\top y|\le \epsilon\sqrt{1+\|w\|^2}+B\,\|r-w^\top X\|.
$$

For the bridge rival the code uses 32 strength intervals and 80 timing intervals. In each rectangle it computes one predictor from the two early rows at the time midpoint and the pseudoinverse of $M$. Rounding its weights is harmless because the test works for any weights. Bound the last norm by its larger computed endpoint value at that time, plus

$$
(2+4\|w\|)J+(1+\|w\|)\rho+2b\,\Delta t,
$$

where $\Delta t$ is half the time interval in seconds. The first term interpolates in strength, the second covers rounding, the third uses the time derivative. On cue alone the third term vanishes. A strict violation excludes the whole rectangle.

**With strength supplied.** Fix $\gamma=8$ and apply the same inequality to B's middle string. Subdivide the last 40 ms of the window until all cells are excluded. For each midpoint use $w^\top=rM^+$, then subtract $(1+\|w\|^2)(y-MM^+y)/(z-w^\top y)$ from $w$ when the denominator is nonzero. The subtracted vector is orthogonal to the columns of $M$. It lets the predictor use the mismatch already present in the later samples. The exclusion still checks all errors together.

**Rounding.** The code uses the [fixed-point exponential](02c-damper.md#checking-a-continuous-range-of-strengths) with 13 squarings. The scaled argument is below 0.12 in norm, including the longest backward step. With the degree-20 series the initial error is below $10^{-24}$. True intermediate norms stay below 1.7. Each squaring grows the error to at most four times its previous value plus $8\cdot10^{-30}$, so transition errors stay below $10^{-16}$. In the 80-cell sweep adjacent steps have norm below 1.02. Propagating the two factors separately costs less than $10^{-12}$ per row even after multiplication. Rounding entries down on the $10^{-10}$ grid then stays inside $\rho$ for the entire matrix. All decisions use rational bounds. Floating point is used for playback and for printing decimal results.

</details>

## What should another passage tell us?

A second recording can help in two different ways. It might supply the undisturbed spectrum for the inverse calculation. Or it might tell us how strongly a particular damper acts. The first depends on the instrument staying put. The second may depend on the player's gesture. What could we actually transfer if two presses on the same key follow [different ramps](03c-contact.md#what-if-the-damper-takes-time-to-press-down)?

In [the two-sample experiment](03d-phase.md) the listener knows where to look for a gradual press. Two readings four cycles apart can distinguish it from a sudden touch. Can a pair chosen before we know the time of contact narrow the drummer's window on this moving bridge?

[Try two readings a quarter cycle apart](03f-bridge-probes.md) on these same fading notes.

[Which two moments before the press?](02e-pair.md) lets the press take time and keeps every reading outside the change.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[The previous seven notes](02c-damper.md) · [Tests](../tests/test_fading.py) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
