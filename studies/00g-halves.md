# Why an even rhythm saves a pulse

Cut a twelve-pulse bar in half anywhere. With six attacks in the bar the two halves must both be odd or both be even. With three attacks one half must be odd and the other even.

That difference buys us exactly one pulse in the [switch experiment](00f-parity.md). The cut can move one step at a time. With an even number of attacks the answer for half a bar **repeats halfway round the circle**. This rules out the last ambiguity in a shorter window.

[Try the two halves](../rhythm.html#halves) · [Check the widths](../research/rhythm_widths.py)

## The exact answer

On a loop of $n\ge6$ pulses select one or two stretches, each consisting of consecutive pulses. Count how many of the $n$ starts give an odd total number of attacks across the selection. Keep the tally for each choice of lengths and intervening gap. The width includes the gap. The starting positions disappear.

These are the least widths guaranteed to identify the loop up to rotation.

| Loop length | Even number of attacks | Odd number of attacks |
|---|---:|---:|
| Even | $\lfloor 2n/3\rfloor-1$ | $\lfloor 2n/3\rfloor$ |
| Odd | $\lfloor 2n/3\rfloor$ | $\lfloor 2n/3\rfloor$ |

The one-pulse tally tells us which column to use. These are worst cases within each column, allowing the attack count to vary. The [previous proof](00f-parity.md#a-pulse-to-spare) settles three of the four entries. Here we prove the remaining one. The same table holds for counts of complete passages, hits and rests included. They supply all the switch tallies, and our examples tie even on the complete passages one pulse shorter.

## How to make a hard pair

Take the familiar three attacks with gaps of 3, 4 and 5 pulses. Now treat the marks as the **state** of a light. Play an attack whenever the current mark differs from the next, including across the join.

```text
             123456789012
C   light    x..x...x....
E   changes  x.xx..xx...x

D   light    x....x...x..
F   changes  x...xx..xx.x
```

E and F have identical tallies of every six-pulse passage, rests included. Select the first pulse and pulses 5 through 7, written `x???xxx`. At the first start E has two selected attacks and F has three. Round the whole circle the switch ends on **4 times for E and 8 for F**. Seven pulses are necessary and sufficient.

The construction works at every even $n\ge8$. Put $k=\lfloor 2n/3\rfloor$. Use the [three unequal gaps](00b-window.md#three-hits-force-the-width) for length $n$. The two light patterns agree on every passage tally of width $k-1$. Each passage specifies its $k-2$ successive changes. So even complete passages of changes at width $k-2$ leave a tie.

There are an even number of changes because the light comes back to where it began. Knowing the changes recovers the light up to its initial state. The two light patterns cannot be rotations, since the gaps run in opposite orders. Nor can they be complements up to rotation, since both have three marks and $n>6$. Thus the two change patterns really are different.

**A test that always separates this pair.** Write $u<v<w$ for the three gaps. We have $u+v=k-1$. Take the endpoints $0,v,u+v$ and one more integer strictly between $0$ and $u+v$, avoiding $u,v$. There is room since $k-1\ge4$. Sort the four ends and pair neighbours, counting the pulse at the left end of each stretch and stopping just before the right. At twelve pulses use $0,1,4,7$.

Give each marked light position sign $-1$ and each unmarked one $+1$. The product of the four signs is $-1$ exactly when the switch test on the changes gives an odd total. Expand each sign as one minus twice the mark indicator. The single and pair counts agree under reversal. Four marks are impossible. The only way to fit three marks in this window is to cut at the unique largest gap. In one direction this needs $0,u,u+v$ and in the other $0,v,u+v$. Only the latter is available, once. Its coefficient is $(-2)^3=-8$. The sum of products drops by eight, giving **four more odd totals** in the second direction.

At six pulses use `...x.x` and `..x..x`. Both have two isolated hits, so they agree on all two-pulse passage counts. A three-pulse stretch gives odd totals at four starts and six starts respectively.

## The information in a pair of ends

For the upper bound suppose $n=2h$ and the attack count is even. Write $x_i$ for each attack bit. Give the light just before pulse $i$ a sign $s_i$ with

$$
s_{i+1}=(-1)^{x_i}s_i,\qquad s_{i+n}=s_i .
$$

A stretch of $j$ pulses starting at $i$ has parity sign

$$
P_j(i)=s_i s_{i+j}.
$$

The special case $P_h(i+h)=P_h(i)$ is the half-bar observation. For an odd number of attacks the sign would reverse here.

Suppose two loops give the same tallies through width $k-1$. Use $s,t$ for their light sequences and $P_j,Q_j$ for their stretch signs. By [pairing the four ends](00f-parity.md#four-ends-of-two-stretches), we know every four-sign product sum whose positions fit in $k$ consecutive positions. We also know every two-sign sum since $h\le k-1$.

If the four-sign sums agree everywhere, the [sign reconstruction lemma](00f-parity.md#recovering-a-circle-of-signs) gives the light up to rotation and overall sign. The attacks then agree up to rotation. We aim to rule out any disagreement.

Write the difference for two pairs of ends as

$$
H_{j,l}(r)=\sum_i \big(P_j(i)P_l(i+r)-Q_j(i)Q_l(i+r)\big).
$$

This compares the positions $0,j,r,r+l$. We can group the same four positions into pairs in any of the three ways, translate them or reverse a pair. We use the shorter distance for each spacing.

Here are three restrictions.

1. **Each row sums to zero.** Summing over $r$ multiplies the two separate pair sums, which agree between loops.
2. **A disagreement needs four distinct positions.** A repeated sign squares to one. And every circular gap must be at most $b=n-k=\lceil n/3\rceil$. A larger gap gives a cut putting all four ends in the known window.
3. **The attack pattern must have full period.** If the first loop repeats after $d<n$ pulses with $d$ dividing $n$, its $P_d$ is constant, equal to $1$ or $-1$. The equal pair sum forces the same constant for $Q_d$. Move each end independently by multiples of $d$, keeping track of that common sign. All four now fit into $d\le h$ positions and their sums agree. This works for either loop.

A lemma proved [below](00g-halves.md#why-some-disagreement-must-use-neighbours) says that if any disagreement exists, one exists with **two neighbouring ends**. We first follow that clue. This is where the two kinds of evenness matter.

## How the half-turn closes the gap

Call a spacing $q$ **active** if $H_{1,q}$ is nonzero somewhere. Put

$$
a=n-2b,\qquad b-a=3b-n\in\{0,1,2\}.
$$

Here $a\ge2$ and $b<h$. With neighbours $0,1$ fixed, the other two positions must occur in the order $r,r+q$ on the remaining arc. The gap between them must be at most $b$, so this is their shorter direction. The other gaps give

$$
n-b-q\le r\le b+1.
$$

When the interval is nonempty it has $q-a+2$ places. One place alone cannot support a nonzero row of sum zero. Consequently only $a\le q\le b$ can be active. In particular $H_{1,1}$ vanishes.

**Try twelve pulses first.** Number the boundaries from zero. Here $a=b=4$. With the first pair at $0,1$, only the placements $4,8$ and $5,9$ for the second pair could hide a difference. A gain at one could cancel a loss at the other. Now put the first pair at $0,6$ instead. The only possibilities are $4,8$ and $10,2$. One is the other turned halfway round. They have to give **equal** differences, so they can sum to zero only if both vanish. The calculation below explains why that also rules out the original gain and loss.

### Two consequences of taking a Fourier transform

Write $A_j,B_j$ for the transforms of $P_j,Q_j$ over $n$ positions. At each frequency, the [pair product identity](00d-pairs.md#the-shorter-pairs-control-the-longer-ones) reads

$$
\widehat H_{j,l}=\overline{A_j}A_l-\overline{B_j}B_l .
$$

At any frequency where $\widehat H_{1,q}\ne0$, we have $|A_1|=|B_1|\ne0$ from $H_{1,1}=0$. At this frequency every **inactive** spacing $j$ satisfies $B_j=\lambda A_j$ with the same unit complex number $\lambda=B_1/A_1$. This follows by setting $\widehat H_{1,j}=0$.

**First consequence.** Two inactive spacings cannot give a disagreement when at least one is shorter than $h$.

Indeed, $\widehat H_{j,l}$ for two inactive spacings vanishes wherever $\widehat H_{1,q}$ is nonzero. Choose any active $q$. Its row fits in at most four consecutive places. Its transform, after removing a monomial, samples a nonzero polynomial of degree at most three. One root is already used at frequency zero. Since every row sums to zero, $H_{j,l}$ has at most **two** frequencies left. Put the shorter pair second. At $r=0,1$ all the ends lie in $[0,h]$, so both values vanish. Two consecutive zeros kill a combination of two distinct Fourier modes.

**Second consequence.** Suppose $H_{1,q}$ is confined to two consecutive places and $H_{h,q}=0$. Then $q$ is inactive.

Otherwise the two entries are $c,-c$ for some nonzero $c$. Their transform is nonzero at every frequency except zero. Since $h>b$, the half-turn spacing is inactive. At each nonzero frequency the common phase relation gives

$$
\widehat H_{h,q}
=\frac{\overline{A_h}}{\overline{A_1}}\,\widehat H_{1,q}.
$$

Thus $A_h$ vanishes at every nonzero frequency. The half-bar sign $P_h$ is constant. Now $s_{i+h}=\pm s_i$ with a fixed sign, so the attacks repeat after $h$ pulses. This contradicts full period.

### Removing the possible spacings

For $H_{h,q}$ with $q\le b$, the two new positions must fall in different halves. Otherwise one whole half is an empty gap. Since the row repeats after $h$, choose $0\le r<h$. The outer gaps give

$$
n-b-q\le r\le b .
$$

Compare this with the upper limit $b+1$ for $H_{1,q}$. **One place has disappeared.** The half-turn repeats each value with the same sign, so the values on just this half must sum to zero.

* **Remove $a$.** At $q=a$ only $r=b$ remains on the half-circle. Thus $H_{h,a}=0$. The neighbouring row has just two possible places, so the second consequence removes $a$. For twelve pulses, $a=b=4$ and this finishes the argument.
* **If $b-a=2$, remove $b$ too.** Now $n=3b-2$ and only $b-1,b$ can still be active. For $q=b$ we can strike out the two outer places in each row by regrouping the four ends.

Each entry in the last column below gives two inactive spacings, so the first consequence applies. Here $b\ge4$ and $h=(3b-2)/2$.

| Row | Start $r$ | New pairs of positions | Shorter distances |
|---|---:|---|---|
| $H_{1,b}$ | $b-2$ | $(0,r),(1,r+b)$ | $b-2,\ b+1$ |
| $H_{1,b}$ | $b+1$ | $(0,r),(1,r+b)$ | $b+1,\ b-2$ |
| $H_{h,b}$ | $b-2$ | $(0,r),(h,r+b)$ | $b-2,\ b/2-1$ |
| $H_{h,b}$ | $b$ | $(0,r+b),(h,r)$ | $b-2,\ b/2-1$ |

The neighbouring row is left with $b-1,b$. The half-turn row has only $b-1$ and must vanish. The second consequence removes $b$.

**A lone remaining spacing is impossible.** If one spacing $q$ remains, it is $a+1$ and $3q\ne n$. Take a disagreement with spacings $1,q$. Mark all edges of length $q$ among the four positions. Every division into two pairs must contain a marked edge by the first consequence. Two diameters cannot be a division here, since the points opposite $0,1$ would also be neighbours and $q>1$.

Choosing one mark from each of the three divisions gives three edges that meet pairwise. They form a triangle or share a single vertex. A vertex has only two neighbours at distance $q$. A triangle of three equal distances would need $3q=n$. Both are impossible.

This rules out all active spacings. It remains to justify why we could start with neighbouring ends.

## Why some disagreement must use neighbours

Choose the smallest circular gap $p$ in **any** disagreement, and take the gap $q$ opposite it in that example. Suppose $p\ge2$. We will get a contradiction. The strategy is to show that all short passages of attacks would have to be made out of very few Fourier modes. Their products would then force a shorter period.

As in [the folded circle proof](00d-pairs.md#how-little-room-a-disagreement-has), slide the second pair. Write $H=H_{p,q}$. At any nonzero entry the ends $0,p$ are consecutive around the circle by minimality. The arc of length $q\le b$ cannot contain just one of them, since that puts a new end inside the gap $p$. It cannot contain both, since then $n-q>b$ is empty. Therefore the other two gaps give

$$
n-b-q\le r\le p+b.
$$

This is at most $p+3$ consecutive places. Thus the zero set $Z=\{f:\widehat H(f)=0\}$ has size at most $p+q+2b-n\le p+2$, including frequency zero.

For $0\le j<p$ the row $H_{j,l}$ vanishes for every $l$. At any frequency outside $Z$, a nonzero $A_j$ or $B_j$ would force the two whole lists of pair transforms to agree up to one common phase, using $l=j$ first and then every $l$. This would kill $\widehat H$ there. Thus all $P_j,Q_j$ for $j<p$ have their spectra inside $Z$.

At least one of $P_p,Q_p$ has a frequency outside $Z$, since $\widehat H$ is nonzero somewhere. Exchange the two light sequences if needed so it is $P_p$.

### A short cancellation uses at most six places

Let $v_i=(s_i,\ldots,s_{i+p-1})^{\mathsf T}$. Every entry of $v_i v_i^{\mathsf T}$ is a translate of a product at spacing less than $p$. Consequently for every $i$,

$$
\sum_r H(r)\,v_{i+r}v_{i+r}^{\mathsf T}=0 .
$$

Indeed, each Fourier mode of an entry meets a zero of $\widehat H$ in this sum. The negative of a zero frequency is also a zero since $H$ is real.

**Some $p$ consecutive vectors $v_i$ are independent.** Otherwise every consecutive $p$ by $p$ matrix $(s_{i+j+l})_{0\le j,l<p}$ would be singular. Here is why that would force a shorter recurrence.

Take the largest $d<p$ for which some consecutive square of size $d$ is invertible. There is at least a nonzero entry. All squares of size $d+1$ are singular. Place the invertible square in the upper right corner of one of them. The lower left square is identical. So the larger matrix has rank $d$, and both its first and last $d$ columns are bases of its column space. Restriction to the first $d$ rows is injective there, and likewise for the last $d$ rows. Both other corners are therefore invertible too. This propagates invertibility one step either way.

In each square of size $d+1$, express the last column using the preceding $d$. Consecutive squares share $d$ equations with invertible coefficient matrix, so these coefficients never change. This is a linear recurrence for $s$. Shift it to express $s_{i+p}$ using earlier entries from $s_i$ through $s_{i+p-1}$. Multiplying by $s_i$ puts $P_p$ inside the spectrum $Z$, a contradiction.

Let $w$ count the nonzero entries of $H$. In the matrix cancellation, the terms with positive and negative weights span the same space of vectors. Indeed, the two positive weighted sums of outer products are equal, and their kernels are the orthogonal complements of those spans. Thus the combined rank is at most $w/2$.

Choose $i$ so the first $p$ slots in the supporting interval line up with the independent vectors. At most three slots lie beyond them. Hence $w-3\le w/2$, giving **$w\le6$**.

### What six places cannot hide

Divide each vector by its first sign. This leaves its outer product unchanged. Drop the initial 1, giving a point of the sign cube of dimension $p-1$. Group the weights $H(r)$ at identical points. The cancellation says that the total weight, the weighted coordinates and the weighted products of two coordinates all vanish.

A nonzero weighting of a sign cube killing all monomials through degree $e$ needs at least $2^{e+1}$ points. For degree zero we need two to cancel. Otherwise split at a coordinate taking both signs on the support. Each half kills monomials through degree $e-1$, by multiplying them by the indicator $(1\pm x)/2$ of the chosen half. Induction gives the bound.

At degree two this requires eight points and we have at most six. Every group of identical points must therefore have total weight zero. **Any function of the normalised vector cancels**, including an indicator for one particular passage of changes between successive signs.

Write $X_i=s_i s_{i+1}$. For every function $F$, the sequence

$$
i\longmapsto F(X_i,\ldots,X_{i+p-2})
$$

has spectrum inside $Z$, since it too is killed by summing against the translates of $H$.

### Too few frequencies for a full circle

Let $S$ be the Fourier support of $X$ with zero added, and $d=|S|$. We have

$$
p\le d\le |Z|\le p+2 .
$$

For the lower bound, if $d<p$, then $X_{i+p-1}$ is a fixed linear combination of the preceding $p-1$ entries. This follows by taking the polynomial with the $d$ Fourier modes as roots. Multiply by $X_i\cdots X_{i+p-2}$. The resulting $P_p$ is a function of those earlier entries and so has spectrum in $Z$, impossible.

Suppose $p\ge5$. Every product $X_i X_{i+j}$ for $|j|\le p-2$ has spectrum in $Z$. We have $2p-3\ge d$ consecutive shifts. They span all translates of $X$, by the Vandermonde determinant on its distinct Fourier modes. Thus products of **any** two translates have spectrum in $Z$, shifting both together as necessary. The translates and the constant sequence span each individual Fourier mode in $S$. Multiplying modes adds their frequencies. It follows that

$$
S+S\subseteq Z,\qquad |S+S|\le d+2 .
$$

Since $S=-S$, the difference set $S-S$ has the same bound. It is actually a subgroup. For any $u=a'-b'$ with $a',b'\in S$, the sets $S+a'$ and $S+b'$ lie in $S+S$, so they overlap in at least $d-2>d/2$ elements. Thus more than half of $S$ stays in $S$ on adding $u$. For two differences $u,v$ choose a point of $S$ that stays inside on adding $u$ and on subtracting $v$. The two results differ by $u+v$, proving closure.

This subgroup contains $S$ and has size at most $p+2<n$ since $4p\le n$. A proper frequency subgroup gives a shorter period for $X$, already ruled out.

For $2\le p\le4$ there are at most six frequencies including zero. A rational sequence has every frequency of a given additive order if it has one, by [cyclotomic conjugacy](00b-window.md#a-phase-at-one-frequency). The cost of an order $m$ is the number of residues coprime to $m$.

| Cost in nonzero frequencies | Possible orders |
|---:|---|
| 1 | 2 |
| 2 | 3, 4, 6 |
| 4 | 5, 8, 10, 12 |

This exhausts costs up to five. Each prime power $l^e$ in $m$ contributes a factor $l^{e-1}(l-1)$ to the cost. The period is the least common multiple of the orders. With five places to spend the table allows at most period twelve. At $n=8,10,12$ the sharper bound $|Z|\le p+3b-n$ from the length of the supporting interval gives at most $3,4,3$ places respectively **including zero**, too few for the required period in each case. At six, $4p\le n$ already excludes $p\ge2$.

So a disagreement must use neighbours. The half-turn argument has ruled those out. This proves the upper bound.

## What an accompanist gains

Try the [Changes pair](../rhythm.html#halves). Set the recent history to six pulses. After `x.xx..`, E plays and F rests. Even the nine-pulse history `..xx.xx..` leaves that same conflict. The loops share no ten-pulse passage. Within either loop every six-pulse passage has a unique continuation, and some five-pulse passages have two.

So with **just these two candidates**, keeping the `x???xxx` tally from a previous repeat reduces the worst case for a perfect forecast from ten recent pulses to six. Seven pulses is the reach of a test accumulated across a whole earlier bar. Six is how long we might have to listen now after losing our place. A practical test for Ugly Duckling would drop the position marker, reveal that history and score the next attack before letting the listener hear it. A missed attack can also change the parity of the bar, so report errors separately from cases where the listener abstains.

## Check the finite cases

The [small checks](../tests/test_rhythm_halves.py) use strings directly, including the hard pairs through 120 pulses. The larger enumeration counts all even-hit loops up to rotation. The middle column of results counts unordered pairs still tied at width $\lfloor 2n/3\rfloor-2$. Every such pair separates one pulse later.

| Pulses | Even-hit loops | Pairs tied one pulse short | Width |
|---:|---:|---:|---:|
| 6 | 8 | 2 | 3 |
| 8 | 20 | 6 | 4 |
| 10 | 56 | 12 | 5 |
| 12 | 180 | 2 | 7 |
| 16 | 2,068 | 4 | 9 |
| 18 | 7,316 | 4 | 11 |
| 24 | 349,716 | 4 | 15 |
| 26 | 1,290,872 | 2 | 16 |
| 28 | 4,794,088 | 4 | 17 |
| 30 | 17,896,832 | 8 | 19 |
| 32 | 67,110,932 | 2 | 20 |

Run `python3 research/rhythm_widths.py --switches` through 18 pulses, or use the [C++20 enumerator](../research/rhythm_ties.cpp) for larger circles.

```sh
g++ -O3 -std=c++20 -march=native research/rhythm_ties.cpp -o /tmp/rhythm-ties
python3 research/rhythm_widths.py --switches --through 32 --native /tmp/rhythm-ties
```

The enumerator groups by a few tallies and checks every remaining selection within the shorter width for candidates in the same group. It omits loops with more attacks than rests. Complementing both loops preserves even weight at even length and preserves ties at every width. The [Python check](../research/rhythm_widths.py) restores multiplicities, verifies the rotation count by averaging fixed words and finds the first separating width of every surviving pair from scratch.

*Developed with OpenAI Codex. The proof is supplied for review. The checks concern exact binary loops on a known grid.*

[Two stretches and a switch](00f-parity.md) · [Next · Back in the pocket](00h-pocket.md) · [Index](../README.md)
