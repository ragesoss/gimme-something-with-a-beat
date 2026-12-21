# Can one damper reveal the tuning of three strings?

[Play seven notes](../audio/02-damper.wav). The first second of every note is identical, down to the last recorded count. Then one string may meet a damper. Listen to the swells that follow. Which note is left to ring?

There are two possible instruments. If we held their bridges still, the three strings of A would sound at 439.249, 440 and 440.749 Hz. On B they would sound at 439.567, 440 and 440.433 Hz. Release the bridges and the instruments share **all four resonances**. A suitable pair of hammer strikes can hide the difference for ever. [The hammer calculation](02a-three-strings.md#a-sharp-boundary) gives the pair.

**One local change can tell us about the whole instrument.** In this example twelve readings from the change onwards identify both the instrument and the string whenever a string is damped. But allow the bridge itself to take the damper and one answer changes.

[Choose an extra reading](../listen.html#t23) · [Run the calculation](../damped.py) · [Check it](../tests/test_damped.py)

## The past of the fifth note

Both of these explanations can reproduce the entire tail of clip 5 before the playback fade and rounding.

* On B, the player damps the middle string.
* On A, the player damps the bridge itself.

The listener knows the time of contact. They can fit any displacements and velocities at that instant, hidden inside the piano. Run each fit backwards **with the damper off** and see what the same microphone should have heard a fraction of a second earlier.

![At 5700 frames before contact both predictions lie near zero. One frame later the middle-string model predicts a much larger velocity.](../figures/bridge.svg)

The figure uses two least squares fits to the twelve readings alone, both at the actual damping strength of 8 per second. In the table we let each rival refit its whole starting state **including** the earlier reading. The final column also lets the strength vary continuously from 4 to 12 per second.

| One extra reading before contact | Recorded count | Best bridge-of-A error at 8 per second, RMS counts | Can the bridge of A fit at any allowed strength? |
|---|---:|---:|---|
| None | | 0.23 | Yes |
| 5700 frames | −33 | 5.90 | Yes |
| 5699 frames | 617 | 91.55 | **No** |
| 2850 frames | 8135 | 387.85 | **No** |

The middle string of B fits every row within half a count RMS. The error allowance is 25 counts RMS over the whole observation. Moving one reading by **one frame**, about 42 microseconds, changes the decision. Neither instrument has to reproduce a known hammer stroke. Only the state at contact has to agree with both sides.

This is one way an album reader could benefit from keeping the signed samples just before a change. No number of extra samples of the tail alone can resolve this particular disagreement.

## What the listener gets

Each note lasts 2.5 seconds, with a 0.2 second gap between notes. Read bridge velocity at the known change time of one second and at eleven further instants, 2850 frames apart at 24 kHz. For clip 5 the twelve signed counts are

```text
48  -1240  11  -10367  -72  12072  41  -2806  53  -5419  -88  3376
```

The choices are A or B, with one constant viscous damper switched on at one site, or continued free motion. Each recording has its own initial state. The microphone reads only the bridge, with constant gain absorbed into that state. There are no further forces. We allow errors to act together, with no statistical assumptions.

| Clip | All explanations of the twelve readings |
|---|---|
| 1 | A, low string |
| 2 | A, middle string |
| 3 | A, high string |
| 4 | B, low string |
| 5 | B, middle string **or** A, bridge |
| 6 | B, high string |
| 7 | Free motion of either instrument |

The [generator](../render.py) starts both instruments from zero displacement. It multiplies the matching kicks in [Study 2a](02a-three-strings.md#a-sharp-boundary) by 7500, including B's scale factor. It switches on a damper of strength 8 at the listed string in clips 1–6, then lets the system evolve without resetting anything. Clip 7 uses A. All clips use the same gain, with 8 ms edge fades outside the measurements and rounding to 16-bit counts. The reader uses neither the kicks nor a bound on their size.

## Why the other strings tell us anything

Give each string and the bridge one coordinate and unit mass. Let $K$ be a positive definite stiffness matrix in angular units. The three string diagonals are $k_i$, the bridge diagonal is $b$ and the only off-diagonal entries are $-c_i$ between each string and the bridge, with $c_i>0$. Holding the bridge fixed gives pitch $\sqrt{k_i}/(2\pi)$ Hz. After contact at site $d$,

$$
\ddot q + \gamma e_d e_d^\top \dot q + K q = 0,\qquad \gamma>0.
$$

Only one velocity appears in the energy loss,

$$
\frac{d}{dt}\frac{\|\dot q\|^2+q^\top Kq}{2}=-\gamma\dot q_d^2.
$$

Yet when the held pitches are distinct **every free mode moves every string**. A mode with a stationary bridge could move at most one string, which would exert an unbalanced force on the bridge. With the bridge moving, none of the string equations allows its string to stand still. Consequently no undamped oscillation can survive the local loss. A sustained sinusoid would have to keep its energy over a cycle and hence keep the damped site stationary throughout.

This differs from [two independent voices](03c-contact.md), where damping A leaves B's waveform intact.

## An inverse result from a single tail

For this calculation leave the tunings, couplings, bridge stiffness and damping strength unknown. Assume distinct held pitches and damping on **one string**. Suppose we can recover the full monic polynomial of the eight complex rates $s$ of the motion, including their decay as well as their frequencies. Then we can recover the whole instrument, including which held pitch was damped, up to exchanging the two remaining labels.

Put $z=s^2$. The determinant is linear in the one changed diagonal entry,

$$
F(s)=\det(s^2 I+\gamma s e_d e_d^\top+K)
=P(s^2)+\gamma s R(s^2).
$$

Here $P(z)=\det(zI+K)$ and $R(z)$ is the determinant after deleting row and column $d$. Read $P$ from the even powers. Since $R$ is monic of degree three, the coefficient of $s^7$ is $\gamma$. The odd powers now give $R$.

Let $U(z)=\prod_{j\ne d}(z+k_j)$ over the two untouched strings. Expanding along the damped string and then along the bridge gives

$$
P=(z+k_d)R-c_d^2 U,\qquad
\frac{R}{U}=z+b-\sum_{j\ne d}\frac{c_j^2}{z+k_j}.
$$

1. Divide $P$ by $R$. The quotient gives $k_d$. The negative remainder gives $c_d^2$ as its leading coefficient and $U$ on normalising.
2. The roots of $U$ give the other two held pitches. Divide $R$ by $U$ to read $b$. At each root $-k_j$ read $c_j^2=-R(-k_j)/U'(-k_j)$.

This argument works with any number of such strings. Coincident partner pitches can hide the division of coupling between them. For example, two equal denominators contribute only the sum of their squared couplings.

**A check with unequal springs.** Try the polynomial

$$
s^8+8s^7+43s^6+256s^5+669s^4+2568s^3+4467s^2+8128s+10812.
$$

The first division gives $z+11$ and remainder $-4(z+7)(z+13)$. The second gives $z+12$. In order of increasing held pitch the couplings are 1, 2 and 3. The middle string was damped. The function `recover` checks this rational example.

**Can finite samples give that polynomial?** If all eight rates are simple, excited and visible, write the samples as $y_k=\sum_{j=1}^8 a_j r_j^k$ with $r_j=\exp(s_j h)$. Sixteen noiseless readings suffice when the nodes are distinct and a known frequency band fixes each logarithm. Solve $y_{k+8}+\sum_{i=0}^7 p_i y_{k+i}=0$ for $k=0,\ldots,7$. The matrix factors into a Vandermonde matrix, the diagonal of nonzero amplitudes and the transpose of the Vandermonde matrix. Its solution gives the polynomial with roots $r_j$. This is [Prony's method](05a-transfer.md#nine-readings-of-a-strike). Missing modes, aliases and sensitivity to noise matter. The twelve-reading experiment above has a much smaller task, choosing between two given instruments.

## How the wrong bridge can sing the entire tail

Return to [the two particular matrices](02a-three-strings.md#give-the-bridge-a-coordinate) $K=\Omega^2 I+\kappa M$ with $\Omega=2\pi\,440$ and $\kappa=(2\pi)^2 220$. Use $x=-(s^2+\Omega^2)/\kappa$ to compare the dimensionless determinants of $xI-M$. Both have the same quartic $x^4-12x^2+9$.

* Delete the bridge of A. The three diagonal entries left in $M$ are $-3,0,3$, giving $x(x^2-9)$.
* Delete the middle string of B. The remaining two string entries are $\pm\sqrt3$. Their squared couplings are both 3. Expansion gives $x(x^2-3)-6x=x(x^2-9)$.

The same scaling takes these minors back to $R$ in both cases. Thus **the complete damped polynomials agree at every common strength**.

Why does this imply equality of the possible sounds? Each bridge velocity solves the same eighth-order scalar equation $F(d/dt)y=0$. Each eight-dimensional initial state maps injectively into its solutions. To see this, a nonzero subspace invisible for all future time would be invariant under evolution and contain a complex eigenvector. Its rate is nonzero since $K$ is invertible, so its bridge displacement must vanish. With a stationary bridge, distinct undamped string frequencies cannot coincide, and a damped string cannot share a purely imaginary rate with either partner. A lone moving string cannot balance the bridge. This proves injectivity, hence both output spaces fill the same eight-dimensional solution space. The argument includes repeated roots.

### Can the entire past fail too?

Yes, for special starting states. At contact set every displacement and the bridge velocity to zero. Give A string velocities $(1,1,1)$ and B velocities $(0,\sqrt3,0)$. The [hammer numerator](02a-three-strings.md#what-the-hammer-adds) is $-3(x^2-3)$ for both. Their free bridge velocities therefore agree, including when run backwards.

For the damped future, take the Laplace transform. The bridge velocity is $s$ times the bridge entry of $(s^2I+K+\gamma s e_d e_d^\top)^{-1}$ applied to the initial velocity. In A the added entry is on the bridge, so the cofactors for the bridge output omit it. In B the only input is on the damped string, so its cofactor omits it as well. The numerator stays the same as in free motion, and both denominators change identically. Even a perfect continuous record on both sides agrees.

These states are allowed by the free-state listener. They are different from the two positive hammer strikes in the listening example. Knowing the preparation can change the inverse problem.

## Checking a continuous range of strengths

Run `python3 damped.py`. The [calculation](../damped.py) reads the WAV. For every proposed instrument and contact site, it tries to fit all the readings with **one** state at contact. Write that state as $u=(\Omega q,\dot q)$. For each time $t$ relative to contact, the corresponding row of $X(\gamma)$ is the last row of $\exp(tG)$, where

$$
G=\begin{pmatrix}0&\Omega I\\ -K/\Omega&-\gamma e_d e_d^\top\end{pmatrix}.
$$

Use zero damping for negative times. The question is whether $\|Xu-y\|\le25\sqrt N$ for any state and allowed strength. The norm is Euclidean. The code exhibits a fit at 8 per second for every accepted contact, and checks free motion separately. To exclude a candidate it must rule out **all** strengths from 4 to 12. Unfinished subdivisions raise an error.

<details>
<summary>Why a whole interval can be ruled out at once</summary>

In energy coordinates use the norm $\|u\|_E^2=\|\dot q\|^2+q^\top Kq$. Evolution contracts this norm. The eigenvalues of $K/\Omega^2=I+M/880$ are between 0.995 and 1.005. Converting an operator bound back to the ordinary norm costs a factor less than 1.01.

Differentiate the solution with respect to $\gamma$ while keeping the state at contact fixed. The first derivative starts at zero and is driven by force $-\dot q_d$ at the damped site. The second is driven by minus twice the first derivative's velocity there. For a zero-state response to a force $f$ at that site, write $v$ for its velocity there. Integration up to any time gives

$$
\tfrac12\|u(t)\|_E^2=\int fv-\gamma\int v^2.
$$

Consequently $\|v\|_{L^2}\le\|f\|_{L^2}/\gamma$, and completing the square gives $\|u(t)\|_E\le\|f\|_{L^2}/\sqrt{2\gamma}$. For unforced motion from a unit energy state, $\|\dot q_d\|_{L^2}\le1/\sqrt{2\gamma}$. Combining these bounds gives $1/\gamma^2$ for the second derivative of the evolution operator in the energy norm. This bound does not grow with the length of the tail.

On $[a,b]$ with $a>0$, linearly interpolate each row between its two endpoints. The interpolation error for that row in ordinary norm is at most $1.01(b-a)^2/(8a^2)$, by applying the scalar second-derivative bound to every unit input. Earlier rows have zero interpolation error. Let $C$ be the average of the two computed endpoint matrices. With $N\le13$, every matrix in the interval lies within operator distance

$$
D=\tfrac12\|X_b-X_a\|_F+4\frac{(b-a)^2}{8a^2}+10^{-8}
$$

of $C$, using the computed endpoints and their rounding allowance. For a single fixed strength the first two terms vanish.

Fit $C$ by least squares, with solution $\hat u$, residual norm $r$ and $L=\|C^+\|_F$. For any true state $u$ write $e=\|Xu-y\|$. Then

$$
r\le e+D\|u\|,\qquad
\|u-\hat u\|\le L(e+D\|u\|).
$$

The second inequality follows by applying the left inverse of $C$ to $Cu-y$. When $DL<1$, substitution yields $e\ge r(1-DL)-D\|\hat u\|$. Otherwise the lower bound is zero. Trying $\hat u$ itself gives the upper bound $r+D\|\hat u\|$ on the minimum error. The code uses rational arithmetic and rounds square roots outwards.

A rejected twelve-reading rival is checked even at 27 counts RMS. Since $12\cdot27^2>13\cdot25^2$, adding one reading cannot bring it back under the thirteen-reading allowance. Fits in the table have separate witnesses at 25.

</details>

<details>
<summary>Checking the numerical allowance for the matrix exponential</summary>

The proof concerns the actual integer readings. Rendering the example uses floating point. The decision uses fixed point with unit $10^{-30}$, then rational arithmetic. The stored $\pi$ and square roots in the two models are within one such unit. For example, check $\pi$ by the alternating series for $16\arctan(1/5)-4\arctan(1/239)$.

For the largest step, 5700 frames, $H=tG/4096$ has norm below 0.17. Forming it costs less than $10^{-26}$ in norm. The degree-20 exponential series has remainder at most $e^{0.17}0.17^{21}/21!$. Evaluate by nested multiplication starting from the identity. Each matrix rounding contributes at most $8\cdot10^{-30}$ in norm, intermediate norms are below 2 and earlier errors shrink by at least a factor of five per iteration. The total error before squaring is below $10^{-24}$.

Square twelve times. At each stage the true norm is below 1.01 by the energy bound, also for free backwards motion. An error $e<0.1$ grows to at most $3e+8\cdot10^{-30}$. The resulting transition error is below $10^{-18}$. Propagating a sensor row eleven times stays below $10^{-15}$ by the same norm bounds. Rounding each of at most 104 entries down on a $10^{-10}$ grid leaves the Frobenius error below $10^{-8}$.

</details>

## What would change on a piano?

The calculation gives the listener an isolated note, the contact time, a direct velocity signal and a choice of just two undamped systems. Real contact can take time, other strings can already be losing energy and a microphone can mix several motions. The [gradual press](03c-contact.md#what-if-the-damper-takes-time-to-press-down) gives a reason to question a sharp switch. How much of the earlier motion would still distinguish a change at one string from a change at the bridge if we only knew a window for contact?

In [the next experiment](02d-fading.md), each coordinate has a natural loss and the drummer gives only a window for contact. We try identifying the string and timing its change separately.

For related inverse problems see [Yang, Wei and Pivovarchik on a star of strings damped at an endpoint](https://doi.org/10.3934/ipi.2020063) and [Boyko and Pivovarchik on a damped chain](https://www.opuscula.agh.edu.pl/om-vol35iss2art1). The calculation here uses one mass per string and one bridge mass.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Three strings](02a-three-strings.md) · [The room](02b-room.md) · [Damper timing](03c-contact.md) · [Index](../README.md)
