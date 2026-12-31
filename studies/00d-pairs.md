# Two pairs on a folded circle

Imagine a twelve-pulse part. The second time round, play every rest and leave out every hit. Now forget the downbeat. How far apart must four hits be allowed to lie if we already know the counts of every pair and triangle?

**Nine consecutive pulses suffice for the four-hit shapes.** [Three changes](00c-switches.md) show why eight can fail. The counts still accumulate over all 24 starts. Nine is the reach of a shape within a repeat.

This works for **every** length $n=2m\ge12$ with one hit in each opposite pair. The exact width is

$$
W=\lfloor n/3\rfloor+1.
$$

There is a surprise. It can be enough for the *difference of the counts* to reverse sign on a half-turn of one corner. The loops themselves can have empty opposite pairs. This gives the same sharp answer for **all binary loops of power-of-two length** from 16 on, and for all lengths twice an odd prime from 14 on.

[Turn the shapes](../rhythm.html) · [The conjecture for other even lengths](00c-switches.md) · [The finite checks](../research/rhythm_widths.py)

## What we can fold

Write $C_f(a,b,c,d)$ for the number of starts where a binary loop $f$ has hits at all four offsets. Extra hits are allowed. Suppose $f,h$ agree through three hits. Put $D=C_f-C_h$. A repeated offset always gives $D=0$. The property we need is

$$
D(a+m,b,c,d)=-D(a,b,c,d).
$$

By symmetry the moving corner can be any of the four. If $f(t+m)=1-f(t)$, the pair counts force $h$ to obey the same rule. Each has $m$ hits and no hit opposite another. Moving one corner then replaces the four-hit count by the count for the other three corners minus the original count. The common triple count cancels.

