# Turn a hit into a change

Take the two three-hit rhythms from [the circle experiment](../rhythm.html). Now use each hit as an instruction. If you're silent, start playing on every pulse. If you're playing, stop. A dot leaves your choice alone.

```text
instructions     x..x...x....   x..x...x....
result           xxx....xxxxx   ...xxxx.....

reversed gaps    x....x...x..   x....x...x..
result           xxxxx....xxx   .....xxxx...
```

Start silent. Three changes in a bar leave you in the opposite state. The same instructions next time bring you back. Each resulting loop has 24 pulses. One is the reversal of the other up to a turn. They agree on every triangle of hits, however large.

They also give the same tally of **every eight-pulse passage**, rests included. But count hits at offsets $0,1,4,8$. The first loop gives one match. The second gives none.

## Two different budgets

The [two-thirds proof](00b-window.md) uses a common window for singles, pairs, triangles and quadrilaterals. Suppose instead that we already have all the counts through triangles. How far apart must we ever put the four points of a quadrilateral?

Write $W(n)$ for the least sufficient width of the four-hit shapes, taking it to be zero if triangles already suffice. Count a tied pair for each pair of distinct rotation classes giving the same report through triangles. A group of four contributes six pairs.

| Pulses | Tied pairs | $W(n)$ |
|---:|---:|---:|
| 12 | 1 | 5 |
| 14 | 1 | 5 |
| 16 | 4 | 6 |
| 18 | 7 | 7 |
| 20 | 18 | 7 |
| 22 | 31 | 8 |
| 24 | 99 | 9 |
| 26 | 134 | 9 |
| 28 | 296 | 10 |
| 30 | 642 | 11 |
| 32 | 1,148 | 11 |

These are finite exhaustive results. [The program](../rhythm.py) first partitions all loops by the counts through triples. It then discards a tied pair as soon as one four-hit count distinguishes it. The last pair to go sets the width. Run `python3 rhythm.py --triples-first --through 24` or use the [faster enumeration through 32](00d-pairs.md#reproduce-the-counts).

**Conjecture.** For every even $n\ge12$,

$$
W(n)=\lfloor n/3\rfloor+1.
$$

Here is a proof of the lower bound, including a single count that works at exactly this width for the examples we construct. [Two pairs on a folded circle](00d-pairs.md) proves the matching upper bound for the entire opposite-pair family and for every power of two in range. [A delayed copy of the loop](00e-delays.md) extends it to lengths in range of the form $2^r p$ with $r\ge1$ and $p$ an odd prime.

## Three changes force the width

Let $n=2m$. On $m$ pulses take the [three distinct gaps](00b-window.md#three-hits-force-the-width) $a<b<c$ with sum $m$ and $c=\lceil m/3\rceil+1$. Put $k=a+b+1=\lfloor 2m/3\rfloor$. Apply the instructions above for two turns, first with gaps $a,b,c$ and separately with $c,b,a$.

The runs of constant symbols have lengths $a,b,c,a,b,c$ in one loop and the reversed lengths in the other. Reading backwards and rotating matches the two. A rotation alone cannot match the circular order of changes. Each symbol is opposite to the one $m$ places later, so [the cancellation of signed triples](00a-rhythm.md#why-every-triangle-fails) applies. For $n=12$ this gives exactly A and B of the opening puzzle up to rotation and exchange.

A passage of $k$ output symbols is determined by its first symbol and the next $k-1$ instructions. Those instructions can contain at most two changes. The two instruction loops therefore give the same tally of exact passages of length $k-1$. For **each** starting position on the instruction circle the two turns supply both possible first symbols. Hence the output tallies of length $k$ agree. Even with all triples supplied, width $k$ cannot work.

## One four-hit shape that sees the difference

Look at offsets $0,1,a+1,k$. Count the starts for which **both** of the following happen.

1. Positions $0$ and $1$ differ.
2. Positions $a+1$ and $k$ differ.

The first test anchors us on a change, the edge from 0 to 1. The second asks for an odd number of changes among the edges starting at offsets $a+1$ through $a+b$, inclusive.

There can be zero, one or two changes in this interval. Adding their numbers over all anchors gives the same result in both loops, since this only counts pairs of changes at specified distances. To count odd replies we must subtract two for every anchor with **both** changes inside.

Only the two shortest consecutive gaps can place both subsequent changes within $a+b$ steps. In the first loop these changes lie at $a$ and $a+b$, so the interval misses the first. In the second they lie at $b$ and $a+b$, so it catches both. This happens once per turn of the instructions, twice in the output. The first loop therefore has **four more** starts passing both tests.

For binary $u,v$, the indicator of disagreement is $u+v-2uv$. Multiply the two indicators. All terms of order at most three have equal totals in the two loops. The only remaining term is $4x_0x_1x_{a+1}x_k$. Thus the four-hit count differs by exactly **one**. The shape fits in $k+1$ pulses.

## Fold the circle in half

Suppose that every pair of opposite pulses contains exactly one hit. The supplied counts reveal this property. There are $m$ hits and no pair a distance $m$ apart. Any rival with the same counts has the property too.

For **this family** a four-hit window of width $\lceil 3n/8\rceil$ suffices. Write $y_i=2x_i-1$ for the signed rhythm. Expanding a product shows that its signed four-point sum is determined by the ordinary count and the known lower orders. We can also go back by $x_i=(1+y_i)/2$.

Since $y_{i+m}=-y_i$, moving any one vertex to its opposite negates the signed sum. Fold the four positions onto a circle of $m$ pulses. We can lift them back independently, keeping track of the sign. If two coincide after folding, their signed factors cancel up to sign since $y_i^2=1$. A pair count then suffices.

Otherwise the four gaps on the folded circle sum to $m$. Unless they are all equal, the largest exceeds $m/4$. Cut there. The four points lift into consecutive positions spanning at most

$$
m-(\lfloor m/4\rfloor+1)+1=\lceil 3m/4\rceil=\lceil 3n/8\rceil
$$

pulses. The one exception is a square. Put $d=m/4$. The product at $0,d,2d,3d$ changes sign when shifted by $d$ because the new last vertex at $4d=m$ is opposite the old first. Its sum is zero.

Thus we have every signed four-point sum, hence every ordinary count. [Global reconstruction](00b-window.md#from-all-four-hit-counts-to-a-rotation) finishes the argument. At 12, 16, 18 and 24 pulses this upper bound and the three-change lower bound agree. In particular, folding explains the nine-pulse answer for the 24-pulse family without enumerating it.

## How much is still missing?

For unrestricted loops the moving-corner argument gives an upper bound near $5n/8$ for the width of the quadrilaterals. For $n=24$ it gives 15, while the exhaustive answer is 9. Can the extra constraints on two binary loops with identical triangle counts close this gap? A proof would have to cover loops without the opposite-position symmetry as well.

For a musical test, have one percussionist follow the change instructions and a second play the resulting hits directly. Record both as binary onset streams. How much earlier can a listener recognise the reversal if it knows which part gives the instructions?

*Developed with OpenAI Codex. The general upper bound remains open here. [Independent string tests](../tests/test_rhythm.py) check the construction and its one-count difference for even lengths from 12 through 120.*

[Why two thirds of a circle?](00b-window.md) · [Next · Two pairs on a folded circle](00d-pairs.md) · [Index](../README.md)
