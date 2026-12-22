# Can 25 readings ever suffice?

[Try pair 94](../listen.html#minimum) · [See the 26 frames that work](03j-fixed.md#where-to-read) · [Run the proof](../minimum_press.py)

A listener must choose all the frames before hearing any new answers. Each answer can miss by seven counts. How many readings guarantee the duration of a damper press to within 8 ms?

**It takes 26.** We already have [a schedule and a rule that work](03j-fixed.md). Here we show why **every choice of 25** can fail, even with all 36,000 frames to choose from and complete freedom to interpret the answers.

## The pair that gets through

Take 94 pairs of performances. In each pair one damper comes down suddenly. The other takes **16.001 ms** to reach full strength. Every performance fits the same 49 original counts.

Here is a choice of 25 frames that tells the two performances apart in **each of the first 93 pairs**.

```text
 5367  10194  22902  22970  23011
23080  23133  23189  23243  23283
23337  23395  23447  23488  23505
23527  23557  23581  23610  23638
23665  23708  23722  23775  24267
```

Now put the sudden press at 989.6383 ms and centre the gradual one at 989.6980 ms. Use the starting vibrations of [pair 94](../minimum_rivals.js), where the times are given in full. At which of our 25 frames do the predictions differ most?

| Schedule | Largest difference in counts | Frame | Can all the replies agree? |
|---|---:|---:|---|
| The 25 above | 13.927 | 23775 | Yes |
| [The previous 26](03j-fixed.md#where-to-read) | 23.809 | 23762 | No |

At each of the 25 frames, report the average of the two predictions. Both errors are at most seven counts. Any one answer for duration has to miss by at least half of 16.001 ms on one performance. That is **8.0005 ms**, just over the limit.

This defeats one particular schedule. To rule out all the others we need to keep track of which pairs each frame can distinguish.

## What can vary?

Keep [the same independent strings](03h-duration.md#what-the-listener-knows). Both sound at 440 and 880 Hz. The tuning, clock, free decay rates and final damping strength are given. The extra damping rate on A rises linearly to full strength over 0 to 20 ms, with midpoint between 800 and 1050 ms. B rings freely. Each performance has its own eight starting sine and cosine coefficients.

The 49 original signed counts allow 25 counts RMS. We can use them when choosing the extra frames. A new reply can be any real value within seven counts of the prediction, including rounding. Errors at different frames can work together. An extra reading means one sample at 24 kHz, counted from zero.

For each pair, mark every frame where the predictions differ by **more than 14 counts**. At exactly 14 the halfway reply still works. Our schedule must include a marked frame for every pair. A single frame can do several jobs.

The first 40 pairs are the [first 40 from the previous study](../fixed_rivals.js). We leave out its last example, used to show why frame 24035 mattered to that particular schedule. The [54 additional pairs](../minimum_rivals.js) are numbered 41 to 94 here. The order makes the calculation easy to follow.

## How to check every choice

### Start with 40 pairs

Write on each frame the list of pairs it distinguishes among the first 40. Call this its **pattern**. There are 84 different nonempty patterns. Only 38 are maximal, meaning no other pattern contains the whole list and more.

For these 40 pairs we can always replace a pattern by a maximal one containing it. To find every smallest collection of maximal patterns that covers the 40 pairs, pick an uncovered pair and try each maximal pattern that covers it. Remove the pairs it covers and repeat. An empty problem needs zero patterns. Keep every tied minimum and count each collection only once.

The minimum for these 40 pairs is **25**. There are **432** minimum collections. This rules out every set of 24 readings. A schedule of 25 that repeats a frame also fails.

### Put the original frames back

A frame we replaced could be just the one we want for pair 41. We must bring it back before doing any more eliminations.

Imagine a successful set of 25 frames. Enlarge each pattern to a maximal one as above. The 25 resulting patterns must all be different, since 24 cannot cover the first 40 pairs. So we have one of the 432 collections, with one original frame behind each pattern.

Take a pattern in that collection. Some pairs on its list occur on **no other list in the collection**. At least one such pair exists, or we could drop this pattern. The original frame assigned to this place must distinguish all those pairs. Its pattern can be any subset of the maximal list that still contains them.

That gives us 25 sets of possible frames, one per place. Every successful schedule is included in at least one collection. We can afford to keep some impossible choices too.

### Add the remaining pairs

Take a pair and look for places that could supply a marked frame.

* With no possible place, discard the collection.
* With only one possible place, remove every unmarked frame from that place.
* With two or more, leave the choices open.

Repeat for all pairs seen so far, including the first 40, until nothing changes. Removing a frame from one place can leave another place solely responsible for a different pair.

| Pairs considered | Collections still possible under these checks |
|---:|---:|
| 40 | 432 |
| 50 | 432 |
| 60 | 320 |
| 70 | 134 |
| 80 | 110 |
| 90 | 94 |
| 93 | 56 |
| 94 | **0** |

The count of 56 at pair 93 is an upper bound on surviving collections. We know at least one works on those pairs because we tried the 25 frames at the start. At 94 there is nowhere left to look. The halfway replies defeat **every fixed schedule of 25**, whatever rule follows the measurements.

### How we found the extra pairs

Start with a choice of 25 frames that passes the checks so far. Look for a sudden press and a gradual one that minimise the largest prediction difference on those frames. Let the two midpoints move separately and refit both sets of starting coefficients within the old error budget. A difference below 14 gives another pair to check.

The useful shortcut was to try that search on **the union of the frames still available** to a collection. A single pair can sometimes rule out the whole collection. When that fails, fix one of the choices and try again. Finally, drop pairs that the elimination argument can do without. The proof needs only the saved performances. It does not require that the numerical search found a true minimum.

## How close are the numbers?

The closest comparison to the 14-count threshold is about 0.0000026 counts away. The largest old error norm is about 174.999977 out of 175. The [waveform checker](../press_bounds.py) reads the decimals as fractions, then computes with integers and allows **one billionth of a count per prediction** for numerical error. It rejects an uncertain comparison.

<details>
<summary>Check the rounding allowance</summary>

Use scale $S=10^{21}$ and count rounding errors below in units of $1/S$. The eight starting coefficients have at most seven decimal places. Scale those separately by $10^7$ so they enter the calculation exactly.

* **Carrier.** The angle advances by 11 or 22 steps of $\pi/300$ per frame. The [test](../tests/test_minimum_press.py) brackets the stored value of $\pi$ within $10^{-30}$ using the alternating arctangent series in Machin's formula. For one step take the sine and cosine series through degree 12. Including the final floor, each component is within two units. Multiplying by this rotation and taking floors adds less than six units of vector error per step for the first 600 steps. Indeed the approximate rotation has norm at most $1+3/S$, and the two floors together contribute less than two units. Reduce the phase index modulo 600.
* **Free decay.** For a per-hop factor $r$, find $\lfloor S r^{1/500}\rfloor$ by comparing integer powers. The multiplier error and one floor add at most two units per frame. After at most 36,000 frames the error is at most 72,000 units. Combining with the carrier and taking a floor costs less than 80,000 units in total per quadrature.
* **Extra damping.** At frames inside the rise and the first frame after it, compute $x=0.048 L\log(3/2)$ from the [accumulated damping time](03h-duration.md#where-is-the-information-about-duration) $L$ in ms. Here $0\le x<1/3$. For the logarithm sum $2/(k5^k)$ over odd $k$ from 1 to 39. Its positive tail is below $10^{-29}$ by a geometric bound. Flooring the scaled argument leaves less than two units of error. Evaluate the degree 20 Taylor polynomial for $e^{-x}$ by starting at one and replacing the value $v$ by $1-xv/k$ for $k=20,\ldots,1$. The truncation error is below one unit. Each new rounding contributes at most one unit and contracts earlier errors by at least a factor of three. After that first frame, use the same decay calculation with $r=2/3$. The total gain error stays below 73,000 units.
* **Mixture.** All exact gains and absolute carrier values are at most one. Even allowing for products of errors, 160,000 units per quadrature suffice. The sum of absolute starting coefficients is checked to be at most 50,000. Thus the final prediction error, including a floor on the contribution from A, is below $10^{-9}$ counts.

For the old data, add the allowance to every absolute residual before summing squares. For a new frame use twice the allowance on the difference. These checks bound the finite counterexamples. The earlier continuous check that **26 suffice** still uses floating point without directed rounding.

</details>

Run `python3 minimum_press.py` from the project directory. The [tests](../tests/test_minimum_press.py) also check all 3,384,000 frame comparisons against the earlier waveform calculation.

## What if the listener can choose as they go?

Our argument needs a single schedule that meets all 94 marked sets. With [adaptive readings](03i-adaptive.md#back-to-seven-counts), the early replies might send the listener to different frames on different pairs. Can that freedom save even one reading at seven counts?

We can [use two readings to choose eight more](03l-choosing.md) and save 16. On pair 79 a change of half a count can send us back to the start of the note.

*Research note developed with OpenAI Codex, including the counterexamples, covering argument, numerical checks and interactive comparison. The sounds are synthetic.*

[Which of the 26 readings could you spare?](03j-fixed.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
