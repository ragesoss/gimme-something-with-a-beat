# Six more after two

[Compare the three rules](../listen.html#choose) · [Try the split](../listen.html#nine) · [Try ten pairs](../listen.html#eight) · [Check the bounds](../eight_press.py)

**Eight extra readings suffice** to estimate the duration of a damper press to within **8 ms**. Read two samples of a stored note, then choose the other six together. We already have 49 noisy samples. Each new reading is one signed waveform value and can be wrong by seven counts.

How much did we gain by waiting for the first two answers?

| How the listener chooses | Extra readings required |
|---|---:|
| Every frame in advance, anywhere on the note | [Exactly 26](03k-minimum.md) |
| Start at 22631 and 23831, then choose together from 61 frames used by three rules | Exactly 8 |
| Same start and one decision, then choose anywhere on the note | Between 6 and 8 inclusive |

The second and third rows allow **any** use of the two replies. The upper bounds use a particular rule and continuous numerical checks. The lower bounds use finite examples checked with integer error bounds. Different starting frames or another decision could change the answer.

## Why six more looked impossible

The [nine-reading rule](03m-nine.md#could-we-drop-another-reading) opens at frames 22631 and 23831. Call the two replies $E$ and $L$. The listener uses $Q=L-1.1E$ to choose seven more frames. Seven pairs of performances showed that, among the 60 frames available there, **one list of six** cannot handle the whole interval $-782\le Q<-743$.

But the seven pairs give **different** values of $Q$. Draw a line at $-766$.

| Part of the old interval | New plan | Six frames | Pairs sent here |
|---|---:|---|---|
| $-782\le Q<-766$ | 6 | 294, 13249, 23176, 23231, 23285, 23776 | 3, 4, 7 |
| $-766\le Q<-743$ | 7 | 404, 13522, 23231, 23286, 23340, 23886 | 1, 2, 5, 6 |

[Switch on the eight-reading rule.](../listen.html#nine) Every pair now has a frame where the predictions differ by more than 14 counts. For pair 7 the only such frame on its list is 23776. For pair 6 it is 23340, which the first list omits.

Both lists stay within the original 60 frames. The continuous check below covers the whole interval. That gives a small exact result of its own. **Two lists of six are necessary and sufficient on this interval** with those frames.

## The rule for the whole note

Keep the [same independent strings and original 49 counts](03h-duration.md#what-the-listener-knows). The 49 allow 25 counts RMS error. Both strings sound at 440 and 880 Hz. The clock, frequencies, free decays and final damping strength are known. The eight sine and cosine coefficients are unknown. B rings freely. The additional damping rate on A rises linearly over 0 to 20 ms, with midpoint anywhere from 800 to 1050 ms. Each new reply can be any real number within seven counts of the prediction, including rounding. Errors may act together.

1. Count from zero at 24 kHz. Read $E$ at frame **22631** and $L$ at **23831**, exactly 22 fundamental cycles apart.
2. Compute $Q=L-1.1E$. Start at plan 1 and advance one plan for each threshold reached, including equality. Read the six listed frames. Some are earlier in the note.
3. Form $y$ from the two original replies and the six new ones in order. Use the [two lists of scores for that plan](../eight_scores.js). A list passes if any row with weights $w$ and ceiling $c$ has $w\cdot y>c+7\sum_i |w_i|$. The middle number in each row is used only for the proof.
4. Answer **8 ms** if the first list passes, **9.5 ms** if only the second passes and **12 ms** otherwise.

<details>
<summary>All 23 choices</summary>

| Plan | Threshold | Six frames in scoring order |
|---:|---:|---|
| 1 | No lower limit | 294, 14122, 22904, 22958, 23013, 23449 |
| 2 | −884 | 349, 13740, 22958, 23013, 23067, 23449 |
| 3 | −863 | 622, 13522, 23013, 23067, 23122, 23449 |
| 4 | −840 | 349, 13740, 23067, 23122, 23176, 23667 |
| 5 | −817 | 294, 13249, 23122, 23176, 23231, 23667 |
| 6 | −792 | 294, 13249, 23176, 23231, 23285, 23776 |
| 7 | −766 | 404, 13522, 23231, 23286, 23340, 23886 |
| 8 | −738 | 786, 14122, 23286, 23340, 23395, 23886 |
| 9 | −710 | 786, 14122, 23340, 23395, 23449, 23886 |
| 10 | −676 | 23395, 23449, 23435, 281, 15035, 23981 |
| 11 | −659 | 23449, 23435, 23490, 226, 13235, 24035 |
| 12 | −652 | 23449, 23504, 23490, 281, 15035, 23981 |
| 13 | −629 | 23504, 23490, 23544, 281, 15035, 23981 |
| 14 | −620 | 23504, 23558, 23544, 226, 13235, 24035 |
| 15 | −598 | 23558, 23544, 23599, 226, 13235, 24035 |
| 16 | −585 | 23558, 23613, 23599, 608, 13126, 23817 |
| 17 | −561 | 23613, 23599, 23653, 608, 12635, 23926 |
| 18 | −549 | 23613, 23668, 23653, 608, 12635, 23926 |
| 19 | −530 | 23667, 23654, 23708, 294, 13249, 24035 |
| 20 | −511 | 23667, 23722, 23708, 294, 13249, 24035 |
| 21 | −491 | 23722, 23708, 23762, 226, 13235, 24035 |
| 22 | −469 | 23722, 23776, 23762, 294, 13249, 24035 |
| 23 | −456 | 23776, 23762, 23817, 226, 13235, 24035 |

</details>

There are 48 distinct follow-up frames across the 23 plans. Only 23654 is new to the [nine](03m-nine.md) and [ten](03l-choosing.md) rules' combined list of 60.

On the [three listening examples](03h-duration.md#listen-for-the-middle-note), the opening replies are 2339 and 1880. All three take plan 9, with $Q=-692.9$. Here are the largest scores on each list after subtracting the ceiling and dividing by the sum of the absolute weights. A score must exceed seven to pass.

| Played | First score | Second score | Eight readings | Nine or ten readings |
|---:|---:|---:|---:|---:|
| Step | 18.334 | 19.916 | 8 ms | 8 ms |
| 10 ms | 7.095 | 8.688 | 8 ms | 9.5 ms |
| 20 ms | −5.123 | −2.368 | 12 ms | 12 ms |

The shorter rule costs us 1.5 ms of accuracy on the middle example. The worst error bound stays the same.

## Ten pairs with identical opening replies

[Try this problem.](../listen.html#eight) Take all 61 follow-up frames used by the three rules. Let the listener choose any five after seeing both opening replies. Could seven readings in all work?

Use [ten pairs](../eight_rivals.js), each a sudden press and a 16.001 ms rise. All twenty performances fit the original counts. **Every one permits the very same replies, 2349 and 1785.** They give $Q=-798.9$. Even a listener who keeps every decimal of both replies must now choose the same frames for all ten pairs.

Mark a frame for a pair if the two predictions differ by more than 14 counts. On any unmarked frame their average is a legal reply for both. Missing a pair lets the two performances agree on every reply. A single estimate then misses by at least **8.0005 ms** on one of them.

Among the 61 frames, pairs 1, 2 and 3 have just one mark each, at **23122, 23176 and 23231** respectively. Those three frames miss all seven other pairs. Try choosing just two more.

* Pairs 4 and 7 share no mark. We must choose one frame for each.
* No frame marked for pair 4 covers all of 8, 9 and 10. The frame for pair 7 must cover at least one of them. That leaves only 226, 281 or 608.
* All three miss both 5 and 6. No frame marked for pair 4 covers both.

That rules out five follow-ups regardless of how we interpret them. Plan 5 takes **six**, adding 294, 13249 and 23667 to the three forced choices. The last of these catches pair 4 by 22.297 counts.

Now move just four samples from 23176 to **23180**, outside the list. This one frame separates all ten pairs. So do 23162, 23163 and 23164. How much of the lower bound survives?

## Allow all 36,000 frames

Keep those same two opening replies. Add [164 more pairs](../eight_more.json) with the same property. Each new row gives the midpoint in ms and eight starting coefficients for the step, followed by the same fields for the rise. The coefficient order is A fundamental, B fundamental, A second harmonic, B second harmonic, cosine then sine.

Pair 11 has **63** marked frames, all from 23050 through 23167. Pair 12 has **57**, all from 23172 through 23287. Their sets are disjoint. Any three-frame solution must pick one from each. That leaves only $63\times57=3591$ cases.

For each choice, discard every pair it separates. Intersect the sets of marked frames of the remaining pairs. A third frame would have to belong to that intersection. **Every intersection is empty**, even using the entire note before playback fades. Therefore we need at least four further readings, or **six in all** with this start and one decision.

Four frames do separate all 174 pairs. Try **23050, 23187, 23162 and 23310**. Here is what happens on pair 175, the last row of the same file.

| Frame | Step at 967.72988432 ms | Rise centred at 966.98970192 ms | Shared reply |
|---:|---:|---:|---:|
| 22631 | 2345.762 | 2352.238 | 2349 |
| 23831 | 1788.238 | 1788.238 | 1785 |
| 23050 | −664.161 | −670.636 | −667 |
| 23187 | 837.608 | 844.084 | 841 |
| 23162 | −1369.006 | −1362.529 | −1366 |
| 23310 | −941.303 | −934.828 | −938 |

All six replies can agree. Plan 5 catches this pair at 23231 by **38.623 counts**. Keep 23187, 23162 and 23310. The only pairs still to settle are 45, 172 and 175. Move the remaining frame earlier by a few samples.

| Remaining frame | Gap on 45 | Gap on 172 | Gap on 175 | Pairs separated in all |
|---:|---:|---:|---:|---:|
| 23050 | 16.975 | 23.596 | 6.475 | 174 |
| 23045 | 32.416 | 37.352 | 13.885 | 174 |
| **23044** | **32.128** | **35.987** | **17.312** | **175** |

One sample earlier, just 41.7 microseconds, makes the difference. We have separated the two performances *within* each pair. The listener, though, has no pair number.

### Change partners

What if the sudden press comes from one row and the rise from another? All of them still allow the same two opening replies. The four frames starting at 23044 leave **93** possible confusions out of $175^2=30{,}625$ comparisons.

Return to the three frames forced in the smaller puzzle, 23122, 23176 and 23231. Try changing the fourth by one sample.

| Follow-up frames | Comparisons still ambiguous |
|---|---:|
| The three alone | 401 |
| Add 23395, in the list of 61 | 31 |
| Add 23394, outside the list | **0** |

This gives an exact answer for the finite problem. The same 350 performances require **six follow-ups** among the 61 and **four** on the whole note. All the lower bounds still apply because every original pair is among the comparisons. For the upper bounds plan 5 handles all fits, and 23394 completes the shorter list for these performances. The listener can check which predictions agree with the replies to within seven counts. Only one duration will remain.

Whether a rule with four or five follow-ups can handle every allowed performance remains open.

## Why eight work for every fit

We searched for thresholds, frames and separating sums on a time grid. The [checker](../choose_press.py) starts again from the saved integers and uses the [continuous rectangle calculation](03l-choosing.md#why-noisy-choices-are-safe). It bounds all eight unknown coefficients together. On a short press it considers every plan the noisy replies could select, keeping those same replies for scoring. On a long press it bounds every row on all plans at once. Both neighbours are checked at a threshold.

| Test | Rows | Must pass | Short rectangles | Must fail | Long rectangles |
|---|---:|---|---:|---|---:|
| First | 113 | Through 1.5 ms | 2962 | From 16 ms | 10006 |
| Second | 112 | Through 4 ms | 2681 | From 17.5 ms | 7019 |

A first pass leaves the duration between 0 and 16 ms. A first failure and second pass leave 1.5 to 17.5 ms. Two failures leave 4 to 20 ms. The three answers are the midpoints of these intervals.

The continuous calculations use floating point without directed rounding. The finite counterexamples use [integer waveform bounds](03k-minimum.md#how-close-are-the-numbers) with an allowance of a billionth of a count per prediction. The [tests](../tests/test_eight_press.py) also check the earlier 94 pairs. Seven split at the opening readings, 50 can share replies on just one plan and 37 can share replies on two plans. Every reachable plan separates its pair.

Run `python3 eight_press.py` to check both bounds. To try the listener on the middle example, run

~~~python
from eight_press import eight
from press_duration import report

print(eight(lambda frame: report(10, (frame,))[0]))  # 8 ms
~~~

The [coupled bridge study](02k-late-pair.md#the-cost-of-one-frame) also shows a decision changing when a sample moves by one frame. Its measurements address damping strength and timing with a different noise allowance. The duration bounds here apply to this synthetic unison.

*Research note developed with OpenAI Codex, including the plans, counterexamples, numerical checks and interactive exercises. No recorded instrument was tested.*

[Nine readings, one choice](03m-nine.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
