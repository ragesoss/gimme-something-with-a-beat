# Can the hammer hide a different tuning?

[Play A, then B](../audio/02-three-strings.wav). Both instruments have three strings. A single moving bridge carries the sound. The four frequencies in **both** clips, rounded to thousandths of a hertz, are

$$
439.163,\quad 439.776,\quad 440.224,\quad 440.836.
$$

With the same kick to each string, every frequency contributes equally in A. In B, the outer two dominate. Imagine listening to a whole album made with one of these instruments. Every time the pianist strikes this key you get a different mixture of the four tones.

**How evenly must the hammer strike the strings for you to be certain which instrument you heard?**

Here is the answer for the little model below. Divide the largest impulse on a strike by the smallest. Below $(1+\sqrt{13})/2$, about **2.303**, one strike is enough. At equality, the two instruments can make exactly the same waveform for ever. And then a second band of frequencies can rescue us.

## Give the bridge a coordinate

The [two-string study](02-bridge.md) joined two strings directly. Here each of three string oscillators is joined to one moving bridge by an identical spring. We give each oscillator unit mass and one direction of motion. The bridge is the fourth coordinate. There is no damping. Work with a centre frequency $F$ in hertz and a scale $L$ in squared hertz.

$$
\ddot q=-(2\pi)^2 (F^2 I + L M)q,\qquad
M=\begin{pmatrix}
-d&0&0&-g\\
0&0&0&-g\\
0&0&d&-g\\
-g&-g&-g&0
\end{pmatrix},\qquad d,g>0.
$$

The diagonal entries include the joining springs. **Holding the bridge still** gives squared string frequencies $F^2+L(-d,0,d)$. **Removing the joining springs** subtracts another $Lg$ from each, and $3Lg$ from the bridge diagonal. These are different experiments. All ground springs in the numerical examples remain positive.

Take $F=440$ and $L=220$. A dimensionless eigenvalue $x$ gives the frequency $\sqrt{F^2+Lx}$. Write $D=d^2$ and $G=g^2$.

| Instrument | $D$ | $G$ | Three frequencies with the bridge held still, Hz |
|---|---:|---:|---|
| A | 9 | 1 | 439.249, 440.000, 440.749 |
| B | 3 | 3 | 439.567, 440.000, 440.433 |

## What the four frequencies give away

Let $Q(x)=(x+d)x(x-d)$. Expand the determinant along the bridge coordinate. Each joining term contributes $-G$ times the product over the other two strings. Those three products sum to $Q'(x)$. Thus

$$
P(x)=\det(xI-M)=xQ(x)-GQ'(x)=x^4-(D+3G)x^2+DG.
$$

The frequencies tell us the sum and product of **$D$ and $3G$**. Which is which? Exchange them and the polynomial is unchanged. Unless they coincide, two assignments remain if both are physically allowed.

For A and B, $P(x)=x^4-12x^2+9$. Its roots are $\pm\sqrt{6\pm3\sqrt3}$, taking both signs independently. No refinement of a frequency measurement will distinguish A from B.

## What the hammer adds

Set all four initial displacements to zero and give the three strings positive velocities $h_-,h_0,h_+$. The bridge starts stationary. The subscripts refer to low, middle and high **held** pitch. Measure the signed bridge velocity, up to one common gain. Write $H=h_-+h_0+h_+$.

Let $c_j$ be the signed cosine coefficient at the frequency belonging to the root $x_j$. Bundle those coefficients into a rational function. With $e_b$ the bridge unit vector and $h=(h_-,h_0,h_+,0)^T$, orthogonal mode decomposition gives

$$
\sum_j\frac{c_j}{x-x_j}=e_b^T(xI-M)^{-1}h
=-gH\frac{x^2+\ell x-\tau}{P(x)}.
$$

To check the numerator, solve the first three rows for the string coordinates and substitute into the bridge row. The numerator before multiplying by $-g$ is

$$
h_-x(x-d)+h_0(x^2-d^2)+h_+x(x+d).
$$

Dividing by its leading coefficient leaves just two numbers,

$$
\ell=d\frac{h_+-h_-}{H},\qquad
\tau=D\frac{h_0}{H}.
$$

Unknown overall strike strength and sensor gain disappear. A different unknown gain at each frequency would **not** disappear.

