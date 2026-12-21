# How faint a new note can four readings reveal?

The pianist is holding the pedal down. The drummer points to one beat. **Did the pianist play A again?**

[Listen to four two-second clips](../audio/03-fresh.wav). The possible attack is halfway through each. There is a fifth of a second of silence between clips.

- In the first two clips the listener gets four samples each. They agree exactly, even before rounding. One performance adds a faint tone. The waveforms away from those four instants are quite different.
- The last two clips start with the *same* old note. Around the beat, a pair of readings changes more when the pianist does nothing than when the hammer hits all three strings again.

The first puzzle has a sharp threshold. The second has a surprise about [where to listen](03a-fresh.md#back-to-the-hammer). At the end, [give the listener information from the rest of the album](03a-fresh.md#what-could-another-recording-buy) and watch the answer change on the same four samples.

Run `python3 fresh.py` to check the numbers against the WAV.

## What the rest of the album might tell us

Suppose we have learnt that the old sound lies within $B$ Hz of 440 Hz. We know neither the frequencies nor their phases. We also have a bound $M$ on the sum of their peak amplitudes. Could that be enough to detect a new tone? Extrapolating a single best frequency invites a phase error that grows with time. Try cancelling a whole interval of possible frequencies instead.

For the first puzzle we grant the beat time exactly. Call it zero. The old sound can contain

- an arbitrary steady 440 Hz sinusoid, with no amplitude limit, and
- any finite sum of other steady sinusoids at $440+\delta$ Hz, $|\delta|\le B$, with arbitrary phases and total peak amplitude at most $M$.

The free central tone represents an unknown baseline at our chosen instants. The new sound is a cosine at 440 Hz of amplitude $J\ge 0$, starting at its **positive peak** at zero. This lets us ask a precise question about a change of amplitude. A hammer on a coupled piano has a different response.

Take four real readings at $-3T,-T,T,3T$, with $440T$ an integer. Each reading can err by up to $\epsilon$ in either direction. Errors can conspire with one another. In the example $T=25$ ms, or 11 cycles, giving a 150 ms span. Use $B=0.85$ Hz, $M=1$ and $\epsilon=0.00005$, half a count at 10,000 counts per unit. These are choices for the puzzle.

## Two differences

Write $D_k=y(kT)-y(-kT)$ for $k=1,3$. Both differences contain exactly $J$. The central tone cancels, as does every old cosine component. An old sine with coefficient $b$ contributes

$$
2b(u,\ 3u-4u^3),\qquad
u=\sin(2\pi\delta T),\qquad
|u|\le s=\sin(\min(\pi/2,2\pi BT)).
$$

This is the triple-angle formula. Each $u$ in the interval is attainable. For the nearest pair alone, the error can be as large as $2(Ms+\epsilon)$. In $(3D_1-D_3)/2$ the linear term disappears. Now the error is at most $4(Ms^3+\epsilon)$.

We can do better by letting a little of the linear term back in.

| Estimate | Worst absolute error in $J$ |
|---|---:|
| $D_1$ | 0.266343 |
| $1.5D_1-0.5D_3$ | 0.009636 |
| $1.513654D_1-0.513654D_3$ | **0.002626** |

The last line uses the exact weights below, rounded for display. It improves the worst error by a factor of about 101 over the nearest pair. Even a nonlinear rule with access to all four original readings cannot improve on that last line in this model.

## The sharp four-reading bound

Estimate $J$ by $W=w_1D_1+w_3D_3$. The **smallest possible worst error** is $E=2r$, with weights and $r$ as follows. In the first two rows $s<1/\sqrt{2}$. Set $c=1/(2-3s^2)$ there.

| Condition | $(w_1,w_3)$ | $r$ |
|---|---|---|
| $\epsilon<Ms(1-2s^2)$ | $(1+c,-c)$ | $Mcs^3+\epsilon(1+2c)$ |
| $\epsilon\ge Ms(1-2s^2)$ | $(1,0)$ | $Ms+\epsilon$ |
| $s\ge 1/\sqrt{2}$ | $(3/4,1/4)$ | $M/\sqrt{2}+\epsilon$ |

**Decision.** If $W>E$, the old sound alone cannot explain the readings. This test always detects $J>2E$. At $J=2E$ there can be a perfect tie with no new tone. For the example, the dividing line is about **0.525% of the old amplitude budget**. The factor of two matters. The old sound can move the result down when a note is present and up when it is absent.

### Why the weights work

The weights sum to one. An old sine contributes $2bP(u)$, where $P(u)=w_1u+w_3(3u-4u^3)$. The error from the four readings is at most $2\epsilon(|w_1|+|w_3|)$. In the first row,

$$
P(u)=c(4u^3-3s^2u).
$$

Write $u=s\cos\theta$. Then $P(u)=cs^3\cos(3\theta)$. It reaches its positive maximum at both $s$ and $-s/2$. Balancing those peaks is what improves on exact cancellation of the linear term.

In the second row $P(u)=u$. In the third, $P(u)=3u/2-u^3$ has maximum absolute value $1/\sqrt 2$ on the allowed interval, attained already at $u=1/\sqrt 2$. These bounds give the table.

### Why every rule can be fooled

Build an old signal of sines plus allowed sample errors whose **positive-time readings are both $r$**. Reflect the errors oddly, so the negative-time readings are both $-r$. The far reading minus the near one for a unit sine is $g(u)=2u(1-2u^2)$.

1. In the first row split amplitude $M$ between $u=s$ and $u=-s/2$. Give the positive-time readings errors $(\epsilon,-\epsilon)$ in near-to-far order. Choose the split so the sines contribute a far-minus-near difference of $2\epsilon$. This is possible because $Mg(-s/2)<0\le 2\epsilon<Mg(s)$. Both sines maximise $P$ and both errors favour the weights. Thus the two equal positive readings have weighted average $r$.
2. In the second row put all the amplitude at $u=s$ and use errors $(\epsilon,\epsilon-Mg(s))$. The condition on this row puts the second error in range.
3. In the third row put all the amplitude at $u=1/\sqrt 2$ and use errors $(\epsilon,\epsilon)$. The two sine values agree.

Call this history A. In history B negate the old sines and their errors. Add a 440 Hz cosine of coefficient $-2r$ throughout, then introduce another 440 Hz cosine of amplitude $4r$ at zero.

| History | Before, at both samples | After, at both samples | New amplitude |
|---|---:|---:|---:|
| A | $-r$ | $r$ | 0 |
| B | $r-2r$ | $-r-2r+4r$ | $4r$ |

The raw data coincide. Every estimate must miss at least one answer by $2r$. Scaling the two histories down gives the same ambiguity at any smaller positive amplitude. The construction uses the freedom in the central tone. Bounding the amplitude of *all* old tones together would change the lower-bound problem.

Clips 1 and 2 use this construction with **zero** measurement error. The second clip adds about 0.004847 at the beat. Both rounded sample lists, in time order, are $(-12,-12,12,12)$ counts. The positive-noise theorem allows arbitrary bounded errors. PCM rounding alone need not realise every such error.

### If the new frequency is uncertain too

In the first row, let the new cosine still start at its peak but anywhere in the old band. Put $x=2\pi\delta T$. Its gain in $W$ is

$$
(1+c)\cos x-c\cos(3x)=\cos x(1+4c\sin^2 x)\ge 1.
$$

Indeed $\cos x>0$, $c\ge 1/2$ and, with $v=\sin^2 x\le 1/2$, $(1-v)(1+2v)^2=1+3v-4v^3\ge 1$. The same detection threshold is still sharp since the band includes 440 Hz. Estimating the amplitude now needs the unknown gain. With unrestricted phase a new 440 Hz sine could be invisible at all four times, however loud.

## When does more time help?

Try $m$ pairs at $\pm T,\pm3T,\ldots,\pm(2m-1)T$. One simple family, including the first two rules of the numerical example, has

$$
a_m=\frac{\binom{2m-2}{m-1}}{4^{m-1}},\qquad
w_{2j+1}=(-1)^j\frac{\binom{2m-1}{m-1-j}}{\binom{2m-2}{m-1}},\quad 0\le j<m.
$$

The weights sum to one by Pascal's identity and their absolute values sum to $1/a_m$ by symmetry. Expand $(e^{ix}-e^{-ix})^{2m-1}$ in pairs to get

$$
\sum_j w_{2j+1}\sin((2j+1)x)=\frac{\sin^{2m-1}x}{a_m}.
$$

Allow each old tone to decay as $e^{-\gamma t}$, with $0\le\gamma\le\Gamma$. Charge its peak amplitude at zero against $M$, including any decaying tone at 440 Hz. Only the unchanged, undamped central tone remains free. Keep the new cosine at 440 Hz without decay.

For an old complex exponential take $x=2\pi\delta T+i\gamma T$. The difference between the two sides uses the same sine identity. The worst phase can put the whole complex difference on the real axis. Since $|\sin(x)|^2=\sin^2(2\pi\delta T)+\sinh^2(\gamma T)$, the exact worst error **for this family** is

$$
E_m=\frac{2(M\rho^{2m-1}+\epsilon)}{a_m},\qquad
\rho=\sqrt{s^2+\sinh^2(\Gamma T)}.
$$

One tone at maximum spread and decay with a suitable phase, plus errors aligned with the weights, attains it. Since $a_{m+1}/a_m=(2m-1)/(2m)$, the next pair helps precisely when

$$
\epsilon < M\rho^{2m-1}\big((2m-1)-2m\rho^2\big).
$$

| Pairs | Span | No decay | Decay up to 6 per second |
|---:|---:|---:|---:|
| 1 | 50 ms | 0.266343 | 0.402048 |
| 2 | 150 ms | 0.009636 | 0.032670 |
| 3 | 250 ms | 0.000490 | 0.002015 |
| 4 | 350 ms | **0.000325** | 0.000405 |
| 5 | 450 ms | 0.000366 | **0.000370** |
| 6 | 550 ms | 0.000406 | 0.000407 |

The first few pairs suppress the phase error. Eventually each extra cancellation costs more in amplified measurement error than it saves. A listener with more data can always ignore some of it. These turning points belong to the specified rule. A globally optimal design with more readings is open here.

## Back to the hammer

Use [the two three-string instruments](02a-three-strings.md) with their four shared modes between 439.162 and 440.836 Hz. Measure bridge velocity directly at unit gain. The bridge velocity is continuous at impact. A new strike adds four signed cosines whose coefficients sum to zero. Its initial value tells us nothing about its strength.

Keep the four-reading weights, $M=1$ and $E=0.002626\ldots$ from the steady-tone calculation. **Use $|W|>E$ only to reject uninterrupted ringing.** The upper bound holds for an arbitrary old mixture in the band with the stated budget. The new sound no longer has the gain assumed in the sharp theorem.

In clips 3 and 4 an old kick of $(1/2,1/2,1/2)$ on instrument A occurred three seconds before the beat. Its absolute modal amplitudes sum to about 0.707. Clip 4 adds $(1,1,1)$ on the beat. Read the WAV at 24 kHz. The comparison centre can move by up to 300 frames either way so that all four samples stay at least 12.5 ms from the strike.

| Where we centre the four samples | What we calculate | Clip 3, no strike | Clip 4, strike |
|---|---|---:|---:|
| On the beat | $W$ | 0.000013 | −0.000087 |
| 286 frames early | $D_1$ | **0.1046** | **0.0431** |
| 286 frames early | $W$ | 0.000380 | **0.057636** |

At the beat the test is inconclusive for both. Move the centre about 11.92 ms earlier. The nearest-pair change gets *smaller* with a strike. The weighted difference rejects continued ringing in clip 4 alone.

### How to choose a time before hearing the answer

For a unit kick on string $\ell$, let $C_{j\ell}$ be its signed coefficient at mode $f_j$ from the [bridge calculation](../bridge.py). With centre $q$ in frames relative to the strike and sample rate $R$, the new contribution is

$$
R_\ell(q)=\sum_j C_{j\ell}\sum_{k=1,3} w_k \cos(2\pi f_j(q/R+kT)).
$$

Only the two positive-side samples see the new kick. For nonnegative kicks of total strength one the possible responses fill the interval between the smallest and largest $R_\ell$. Find its distance from zero for each instrument, then take the smaller distance. Call that $d(q)$.

On the beat two strings have opposite signs. A mixture can give exactly zero. Searching all 601 allowed integer centres gives the largest $d$ at $q=-286$, about 0.018519. This choice uses the instrument models and the chosen guard time. It needs no samples of the performance. For total kick strength $H$, the recording must reject uninterrupted ringing if $H d(q)>2E$. At this centre, $H>0.284$ suffices. This is a sufficient bound for this test in the two specified instruments.

### How good a drummer do we need?

Allow the actual impact to miss the suggested beat by up to **one millisecond**, or 24 frames. Keep the 12.5 ms gap around every possible impact. No single placement of this test can guarantee a response. On instrument A alone, list the integer offsets at which two unit responses have opposite signs by more than 0.0001 on each side. The list runs from −300 to 300 with no gap larger than 23 frames. Every allowed uncertainty interval contains a placement where some nonnegative kick cancels.

Try two centres, **262 and 276 frames after the suggested beat**. The separation is close to a quarter cycle of A4. Reject if either absolute reading of $W$ exceeds $E$. The error bounds hold simultaneously, even with dependent errors. Each centre has blind spots. They occur at different times.

![Minimum absolute response to a unit kick versus actual impact time. Each of the two curves reaches zero while the larger stays above 0.0075 throughout.](../figures/timing.svg)

For a timing error $t$ in frames, at least one contrast has absolute new contribution at least

$$
H\max\{d(262-t),d(276-t)\}.
$$

Across the whole interval, including times **between** samples, the maximum in braces stays above 0.0075. Thus a total kick above **0.701** suffices even with the timing uncertainty. We use eight readings for this guarantee.

<details>
<summary>Checking the gap between sample times</summary>

Split the 48-frame interval into 384 pieces. For each piece and centre, pool the three string responses at both endpoints into a single interval for each instrument. Take the smaller distance to zero across instruments. Keep the better centre on that piece. The smallest result across pieces is about 0.0075672.

For each string, $\sum_j |C_{j\ell}|\le 1$ by Cauchy–Schwarz applied to the bridge and string rows of the orthogonal mode matrix. Hence the absolute second derivative with respect to frames is bounded by

$$
K=(|w_1|+|w_3|)(2\pi\max_j f_j/R)^2.
$$

Over a piece of width $h=1/8$ frame, linear interpolation errs by at most $Kh^2/8<0.000053$. Subtract this from the endpoint bound. This covers every nonnegative mixture by linearity. The code evaluates the analytic bounds in floating point. It does not enclose machine roundoff.

</details>

## What could another recording buy?

For the first puzzle, halving $B$ from 0.85 to 0.425 Hz drops the guaranteed detection threshold from 0.005252 to 0.000999. Halving it again gives 0.000475. The four readings have stayed put. This is a way to put an actual price on information from another recording.

There is a catch for a coupled piano. The four bridge modes really span about 1.67 Hz. Learning their positions more accurately would narrow **four separate intervals**, while leaving the overall span essentially unchanged.

### The same four numbers, with and without the album

Go back to the opening cosine puzzle. Imagine the listener is handed just the four counts $(-12,-12,12,12)$. With only the outer limits on the old frequencies, a listener can give two explanations.

- **No new tone.** Clip 1 supplies this history. Even without rounding we can scale down its old tones slightly to hit the counts exactly.
- **A new tone.** Start with a central cosine of coefficient $-0.0012$. Add a central cosine of amplitude $0.0024$ at the beat.

Now suppose independent tracks have established that *every off-centre old tone* in this passage has absolute detuning in $[0.21,0.24]$ or $[0.82,0.85]$ Hz. These four signed intervals cover all four modes of both instruments. Leave the central tone free as before. The second explanation still fits. Can some other old mixture replace the first?

**No.** With these gaps the sharp error drops from 0.002626 to **0.002174**. Both differences are 0.0024, so any weights summing to one give $W=0.0024$. The complete interval of possible new amplitudes now runs from about **0.000226 to 0.004574**. The recording itself has not gained a single sample.

Here is the calculation. Put $p=\sin(2\pi\cdot 0.24 T)$ and $v=s^2-sp+p^2$. The inner band ends at $p\approx0.03769$. The outer band starts above $\sqrt v\approx0.11885$. Put

$$
c=\frac{1}{2-4v},\qquad P(u)=4cu(u^2-v).
$$

These are again the weights $(1+c,-c)$. On $[0,p]$ the polynomial decreases since $p\le s/2$ implies $3p^2\le v$. On $[\sqrt v,s]$ it increases from zero. Its two positive peaks on the allowed set have the same height.

$$
P(-p)=P(s)=4csp(s-p).
$$

Thus $E'=2(4Mcsp(s-p)+\epsilon(1+2c))$. The earlier lower bound works with $-p$ in place of $-s/2$, since $g(-p)<0$ and $Mg(s)>2\epsilon$. This proves sharpness. The original pair of indistinguishable histories used a tone in a gap that these other tracks have ruled out.

For these particular data, the new extremal histories give readings $\pm E'/2$ on the two sides. Choose the sign giving a difference of $E'$ or $-E'$. Add an old central coefficient $-J/2$ and a fresh cosine $J$ with $J=0.0024\mp E'$. Both endpoints fit exactly. Mixtures of the two histories give every intermediate value within the budgets.

The distinction matters for interpretation. Neither of the first two *complete* clips obeys the new restriction. This is a conditional inference about a four-number observation. A mistaken belief that the same piano, tuning and sound sources persisted across tracks could make us invent a note. In the direct bridge test the four intervals also improve the sufficient kick bound at −286 frames from 0.284 to 0.234, after recalculating the response with the new weights.

**Next experiment.** Instead of granting these intervals, derive them from finite observations on other tracks, with room for drift. Compare a listener who keeps the four intervals with one who keeps the joint constraints between them. What if the [room](02b-room.md) rotates each mode differently?

[Forty samples and a disputed note](05a-transfer.md) takes up this experiment. The strike with a changed microphone path supplies a missing equation. [Two possible frequencies that cannot go together](05b-joint.md) compares the exact projections with the joint fit.

The WAV files are synthetic, with 8 ms fades at the ends of each clip. These tests assume a known clock and no other changes to the ringing sound. An unmodelled instrument, a damper or a moving microphone could also trigger rejection. No recorded piano was used.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Calculations](../fresh.py) · [Tests](../tests/test_fresh.py) · [Reading](../READING.md) · [Ten short notes](03-duration.md) · [Index](../README.md)
