# Can you catch a rise between readings?

[Place the tenth reading](../listen.html#adaptive) · [Hear the original three presses](../audio/03-duration.wav) · [Run the calculation](../adaptive_press.py)

A damper comes down over **one millisecond**. The middle of the press falls halfway between frames 23395 and 23450. Those are the nearest two of [the 26 readings we chose last time](03h-duration.md). All 26 give exactly the same answers as a sudden press.

Suppose we can go back to the stored performance. Take eight readings while the strings are still ringing freely, then one after the damper is fully down. They tell us where to look. Read **frame 23422**. With exact answers we can now recover the one millisecond.

How much can this help when the middle of the press could be anywhere in the drummer's 250 ms window?

| Error allowed on each extra reading | Extra readings | Worst error in duration |
|---|---|---:|
| Exact | 10, choosing the last one after the first nine | Exactly 1/24 ms |
| Up to 1/16 count | 10, choosing the last one after the first nine | At most 0.65 ms |
| Exact | Any 26 fixed in advance | At least 17/24 ms |
| Up to 7 counts | 26, choosing 13 of them after two initial readings | At most 8 ms |
| Up to 7 counts | The previous 26 fixed readings | Between 8.48 and 8.50 ms for the best rule |

So **ten slightly noisy readings can beat any fixed set of 26 perfect ones**. At seven counts we can beat the previous schedule. In [the next study](03j-fixed.md) a new fixed schedule matches the 8 ms guarantee.

## What changes when we can go back?

We still estimate the time the extra damping rate takes to rise linearly from zero to full strength. It can be anything from 0 to 20 ms. Use [the same unison, known decay rates, tuning and final strength](03h-duration.md#what-the-listener-knows). The two strings each have a fundamental at 440 Hz and an octave at 880 Hz. Only A meets the damper. There are eight unknown sine and cosine coefficients.

Every performance must fit [the same 49 signed counts](03c-contact.md) within 25 counts RMS. These are given before we choose **any** new frames. Even the fixed schedules can use them. An adaptive schedule also uses the first new answers to decide where to read next. We want an error guarantee on every permitted performance and reply, with no averaging over random choices.

The listener can read any frame of the 1.5 second note at 24 kHz, in any order. This requires access to a stored signal. The extra answers are real numbers with an absolute error limit including rounding, and the errors can work together. The existing 16-bit listening examples are suitable for the seven-count test. The two finer tests need the underlying signal at greater precision.

## Nine readings to locate the middle, one to measure the rise

The original counts already put the midpoint $\tau$ between **954 and 992 ms** for all allowed durations. This follows by [covering the two excluded ranges](03h-duration.md#how-to-check-the-ranges) in the original 800 to 1050 ms window. The code checks both ranges with the original error allowance alone.

1. Read frames **192, 201, 224, 233, 14345, 15313, 15413 and 17463**. Four are near the attack and four are much later. The different rates of decay help separate the strings. These eight rows form an invertible matrix. With exact readings we have the starting coefficients, hence the separate free contributions $A_i$ and $B_i$ at every frame.
2. Read frame **24050**, just over one second into the note. Even the latest and longest admissible rise has finished. B keeps ringing freely. Subtract $B_i$ from the reading and divide by $A_i$ to recover the extra gain $q_i$. At this frame $A_i$ exceeds 902 counts for every fit.
3. Compute the midpoint. Time is in milliseconds, $t_i=i/24$ and $\lambda=0.048\log(3/2)$. At this late frame $q_i=\exp(-\lambda(t_i-\tau))$, so $\tau=t_i+\log(q_i)/\lambda$.
4. Look at the two frames bracketing the midpoint. When the midpoint falls on a frame, use that frame and the following one. Pick the nearer one at which we can guarantee $|A_i|\ge53$ counts, taking the earlier one in a tie. At least one always qualifies. **Only now take reading ten.**

The last reading gives another gain. Let $u=t_i-\tau$, $h=|u|$ and $L=-\log(q_i)/\lambda$. As in [the duration study](03h-duration.md#where-is-the-information-about-duration), the excess damping over a sudden press is

$$
e=L-\max(0,u)=\frac{(w-2h)_+^2}{8w}
$$

for duration $w>0$, with $e=0$ for a step. Here $x_+=\max(0,x)$.

If $e>0$ we are inside the rise. Solve the quadratic to get the duration exactly,

$$
w=2h+4e+4\sqrt{e(e+h)}.
$$

If $e=0$, any duration from zero to $2h$ gives this reading. Answer $h$. The error is at most $h$, and we took the reading **within one frame** of the midpoint. That gives the $1/24$ ms guarantee.

### Why the entire sampled note can do no better

Put the midpoint exactly at frame **23442**. Arrange for the two harmonics of A to cancel there. Both strings can still be vibrating, and B is still audible in the mixture.

Compare a step with a rise lasting two frames. Only the centre frame lies strictly inside the rise. Its contribution from A is zero either way. **All 36,000 predictions agree.** The durations differ by $2/24$ ms, so any answer can miss by $1/24$ ms. This meets the ten-reading guarantee.

To reproduce the cancellation, take the starting coefficients $c$ of the three listening examples. Let $v^\top c$ be the free A contribution at frame 23442. Replace $c$ by $c-v(v^\top c)/(v^\top v)$. The original error norm is below 48 counts out of the allowed 175. The cancellation follows algebraically. The [tests](../tests/test_adaptive_press.py) also compare the resulting waveforms frame by frame.

## How many fixed readings would we need?

Imagine **27 short rises** at different places in the note. Each lasts 34 frame periods. There are 33 frames strictly inside each rise. Space their centres 33 frames apart, starting at 955 ms. The interiors overlap in time, but their sets of interior **sample positions** are disjoint.

For each centre, fit a step by least squares to the 49 counts. Use exactly those coefficients for the gradual press too. All 54 performances fit the original data with less than 24.15 counts RMS. Each pair makes identical extra predictions outside its own 33 frames.

Any fixed choice of 26 positions misses one whole set. That pair leaves a worst error of at least **17 frame periods**, or about 0.708 ms, even with exact extra readings.

Shrink each rise to three frame periods and centre it halfway between two frames. Start at frame 22920.5 and advance by two frames each time. The same check gives **432 disjoint pairs** of interior sample positions. Missing any pair leaves a worst error of at least 1.5 frame periods. A fixed schedule therefore needs **at least 432 readings** to match the exact ten-reading guarantee. The construction gives a necessary count. It leaves open how many would suffice.

## How much precision do the ten readings need?

The weakest part of the calculation is dividing by a nearly silent string. Give each reading an error allowance of **1/16 count**. Keep the first nine readings. Estimate the midpoint as before and clip the estimate to the known window. Look at eight possible last frames, starting four frames before the integer part of the estimated frame number and ending three frames after it.

Choose the one with the largest guaranteed magnitude of A. This may move the last reading a little earlier, where a timing error has less effect on the accumulated damping. We still take only **one** of those eight readings. Now $|A_i|$ exceeds 537 counts. On the one-millisecond example in the opening, the rule picks frame 23421. With the true values as answers, the duration interval is approximately **0.674 to 1.325 ms**.

<details>
<summary>Check the effect of all ten measurement errors</summary>

The first 36 of the 49 old readings precede every possible touch. For any frame, [the original least squares bound](03h-duration.md#how-to-check-the-ranges) on the free contribution of A gives an interval $[l_i,r_i]$. Its distance from zero is our guaranteed magnitude. The code checks every adjacent pair and every eight-frame block in the region where the last reading could fall.

Let $F$ be the eight-by-eight matrix for the new early readings. Write $v_i$ for the row giving A alone and $z_i(q)$ for the row giving $qA_i+B_i$. With early errors bounded by $\epsilon=1/16$, the error on the predicted A is at most $\epsilon\|v_i F^{-1}\|_1$. This norm is below one at all the relevant frames.

The gain estimate is $(y_i-\hat B_i)/\hat A_i$. Subtract the true gain and combine the two extrapolation errors **before** taking absolute values. The resulting bound is

$$
|\hat q_i-q_i|\le
\frac{\epsilon(1+\|z_i(q_i) F^{-1}\|_1)}{|A_i|-\epsilon}.
$$

The norm is convex in $q_i$, so we check the two endpoints of its range. For lower gain $q_*$, divide the right side by $q_*$ to get a relative error bound $r$. The error in $-\log(q_i)/\lambda$ is at most $-\log(1-r)/\lambda$.

| Reading | Lower gain | Lower magnitude of A | Upper bound on $1+\lVert z_i F^{-1}\rVert_1$ | Error in ms below |
|---|---:|---:|---:|---:|
| Ninth | 0.392 | 902 | 3.33 | 0.032 |
| Tenth | 0.94 | 537 | 4 | 0.026 |

For the ninth reading use the earliest possible midpoint of 954 ms. Its error bound gives the midpoint error $a=0.032$ ms. For the tenth, the latest possible offset from the true midpoint is $3/24+a$ ms. Even with a 20 ms rise the gain there exceeds 0.94. Write $b=0.026$ ms for the loss error at the final frame.

</details>

<details>
<summary>Why the duration interval is less than 1.30 ms wide</summary>

Write $L_w(u)$ for the accumulated damping time at duration $w$ and offset $u$. It is nondecreasing in both arguments. At fixed $u$ it is convex in $w$, since the derivative inside the rise is $1/8-u^2/(2w^2)$ and it is zero for shorter rises. At fixed $w$ it is convex in $u$, since its slope is the rising damping rate.

Let $s$ be the offset from the **estimated** midpoint. The rule puts $-5/24\le s\le3/24$. For the lower endpoint of the duration interval use the least measured loss $\hat L-b$ at offset $s+a$, allowing zero duration if the step already reaches this loss. For the upper endpoint use $\hat L+b$ at $s-a$ and cap the result at 20 ms.

Suppose the interval contains $w$ and $w+D$ with $D=1.30$ ms. Then

$$
L_{w+D}(s-a)-L_w(s+a)\le 2b=0.052.
$$

For $s\ge0$ the left side is nondecreasing in $w$. Indeed $|s-a|\le|s+a|$, so the duration derivative of the first term is at least that of the second. Set $w=0$ for a lower bound. The result $L_D(s-a)-(s+a)$ decreases with $s$ because the rate never exceeds one. At $s=3/24$ this is

$$
\frac{(D-2(3/24-a))^2}{8D}-2a > 0.0553.
$$

For $s\le0$, write $L_w(u)=u/2+G_w(|u|)$ with $G_w$ nondecreasing in its argument. Now $|s-a|\ge|s+a|$. Replacing the first absolute offset in $G$ by the second gives a lower bound of $-a+L_{w+D}(s+a)-L_w(s+a)$. By convexity in duration this is smallest at $w=0$. Since $|s+a|\le5/24-a$, it is at least

$$
\frac{(D-2(5/24-a))^2}{8D}-a > 0.0542.
$$

Both bounds exceed 0.052. Halve the interval width for the **0.65 ms** error guarantee.

</details>

## Back to seven counts

Here is a separate rule for the original error allowance. Start with frames **22686 and 24050**. Compute the second reading minus 1.14 times the first. Depending on that answer, keep one of six groups of 13 frames near the press. Use the same 13 other frames in every case, including the two we already read. This costs **26 readings in total**.

| Initial result | Group | First and last of the 13 selected frames |
|---|---:|---:|
| Below −944 | 1 | 22889–23217 |
| From −944 to below −904 | 2 | 22999–23326 |
| From −904 to below −860 | 3 | 23108–23435 |
| From −860 to below −815 | 4 | 23217–23544 |
| From −815 to below −750 | 5 | 23285–23667 |
| At least −750 | 6 | 23435–23817 |

The groups follow strong swings of A in both directions. The initial subtraction gives a rough indication of how much decay has accumulated. It can be wrong by up to $2.14\times7=14.98$ counts. Near a boundary the guarantee has to hold for either group.

Use [two lists of weighted sums](../adaptive_scores.py), keeping only sums whose readings are available. As in [the previous rule](03h-duration.md#a-rule-that-comes-within-002-ms-of-that-limit), divide each sum by the sum of absolute weights. Each has its own ceiling. A test passes when at least one of its available sums exceeds its ceiling by more than seven counts.

| Test | Must pass at or below | Must fail at or above |
|---|---:|---:|
| First | 1.8 ms | 16 ms |
| Second | 4 ms | 17.8 ms |

If the first test passes, answer **8 ms**. Otherwise the duration exceeds 1.8 ms. If the second passes, answer **9.8 ms**, halfway from 1.8 to 17.8. If both fail, answer **12 ms**, halfway from 4 to 20. All three answers are within 8 ms of every surviving duration.

On all three listening notes the first two readings are 2478 and 2000, giving −824.92 and group 4. The three estimates in order are 8, 9.8 and 12 ms. This coarse rule aims to control the worst possible error. For individual notes [the previous measurements](03h-duration.md#how-fast-or-slow-could-each-press-have-been) can give narrower ranges.

<details>
<summary>Check the six choices without enumerating possible reports</summary>

For each test, check all ceilings on long presses throughout the original midpoint window. For short presses, repeat the check separately for each group. On each rectangle of midpoints and durations we need one of two conclusions.

* The initial subtraction cannot reach this group's range even after allowing 14.98 counts of error.
* At least one available true sum exceeds its ceiling by more than 14 counts. Even under the worst error it passes.

Use [the same rectangle bounds](03h-duration.md#how-to-check-the-ranges). A negative A reverses the direction of a gain change. With possible decrease $d$ and increase $u$ in gain and $A_i\in[l_i,r_i]$, the largest possible drop in the reading is bounded by $\max(dr_i,-ul_i)$ and the largest increase by $\max(ur_i,-dl_i)$. Subdivide unresolved rectangles. The code checks 35 ceilings for the first test and 26 for the second.

To find sums, start at a poorly covered short press. Use the common frames and nearby extrema of A. Search for weights separating its predictions from the long presses, adding the most troublesome competing fits as the search proceeds. The [checks](../adaptive_press.py) use the saved weights and ceilings and need no optimiser.

</details>

At seven counts the [pair that agrees throughout the note](03h-duration.md#would-it-help-to-measure-the-whole-note) still forces a worst error of at least 7.5 ms. That leaves only **half a millisecond** between the best imaginable guarantee and the one above.

## Try it

Run `python3 adaptive_press.py` from the project directory. To compare the two precise measurements on the opening example, use

```python
from adaptive_press import ten, twenty_six
from phase import PHASES, coefficients
from press_duration import predict, report

def precise(i):
    return predict((i,), 975.9375, 1, coefficients(PHASES))[0]

print(ten(precise, exact=True))  # midpoint, frame and duration interval
print(ten(precise))              # allow 1/16 count on the same replies
print(twenty_six(lambda i: report(10, (i,))[0]))  # rounded middle note
```

The exact statements use real arithmetic. The bounds on these particular data and the rectangle checks use floating point without directed rounding. The example code treats excess loss within $10^{-10}$ ms of zero as zero in exact mode. [The tests](../tests/test_adaptive_press.py) check the numerical bounds, the disjoint windows, the cancellation and both measurement strategies.

*Research note developed with OpenAI Codex, including the selection rules, proof arguments and synthetic checks. No recorded instrument was tested.*

[How long did the damper take?](03h-duration.md) · [Which of the 26 readings could you spare?](03j-fixed.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
