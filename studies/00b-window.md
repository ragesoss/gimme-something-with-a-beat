# Why two thirds of a circle?

[Two reversed rhythms](00a-rhythm.md) can agree on every triangle. With four hits available, how far apart do we ever have to look?

**Window theorem.** On a circle of $n\ge 6$ pulses, let $f$ take values zero and one. Count the translations of every set of one to four required hits that fits in $L$ consecutive pulses. The smallest $L$ that always determines $f$ up to rotation is

$$
L=\lfloor 2n/3\rfloor.
$$

The same minimum holds if we count complete windows of hits and rests of length $L$, with multiplicity and without their addresses. We know $n$. We count all $n$ starts, even for a loop with a shorter period. A mirror image gets no special treatment.

[Compare the two obstructions](../rhythm.html) · [Check finite cases](../rhythm.py)

## Three hits force the width

Put $B=n-L=\lceil n/3\rceil$. Measure gaps from hit to hit, so adjacent pulses have gap one. A shape with largest gap $g$ fits in $n-g+1$ consecutive pulses and no fewer. We can cut out the interior of that gap. Thus the shapes missing at width $L$ have **all gaps at most $B$**.

Write $n=3m+r$. For the lower bound use the following three gaps in the given order, then in reverse order.

| $r$ | Gaps |
|---:|---|
| 0 | $m-1,\ m,\ m+1$ |
| 1 | $m-1,\ m,\ m+2$ |
| 2 | $m-1,\ m+1,\ m+2$ |

They are positive and distinct. Reversal changes the circular order. The largest gap is $B+1$, so the shortest window holding all three hits has width $L$. At width $L-1$ all higher counts vanish and reversal preserves the singles and pairs. Even specifying rests cannot help. Replace each required rest by $1-f$ and expand the product. Conversely, a tally of complete windows supplies all the shape counts within that width by ignoring the untested positions.

## Completing the triangles

For offsets modulo $n$ write

$$
C_f(t_1,\ldots,t_j)=\sum_{x=0}^{n-1}\prod_{i=1}^j f(x+t_i).
$$

Repeating an offset has no effect. We can permute the arguments or move them all by the same amount. Suppose two loops $f,h$ agree on the available counts at width $L$. All pairs fit since $\lfloor n/2\rfloor+1\le L$.

The three gaps of a missing triangle sum to $n$. Their deficits from $B$ sum to $3B-n$, which is at most two. Here are **all** missing triangles, up to rotation. Each has two equal gaps, so reversing it gives a rotation.

| $n$ | Gaps | Fix two vertices at distance |
|---|---|---:|
| $3m$ | $m,m,m$ | $m$ |
| $3m+1$ | $m-1,m+1,m+1$ | $m-1$ |
| $3m+1$ | $m,m,m+1$ | $m$ |
| $3m+2$ | $m,m+1,m+1$ | $m$ |

For each indicated $d$, use

$$
\sum_t C_f(0,d,t)=C_f(0,d)\sum_x f(x).
$$

The right side is known. The terms with repeated offsets are known. In a missing triangle, $n-d>B$ rules out the third vertex lying strictly between $0$ and $d$ on the short forward arc. Hence $d$ itself must be a gap. In each row only the indicated type can then be missing, and it occurs at least once. Subtract the known terms and divide by the number of remaining positions. **All triple counts agree.**

## One moving corner

Suppose some four-hit count differs. In that quadrilateral the four sums of neighbouring gaps add to $2n$. At one corner the adjacent gaps therefore add to at least $\lceil n/2\rceil$. Lift that corner off the circle. Turn the circle so that the empty arc it leaves runs from $0$ to $g$, with $g\ge\lceil n/2\rceil$. Call the third fixed position $c$.

Move the lifted corner to $t$ and consider

$$
D(t)=C_f(0,g,c,t)-C_h(0,g,c,t).
$$

This function is nonzero at the original corner. Outside the arc the long gap $g>B$ would remain, making the shape visible. Inside it, both new gaps must be at most $B$ for the count to differ. Repeated vertices already agree. Hence

$$
D(t)\ne 0\quad\Longrightarrow\quad g-B\le t\le B.
$$

