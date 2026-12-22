# Read the tail first

[Try both listeners](../listen.html#rewind) · [Hear notes 2 and 4](../audio/02-calibration.wav) · [Check the bounds](../adaptive_bridge.py)

You have a stored piano note and fourteen noisy measurements of its bridge. You can ask for two more. How hard did the damper press?

**Waiting for the first answer buys precision.** Choose both frames in advance and any choice can fail at 1.03 counts RMS. Let the first answer choose the other frame and two readings work through **1.17 counts RMS**. We can even do this with both readings before the playback fade.

## Start nine milliseconds from the end

Read frame **59787**. At 24 kHz that's 2491.125 ms after the strike. Now go backwards.

| First reply | Read next | How far back? | Example from the recording |
|---|---:|---:|---|
| Below 1900 | 48359 | 476.2 ms | Note 2 gives 1848, then 718 |
| 1900 or more | 31533 | 1177.3 ms | Note 4 gives 1944, then 4278 |

All three frames are after the last possible damper movement. The second reading always comes earlier in the music. This rule needs access to the stored waveform.

Keep the [same fourteen counts](02g-calibration.md#three-lines-of-evidence) with their allowance of 25 counts RMS. Take any of the [forty synthetic performances](02h-variation.md#an-album-we-can-check) as the true motion. Two performances per slot give us a late press L or an early press E. The new replies may be **any real values** within their shared RMS allowance, including any rounding error. Use signed bridge velocities, counting frames from zero before playback edits.

| True motion | Strength forced by both reports | Midpoint forced by both reports |
|---|---|---|
| L | $4\le\gamma<4.135$ per second | After the one-second beat |
| E | $5.035<\gamma<5.29$ per second | Before the beat |

Every compatible performance must satisfy the corresponding row. The [model](02g-calibration.md#what-goes-from-track-to-track) allows either piano, both loss profiles, a half-spread change of up to 0.004 in either direction and three independent hammer velocities from 10000 to 18000. The middle string gets a step or a 20 ms rise. Its midpoint may lie anywhere from 900 to 1100 ms and the extra damping strength anywhere from 4 to 12 per second.

The distinction between the forty possible sources of replies and the much larger family of explanations matters. Among those forty, the first reading alone tells us which group played. An outside performance can give that reading too. We use the second reading to rule out every explanation outside the required band.

## Why keep two plans?

Try fixing the second frame at **48359** for everyone. Play note 4. Then try fixing it at **31533** and play note 2. In each case there is a rival on the wrong side of the strength limit. Here are two possible integer reports, with at most one count RMS of error.

| True note | Fixed frames in request order | Shared replies | Strength, true / rival | Rival press |
|---|---|---|---|---|
| 4 | 59787, 48359 | 1943, 707 | 5.18 / 5.035 | 940 ms |
| 2 | 59787, 31533 | 1849, 4322 | 4 / 4.135 | 1035 ms |

The first reply in each row would have sent us to the **other** frame. Try locking in either plan in the [listening room](../listen.html#rewind). The page puts the shared replies halfway between predictions, so it can use even less error than the integers above.

Both rivals use sudden presses on A with unequal losses. For the first, change the half-spread by −0.0005 and strike at (10173.17055, 10106.70915, 10152.48). For the second, change it by −0.001125 and strike at (10000, 10093.2888, 10120.5648). Both pass the original fourteen-count test.

## Could a different fixed pair work?

We checked every pair, including repeats and both orders. Even if the listener aims only for strength, the following error allowances already let in a rival.

| Frames available to the fixed listener | True notes needed to exhibit failure | Counts RMS |
|---|---|---:|
| 0–59807, through the last frame before the final fade | Notes 2 and 4 | 1.00 |
| 0–59999, the entire underlying motion | Notes 2 and 4 | 1.05 |
| 0–59999 | Notes 2 and 4 plus L in slot 20 | 1.03 |

The true note and rival may depend on the pair. The last row gives the fixed listener the widest choice and asks it to handle the same album as the adaptive listener. Allowing the listener one decision therefore buys at least **0.14 counts RMS**. At one count on the unfaded part, the two notes in the recording already demonstrate the advantage.

The [previous study](02k-late-pair.md) showed that two fixed readings can settle strength with sufficiently accurate replies. The advantage here is how far the replies can move. This comparison concerns strength. The [tighter timing windows](02k-late-pair.md) are a separate question.

## Where does the new rule fail?

At **1.27 counts RMS** even the new rule can fail. Take L in slot 19. Compare a step at 1026 ms on A with unequal losses, strength 4.135, half-spread change −0.0025 and strike (10000, 10078.6, 10000).

| Frame | L in slot 19 | Rival | Common reply |
|---:|---:|---:|---:|
| 59787 | 1847.663 | 1850.468 | 1849.065 |
| 48359 | 718.978 | 721.194 | 720.086 |

Both performances can give that first answer. It sends the listener to 48359 in both cases. Both can also give the second, with less than 1.265 counts RMS over the pair. This example sets a limit on this particular rule. The best adaptive choice remains open.

<details>
<summary>Check the two decisions and all 3.6 billion ordered pairs</summary>

Run `python3 calibration.py` and `python3 sparse_reads.py` for the inherited exclusions, then `python3 adaptive_bridge.py`. See [the reader](../adaptive_bridge.py), [the strikes](../bridge_segments.js) and [the tests](../tests/test_adaptive_bridge.py).

~~~python
from adaptive_bridge import two
from calibration import TARGET

def sample(frame):
    return {59787: 1848, 48359: 718}[frame]

print(two(TARGET, sample))  # (4, Fraction(827, 200))
~~~

### Check one branch at a time

Write $x$ for the first reply and $y$ for the requested second reply. For these ordinary counts at 1.17 counts RMS the following tests suffice. The thresholds round inwards.

* Below 1900, check $0.782764x+0.622158y<1895.296$ for the weak band.
* At or above 1900, check $-0.794366x+0.582503y<949.726$ for the firm band.

The two WAV examples score about 1893.26 and 947.70 respectively. A failed test gives no decision. Choosing a branch alone never certifies strength.

For the full calculation, first use PROFILE and CEILING on the ordinary readings. These leave only A with unequal losses and strength below 5.29. Then use [the two-report bound and continuous interpolation checks](02k-late-pair.md#excluding-a-region). The weights in `PLANS` apply to the ordinary counts followed by the two new velocities in **chronological** order. Both rows cover the full midpoint, hammer and tuning ranges and both press laws.

| Earlier frame | Excluded strengths | Cut | Verified lower bound exceeds |
|---:|---|---:|---:|
| 48359 | 4.135–5.29 | 1941.953 | 1941.9537 |
| 31533 | 4–5.035 | 20.541 | 20.5417 |

The L and E predictions at 59787 range from 1847.56 to 1849.49 and 1943.07 to 1944.73 respectively, rounded outwards. One error can use up to $1.17\sqrt{2}<1.66$ counts. No allowed answer changes which frame we request within either group.

To allow any such pair of replies, use the computed true velocities as the centre and test with radius $2(1.17)+0.001$ counts RMS. One radius covers the reply and one covers a proposed fit. The last 0.001 pays for arithmetic. Both checks pass on each of the twenty corresponding notes. By linearity in the strike and convexity of the ordinary error ball they also hold between slots within each family. The [LATER and EARLIER bounds](02g-calibration.md#carry-one-inequality) then settle the midpoint's side of the beat.

### Check every fixed choice

Use the same pair of frames for the true motion and its rival. If the two ideal pairs differ by at most $2r$ RMS, their midpoint is a common reply at $r$ RMS. For every fixed plan it suffices to find **one** such case outside the required strength band.

The data specify 43 line segments and four individual strikes. Each segment joins two rival strikes on one instrument with identical tuning, step time and strength. Negative slots use L as the truth and strength 4.135 for the rival. Positive slots use E and 5.035. Both are excluded endpoints. Check each endpoint against the ordinary report. Every strike between them still fits, and its velocity at any frame interpolates linearly.

For a quick first pass use only the segments for notes 2 and 4. On each segment take 513 equally spaced strikes, including the endpoints. For each frame $i$, find the interval of indices giving a difference from the true velocity at most 1.998 counts in absolute value. Two frames with overlapping intervals admit the very same strike. Their halfway reply costs less than one count RMS.

The interval test takes two comparisons. If the first interval is $[l,h]$, keep second frames whose nonempty interval **starts by** $h$ and **ends at or after** $l$. Store each condition as a bit mask. Intersect the masks, then remove those pairs from consideration. Work in blocks of 6000 second frames.

Only **2630 ordered pairs** need a closer look. For each remaining pair the differences along a strike segment form a straight line segment in the plane. Drop a perpendicular from the origin, using the nearer endpoint if the foot falls outside. For a point use that point itself. Compare the minimum squared length with $8r^2$, allowing for arithmetic. Check both full-note claims separately whenever either frame reaches the final fade.

The [fixed-point traces](02i-sparse.md#arithmetic-for-the-counterexamples) have less than a millionth of a count of error per prediction. Round each difference down to millionths. Even after interpolation the resulting coordinate error is below three millionths. The distance check reduces $r$ by 0.0001 count. All interval and distance comparisons use integers.

We searched numerically for frames and linear tests on sampled performances, then checked the tests over the continuous model. We selected strike segments for the pairs they covered together. The verification needs neither search. The browser reconstructs a rival independently in floating point.

</details>

## Can we make the choice earlier?

The [three-strings listener](03n-eight.md) measures the duration of a press by reading two frames and then choosing six. Its noise limit applies to each reading separately. Here two readings share a budget and the first comes almost at the end of the sound. Can we still beat every fixed plan if the second reading must come **later** than the first?

[No going back](02m-forward.md) settles this question for the forty performances. A fixed pair works whenever any forward decision can. It tolerates 1.019 counts RMS and can fail at 1.020.

*Research note developed with OpenAI Codex, including the numerical search, proofs, tests and listening controls. All motions and replies are synthetic. The clip is reused from Study 2g.*

[Three frames in the tail](02k-late-pair.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