The coefficients themselves are $c_j=-gH(x_j^2+\ell x_j-\tau)/P'(x_j)$. For an even kick $\ell=0$ and $\tau=D/3$. Substituting the four roots gives the ratio of the absolute amplitude of either outer mode to either inner mode.

| Instrument | $\tau$ | Outer / inner amplitude |
|---|---:|---:|
| A | 3 | 1 |
| B | 1 | $7+4\sqrt3\approx13.928$ |

The WAV uses these signed coefficients, dividing each clip by the sum of their absolute values. It adds an 8 ms fade at each end. The calculations use ideal signals before fades, rounding or playback scaling.

## A sharp boundary

Suppose on every strike the largest velocity is at most $R$ times the smallest, $R\ge1$. The fraction reaching the middle string is between $1/(2R+1)$ and $R/(R+2)$. Both ends are attained by giving the outside strings equal kicks.

Even the **smallest** possible $\tau$ for A exceeds the **largest** for B precisely when

$$
\frac{9}{2R+1}>\frac{3R}{R+2}
\quad\Longleftrightarrow\quad R^2-R-3<0.
$$

Below the positive root, $\tau$ alone distinguishes the two. But where the intervals first touch, perhaps the other coefficient $\ell$ saves us?

At $R_*=(1+\sqrt{13})/2$ try these two strikes.

| Instrument | Relative kick, from low to high |
|---|---|
| A | $(R_*,1,R_*)$ |
| B | $(1,R_*,1)$ |

Both give $\ell=0$ and $\tau=\sqrt{13}-2$. They share the whole numerator after normalisation, and already share the denominator. Multiply B's kick by $(2R_*+1)/(\sqrt3(2+R_*))$ to match the remaining scale. The four coefficients now agree **including their signs**. The bridge motions agree at every instant.

The same witness works for every larger allowed $R$. It can be repeated with different overall strengths on as many tracks as we like. This is a worst-case obstruction. Many individual strikes above the threshold can still be informative.

## How finite is the observation?

Suppose the four frequencies are supplied, the instant of impact is known and we read the ideal bridge velocity at times $0,t,2t,3t$. The first value is known to be zero. Put $z_j=\cos(2\pi f_j t)$. The four columns of the observation matrix are

$$
(1,\ z_j,\ 2z_j^2-1,\ 4z_j^3-3z_j)^T.
$$

Its determinant is $8\prod_{i<j}(z_j-z_i)$ by a change of polynomial basis. Distinct cosine nodes suffice. Recover the four signed coefficients, multiply their rational sum by $P$ and divide by the leading coefficient to read $\ell,\tau$.

In [the calculation](../bridge.py), $t=6010/24000$ seconds gives nodes about $0.986,0.697,0.066,-0.781$. Consecutive samples at 24 kHz put all four between 0.9933 and 0.9934. The determinant remains nonzero but division by tiny differences can magnify a slight error enormously. This argument grants exact frequencies even when a strike suppresses a mode. It does not recover four unknown frequencies from three samples.

### Try it on the actual WAV

Use the full-precision frequencies from the model. We know each clip starts at zero velocity at the bridge. Read just three more samples from the 24 kHz WAV, at equal spacings after the start of each clip. These samples are beyond the opening fade. Their values are signed 16-bit counts.

| Spacing in samples | A | B |
|---|---|---|
| 6000 | −6, −7, 12 | −11, −12, 25 |
| 6010 | 5996, 4225, −242 | 8455, 3710, 1878 |

At 6000 samples the 440 Hz carrier completes exactly 110 cycles. The two modes on either side of the carrier are almost mirror images, so their cosines nearly coincide at these times. Their signed contributions largely cancel. Waiting another ten samples **per step**, about 0.42 ms, changes the picture.

Give each count a rounding allowance of half a unit in either direction. The unnormalised coefficients of the numerator are linear in the samples. Thus $\tau$ is a ratio of two linear functions. If the denominator has one strict sign throughout the box, the extrema of this ratio occur at corners. Indeed, write any point as a convex combination of corners. Its ratio is a weighted mean of their ratios, with the weights rescaled by the absolute denominators.

[Checking all eight corners](../bridge.py) gives these numerical outer bounds, displayed with rounding outwards.

