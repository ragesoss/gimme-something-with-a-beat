# Nine readings, one choice

[Compare the listeners](../listen.html#choose) · [Try seven pairs](../listen.html#nine) · [Run the checks](../nine_press.py)

**Nine extra readings suffice** to put the duration of a damper press within 8 ms, even with seven counts of error on each reading. [Choosing every frame in advance takes 26.](03k-minimum.md) We save 17 by choosing once, after two replies.

We can use the same first two readings as the [ten-reading listener](03l-choosing.md). We break the possible answers into 23 ranges instead of 15. Each range gives a list of seven more frames. Some neighbouring lists differ by just one frame.

## What changes with half a count?

Try pair 94 in the [listening room](../listen.html#choose). This was the pair that defeated the last fixed choices of 25. A sudden press and a rise lasting 16.001 ms both allow **2333.3** at frame 22631 and either of the replies below at frame 23831.

| Second reply | Second minus 1.1 times first | Nine-reading plan | Which extra swing? |
|---:|---:|---:|---:|
| 2090.5 | −476.13 | 21 | Frame 23667 |
| 2091 | −475.63 | 22 | Frame 23776 |

Either way, take frames 23722, 23708, 23762, 226, 13235 and 24035 as well. The older listener took **both** extra swings here. The new rule drops one and changes the weights on the readings it keeps. On this pair the gap at frame 23762 is 23.809 counts. Both plans catch it.

## How to listen

Use the [same synthetic note and original 49 counts](03h-duration.md#what-the-listener-knows), with 25 counts RMS allowed on those counts. We know the clock, tuning, free decay rates and final damping strength. A and B both sound at 440 and 880 Hz. Their eight starting sine and cosine coefficients are unknown. B rings freely. The extra damping rate on A rises linearly over 0 to 20 ms with midpoint anywhere from 800 to 1050 ms. Every new reply may differ from the true sample by up to seven counts, including rounding. Errors can act together.

1. On the stored note at 24 kHz, count frames from zero. Read $E$ at **22631** and $L$ at **23831**, exactly 22 cycles of the fundamental apart.
2. Form $Q=L-1.1E$. Use the last plan whose threshold you reach, starting at plan 1. Ask for the seven frames of that plan. Some are earlier in the note.
3. Keep the original two replies and the seven new ones. Use the [scores for this plan](../nine_scores.js) with the [same two tests](03l-choosing.md#how-to-answer). The three possible answers are 8, 9.5 and 12 ms.

<details>
<summary>All 23 choices</summary>

| Plan | Threshold | Seven frames in scoring order |
|---:|---:|---|
| 1 | No lower limit | 294, 14122, 22904, 22958, 23013, 23067, 23449 |
| 2 | −874 | 349, 13740, 22958, 23013, 23067, 23122, 23449 |
| 3 | −854 | 622, 13522, 23013, 23067, 23122, 23176, 23449 |
| 4 | −830 | 349, 13740, 23067, 23122, 23176, 23231, 23667 |
| 5 | −808 | 294, 13249, 23122, 23176, 23231, 23285, 23667 |
| 6 | −782 | 294, 13249, 23176, 23231, 23285, 23340, 23776 |
| 7 | −743 | 404, 13522, 23231, 23286, 23340, 23395, 23886 |
| 8 | −724 | 786, 14122, 23286, 23340, 23395, 23449, 23886 |
| 9 | −698 | 23340, 23395, 23380, 23435, 281, 15035, 23981 |
| 10 | −684 | 23395, 23449, 23380, 23435, 281, 15035, 23981 |
| 11 | −673 | 23395, 23449, 23435, 23490, 281, 15035, 23981 |
| 12 | −657 | 23449, 23504, 23435, 23490, 281, 15035, 23981 |
| 13 | −641 | 23449, 23504, 23490, 23544, 281, 15035, 23981 |
| 14 | −626 | 23504, 23559, 23490, 23544, 281, 15035, 23981 |
| 15 | −609 | 23504, 23558, 23544, 23599, 226, 13235, 24035 |
| 16 | −592 | 23558, 23613, 23544, 23599, 608, 13126, 23817 |
| 17 | −575 | 23558, 23613, 23599, 23653, 608, 12635, 23926 |
| 18 | −557 | 23613, 23668, 23599, 23653, 608, 12635, 23926 |
| 19 | −537 | 23613, 23667, 23653, 23708, 294, 13249, 24035 |
| 20 | −518 | 23667, 23722, 23653, 23708, 294, 13249, 24035 |
| 21 | −497 | 23667, 23722, 23708, 23762, 226, 13235, 24035 |
| 22 | −476 | 23722, 23776, 23708, 23762, 226, 13235, 24035 |
| 23 | −453 | 23722, 23776, 23762, 23817, 226, 13235, 24035 |

</details>

The early plans use three readings to help constrain the vibration and four near the change. Further along, two of the four near the change move to the opposite swing. All 23 plans together use 49 distinct follow-up frames. Each performance uses just seven of those.

On the [three listening examples](03h-duration.md#listen-for-the-middle-note) the first replies are 2339 and 1880, giving $Q=-692.9$ and plan 9. The middle note gives 2199, 2324, −1301, −1362, −846, −2746 and −1087 on the seven frames. Its two scores, after subtracting the ceilings and dividing by the sum of absolute weights in each row, peak at 6.506 and 8.314 counts. Only the second clears seven. The answer is **9.5 ms** for the 10 ms press. The other notes give 8 ms for the step and 12 ms for the 20 ms rise.

## Could we drop another reading?

[Try this smaller problem.](../listen.html#nine) Keep plan 6's range, $-782\le Q<-743$. Choose **one fixed set** of follow-up frames to use throughout that range. Allow any of the 60 distinct follow-up frames from the nine- and ten-reading rules together. How many do we need?

**Exactly seven under those restrictions.** Plan 6 works. To see why six cannot, consider [seven new pairs](../nine_rivals.js). In each pair the two performances fit the old counts and can share both initial replies. All seven pairs reach plan 6. The exact replies can differ from pair to pair.

A step and a 16.001 ms rise must be told apart, since a single duration estimate has to miss by at least 8.0005 ms on one of them. Mark a frame if the two predictions differ by more than 14 counts. At an unmarked frame their average is an allowed reply for both. Here are **all** the marked frames among the 60, with plan 6's choices in bold.

| Pair | Shared contrast, rounded | Frames that separate this pair |
|---:|---:|---|
| 1 | −759.066 | 226, 281, **294**, 295, 349, 404, 513, 608, 622, 785, 786 |
| 2 | −760.866 | 12635, 13126, 13235, **13249**, 13522, 13631, 13740, 14013, 14122, 14831 |
| 3 | −779.916 | **23176** |
| 4 | −770.253 | **23231** |
| 5 | −755.339 | **23285**, 23286 |
| 6 | −743.681 | **23340** |
| 7 | −781.012 | 23448, 23449, 23558, 23667, **23776** |

No frame appears in two rows. Each choice settles at most one pair. This argument works even if we completely redesign the scoring rule.

### One frame outside the list

Allow **23310**, just 25 samples after 23285. It separates six pairs on its own. Add **23285** for pair 5 and all seven pairs are settled. No single frame on the whole note settles all seven.

So have we found a listener that only needs four readings? Try an eighth pair. Put both midpoints at 967 ms and use the same starting coefficients in both performances, in the order A fundamental, B fundamental, A second harmonic, B second harmonic, cosine then sine.

```text
8000, 0, 2680, −820, 1600, −5750, 2060, 400
```

| Frame | Sudden press | 16.001 ms rise | Shared reply |
|---:|---:|---:|---:|
| 22631 | 2344.442 | 2344.442 | 2339 |
| 23831 | 1788.517 | 1788.517 | 1794 |
| 23285 | 1993.895 | 1980.631 | 1987 |
| 23310 | −915.387 | −920.447 | −918 |

Every error is below seven counts. The contrast is −778.9, so we are still on plan 6. Its frame 23231 separates this pair by **30.016 counts**. The two-frame shortcut misses it.

The restriction to 60 frames matters. So does fixing one plan over the whole contrast range. A listener who uses the exact replies more finely could choose different frames for these same pairs.

## How to check the bounds

During the search we changed thresholds and frames, then looked for sums separating short and long presses on a timing grid. The [continuous check](03l-choosing.md#why-noisy-choices-are-safe) starts again from the saved integers. It checks every relevant range of midpoint, duration and starting vibrations. On the short side it keeps track of which noisy pilot replies could have chosen each plan. On the long side it bounds all rows at once. It allows either plan at each threshold.

| Test | Rows across plans | Must pass | Short rectangles | Must fail | Long rectangles |
|---|---:|---|---:|---|---:|
| First | 121 | Through 1.5 ms | 1864 | From 16 ms | 7217 |
| Second | 105 | Through 4 ms | 2446 | From 17.5 ms | 4273 |

Those bounds use floating point without directed rounding. The finite pairs use [integer waveform bounds](03k-minimum.md#how-close-are-the-numbers) with a billionth of a count allowed per prediction. The [tests](../tests/test_nine_press.py) also try every reachable plan for shared replies on the earlier 94 pairs. Seven pairs split on the first two readings, 64 allow just one shared plan and 23 allow two.

Run `python3 nine_press.py` from the project directory. To ask for individual counts on the middle listening example, run

```python
from nine_press import nine
from press_duration import report

print(nine(lambda i: report(10, (i,))[0]))  # 9.5 ms
```

[Six more after two](03n-eight.md) shows how to split the difficult interval and what happens when ten pairs all share the same opening replies.

*Research note developed with OpenAI Codex, including the plans, examples, numerical checks and interactive exercise. The sounds are synthetic.*

[Two readings to choose eight more](03l-choosing.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