For example, at $n=24$ the arc is at least 12 steps long. The moving corner can hide a disagreement in at most five consecutive places. The sum of $D$ is zero by the completed triangle counts and the common number of hits.

## Too many missing frequencies or too few

Use $\widehat f(k)=\sum_x f(x)e^{-2\pi i kx/n}$. Transforming $C_f$ in **all** offsets gives zero unless their frequencies sum to zero modulo $n$. On that plane the value is

$$
n\,\widehat f(k_1)\cdots\widehat f(k_j).
$$

Indeed, replace each $x+t_i$ by a new summation variable. The sum over $x$ is then a geometric sum. Pair counts give $|\widehat f|=|\widehat h|$. Write $S=\{k:\widehat f(k)\ne 0\}$ for the common Fourier support. It includes frequency zero for a nonempty loop. The empty loop is already identified.

Let $q=n-|S|$. As a function of $t$, each term in $D$ is a combination of translates of the corresponding loop. Thus $\widehat D$ vanishes at all $q$ missing frequencies and at zero. Remove the initial power of $z$ from

$$
\sum_{t=g-B}^{B} D(t)\,z^t .
$$

The resulting nonzero polynomial has degree at most $2B-g$ and at least $q+1$ distinct roots among the $n$th roots of unity. Consequently

$$
q\le 2B-g-1\le n/6+1/3 < n/4.
$$

So few missing frequencies force a contradiction. Define $\rho(k)=\widehat h(k)/\widehat f(k)$ on $S$. It has modulus one. The completed triples at frequencies $a,b,-a-b$ give

$$
\rho(a+b)=\rho(a)\rho(b)
\quad\text{when }a,b,a+b\in S.
$$

Take any $a,b,c,d\in S$ with sum zero. We can start at some $u$ such that all four places

$$
u,\quad u+a,\quad u+a+b,\quad u+a+b+c
$$

lie in $S$. Each requirement rules out just $q$ starts and $4q<n$. Follow the four steps $a,b,c,d$ back to $u$. Multiplying the four triple identities cancels the intermediate ratios, giving $\rho(a)\rho(b)\rho(c)\rho(d)=1$. This holds for every such quadruple. Products with any frequency outside $S$ vanish for both loops. By Fourier inversion every four-hit count agrees, contradicting the choice of the corner.

**This completes the short-window argument.** It gives the entire collection of counts through order four. The remaining question is whether two loops could still share that collection.

## From all four-hit counts to a rotation

