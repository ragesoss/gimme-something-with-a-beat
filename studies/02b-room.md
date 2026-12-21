# Can three strikes tell us what the room did?

[Hear five strikes of one key](../audio/02-room.wav). The last two begin with identical motion of the strings. Listen to the way each sound swells. Would you trust a piano model fitted to the first three strikes to explain the fourth? The fifth?

In the [previous study](02a-three-strings.md) two different tunings gave the same four resonant frequencies. We could distinguish them by how much each mode moved the bridge. Now all we have is a microphone recording. Each frequency may arrive louder, quieter or shifted in phase by an unknown amount.

One physical fact helps. **At the instant the hammer gives the strings a kick, the bridge is still.** We never have to record that instant.

## A silence we can use

Keep the same lossless model. The hammer instantaneously sets three string velocities. All displacements start at zero. In strike $i$ the bridge velocity after the kick is

$$
v_i(t)=\sum_{j=1}^4 c_{ij}\cos(2\pi f_j t).
$$

The four signed coefficients add to zero because $v_i(0)=0$. Individual terms may be large.

Give each frequency its own unknown nonzero complex gain $a_j$, constant across strikes. Supply the four frequencies. From an isolated stretch of each note we observe the complex coefficients

$$
Y_{ij}=c_{ij}a_j.
$$

We use the convention that the recorded sound is the real part of the sum of $Y_{ij}\exp(2\pi i f_jt)$. A fixed delay can be absorbed into the gains. So can a common shift of the start of every reading. Different timing errors need attention below.

This describes a path by its action on four persistent sinusoids. For example, a fixed finite impulse response has this form after its initial transient, while the sinusoids continue. The example synthesises the four received modes directly. It leaves out early reflections still building up, lingering notes, string damping and changes in microphone position during a strike. The path values are invented.

### Try a ratio

Compare two strikes at a single frequency. If the divisor is nonzero, $Y_{ij}/Y_{kj}=c_{ij}/c_{kj}$. To remove unknown overall levels too, use two modes $j,l$ and form

$$
\frac{Y_{ij}Y_{kl}}{Y_{il}Y_{kj}}
=\frac{c_{ij}c_{kl}}{c_{il}c_{kj}}.
$$

The room has disappeared. So has some information we wanted. How can we recover the ratios *within* a strike?

### Keep all four columns

Write $b_j=1/a_j$. The zero at the bridge gives one linear equation per strike,

$$
Y b=0.
$$

**If three rows are independent, the four gains are determined up to a common factor.** The nullspace has dimension one. Any nonzero solution is proportional to the true reciprocals. Multiply column $j$ of the observations by $b_j$ to recover the signed bridge coefficients, up to one factor common to them all. A separate overall recording level on each strike merely rescales its row and drops out of the tuning calculation.

There is no complex conjugation in this equation. We want the sum of the four corrected coefficients. Using only the four powers would lose their relative signs and phases.

Which strikes count as independent? In this model the kick vector has three real entries. The map to bridge coefficients is linear and injective. Every mode has a nonzero bridge component. Otherwise the distinct string diagonals force the mode onto a single string and that string alone cannot balance the bridge. If all four coefficients vanish, the kick is therefore orthogonal to every mode, hence zero. Scaling the columns by nonzero gains preserves rank.

Consequently **three linearly independent distributions of the hammer impulse suffice**. Playing the same balance softly, moderately and loudly gives rank one. Varying the balance along one line in the triangle of normalised impulses gives at most rank two. Three points off a common line give rank three. We can test this property in the observations without being told how the hammer struck.