| Spacing | A, possible $\tau$ | B, possible $\tau$ |
|---|---|---|
| 6000 | Scale interval crosses zero | Scale interval crosses zero |
| 6010 | 2.9988 to 3.0008 | 0.9993 to 1.0003 |

At $R=2$ instrument A requires $\tau\ge 1.8$ and B requires $\tau\le1.5$. The second spacing therefore separates these clips despite rounding. At the first spacing this particular check declines to decide. A stronger check could use physical restrictions on the unknown kicks.

This is a floating-point calculation on a synthetic signal with known start time, gain constant across modes and known frequencies. Only PCM rounding is modelled. The spacing was chosen with the frequencies in hand. It is not a proposed universal recording interval.

## Two bands, one hammer

Now allow two separate instances of this toy model, one near 440 Hz and another near 880 Hz. In the second band use $F=880$ and $L=440$. Allow the spread and coupling to change. Require only that the same physical string occupies the middle rank and receives the same **fraction** of the kick in both bands. Overall gains can differ. Suppose the measured $\ell$ is zero in each.

| Band | Unordered pair from frequencies, $\{D,3G\}$ | Measured $\tau$ | Possible middle fractions $\tau/D$ |
|---|---|---:|---|
| First | 9 and 3 | 9/5 | 1/5 or 3/5 |
| Second | 6 and 3 | 6/5 | 1/5 or 2/5 |

Every entry is attainable with positive kicks. Split the remaining fraction equally between the two outside strings. Neither band settles its own tuning. Together they leave **one common fraction, 1/5**. This fixes $D=9$ in the first and $D=6$ in the second.

Allow the middle fractions to differ by at most $\delta$. The answer is still unique for $\delta<1/5$. At equality the pairs $(1/5,2/5)$ and $(3/5,2/5)$ enter. There is no need to know the hammer balance in advance. A bound on how much it changes suffices.

The two bands here are independent oscillator blocks linked by that single assumption. No claim is made that a real hammer, bridge or room preserves it. Testing what actually carries across partials is the important next experiment.

## Beyond symmetric tuning

If the kick is exactly equal, the same method gives a short inversion for **three arbitrary string diagonals** $a_1,a_2,a_3$ and bridge diagonal $\beta$, retaining equal couplings. Let $Q=\prod_i(x-a_i)=x^3-sx^2+ux-v$ and $P=x^4+p_3x^3+p_2x^2+p_1x+p_0$. Given the full spectrum and relative signed returns, the monic numerator is $Q'/3$. Read $s,u$ from it. Equating coefficients in $P=(x-\beta)Q-GQ'$ gives, in order,

$$
\beta=-p_3-s,\qquad G=(u+\beta s-p_2)/3,\qquad v=-p_1-\beta u+2Gs.
$$

Check $p_0=\beta v-Gu$, $G>0$, real roots and positive physical stiffnesses. The roots of $Q$ give the unordered held tuning. If two diagonals coincide, opposite displacement on just those strings is invisible at the bridge. An independent source of the full spectrum may then be essential.

## What would make this useful on a recording?

[The next study](02b-room.md) takes up the first question with three strikes and an uncalibrated sensor.

[One damper on the bridge system](02c-damper.md) uses the matching kicks above to ask whether the end of a note can distinguish the tunings.

1. With the same unknown sensor response across several strikes, which ratios between **strikes** remove the sensor while retaining hammer information? Give a pair of recordings on which the ratios still fail.
2. Allow each measured cosine coefficient a bounded error. Find the new worst-case threshold with a lower bound on signal strength. Compare sample spacings at the same deadline.
3. If one hammer touches three strings at slightly different times, the coefficients acquire phase shifts. Can several partials bound the timing offsets and the tuning together?

[Run the example](../bridge.py) with `python3 bridge.py`. The [checks](../tests/test_bridge.py) compare the four-mode calculation with powers of the original matrix, invert finite samples and verify the ambiguous pair. The method uses the standard [symmetric arrowhead matrix](https://www.cs.umd.edu/~oleary/reprints/j31.pdf#page=1). For the physical distinction between string pitches and collective motion, see [Weinreich](https://www.speech.kth.se/music/5_lectures/weinreic/mistuned.html).

*Research note developed with OpenAI Codex. The examples and bounds are deductions in the stated model, open for independent review.*

[Two strings](02-bridge.md) · [The album question](05-album.md) · [Index](../README.md)