This last step is the global cyclic reconstruction problem. [Babanskyy's candidate proof](https://hexagonmath.org/2610.00616v1) supplies the finite-phase argument. See also [Five-Spots, section 2](https://aixiv.online/pdf/2612.12749) for the doubled subgroup approach. Here is a derivation for the cyclic case, finishing with a count of ordered pairs modulo two. It uses standard facts about [cyclotomic fields](https://kconrad.math.uconn.edu/blurbs/galoistheory/cyclotomic.pdf). The argument above does not require those facts.

### A phase at one frequency

First reduce to the case in which $S$ generates the circle. If it generates a subgroup of order $p<n$, all supported frequencies are multiples of $n/p$. By Fourier inversion both loops repeat words of length $p$. Each count is $n/p$ times the count on that shorter circle, reducing offsets modulo $p$. We can work on the shorter circle and then repeat the recovered word.

For any zero-sum list of at most four frequencies in $S$, the product of their ratios is one. This remains true after raising each ratio to any positive integer power $j$. Invert the transform $\rho^j\widehat f$ on $S$, zero elsewhere, to obtain $v_j$. Opposite coefficients are conjugates, so $v_j$ is real. Its correlations through order four still agree with those of $f$. In particular the repeated-offset moments give

$$
\sum_x v_j(x)^2(v_j(x)-1)^2=0.
$$

Every $v_j$ is binary. Two of these infinitely many loops coincide, so each $\rho(s)$ is a root of unity.

If $s$ has additive order $d$, the coefficients at $s$ belong to $\mathbb Q(\zeta_d)$ for $\zeta_d=\exp(2\pi i/d)$. The roots of unity in this field are $d$th roots for even $d$ and signed $d$th roots for odd $d$. For odd $d>1$, write $\rho(s)=\pm w$ with $w^d=1$. Sending $\zeta_d$ to $\zeta_d^2$ gives $\rho(2s)=\pm w^2$, while the triple relation gives $w^2$. This forces the plus sign. At zero the ratio is one.

More generally, replacing $\zeta_d$ by $\zeta_d^u$ for any unit $u$ modulo $d$ preserves nonvanishing and sends $\rho(s)$ to $\rho(us)=\rho(s)^u$. Here rationality of the input matters.

### Align the even multiples

For any difference $a-b$ of two members of $S$, set

$$
R(a-b)=\rho(a)/\rho(b).
$$

This is well defined. Two representations give a zero-sum relation of length four. For each $s\in S$ and every integer $j$ we have $R(2js)=\rho(s)^{2j}$. Indeed, choose a residue $u$ with both $u$ and $u+2j$ coprime to the order of $s$. At each odd prime avoid at most two residues. At two choose an odd residue. Combine by the Chinese remainder theorem and apply the preceding paragraph to the difference $(u+2j)s-us$.

Thus $R$ is a character on each subgroup generated by $2s$. These characters come from a single character of the circle. To see this, write a character on the subgroup of order $b$ as $k\mapsto\exp(2\pi i t_b k/n)$ there, with $t_b$ specified modulo $b$. Any two prescriptions agree on the intersection, so their integers agree modulo the greatest common divisor of the orders. The generalised Chinese remainder theorem gives a common $t$. Removing that character from $\rho$ just rotates $h$.

Now $R$ is one on each of these subgroups. In particular $\rho(s)^2=R(2s)=1$. We have only signs left, unchanged by unit multiples.

### One possible half-turn

Write $n=2^r M$ with $M$ odd and use frequency coordinates $(a,b)$ modulo $2^r$ and $M$ respectively. If $r=0$, every $s$ belongs to the subgroup generated by $2s$ and $\rho(s)=R(s-0)=1$. Otherwise some supported frequency has odd first coordinate, since $S$ generates the circle. Its double generates a subgroup containing every $(2j,0)$ by the Chinese remainder theorem. Thus at any fixed $b$, signs for first coordinates of the same parity agree.

If both parities occur at this $b$, choose a supported even coordinate $a$. Then $(a+1,b)$ is supported too. Indeed, all odd first coordinates occur together by multiplying an existing one by a unit chosen to be one modulo $M$. The ratio of the odd sign to the even sign is therefore $R(1,0)$, independent of $b$. If this common ratio is negative, translate by a half-turn, multiplying the signs by $(-1)^a$. Now each occupied $b$ has just one sign.

### Count pairs on an odd circle

In the corresponding product coordinates on the physical circle, invert the first frequency coordinate $a$. At each fixed physical first coordinate, the two binary rows $F,H$ of length $M$ have Fourier transforms differing by at most a sign at each frequency $b$. This works because the sign is the same throughout the sum over $a$. Their **squares** agree. Hence the cyclic convolutions $F*F$ and $H*H$ agree.

At position $2j$, count the ordered pairs of hits whose indices sum to $2j$ modulo $M$. Unequal partners occur in both orders. The only possible equal pair is $(j,j)$ because doubling is invertible on an odd circle. The parity of the count is exactly $F(j)$. The same argument gives $H(j)$. The rows agree everywhere, completing the proof up to the rotations already made.

## What to try next

Four hits need not have the same reach as three. If triples are already known, repeat the moving-corner argument with a separate width $W$ for quadrilaterals. It suffices that $2(n-W)-\lceil n/2\rceil-1<n/4$. For 24 pulses, width 15 suffices for the four-hit shapes while triangles can need 16. How short can we make the four-hit tests? How many different shapes must we actually count?

*Proof and exposition developed with OpenAI Codex. The local argument and the finite checks are separate. The global derivation draws on the linked recent manuscripts and is included for inspection. No independent proof review or claim of priority is implied.*

[Does a rhythm have an arrow of time?](00a-rhythm.md) · [Next · Turn a hit into a change](00c-switches.md) · [Index](../README.md)
