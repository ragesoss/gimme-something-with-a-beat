# 4 · The same piano twice

A high note is hard to hear over a bass chord. Near A4, the ear might catch the first partial of A4, the third partial of D3 or the sixth of D2. Other tracks give two useful comparisons. How far could the piano have drifted before they cease to settle the question?

[Listen to the three pairs](../audio/04-path.wav). The first two pairs are a cent apart. The last pair joins the extremes. Listen for how soon the sound dips. These are three invented lines around 440 Hz.

## A sharp threshold

Call the three partial positions $a,b,c$, measured in cents above 440 Hz, in the order A4, D3, D2. A position is $1200\log_2(f/440)$. Assume signed intervals are available from the measurements. Beat rate alone would leave the sign open.

| Passage | Report in cents |
|---|---|
| First comparison | $0.8\le a-b\le 1.2$ |
| Second comparison | $0.8\le b-c\le 1.2$ |
| Proposed reading of the target | $-0.2\le a-c\le 0.2$ |

Suppose that each reported **difference** can move independently by at most $\rho$ cents on its way to the target track. The exact range is

$$
1.6-2\rho\le a-c\le 2.4+2\rho.
$$

Indeed, choose any two allowed differences, set $c=0$, reconstruct $b$ from the second difference and $a$ from the first. All sums are possible.

The proposed reading fails for $\rho<0.7$. At exactly $0.7$ choose $a=0.2$, $b=0.1$, $c=0$. The reading survives, even if barely. This says nothing about whether a remaining reading is correct unless the alternatives and the error model cover the truth.

Change the assumption to independently moving **endpoints** by at most $\rho$ per pitch per comparison and each difference can move by $2\rho$. The threshold falls to $0.35$. A common speed shift in cents across both members of a simultaneous comparison cancels exactly. The unit of the drift budget matters.

## More than two tracks

An interval $\ell\le x_j-x_i\le u$ gives directed edges $i\to j$ of length $u$ and $j\to i$ of length $-\ell$. A path bounds its endpoint difference by adding the inequalities. A negative cycle is impossible for real pitches.

Conversely, in a connected component with no negative cycle, set each pitch to its shortest-path distance from a chosen vertex $s$. This satisfies every edge by the triangle inequality and attains every upper bound from $s$ at once. Reverse the roles for a lower bound. Thus the exact range for $x_t-x_s$ is

$$
[-d(t,s),d(s,t)].
$$

Every intermediate value occurs by convexity. Disconnected components can slide independently. This is the [standard difference constraints construction](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/0013aa51920e6d02da1e3630bdc678b3_MIT6_046JS15_writtenlec15.pdf).

## An experiment for the reader

Add a direct report $a-c\in[1.7,1.9]$ from a third track with no drift allowance. Then try $[1.2,1.4]$ instead, holding the first two tracks fixed at zero drift. Write down the cycle that rules out the second report.

- What if *one* report could be from another piano, and you do not know which one? Find the tight set after allowing one deletion. Must it be an interval?
- Suppose only unsigned gaps survive. Characterise the cycles that determine the missing signs, up to global reflection.
- With one shared drift variable for a session, which shortest-path bounds are still attainable? When can we eliminate that variable without losing information?

[Try `bounds`](../examples.py) · [Next · An album of experiments](05-album.md) · [Index](../README.md)
