# Two readings to choose eight more

[Try pair 79](../listen.html#choose) · [Hear the three presses](../audio/03-duration.wav) · [Run the listener and checks](../choose_press.py)

How many extra readings does it take to measure a damper press to within **8 ms**, if every reply can be wrong by seven counts?

* Choose all the frames in advance and it takes [exactly 26](03k-minimum.md).
* Read two frames, then choose the rest, and **ten in all suffice**.

That saves 16 readings with a single decision. We need a stored note. After the first two replies the listener sometimes goes back almost a second. [The next study](03m-nine.md) shows how to save one more reading.

## Half a count changes the plan

Take [pair 79](../listen.html#choose) from the previous study. One damper comes down suddenly. The other takes 16.001 ms. Either performance could give **2349** at frame 22631. At frame 23831 either could give **2078.5** or **2079**.

| Frame | Sudden press | Gradual press |
|---:|---:|---:|
| 22631 | 2342.703 | 2351.652 |
| 23831 | 2073.123 | 2085.164 |

Subtract 1.1 times the first reply from the second. Use the result to choose eight more frames. Here the choice turns on whether we reached −505.

| Second reply | Contrast | Plan | Largest gap between predictions | Where |
|---:|---:|---:|---:|---:|
| 2078.5 | −505.4 | 14 | 19.793 counts | Frame 24035, at 1001.46 ms |
| 2079 | −504.9 | 15 | 52.858 counts | Frame 226, at 9.42 ms |

**Both plans separate the pair.** A gap over 14 leaves no reply within seven counts of both predictions. Even if we push the eight replies as close together as possible, the listener gives 8 ms for the step and 9.5 ms for the gradual press under either plan.

Why can the start of the note help? The two performances have slightly different starting vibrations. Frame 226 measures that difference long before either damper moves.

## What the listener gets

Keep the [two independent strings](03h-duration.md#what-the-listener-knows) sounding at 440 and 880 Hz. The tuning, free decay rates, final damping strength and clock are given. The eight starting sine and cosine coefficients are unknown. The extra damping rate on A rises linearly over **0 to 20 ms** with midpoint anywhere from **800 to 1050 ms**. B rings freely.

The same 49 original signed counts allow 25 counts RMS. We can use them to design the plans. Each extra reply may be any real number within seven counts of the prediction, including rounding. All ten errors can work together.

The old counts already [confine the midpoint to 954–992 ms](03i-adaptive.md#nine-readings-to-locate-the-middle-one-to-measure-the-rise). Our first two frames are **50 ms apart**, exactly 22 cycles at 440 Hz and 44 at 880 Hz. They catch both harmonics at the same phases. An earlier press gives A more time to fade by the second reading. Comparing the two helps locate the change even though the strength of the starting vibration is uncertain. We tried several weights on the earlier reading to narrow the range of plausible midpoints for short presses. The factor 1.1 worked well for these data.

For an early press, try four successive positive swings near the change. As the note fades, try three positive swings and two negative ones in between. Use the remaining readings to constrain the levels and phases. This was the search strategy. The checks below allow every timing and vibration that fits the old counts.

## Where to read

Count frames from zero at 24 kHz. Take the two replies $E$ at **22631** and $L$ at **23831**. Form $Q=L-1.1E$. Start on plan 1 and move down one row for each threshold reached, **including ties**. Read the eight listed frames and keep the two original replies.

| Plan | Threshold | Eight more frames in scoring order |
|---:|---:|---|
| 1 | No lower limit | 294, 14122, 22904, 22958, 23013, 23067, 23449, 23340 |
| 2 | −874 | 349, 13740, 22958, 23013, 23067, 23122, 23340, 23558 |
| 3 | −854 | 294, 13631, 23013, 23067, 23122, 23176, 23449, 23667 |
| 4 | −830 | 294, 13249, 23067, 23122, 23176, 23231, 23449, 23776 |
| 5 | −808 | 294, 13249, 23122, 23176, 23231, 23285, 23776, 23558 |
| 6 | −782 | 404, 13522, 23176, 23231, 23286, 23340, 23667, 23886 |
| 7 | −754 | 513, 14013, 23231, 23286, 23340, 23395, 23613, 23995 |
| 8 | −724 | 295, 13522, 23286, 23340, 23395, 23449, 23886, 24213 |
| 9 | −698 | 23340, 23395, 23448, 23380, 23435, 785, 14831, 23653 |
| 10 | −681 | 23395, 23449, 23505, 23435, 23490, 281, 15035, 23981 |
| 11 | −648 | 23449, 23504, 23559, 23490, 23544, 281, 15035, 23981 |
| 12 | −617 | 23504, 23558, 23614, 23544, 23599, 608, 13126, 23817 |
| 13 | −583 | 23558, 23613, 23668, 23599, 23653, 608, 12635, 23926 |
| 14 | −546 | 23613, 23667, 23722, 23653, 23708, 294, 13249, 24035 |
| 15 | −505 | 23667, 23722, 23776, 23708, 23762, 226, 13235, 24035 |

All 15 plans together mention 60 different frames, including the two shared ones. A single performance costs ten. This is a different use of ten readings from [choosing the tenth after the first nine](03i-adaptive.md), which needed much cleaner replies to catch very short rises.

## How to answer

Each plan has two lists of [weighted sums](../choose_scores.js). Put the two initial replies first in the vector of ten replies $y$. Each row gives a ceiling $c$, a number $h$ used only in the check, and ten weights $w$. Use the stored integers directly. A list passes when **any** row gives

$$
w\cdot y > c + 7\sum_i |w_i|.
$$

| Test | Has to pass through | Has to fail from |
|---|---:|---:|
| First | 1.5 ms | 16 ms |
| Second | 4 ms | 17.5 ms |

* If the first passes, answer **8 ms**. The duration is below 16 ms.
* If the first fails and the second passes, answer **9.5 ms**. The duration lies between 1.5 and 17.5 ms.
* If both fail, answer **12 ms**. The duration exceeds 4 ms and cannot exceed 20 ms.

Each possible interval has length at most 16 ms. An answer of 8 ms for a sudden press uses the whole allowance.

On all [three listening examples](03h-duration.md#listen-for-the-middle-note) the first replies are 2339 and 1880. The contrast is −692.9, so take plan 9. The middle note gives the eight further replies 2199, 2324, 1733, −1301, −1362, −2336, 4004 and −1165. For each list, take the largest value of $(w\cdot y-c)/\sum_i |w_i|$ and compare with seven counts.

| Actual duration | First list | Second list | Answer |
|---:|---:|---:|---:|
| 0 ms | 16.541 | 18.067 | 8 ms |
| 10 ms | 6.873 | 8.447 | 9.5 ms |
| 20 ms | −4.609 | −3.045 | 12 ms |

## Why noisy choices are safe

The 94 pairs that defeated every fixed choice of 25 make a useful first check. Seven pairs already separate on the first two readings. For the other 87, intersect the two allowed reply intervals at each frame. The opposite corners of that rectangle give the lowest and highest shared contrast. **Eleven pairs can reach two plans** with shared replies. Every reachable plan has a gap over 14 somewhere in its eight further readings.

That explains how the listener escapes the earlier lower bound. For the guarantee we must also handle performances outside the 94 pairs.

### Use the same error twice, consistently

Let $x$ be the ten true values for a plan, so each component of $y-x$ has magnitude at most seven. Write $\|w\|_1=\sum_i |w_i|$. For a long press in either test, check $w\cdot x<c$ for **every** row of that test on every plan. Even the worst errors cannot push a row over the passing threshold.

For a short press we need **one** passing row on whichever plan the noisy replies chose. Treating the first two errors as free to change after the choice would throw away information. For instance, if a reply had to be high to reach plan 15, we should remember that when scoring plan 15.

Write $p=(-1.1,1,0,\ldots,0)$, so $p\cdot y=Q$. Enclose a plan's possible contrasts in the closed interval $I$ between its two cuts, allowing an infinite end for the first and last plans. For each row set $v=w+h p$. Then

$$
w\cdot y = v\cdot y-hQ
\ \ge\ v\cdot x - 7\|v\|_1 - \sup_{q\in I} hq.
$$

Use the upper cut for positive $h$, the lower cut for negative $h$ and zero for $h=0$. The saved signs always give finite bounds. If the right side exceeds $c+7\|w\|_1$, the row passes for **every** allowed report that takes this plan. This is why we can use the first two readings again without asking for two more.

### Check continuous times and durations

Use the [rectangle calculation](03h-duration.md#how-to-check-the-ranges) over the full 800 to 1050 ms range. Bound the gain at opposite corners. At the centre enlarge the old error allowance to include every fit in the rectangle. Least squares bounds a whole weighted sum over the eight unknown coefficients together. Allow also for movement of the new readings away from the centre.

Discard a rectangle if no performance fits. For a short press we may also discard it on a particular plan if the true contrast stays more than $7(1+1.1)=14.7$ counts outside that plan's interval. Otherwise check the required inequalities or split the rectangle and try again. At a cut the check allows either neighbouring plan.

| Test | Rows over all plans | Short rectangles summed over plans | Long rectangles checked jointly |
|---|---:|---:|---:|
| First | 90 | 1406 | 5368 |
| Second | 77 | 1720 | 3591 |

A numerical search tried frames near large swings, varied the earlier readings and looked for weights that separated short and long fits on a grid. The [checker](../choose_press.py) starts afresh from the saved plans and integers. It needs no optimiser. It uses floating point without directed rounding, so the continuous bounds have that numerical limitation.

## Try it

Run `python3 choose_press.py` to check the bounds. To try the rule on just the middle note, give the listener a function that returns one signed count at a time.

```python
from choose_press import ten
from press_duration import report

print(ten(lambda frame: report(10, (frame,))[0]))  # 9.5 ms
```

The [tests](../tests/test_choose_press.py) check the order and number of requests, all shared choices on the 94 pairs and extreme errors on selected performances. This result applies to the specified synthetic unison. The [coupled bridge](02j-precision.md) has different dynamics.

*Research note developed with OpenAI Codex, including the plans, scoring rule, numerical checks and interactive comparison. No recorded instrument was tested.*

[Can 25 readings ever suffice?](03k-minimum.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