More generally, $m$ strings and one initially stationary bridge give the same argument with $m$ independent strikes, provided the modes are distinct and all visible at the bridge. The linear algebra is a special case of [blind gain and phase calibration](https://arxiv.org/abs/1512.07293). The mechanical model supplies the known constraint on the signals.

## An album that still fails

Can a thousand *different* strikes be insufficient? Here are two explanations of one such album. Each keeps its own recording path fixed from the first track to the last.

Recall the two tunings. In dimensionless squared-frequency coordinates $x_j$ the shared characteristic polynomial is $P(x)=x^4-12x^2+9$. Instrument A has squared half-spread $D=9$ and coupling $g=1$. B has $D=3$ and $g=\sqrt3$. For a kick $(1,w,1)$ the bridge weights are

$$
c_j=-g\frac{N_D(w,x_j^2)}{P'(x_j)},\qquad
N_D(w,z)=(2+w)z-Dw.
$$

Choose any sequence of $w$ between $1/2$ and $2$. For each note play the following kicks, in order of held pitch.

| Explanation | Kick | Path at a mode with $z=x_j^2$ |
|---|---|---|
| A | $(1,w,1)$ | $a_j$ |
| B | $(1,(w+2)/3,1)$ | $a_j(z-3)/(\sqrt3(z-1))$ |

Both obey a largest-to-smallest kick ratio of at most two. Both paths have finite, nonzero gains. To check that all the received coefficients agree, expand

$$
N_9(w,z)(z-1)-N_3((w+2)/3,z)(z-3)
=\tfrac23(w-1)(z^2-12z+9).
$$

The right side vanishes at every mode. The recordings match sample for sample. The first two strikes of the WAV use $w=1,2$ and admit both explanations.

These are two possible **instrument and path pairs**. If we knew the path was the same in both explanations, this construction would fail. The alternative path also has substantial variation over a narrow frequency band. A bound on that variation could rule it out. This is a worst-case result for unconstrained gains.

## What the third strike buys

Give A a third kick $(1,1,2)$. Together with $(1,1,1)$ and $(1,2,1)$ the kick matrix has determinant one. The observations now determine the inverse gains up to scale.

From [the bridge calculation](02a-three-strings.md#what-the-hammer-adds), the following ratio of linear forms in a corrected row $c$ has a simple meaning. Here $h_0$ is the kick of the middle string by held pitch, and $H$ the sum of the three kicks.

$$
\tau=\frac{\sum_j c_j\prod_{k\ne j}x_k}{\sum_j c_j x_j}
=D\frac{h_0}{H}.
$$

With largest-to-smallest kick ratio at most two, $1/5\le h_0/H\le 1/2$. Thus A requires $\tau$ between 1.8 and 4.5, and B between 0.6 and 1.5. The first strike gives $\tau=3$. **The third strike makes the first one readable.** We did not have to know that the first kick was balanced.

This separates two questions. Rank three recovers the recording gains. The hammer bound distinguishes the tunings once those gains are removed. Dropping the hammer bound can leave the physical interpretation open even with perfect calibration.

## Eight readings per strike

[Run `python3 room.py`](../room.py). It reads the included mono 16-bit WAV at 24 kHz. Each strike lasts three seconds, followed by a gap of 0.2 seconds before the next. The generator applies 8 ms edge fades. The decoder uses only eight samples from each note, starting 50 ms in, with no overlap or fade.

The exact fixture uses complex gains $(0.8+0.6i,-0.5+0.5i,0.6-0.8i,0.4+0.3i)$ in ascending frequency order. The fifth strike flips the sign of the last gain. Neither those values nor the kicks are supplied to the decoder.

| Strike | Kick used to make the example | Result at spacing 6010 samples |
|---|---|---|
| 1 | (1, 1, 1) | $\tau$ inside [2.902, 3.102] |
| 2 | (1, 2, 1) | $\tau$ inside [4.365, 4.638] |
| 3 | (1, 1, 2) | $\tau$ inside [2.181, 2.321] |
| 4 | (2, 1, 1) | No rejection of the shared path |
| 5 | (2, 1, 1) | Incompatible with the first three |

The first three rows calibrate the path. The last two are checked afterwards. A row passes the necessary check if its corrected sum can be zero within the error bound. Passing cannot prove an unchanged setup. A rejection challenges the joint assumptions and cannot by itself diagnose the cause.

<details>
<summary>How the samples, minors and rounding bounds work</summary>

Eight real samples suffice for four known complex amplitudes if the eight nodes $\exp(\pm2\pi i f_j t)$ at sample spacing $t$ are distinct. The samples are the first eight power sums of the nodes weighted by half the amplitudes and their conjugates. To isolate one weight, take the polynomial of degree at most seven that is one at its node and zero at the other seven. Dot its coefficients with the samples. Double the answer to recover the complex amplitude. The common 50 ms offset appears in its phase.

Each measured count has a rounding allowance of half a unit. A linear combination of counts has error radius at most half the sum of the absolute weights. In the rest of the calculation we carry complex discs. For centres $a,b$ and radii $r,s$, the product has centre $ab$ and radius at most $|a|s+|b|r+rs$. Add radii when adding terms.

For the first three rows use the four alternating signed determinants obtained by deleting one column. These form a null vector by determinant expansion along a repeated row. Here all four minors exclude zero even after propagating rounding. Apply the vector column by column, carrying the radii through each product. Reusing a reading in the calibration and the corrected row makes the errors dependent. These bounds use no independence.

Write $\tau=U/S$, with coefficient vectors $u,s$ from the displayed formula above. Put $t_0=\widehat U/\widehat S$ at the measured centres and let $r_j$ bound the corrected coefficients' errors. If the denominator below is positive, subtract $t_0S$ from $U$ to obtain

$$
|\tau-t_0|\le
\frac{\sum_j |u_j-t_0 s_j|r_j}
{|\widehat S|-\sum_j |s_j|r_j}.
$$

Project this disc onto the real line. The table rounds outwards. For a new row compare the magnitude of its corrected sum with the sum of the four error radii. Their ratio is 0.031 for the fourth row and 16.23 for the fifth. Only values above one reject.

Change the sample spacing from 6010 to 4007 frames. The same calculation on the same WAV now fails to separate any of the four minors from zero. It declines to name a tuning or reject either new row. Both spacings use eight samples, with different elapsed spans. Neither was chosen as an optimum.

These are numerical evaluations of analytic bounds. They allow for PCM rounding only, with exact frequencies and sample clock assumed. Floating-point roundoff in the calculations is not enclosed.

</details>

## A drummer can get us close

Start the fourth reading **20 ms late**. Its corrected sum now misses zero by 2.72 times the error radius. We could mistakenly discard a good track.

Let the fourth reading be $\delta$ seconds later relative to its strike than the first. Multiply each of its observed modes by the conjugate of the corresponding first mode. The unknown path contributes a positive real factor $|a_j|^2$. The two bridge weights are signed real numbers. Hence

$$
Y_{4j}\overline{Y_{1j}}\exp(-2\pi i f_j\delta)
\quad\text{must be real for every }j.
$$

A listening drummer might give us a rough window. Try every integer offset within 50 ms either way. For each candidate discard it if any imaginary part exceeds the propagated error radius. Among **2,401** candidates only **+480 samples** survive on the delayed reading. Undo that rotation and the residual ratio falls to 0.028.

The fifth strike, with its changed path, passes this timing test at zero. A sign flip keeps a real number real. The independent zero-sum check catches it. The two tests answer different questions.

The grid search assumes the actual offset lies on the sample grid within the window. It also assumes every string is kicked at the same instant. A hammer rolling across three strings or an old note already moving the bridge can break both tests.

## The bridge is already moving

An obvious objection to the opening argument is that a pianist might play the same key again before it dies away. The bridge is moving at the new strike. What vanishes now?

The new impulse changes only string velocities. **The jump in bridge velocity is zero.** If the dynamics and observation path stay fixed, the motion after the strike is exactly the sum of the old motion continued forward and the response to the new kick from rest.

Let $Z_j^-$ and $Z_j^+$ be the complex coefficients fitted on either side, each referred to the start of its own observation block. If the block starts are $T$ seconds apart, form

$$
\Delta Z_j= Z_j^+ - e^{2\pi i f_j T} Z_j^-.
$$

The old component cancels. With the same delay from kick to post-strike block in every trial, these rows have exactly the structure used above. We need the old signed amplitudes and their reference time. Levels alone cannot tell us which way to subtract. Add the two blocks' error radii, since a phase rotation preserves the size of a disc.

A separate synthetic check in [room.py](../room.py) repeats each of the first three kicks over the sound of a half-strength kick three seconds earlier. It uses eight rounded samples before and eight after, on a continuous grid with spacing 6010 frames. The first post-strike reading is 50 ms after impact. For the first new kick the interval for $\tau$ widens from [2.902, 3.102] to [2.795, 3.206]. It still excludes B. In three controls the earlier sound continues without a new impulse. All twelve complex differences include zero within rounding.

This grants the true frequencies, a common clock and isolated stretches long enough to take those readings. At this spacing each block spans about 1.75 seconds. Changing the damper or predicting the old phase at a slightly wrong frequency may leave a spurious increment. The test says nothing yet about a rapid passage on a real piano.

## What to try next

- **Can two strikes suffice?** Give the path a bound on its relative change across 2 Hz. Find the smallest variation admitting a second explanation of the first two strikes. The explicit path above gives one competitor.
- **How short can the blocks be?** Allow the old frequency to be uncertain. Compare a longer block that better separates modes with the increased phase error of a longer extrapolation. How faint a new kick can we still distinguish from no kick? [Four readings around the beat](03a-fresh.md) start with a simpler question about the continuation of a whole band.
- **Which three attacks should an album keep?** On a long list, choose rows that keep the tuning interval small under noise. Compare with the loudest three and with three drawn from different chords. Loudness alone cannot guarantee independent kicks.

The numerical example and [tests](../tests/test_room.py) are synthetic. They demonstrate a sufficient condition, a failure family and a timing check. Whether human playing supplies three sufficiently independent kicks on a piano remains open.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Three strings](02a-three-strings.md) · [The drummer](00-beat.md) · [Index](../README.md)
