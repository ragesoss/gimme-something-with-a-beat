# Two possible frequencies that cannot go together

Suppose an album gives you four lists, one for each resonance of a piano key. **Every entry in every list is possible.** How can using them lead to a wrong transcription?

Use the [forty samples](05a-transfer.md) again. Four strikes give 36 calibration readings. On a different passage the four observations are $(-12,-12,12,12)$. Did a new tone enter? This time both listeners have the same total drift allowance. They differ only in what they kept from the calibration.

| Total movement in Hz | All four exact individual ranges | Joint calibration |
|---|---|---|
| 0.06666 | Ringing alone is possible | **A new tone is required** |
| 0.06667 | Ringing alone is possible | Ringing alone is possible |

The close numbers are deliberate. We looked for the point where the answer changes. The two numbers bracket a **decision threshold in the model**. The frequency measurements themselves are much less precise.

There are two different lessons here. One concerns the little bit of tuning information that disappears between the columns. The other concerns why a single linear filter can never exploit that information in this experiment.

Run `python3 joint.py` to check both decisions from the distributed WAV files.

## Only pairs have to survive

For a fixed tuning, the [pair rule](05a-transfer.md#can-any-old-mixture-reach-24-counts) gives the greatest equal difference an old sound can make in the near and far samples. Write that number as

$$
\max_{i<j} L(u_i,u_j)
$$

with the arguments sorted before evaluation. Here $u_j$ is the sine of the absolute detuning times $2\pi T$. A new tone is forced exactly when every allowed target tuning makes this maximum less than 24. We use closed bounded sets, so maxima are attained.

For a shared drift budget, take any two calibration frequencies and spend the allowance on just those two. The unused modes can stay still. In our range the four frequencies remain ordered. Consequently, for this particular question, the only calibration information we need is **which pairs of frequencies can occur together**. One-dimensional projections can lose too much. Full four-way information could matter for other questions.

### Why no single linear reading can settle it

Take any linear combination of the four target samples and maximise it over continued ringing. Fix the tuning first. Because phases are arbitrary and the peak amplitudes share a sum budget, the entire budget can go on the one mode giving the largest response. A free central tone either cancels or gives unlimited range. The allowed measurement errors add the same interval in every case.

Now vary the tuning. Which other modes can coexist with the winning one makes no difference to this maximum. The minimum follows by changing signs. Scaling fills the interval between. Thus **every single linear reading has exactly the same range for the joint fit and for the separate projections**.

The decision in the table is possible because we retain the vector of readings. We can use a different weighted difference to exclude each proposed tuning. Maximising the response of one filter first would lose that distinction.

## Recover the joint fit from raw samples

Use the assumptions and notation of [the preceding study](05a-transfer.md). In particular, each calibration strike may have arbitrary complex amplitudes at the same four frequencies. We observe nine real samples per strike, with independent error allowances of half a count. We impose no probability law.

Write the resulting table of pair sums as $[A\ b]$, with entry error $e=1$. The quartic $P=T_4+\sum_{k=0}^3 c_k T_k$ has the four folded frequencies as roots. An exact description of the possible coefficients is

$$
\boxed{\quad \|Ac+b\|_\infty\le e(1+\|c\|_1).\quad}
$$

Necessity was the error estimate used to find the frequency intervals. Why is it also sufficient?

For every $c$ in this set the same sign bounds give four distinct roots in the calibrated intervals. In time order, any noiseless row of nine samples at those frequencies is perpendicular to

$$
w=(1,c_3,c_2,c_1,2c_0,c_1,c_2,c_3,1).
$$

The eight exponential nodes from the four frequencies and their negatives are distinct. The first eight time samples give a Vandermonde matrix. Consequently the four cosines and four sines span the entire real eight-dimensional hyperplane perpendicular to $w$. There is no other constraint on that row.

The measured row's dot product with $w$ is the corresponding entry of $Ac+b$. Perturbing its samples by at most half a count can change that dot product by any amount up to $\|w\|_1/2=1+\|c\|_1$ in either direction. This proves sufficiency, row by row. It also proves that the nominal fit with $Ac+b=0$ is realisable.

### A set with sixteen corners

Put $B=A^{-1}$ and $\hat c=-Bb$. All four coefficients stay negative. To check this, bound $|c_k-\hat c_k|$ by $eR\sum_i|B_{ki}|$, using $R$ from the [calibration](05a-transfer.md#the-strike-we-might-have-discarded).

| Coordinate | Nominal | Maximum displacement, rounded up |
|---|---:|---:|
| Constant | −0.294150 | 0.001624 |
| First | −0.003431 | 0.000610 |
| Second | −0.126993 | 0.000599 |
| Third | −0.001831 | 0.000744 |

Hence $1+\|c\|_1=1-\sum c_k$. The feasible set is cut out by eight linear inequalities. Let $v$ vary over the four-dimensional cube $[-1,1]^4$. With $d=eBv$ the exact parameterisation is

$$
c(v)=\hat c + \frac{1-\sum_k\hat c_k}{1+\sum_k d_k}\,d.
$$

Indeed, set $Ac+b=e(1-\sum c_k)v$ and solve. The denominator is positive since $|\sum d_k|\le\eta<1$. Conversely the formula gives a displacement bounded by the same row bounds, so the signs stay negative and each such point is feasible.

The numerator and denominator are affine after bringing everything over a common denominator. Express $v$ as a convex combination of cube vertices and reweight each vertex by its positive denominator. This expresses $c(v)$ as a convex combination of the sixteen images. All sixteen are feasible. That gives the whole polytope.

**Caution.** A root of $P$ is a nonlinear function of $c$. Checking a sum of two roots at just sixteen points would leave a gap in the proof.

## How to bound a pair together

Use signed offsets $t$ in Hz from 440. Put

$$
Q_c(t)=P_c(-\sin(\lambda t)),\qquad \lambda=2\pi\frac{5850}{24000}.
$$

The largest potentially troublesome sum is the sum of absolute detunings of the two flat modes. The other three inner–outer sums are at most 1.0619 Hz already by the individual intervals.

For either flat root $t$, let $m$ be the midpoint of its certified bracket. The mean value theorem gives

$$
-t=-m+\frac{Q_c(m)}{Q'_c(\xi)}
$$

for some $\xi$ in the bracket. We can bound the derivative over the **whole** bracket and the **whole** polytope. At each vertex compute the secant slope. Enlarge the range of slopes by $K$ times half the bracket width on both sides, with $K=16R\lambda^2$. This works because $Q_c$ is a sum of cosines with angular frequencies at most $4\lambda$. Its derivative differs from its average by at most $K$ times the mean distance to the other points of the interval. Include endpoint evaluation errors in the slope bounds.

Neither derivative interval contains zero. For each vertex and each root, bound the displayed quotient from above using both ends of the derivative interval. **Add the two bounds at the same vertex**, then take the largest sum. For an interior coefficient vector the numerator is affine. Holding its actual denominator fixed, expand that numerator over the vertices. Each quotient is bounded by its vertex allowance. The same convex weights serve both roots, which proves the bound for every interior point.

The calculation gives

$$
|t_1|+|t_2| < 1.061965\ \text{Hz}.
$$

With 0.06666 Hz total movement, every possible target inner–outer sum is therefore below **1.128625 Hz**.

### Does this bound exclude every old sound?

Yes. In the range of budgets up to 0.067 Hz the [two inner modes and the two outer modes](05a-transfer.md#one-allowance-or-four) each fall short of 24 counts even when considered separately. For a mixed pair, the inner detuning is between 0.15 and 0.30 Hz. The outer is between 0.75 and 1 Hz.

Divide the possible inner detunings into closed cells. If a cell starts at $a$, the outer detuning is at most $1.128625-a$. Enclose $L$ over that rectangle. Keep the cell if its upper bound is below 24. Otherwise bisect it.

[The rational calculation](../joint.py) finishes with 1,490 cells. The largest upper bound is less than **23.9999996** counts. That last number describes the stopping rule for subdivision. It need not be close to the true maximum. The strict comparison is done before conversion to decimal.

## Two witnesses

Label the cube vertices in lexicographic order starting at zero, with the signs in strike order 1, 2, 3, 5. Two of them allow the following absolute detunings, enclosed outwards in Hz.

| Vertex | Outer flat | Inner flat |
|---|---|---|
| 4, $(-,+,-,-)$ | 0.8373637 to 0.8373639 | 0.2244352 to 0.2244354 |
| 7, $(-,+,+,+)$ | 0.8372875 to 0.8372876 | 0.2246753 to 0.2246754 |

Move the two flat modes to absolute detunings **0.89363 and 0.235 Hz**. Leave the others alone. The [pair construction](05a-transfer.md#can-any-old-mixture-reach-24-counts) can produce more than 24.00005 counts there. Scale it to the exact observation.

- **One genuine calibration.** Start both modes at vertex 7. Total motion costs less than 0.066668 Hz. This proves that 0.06667 Hz suffices.
- **Separate projections.** Start the outer mode at vertex 4 and the inner at vertex 7. Each starting frequency belongs to an actual fit. The apparent cost is less than 0.066591 Hz. Yet their starting sum exceeds 1.062039 Hz, contradicting the joint upper bound.

Thus the smallest shared drift permitting continued ringing lies in **$(0.06666,0.06667]$ Hz**. Saving even the exact individual ranges changes the decision at the lower endpoint. The second witness works with exact projections, independently of how the earlier study rounded its intervals.

## Where to take this

The pair rule rests on two differences agreeing and on a single total amplitude allowance. Try giving the listener three pairs of time samples. Is there a corresponding rule for triples? How does it change when the hammer, room and decay force relationships among the amplitudes?

A return to recorded music will also need a test of whether the sounding sources are shared in the first place. A fifth sustained line outside the model could undermine both listeners. The precision here belongs to an intentionally small mathematical experiment.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Run the calculation](../joint.py) · [Checks](../tests/test_transfer.py) · [Forty samples](05a-transfer.md) · [Index](../README.md)