**Claim.** Whenever the displayed property holds, agreement for all four-hit shapes inside $W$ pulses implies $D=0$ everywhere. The [full-circle argument](00b-window.md#from-all-four-hit-counts-to-a-rotation) then identifies the rhythm up to rotation.

## How little room a disagreement has

Suppose instead there is a disagreement. Fold positions modulo $m$. We can lift any one position to the other half without changing whether the counts disagree. A collision after folding would let us repeat an offset, so all four folded positions are distinct.

Set $B=m-W$. A folded gap larger than $B$ lets us cut the circle there and lift the shape into a window of $W$ pulses. Hence all four gaps are at most $B$. The crucial inequality is $3B<m$. This also rules out collisions for real signals if we assume local agreement including repeated offsets. At most three distinct folded positions always leave a gap larger than $B$.

Choose a disagreement with **the smallest gap $p$ in any disagreement**. Write $q$ for its opposite gap and put the two pairs at $0,p$ and $r,r+q$. Keep the two gaps fixed and slide the second pair around the folded circle. Write

$$
H(r)=D(0,p,r,r+q).
$$

It is $m$-periodic since both moving corners change sign together. Whenever $H(r)\ne0$, each pair must still be consecutive in the circular order. Even two successive gaps add to at least $m-2B>B$, too far for either pair to enclose another corner. The remaining gaps $r-p$ and $m-r-q$ must each be at most $B$. Therefore

$$
m-q-B\le r\le p+B.
$$

The interval contains at most $p$ positions since $p+q+2B-m+1\le p$. At $n=32$, for example, $m=16$ and $B=5$. If the gaps are $2,5,4,5$, then $p=2$ and $q=4$. Only $r=7$ is possible.

A nonzero $H$ confined to $p$ consecutive positions has **at most $p-1$ zero Fourier coefficients**. Its transform samples a polynomial at the $m$th roots of unity. Removing the initial monomial leaves degree at most $p-1$. Call the set of zero frequencies $E$.

## The shorter pairs control the longer ones

Replace each loop by its half-turn difference

$$
u(t)=\frac{f(t)-f(t+m)}2,\qquad v(t)=\frac{h(t)-h(t+m)}2.
$$

These functions change sign on a half-turn. Some entries may be zero. Their four-point product sums still differ by precisely $D$. Expand the sixteen terms. Each minus sign from taking an opposite value cancels the sign change in $D$, and the factor $1/16$ cancels the sixteen copies.

For any spacing $j$, the sequence $u(t)u(t+j)$ has period $m$. Write $A_j$ for its $m$-point Fourier transform and $B_j$ for the corresponding transform using $v$. Cross-correlating two such sequences gives

$$
\sum_{r=0}^{m-1} D(0,j,r,r+l)\exp(-2\pi i kr/m)
=2\big(\overline{A_j(k)}A_l(k)-\overline{B_j(k)}B_l(k)\big).
$$

The factor two counts both halves of the original loop. The conjugate comes from summing over the starting position of the first pair.

For $0\le j<p$ the left side vanishes for **every** $l$. A coincidence or a closer pair would be required for a disagreement. At a frequency $k$ outside $E$, first take $l=j$. We get $|A_j(k)|=|B_j(k)|$. If either were nonzero, the identity for all $l$ would make the two lists $A_l(k),B_l(k)$ proportional by a single factor of modulus one. The product difference for $p,q$ would vanish too, contrary to $\widehat H(k)\ne0$.

So all the shorter product sequences, for both loops, have their frequencies confined to the same set $E$ of fewer than $p$ frequencies.

## Why the next pair cannot escape

Here is the step that handles zeros in $u$. Choose real coefficients $c_0,\ldots,c_{p-1}$, not all zero, so that

$$
z(t)=\sum_{i=0}^{p-1} c_i u(t+i)
$$

vanishes for the first $|E|$ values of $t$. There are fewer equations than unknowns. Now **square the equation**. Every term of $z(t)^2$ is a translate of a shorter product $u(t)u(t+j)$ with $j<p$, multiplied by a constant. Its spectrum lies in $E$.

A sum of $|E|$ distinct Fourier modes vanishing at $|E|$ consecutive positions vanishes everywhere. The evaluation matrix is Vandermonde with distinct nodes. Thus $z^2$, and hence $z$, vanishes everywhere.

Solve for the last translate of $u$ with a nonzero coefficient and shift the identity so it ends at $t+p$. This expresses $u(t+p)$ as a linear combination of earlier terms from $u(t)$ through $u(t+p-1)$. Multiplying by $u(t)$ puts the product at spacing $p$ in the same frequency set $E$. The argument for $v$ is identical.

We now have $A_p(k)=B_p(k)=0$ outside $E$. The cross-correlation formula makes $\widehat H$ zero outside $E$, and it is zero on $E$ by definition. This contradicts our original disagreement. The claim follows.

## Why powers of two work

The counts through triples can force the half-turn rule on $D$ without forcing it on either loop. Here is a useful test.

Let $S$ be the common Fourier support of $f,h$. By the [product formula](00b-window.md#too-many-missing-frequencies-or-too-few), a nonzero coefficient of $D$ requires four frequencies in $S$ with sum zero. **No pair among them can have its sum in $S$.** Otherwise the two corresponding triple identities, one with the negative of that sum and one with the sum, force the fourfold products to agree.

Suppose all odd frequencies are present. A mixed quartet of odd and even frequencies is impossible since an odd plus an even is odd. An all-even quartet $a,b,c,d$ is impossible too. Start at 1 and add the four steps in turn. The running frequencies stay odd and end at 1. The triple identities for the ratios $\rho=\widehat h/\widehat f$ multiply to give $\rho(a)\rho(b)\rho(c)\rho(d)=1$.

Only all-odd quartets can contribute. Shifting one corner by $m$ multiplies each such Fourier term by $-1$, as claimed.

When $n$ is a power of two, the odd frequencies are all primitive. Either all are present or all absent since the loop polynomial has rational coefficients and the primitive roots are conjugate. In the second case both loops repeat a word of length $m$. Divide the counts by two. Our width is $\lfloor 2m/3\rfloor+1$, already enough by the [two-thirds theorem](00b-window.md) for the shorter circle. Together with the three-change lower bound this proves the formula for these lengths.

When $n=2p$ with $p$ an odd prime, the **nonzero even** frequencies form one conjugate family. If present, all even frequencies including zero belong to $S$ for a nonempty loop. Any quartet contains two of like parity, with an even sum, so the triple counts alone settle the loop. If absent, only odd frequencies and possibly zero remain. A quartet containing zero cannot contribute, since adding zero to a supported frequency stays in $S$. Again the half-turn rule follows.

## Where the proof stops

At 24 pulses these two loops agree through triples.

```text
.....x.xx.x..x.x....xxxx
.....xxxx....x.x..x.xx.x
```

Here $D(0,1,2,3)=0$ but $D(12,1,2,3)=2$. The half-turn rule fails. Yet $D(0,1,3,6)=1$, so seven pulses already resolve this pair. It is a counterexample to the shortcut. The [one-third conjecture](00c-switches.md#two-different-budgets) survives.

The table groups unordered pairs of rotation classes that agree through triples. Test the categories from left to right. First come the loops with one hit in each opposite pair, then shorter repeats, then additional pairs where $D$ obeys the half-turn rule. The last column gives the worst required four-hit width across **all** categories.

| Pulses | Tied pairs | Opposite hits and rests | Repeats | Also fold | Other | Width |
|---:|---:|---:|---:|---:|---:|---:|
| 12 | 1 | 1 | 0 | 0 | 0 | 5 |
| 16 | 4 | 4 | 0 | 0 | 0 | 6 |
| 24 | 99 | 94 | 1 | 2 | 2 | 9 |
| 28 | 296 | 293 | 1 | 2 | 0 | 10 |
| 30 | 642 | 642 | 0 | 0 | 0 | 11 |
| 32 | 1,148 | 1,136 | 4 | 8 | 0 | 11 |

An ear for the difference between two parts suggests a listening test. Use the [two twelve-pulse patterns](00a-rhythm.md), each stretched to 24 by inserting a rest after every pulse. The opposite-pair condition is lost. The first distinguishing four-hit shape stretches from $0,1,2,4$ to $0,2,4,8$. Predict the width before trying it. Any shape using both parities has zero matches. A shape on a single parity reduces to the shorter circle. This accounts for the two additional pairs that fold at 24, counting the pair of complements as well.

### Reproduce the counts

Use `python3 research/rhythm_widths.py --through 18` for a quick standard-library check. For larger lengths the optional [C++20 enumerator](../research/rhythm_ties.cpp) groups by a few integer counts before comparing all pairs and triangles. It skips loops with more hits than rests. Complementing both loops preserves a tie through order three and preserves the fourth-order difference by expansion. The [Python checker](../research/rhythm_widths.py) restores multiplicities, verifies the total rotation count by averaging the fixed loops under each rotation, tests the half-turn identity and finds the first separating shape.

```sh
g++ -O3 -std=c++20 -march=native research/rhythm_ties.cpp -o /tmp/rhythm-ties
python3 research/rhythm_widths.py --through 32 --native /tmp/rhythm-ties
```

At 32 pulses this covers 134,219,796 rotation classes. Allow a few gigabytes of memory. The counts check finite cases independently of the argument for general lengths.

*Developed with OpenAI Codex. The proof uses exact, unaccented binary loops and counts accumulated over a whole cycle. The general even-length conjecture remains open here.*

[Turn a hit into a change](00c-switches.md) · [Next · A delayed copy of the loop](00e-delays.md) · [Index](../README.md)
