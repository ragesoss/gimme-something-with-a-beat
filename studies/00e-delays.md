# A delayed copy of the loop

The [folding proof](00d-pairs.md) had an exception at 24 pulses. Two loops agree on every triangle, but turning one corner of a quadrilateral halfway round can turn a tie into a disagreement. How do we compare the loops if we cannot fold them?

Start by adding a delayed copy to each. If a component changes sign during the delay, it drops out. At other frequencies the addition changes the magnitude and phase. We can account for both changes exactly.

For the [two troublesome loops](00d-pairs.md#where-the-proof-stops), add the value four pulses ahead to the current value. Here are the sums for each of the two parts.

```text
010111111111 010111111111
011111111101 011111111101
```

Each part now repeats after twelve pulses. The two shorter parts are rotations of each other. We still need to account for the information that disappeared in the addition.

**Result.** Suppose $n=2^r p\ge12$ with $r\ge1$ and $p$ an odd prime. Given every single, pair and triangle count, the sharp width for four-hit tests of binary loops is

$$
W(n)=\lfloor n/3\rfloor+1.
$$

This includes 12, 20, 24, 28, 40 and 48 pulses. The [three changes](00c-switches.md) give necessity. Below is an argument for sufficiency, including a separate step for the prime three. Only the **reach of the four-hit shapes** is bounded. Count their matches over the whole circle.

[Try the twelve-pulse example](../rhythm.html) · [Check the exceptional pair](../research/rhythm_widths.py)

## What a delay costs

Write $L=\lfloor n/3\rfloor$. For the proof allow nonnegative integer signals, since adding two copies can put a 2 on a pulse. Use the product sums

$$
C_f(t_1,\ldots,t_j)=\sum_x f(x+t_1)\cdots f(x+t_j).
$$

Assume equality for two signals $f,h$ through order three at **all** offsets, and at order four when the offsets lie within $0,\ldots,L$ up to a common translation. Include repeated offsets throughout. These are supplied for binary loops because repeating a factor does nothing. We prove by induction on $r$ that the fourth-order difference $D=C_f-C_h$ vanishes everywhere. We only use [reconstruction up to rotation](00b-window.md#from-all-four-hit-counts-to-a-rotation) at the end, for binary loops.

Here are the tools.

* **Shifts.** Write $T_j$ for increasing an offset by $j$. Applying $1+T_j$ in every argument replaces each signal $f(x)$ by $f(x)+f(x+j)$. Expansion proves the identity, including at coincident offsets. We can use the filtered counts inside $0,\ldots,L-j$ for free when $0\le j\le L$. We can also operate on just one or two arguments.
* **Support.** Ignore the trivial zero signal. The common Fourier support $S$ contains zero by nonnegativity. If a frequency is present, all frequencies of the same additive order are present by [cyclotomic conjugacy](00b-window.md#a-phase-at-one-frequency). Put $\rho(k)=\widehat h(k)/\widehat f(k)$ on $S$. It has modulus one. For any supported $a,b,a+b$, the triples give $\rho(a+b)=\rho(a)\rho(b)$.
* **Which quartets matter?** The [Fourier product formula](00b-window.md#too-many-missing-frequencies-or-too-few) restricts the support of $D$ to zero-sum quartets in $S$ with product of ratios different from one. No two can sum to a member of $S$, by the triple identities for the two pairs. Also, if some ordering of the four steps lets us walk from a frequency back to itself entirely inside $S$, multiplication along the walk gives product one.
* **Interpolation.** A function with at most $b$ frequencies is determined by any $b$ consecutive values, by the Vandermonde determinant. We will use this in one offset at a time.
* **Finishing.** Once only all-odd quartets can contribute, shifting one corner by $n/2$ negates $D$. The [two-pair argument](00d-pairs.md#how-little-room-a-disagreement-has) gives $D=0$. That argument uses real signals and local agreement, including repeated offsets. Binary values are unnecessary for this step. Even on a folded circle with fewer than four positions, any collision lifts to a triple of distinct positions or fewer. They fit because three gaps cannot all be at most $n/2-W$.

At $r=0$ the length is prime. The support is either just zero or the whole circle. Both cases give $D=0$.

## When the primitive frequencies are missing

Let $n=2pd$ with $d=2^{r-1}$ and put $m=n/2=pd$. A primitive frequency is odd and prime to $p$. If none is present, the only possible odd frequencies are the odd multiples of $p$. If no odd frequency is present, simply take one half of each repeated signal and invoke induction. The counts halve.

Otherwise **every** odd multiple of $p$ is present by conjugacy. A delay of $d$ steps multiplies frequency $k$ by $\exp(2\pi i k/(2p))$. Thus $1+T_d$ removes all supported odd frequencies and preserves every supported even one with a nonzero multiplier.

Apply this filter in all four arguments. The filtered signals repeat after $m$ steps. Restrict to one repeat, halving the counts. All shorter products agree and the available fourth-order span is

$$
L-d=\lfloor(2p-3)d/3\rfloor\ge \lfloor pd/3\rfloor.
$$

Induction applies to the shorter circle. Hence the all-even part of $D$ is zero, since the filter was invertible there.

Now apply $1+T_d$ to just the **first two** arguments of the original $D$. Call the result $G$. A zero-sum quartet contains an even number of odd frequencies. Only even, even, odd, odd can remain.

Consider $G(0,x,y,z)$. If $|x|\le L-d$, there is an interval spanning $L$ steps containing $0,d,x,x+d$. Move $y$ and $z$ independently into this interval by multiples of $d$. Either move can at most change the sign, since the last two frequencies are odd multiples of $p$. Thus $G$ is zero at these $x$ for **all** $y,z$.

The frequency in the $x$ argument is even and cannot be divisible by $p$. Adding such a multiple of $p$ to an odd multiple of $p$ would give a supported sum. There are at most $m-d$ possible frequencies. We have enough consecutive zeros since

$$
2(L-d)+1\ge m-d
$$

for $p\ge3$. Interpolation in $x$ gives $G=0$ everywhere, using common translation for the first argument. The filters did not kill any of the even frequencies. By permutation, no mixed term survives in $D$. Only all-odd quartets remain.

## When the primitive frequencies are present

First suppose $p\ge5$. For an all-even quartet, start at an odd frequency and take the four steps. Each of the four visited positions rules out just one starting residue modulo $p$ if we want to avoid multiples of $p$. Choose a residue avoiding all four. Every position is primitive, and the walk rules out the quartet.

For a mixed quartet write the steps as $a,b,c,e$ with $a,b$ even. If all supported evens are multiples of $p$, there are two possibilities. If odd multiples of $p$ are present, all odds are present. Otherwise every supported odd is primitive. Either way $a+c$ is supported, ruling out the quartet.

So suppose some supported even is prime to $p$. Among such evens we can prescribe any nonzero residue modulo $p$, keeping the power-of-two coordinate fixed by the Chinese remainder theorem and using conjugacy. Choose one, $w$, avoiding $0,-e,-e-a,c$ modulo $p$. Take the walk

$$
w+e,\quad w+e+a,\quad w-c,\quad w,\quad w+e.
$$

Its steps are $a,b,c,e$. The first three positions are primitive and $w$ is supported by choice. This eliminates mixed quartets. Again only the all-odd part remains.

## The prime three

Here $n=6d$, $L=2d$. We still assume the primitive frequencies are present. If all odd frequencies are present, [the walk starting at 1](00d-pairs.md#why-powers-of-two-work) and the mixed pair test finish the proof. So assume the supported odds are just the primitive ones.

Use frequency coordinates $(a,b)$ modulo $2^r$ and 3. Write $+,-$ for $1,-1$ modulo 3. The supported odds are all $(t,\pm)$ with $t$ odd. Define

$$
A=\{a\text{ even}:(a,+)\in S\}.
$$

The same set occurs at sign $-$ by conjugacy. It is a union of complete classes of elements of each additive order in the power-of-two circle.

Two simple restrictions cut down the problem.

1. In a mixed quartet, adding an even to an odd must always give a missing odd. Hence both evens have the same nonzero sign and both odds have the opposite sign. We may negate the quartet to put $+$ on the evens.
2. In an all-even quartet with equally many $+$ and $-$ signs, alternate the nonzero signs starting with $+$ and insert the zero residues anywhere. Start the walk at an odd with residue $+$. It only visits residues $+$ and $-$, so all its positions are supported. The only unbalanced possibility, up to negation, has three $+$ signs and one zero, since the residues sum to zero.

If $A$ is empty these restrictions suffice. If $A=\{0\}$, two even $+$ frequencies already have a supported sum. From now on $A$ contains a nonzero element.

### The ratios on the even frequencies

Write $R(t)=\rho(t,-)$ for odd $t$ and $U(a)=\rho(a,+)$ for $a\in A$. Two successive uses of the triple rule give

$$
R(t)R(a-t)=U(a),\qquad
R(t+a-b)/R(t)=U(a)/U(b)\quad(a,b\in A).
$$

Consequently on the subgroup $K$ generated by $A-A$, shifting $t$ by $k\in K$ multiplies $R(t)$ by a factor depending only on $k$. Indeed, compose the displayed translations. Any two expressions for the same displacement must give the same multiplier since $R(t)\ne0$. These factors form a character. Extend it to the whole power-of-two circle by choosing a root of its value on a generator of $K$. Divide $\rho$ by this character, keeping the same notation. This changes no product on a zero-sum quartet.

Now $R$ is constant on each coset of $K$ among the odd coordinates, and $U(a)$ has a common value $\beta$.

Suppose first that $A$ contains two different orders. Then $K$ is the entire subgroup generated by $A$. Subtracting an element of smaller order from one of largest order preserves that largest order. Adding the same two elements also keeps the larger order, so for some $a,b,a+b\in A$ the triple rule gives $\beta^2=\overline\beta$. Hence $\beta^3=1$.

In a mixed quartet the two odd coordinates sum to an element of $K$. Their ratio product is $\beta$ by the first displayed identity and invariance under $K$. The quartet product is $\beta^3=1$. In the all-even unbalanced case the zero-residue coordinate lies in $K$. Its ratio is one by adding it to an odd $-$ frequency and using the same invariance. The quartet product is again one.

### When the even coordinates have a single order

It remains to treat $A$ consisting of all elements of order $2^j$, with $1\le j\le r-1$. Write $H$ for their subgroup and $h_0=2^{j-1}\le d/2$. The $h_0$ elements of $A$ are the odd multiples of a generator of $H$, so $K=2H$ has $h_0$ elements too.

In a possible all-even contribution the fourth coordinate is the negative sum of three members of $A$, hence itself in $A$. In a mixed contribution both even coordinates lie in $A$. Thus two simple filters separate the possibilities.

| Filter on one argument | Effect on remaining possible frequencies |
|---|---|
| $P=T_{-d}-1+T_d$ | Zero on primitive odds. On evens it is $-2$ at signs $+,-$ and $1$ at residue zero. |
| $Q=1+T_{3h_0}$ | Zero on first coordinates in $A$. Nonzero on odds. |

For $P$ evaluate $2\cos(2\pi k/6)-1$. For $Q$ the shift has multiplier $\exp(2\pi i k h_0/2^r)$, equal to $-1$ on $A$.

Apply $P$ in the first two arguments and $Q$ in the third. Only even, even, odd, odd survives. Denote the result by $J$. The available window $[-d,d]$ gives

$$
J(0,0,y,z)=0\qquad
(-d\le y\le d-3h_0,\quad -d\le z\le d).
$$

Interpolate first in $z$. There are only $2d$ primitive odd frequencies. For each such frequency, the $y$ frequency must have the same sign modulo three, and its first coordinate added to the first coordinate of the $z$ frequency must lie in $2H$. This gives at most $h_0$ choices. Since $2d-3h_0+1\ge h_0$, interpolation in $y$ gives zero for **all** $y,z$.

### Why fixing both even offsets at zero suffices

Fix the two odd frequencies $(t,-),(u,-)$ with $t+u\in 2H$. In the transform of $J(0,0,y,z)$ their coefficient, up to nonzero common factors, is

$$
(1-\beta^2 R(t)R(u))\sum_{a+b=-t-u} F(a)F(b),
\qquad F(a)=\widehat f(a,+),
$$

where $F$ is taken as zero outside $A$. This follows by summing over the two unobserved even frequencies. Both must have sign $+$ and both $P$ multipliers equal $-2$. All other types were eliminated above.

The convolution $F*F$ is supported in $2H$ and cannot vanish identically. Its Fourier transform is the square of a nonzero transform. Keeping $t$ fixed, vary $u$ within its coset of $2H$. Every such odd frequency is available. We can reach any argument of the convolution in $2H$ while $R(u)$ stays fixed. Thus the first factor must vanish. This rules out every mixed contribution, including the negated case by conjugacy.

Finally apply $P$ in just the first argument at zero. Only the all-even part can remain. Each other frequency has at most $3h_0$ possibilities, since its first coordinate belongs to $A$. The other three offsets can each range independently over $[-d,d]$. As $3h_0\le2d+1$, interpolate in all three. The first frequency is determined by the other three and its multiplier is nonzero. The all-even part vanishes.

This leaves the all-odd part for folding, completing the induction.

## The remaining question

The argument uses a single odd prime to classify the missing odd frequencies. At 36 pulses there are two powers of three in the length. At 42 pulses there are two different odd primes. A single delayed copy need no longer erase just the right frequencies. Can a small combination of delays still leave enough of the window for interpolation?

*Argument developed with OpenAI Codex. The proof is supplied for review. The [finite census](00d-pairs.md#reproduce-the-counts) and [checks of the frequency calculations](../tests/test_rhythm_delays.py) are separate from the general argument. Here the delays combine exact mathematical signals. A live player would also need to wait for the delayed part.*

[Two pairs on a folded circle](00d-pairs.md) · [Next · Two stretches and a switch](00f-parity.md) · [Index](../README.md)
