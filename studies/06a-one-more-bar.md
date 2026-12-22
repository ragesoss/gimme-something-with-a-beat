# One more bar

[Try the three requests](../one-more-bar.html) · [Play Protonk’s Seven Beats](https://protonk.github.io/Dovetail/) · [Check every answer](../one_more_bar.py)

The first bass note is on beat **6**. In the second bar it is on beat **1**. Count forward in seven. The bass has moved two places later.

Alice can move it two beats later. Bob can move it one beat earlier. Both can act. Did Bob do anything?

If the drummer kept the count, Alice acted alone. If the second count came one beat late, both acted. The bass lands in exactly the same place. Listening to those two bars again cannot tell us which happened.

**Ask Bob for one more bar. Give him Alice’s move.** If he moved before, he now moves the bass two beats later than the original reference. Otherwise he leaves it alone. Alice sits out.

| Where the new bass lands | Who moved in the disputed bar? |
|---|---|
| 6 or 7 | Alice alone |
| 1 or 2 | Both players |
| 3, 4 or 5 | Something broke our assumptions |

Even this third count can be a beat late, independently of the second. Bob only has to remember his own decision.

## Two ways to arrive at the problem

In [The drummer’s two jobs](00-beat.md), the same four attacks fit two rhythms until someone supplies an independent pulse. In [An album of experiments](05-album.md), two identical duets can tell us something new when they come from different keys on the same piano. Which fact crosses from one recording to the next?

Protonk came from the other side. [Dovetail’s Seven Beats](https://github.com/Protonk/Dovetail/blob/4a2e5b3e941839465c63f364027a88718d25b821/experiments/README.md#seven-beats) starts with a hidden choice and designs a score that can tell it to a listener. All five strips in the [score](https://github.com/Protonk/Dovetail/blob/4a2e5b3e941839465c63f364027a88718d25b821/docs/score.js) have the same four changes. Each bar alone admits all four choices if the starting beat is unknown. Keep the same count across the pair and their **relationship** carries the answer.

Why seven? In [the integer argument](https://github.com/Protonk/Dovetail/blob/4a2e5b3e941839465c63f364027a88718d25b821/clients/Album.v), the two positions are $m+a$ and $8m+k+a$ on a repeating count. Subtraction removes the unknown origin $a$. The difference is $7m+k$, so a seven-beat count also removes $m$ and leaves one of four distinct moves $k$. The bass marks a fixed place in that count. Cutting the bar later brings the bass earlier, which reverses the sign.

In the original [listener](https://github.com/Protonk/Dovetail/blob/4a2e5b3e941839465c63f364027a88718d25b821/docs/album.js), the delay is supplied. Our question starts when the drummer forgets to tell us. We work with the audible positions alone. The extra bar is a new instruction to the players.

## Whatever the opening beat

Let $A,B,C$ be the bass positions, numbered 1 through 7. Each bar uses A’s reference. Take differences modulo seven, in the range 0 through 6. Let $x,y$ be Alice’s and Bob’s original decisions, with 1 for a move and 0 for a stay. Let $u,v$ be the hidden delays in B and C, each 0 or 1. Then

$$
B-A \equiv 2x-y+u,\qquad C-A \equiv 2y+v \pmod 7.
$$

1. Read $C-A$. Zero or one gives $y=0$. Two or three gives $y=1$.
2. Undo Bob’s original move by adding $y$ to $B-A$. Use the same rule to read $x$.

At each step the remainder on division by two gives the delay. Any value above three rejects the model. This proves that one extra bar suffices. The opening pair proves that in the worst case at least one is necessary.

Sometimes we already know enough. With A on 6 and B on 7, the players either both moved or both stayed. The pair settles whether the players agreed while leaving both individual answers open. If agreement was the question, stop there.

## Compare the requests at equal cost

Every row below starts with the same pair of bars. Give the players the indicated instruction for C. Count all seven references, four choices and four combinations of delays. There are 112 histories in each row.

| Instruction for C | Different triples heard | Triples with two possible answers | Impossible triples out of 343 |
|---|---:|---:|---:|
| Repeat both moves | 91 | 21 | 252 |
| Bob alone, one earlier if he moved | 91 | 21 | 252 |
| Bob alone, two later if he moved | 112 | **0** | 231 |

With only A and B, 14 of the 49 possible pairs settle both choices, 21 are ambiguous and 14 are impossible. These counts describe possibilities. They say nothing about their frequency in music.

A repeat can fail indefinitely. Keep the second bass on 1 after a reference on 6. In one history Alice acts alone and every count is on time. In the other both act and every count is late. If Bob instead plays alone with his usual move, a one-beat delay can still erase that move. The larger move gives Bob two disjoint sets of replies.

The exact beat positions, the memory of the players, the shared reference and the one-sided delay bound all matter. Allow a two-beat delay in C. With A on 6 and B on 1, C on 1 can now mean Bob stayed and the drummer was two beats late, or Bob moved and the drummer was on time.

## Try it

Run `python3 one_more_bar.py`. In [the silent table](../one-more-bar.html), select **Repeat B** and try C on 1. Switch to **Bob alone, two later** without moving the bass. The answer changes because the request changed. The [tests](../tests/test_one_more_bar.py) compare the inverse rule with the forward histories for every triple, including contradictions.

*An independent response to Protonk’s Seven Beats, developed with OpenAI Codex. The new question, proof, enumeration and interactive table use no recorded sound or Dovetail code. The exercise assumes exact beat positions and makes no claim about what a listener can hear.*

[One more note](06-design.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
