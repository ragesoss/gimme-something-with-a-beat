# Does a rhythm have an arrow of time?

A drummer has played a twelve-pulse loop several times. You remember every distance between two hits. You even remember how often **every triangle of hits** came round, including which way the triangle faced. Now you hear a hit, three rests and a hit. Should you play on the next pulse?

```text
    heard | next
A   x...x | x.xxx..
B   x...x | ..xxx.x
```

Both loops fit everything you remember. That five-pulse passage comes up just once in each. A continues with a hit. B leaves a space.

[Turn the shapes around both loops](../rhythm.html) · [Why two thirds is sharp](00b-window.md) · [Run the count](../rhythm.py)

## What the drummer kept

Assume an exact pulse and a known loop length $n$. A hit is `x` and a rest is `.`. There are no accents. Forget where the count started, so rotations agree. Keep the direction of time.

A shape names the places where we require hits. For example, try offsets $0,1,2,4$. Start on each pulse in turn, wrapping at the end. The fourth pulse is free. Either a hit or a rest there is fine. In a window of five pulses we are counting `xxx?x`.

* A gives **zero** matches.
* B gives **one**, starting on its eighth pulse if we number from one.

This one count settles the opening puzzle. How often does a listener need four hits together? Here are all $2^{12}$ loops including silence, grouped first by rotation and then by the counts the drummer kept.

| What we keep | Different reports |
|---|---:|
| The loop, up to rotation | 352 |
| How many hits and all pair counts | 201 |
| Also all triangle counts | 351 |
| Also the count of `xxx?x` | 352 |

A and B are the only pair still together in the third row. Read one backwards and turn it. You get the other. No turn alone will do it.

## Why every triangle fails

Pick a pulse on either circle. Exactly one of that pulse and its opposite is a hit. Write $y_i=+1$ for a hit and $-1$ for a rest. Then $y_{i+6}=-y_i$.

The signed product at any three positions changes sign when all three move half a turn. Summed over the circle, it vanishes. The same holds for one position. Write the actual hit indicator as $x_i=(1+y_i)/2$ and multiply out. With $R(d)=\sum_i y_i y_{i+d}$ we get

$$
\sum_i x_i x_{i+a} x_{i+b}
=\frac{12+R(a)+R(b)+R(b-a)}{8}.
$$

Reversing time leaves $R$ alone because $R(d)=R(-d)$. Every triangle count survives the reversal. A product of four signs survives the half-turn too, so this cancellation argument stops at three.

The argument works for any even loop with one hit in each opposite pair. Some such loops turn into their own reversals. [Keleti and Kolountzakis](https://arxiv.org/abs/math/0603415) determined which loop lengths admit different sets with identical counts through three hits.

## The other way a listener can lose the answer

Now use just three hits. Take gaps of 3, 4 and 5 pulses from hit to hit. Reverse their order.

```text
C   x..x...x....
D   x....x...x..
```

No stretch of seven pulses contains all three hits. All pair counts agree by reversal. You could even keep a tally of **every exact seven-pulse passage**, rests included, and get the same table. To see this, replace each required rest by $1-x_i$ and expand. Only single and pair counts contribute besides the constant.

Eight pulses let you see the whole of `x..x...x` in C. This time we needed a longer reach and only three hits. The two examples expose different limitations of the same listener.

**For every $n\ge 6$, the shortest window guaranteed to identify any binary loop up to rotation is**

$$
L=\left\lfloor\frac{2n}{3}\right\rfloor.
$$

Count every shape with one to four required hits that fits in $L$ consecutive pulses. Add up matches **around the whole loop**, losing the starting places. Even unrestricted shapes in $L-1$ pulses can fall short. [The proof](00b-window.md) gives the three-hit obstruction at every length and explains how short windows recover the missing long-distance counts.

| Pulses in the loop | Rotation classes | First sufficient width |
|---:|---:|---:|
| 6 | 14 | 4 |
| 7 | 20 | 4 |
| 12 | 352 | 8 |
| 16 | 4,116 | 10 |
| 20 | 52,488 | 13 |
| 24 | 699,252 | 16 |

These are exhaustive finite checks. Run `python3 rhythm.py --through 24` for all lengths from 6 to 24. The [tests](../tests/test_rhythm.py) also count matches directly on strings for small circles and compare exact passage tallies for the three-hit example through 100 pulses.

## When to come back in

We have a report from earlier repeats. The drummer keeps playing the same loop, and we lose our place. How many **recent pulses in order** do we need to hear to predict the next one every time?

| What survived from the earlier repeats | Recent pulses needed in the worst case |
|---|---:|
| A and B both possible | 6 |
| A or B identified by the four-hit test | 4 |
| A known twelve-pulse loop with one hit | 11 |

A and B contain the same twelve different four-pulse passages, each once. Three pulses sometimes give two continuations even within A. The loops share four five-pulse passages, including `x...x`, and no six-pulse passage. Keeping one extra count from the earlier repeats saves **two live pulses** in the worst case.

Here is a general rule for a known loop of shortest period $p$. Group the $p$ possible places by their last $k$ symbols. If each group has a single next symbol, we can append it, drop the oldest symbol and do the same again. Equal histories would give identical futures forever. Two such places would contradict the shortest period. So perfect prediction at every place requires exactly enough history to locate ourselves within the period.

At most $p-1$ pulses suffice. They leave one symbol unobserved, determined by the total hit count. A single hit attains the bound since $p-2$ rests can still lead to a rest or a hit. For a constant loop no history is needed. A listener who has kept the phase throughout may also need no fresh pulses.

## A hit goes missing

Allow the detector to miss one hit per repeat. Drop pulse 6 of A or pulse 12 of B, counting from one as printed at the top. Either gives the complete record `x...x..xxx..`. The detector could make that same mistake forever. Even a listener who kept every detected pulse from those repeats would have to allow both answers after a fresh `x...x`.

Change the promise to one missed hit **in total over two repeats**, with no added hits. Keep the counts separately for each repeat. At least one repeat is intact, and the one with more hits must be intact. In a tie both are intact. Its four-hit count settles the question even if the repeats began at different places. Forgetting the two separate hit totals would throw away a useful check.

## Three experiments

There is a connection between the puzzles. [Use the hits in C or D as instructions to switch](00c-switches.md) between playing every pulse and resting. The resulting 24-pulse loops agree on all the triangles. A single four-hit shape distinguishes them.

* **Ugly Duckling.** Feed an accompanist repeated, quantised A or B, drop the position marker and reveal the last five pulses. Compare a listener keeping triples with one also keeping `xxx?x`. Score a prediction before revealing the next pulse. Count abstentions separately. Then drop one detected hit and see which guarantees survive.
* **Mode Collapse.** Keep the same seed, instruments, tempo and attack strength. Exchange A and B in one part. Log the first change in another part's response. Try one player that sees only accumulated triangle counts and another that knows recent order.
* **Stray Signals.** Let an onset detector light points on two rings, one playing back the loop in reverse. Superpose the shapes as they occur. The completed triangle tallies match. Give the viewer a fourth point and a shape can light up on just one ring. During rests the pulse marker continues at the last tempo while the old traces fade.

*Developed with OpenAI Codex. All examples are exact binary patterns. The enumeration and proofs address what the reports contain. They make no assumption about a musician's ability to count the shapes by ear.*

[The drummer’s two jobs](00-beat.md) · [Next · Why two thirds of a circle?](00b-window.md) · [Index](../README.md)
