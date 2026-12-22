# How steady was the damper?

[Hear the two pairs again](../audio/02-calibration.wav) · [Try a twenty-note album](../listen.html#variation) · [Run the calculation](../variation.py)

Two tracks give us the same opening sound. The strength of the damper changes by **more than 1.08 and less than 1.25 per second** between them. We can prove both bounds from the bridge readings alone, even with unknown hammer strikes and unknown contact times.

What can this tell us about another track? A single unchecked note can always be the exception in the experiment below. We can still answer a question about the **album as a whole**, with a risk we can calculate exactly.

Take twenty disputed notes. Suppose we can go back to a cleaner copy for some of them. We want to say that at least eighteen of the presses fall in the same narrow strength range, and hence on the same side of the beat in this example. **Twelve random checks suffice** for the rule below, with at most a 5% chance of making a false claim. Require an answer when all twenty are copies of our late example with different strikes. Then eleven checks cannot give the same guarantee, even with a clever choice of which note to check next.

## What we can measure on two tracks

Listen to **notes 1 and 3**, the louder note in each pair. Their two early readings are identical. The decay in each note places a different constraint on the final extra loss $\gamma$ applied to the middle string.

Use exactly the [reference counts and press model](02g-calibration.md#three-lines-of-evidence) from the previous study. Each track gets its own choice of piano A or B, spread deviation within $\pm0.004$, either natural loss profile, and three independent hammer velocities in $[10000,18000]$. The extra loss can be anywhere from 4 to 12 per second. Allow a step or a 20 ms linear rise, with midpoint anywhere from 900 to 1100 ms. Keep the gain and strike clock known. Five counts RMS cover all errors including rounding on fourteen signed bridge velocity readings per reference.

| Reference | What the fourteen counts require | Strength used in the sound |
|---|---|---:|
| Note 1 | $4\le\gamma_1<4.045$ | 4 |
| Note 3 | $5.125<\gamma_3<5.25$ | 5.18 |

The [earlier calculation](02g-calibration.md#carry-one-inequality) supplied both lower bounds and the first upper bound. The new upper bound on note 3 closes the other end. Subtract to get $1.08<\gamma_3-\gamma_1<1.25$. No assumption on how far one strength can move from the other enters the calculation.

**How close are those bounds?** Keep the two reports fixed. Here are four more performances on A with unequal natural losses, all sudden presses. Use the two rows of either pair.

| Difference | Note | Midpoint, ms | Strength | Half-spread $d$ | Initial velocities | RMS below |
|---|---|---:|---:|---:|---|---:|
| 1.089 | 1 | 900 | 4.041 | 2.9999 | 18000, 17998, 18000 | 4.95 |
| | 3 | 1100 | 5.130 | 3 | 17992, 18000, 17991 | 4.93 |
| 1.247 | 1 | 900 | 4 | 3 | 18000, 18000, 18000 | 0.31 |
| | 3 | 1092.625 | 5.247 | 2.999875 | 18000, 18000, 18000 | 4.98 |

The smallest possible difference is now bracketed within 0.009 per second and the largest within 0.003. These brackets allow the small retunings in the table. Both outside bounds would still hold on an unchanged instrument.

Could both references have been within the same tolerance of a single setting? Half their difference is the smallest tolerance that works, with the setting halfway between. A tolerance of **0.54** per second is impossible. At **0.5445**, the first pair in the table works with a setting of 4.5855. We can reject the previous study's 0.05 allowance for this pair before we touch the disputed counts.

### More than two tracks

For any list of recorded notes take the **range** of their strengths, $\max_i\gamma_i-\min_i\gamma_i$. Suppose all we carry away from each measurement is a closed interval $[l_i,u_i]$. The smallest and largest ranges possible for independent choices from those intervals are

$$
R_{\min}=\max(0,\max_i l_i-\min_i u_i),
\qquad
R_{\max}=\max_{i\ne j}(u_i-l_j).
$$

Set both to zero for one note. For the minimum, a common intersection permits zero range. Otherwise the segment joining the smallest upper end to the largest lower end meets every interval. Choose one point from each intersection. For the maximum, take the indicated two endpoints on **different** notes. One measurement spanning 4 to 12 and one spanning 7 to 8 permit at most 5 units of variation, even though the union runs from 4 to 12.

The formulas are sharp for the interval summaries. Applied to our outer bounds they give enclosures for the physical problem. Some points inside a summary may have no fitting performance. That is why we checked actual motions near the two extremes above.

## Why the next track can still surprise us

Give the listener the entire history of the piano up to the disputed note, even the true strength of every earlier press. Append either of the two [softer performances](02g-calibration.md#three-lines-of-evidence) to that same history. Both can give exactly the same disputed counts. One has strength 4 and stops at 1100 ms. The other has strength 5.18 and stops at 900 ms. They even use the same tuning.

Without a rule linking this particular next press to the others, its best worst-case midpoint error is still **100 ms**. Taking the largest change heard so far as a ceiling on future changes could produce a confident mistake.

## An album we can check

Now all twenty notes have already been played. Fix the collection before choosing which notes to inspect. It can consist entirely of passages we found difficult. Every note has the same ordinary fourteen-count report, the [disputed line](02g-calibration.md#three-lines-of-evidence) with a 25-count RMS allowance.

For any note we choose, suppose we can recover a **cleaner reading of that very performance** at the same fourteen frames, with five counts RMS of error. This is new information. Replaying or averaging copies of the ordinary report need never provide it. The two errors can be related. We need no independence of players, hammers, notes or errors.

Here is a family of albums to try. For each slot $i=1,\ldots,20$ put $j=i-11$. Choose either row independently, always using A at $d=3$ with unequal losses and a sudden press.

| Choice | Midpoint | Strength | Initial velocities |
|---|---:|---:|---|
| L | 1100 ms | 4 | $10000,\ 10000,\ 10065+2j$ |
| E | 900 ms | 5.18 | $10149+j,\ 10157,\ 10152+2j$ |

Slot 11 gives the two softer notes in the WAV. All forty alternatives fit the same ordinary report with errors below 24.97 counts RMS. For the cleaner copy round each motion's own prediction at each frame. This gives forty different reports. Here are the two at slot 11, in the usual order of twelve late readings then two early ones.

~~~text
2564  -1122  -6361  25  5682  1036  -1426  -608  -1267  -734   43  1132  7811  131
2518  -1132  -6279  22  5635  1051  -1426  -618  -1225  -741  -47  1155  7922  115
~~~

**Give the listener the full continuous family of possible motions**, including gradual presses. The table of forty is for constructing examples. The listener need never be told that the performance came from the table.

| Which cleaner report | Strength required by that report | What the ordinary report then implies |
|---|---|---|
| Any L | $4\le\gamma<4.135$ | Midpoint after 1000 ms |
| Any E | $5.035<\gamma<5.29$ | Midpoint before 1000 ms |

The last column uses the [four timing implications](02g-calibration.md#carry-one-inequality). Each implication applies to the same note that supplied the cleaner report. The side of the beat here concerns the **midpoint**. First touch can be 10 ms earlier.

Two inspected notes of opposite kinds already force a difference greater than **0.9** per second. Twenty L reports put the whole recorded range below **0.135**. Twenty E reports put it below **0.255**. No additional bound on transfer has been assumed.

## When twelve checks suffice

Before opening the cleaner copies, choose a uniformly random subset of twelve different slots. Use this rule once.

1. If all twelve cleaner reports force their strengths into the L range, claim that at least eighteen of the twenty presses lie in that range. Do the same for E.
2. Otherwise withhold the claim. This includes a cleaner copy too uncertain to classify.

For these ordinary readings, success means at least eighteen midpoints on one side of the beat. At least six of the eight unchecked notes must then be on that side. We have no way to name which six.

**Count the mistakes.** Imagine the true twenty strengths written in sealed envelopes. For a false L claim there must be at least three strengths outside L. The sample must miss all three. With exactly three outsiders the chance is

$$
\frac{\binom{17}{12}}{\binom{20}{12}}
=\frac{\binom{8}{3}}{\binom{20}{3}}
=\frac{14}{285}\approx 4.91\%.
$$

More outsiders make a miss less likely. The same holds for E. There is no need to double the bound. On a fixed album only one of the two disjoint bands can contain twelve or more notes. The other can never supply twelve unanimous checks.

**This is the chance of issuing a false claim over all draws.** It includes draws on which we withhold judgement. On an album of seventeen L and three E performances the bound is attained. Every time we say anything about eighteen notes on that album we are wrong. Try [Show a miss](../listen.html#variation) to see precisely that event.

### Could we spend fewer checks?

Require the listener to make the claim on an album consisting entirely of the L examples, with certainty. This prevents a rule that always declines. Give it any strategy, including choosing each next slot from the answers so far and using its own random choices.

Run the strategy on that all-L album with its random choices fixed. Mark the slots it inspected. Now replace three slots chosen uniformly at random by their E alternatives. The ordinary readings are unchanged. If the three replacements miss the marked slots, the listener receives the same answers at every step and makes the same claim. That claim is false.

With at most eleven checks, at least nine slots remain unmarked. The probability of this event over placements is at least

$$
\binom{9}{3}/\binom{20}{3}=7/95\approx7.37\%.
$$

Average over the listener's random choices. At least one **fixed** placement has false-claim probability at least that large. Thus twelve checks are necessary under this requirement and sufficient for the 5% limit. With a deterministic strategy and no mistakes allowed, a listener must check at least eighteen on the all-L album. Otherwise an adversary can put the three E alternatives in unchecked slots.

The guarantee depends on how the sample was chosen. Convenient earlier tracks, or only the recordings for which a better copy happens to survive, need not form a random sample. Trying several draws until one is unanimous changes the calculation too.

<details>
<summary>How to check the bridge bounds and change the sample size</summary>

Run the two scripts from the project directory.

~~~sh
python3 calibration.py
python3 variation.py
~~~

The first verifies the profile, strength and timing cuts used in the previous study. The second prints the fits and sampling results and verifies four new cuts. The [tests](../tests/test_variation.py) check every slot and both original recordings, and count missed placements independently.

### Four more linear scores

Use the [same proof for every press time and hammer strike](02g-calibration.md) as before. First exclude the other three instrument and natural loss combinations with PROFILE, separately for every report. For A with unequal losses, the [integer weight rows](../variation.py) give the following bounds on noiseless scores throughout the specified strength regions. Every check covers the entire 900 to 1100 ms interval.

| Row | Strength region excluded | Apply to | Cut | Checked lower bound, rounded |
|---|---|---|---:|---:|
| CAP | 5.25–12 | Original reference 3 | −10606.2 | −10605.9983 |
| LOW | 4.135–12 | All L reports | 67.6 | 68.0538 |
| HIGH | 4–5.035 | All E reports | 8 | 8.4526 |
| TOP | 5.29–12 | All E reports | 4 | 4.4614 |

For example, the CAP score at the measured counts, even increased by the full five-count RMS error allowance, is below $-10606.50$. Every prediction with strength at least 5.25 scores above $-10606.2$. This rules out that whole interval. The upper bound on each score uses the exact squared norm of its row.

The search used sampled hammer corners to propose directions, then verified the resulting integer rows over the continuum. As before, convert the three cubic interpolants to Bernstein controls and minimise each control over the box of hammer velocities. Subtract the interpolation and arithmetic allowances before comparing with the cuts. CAP uses a time step as small as one frame, giving fewer than 5000 propagation steps on any path. The earlier fixed-point arithmetic allowance still suffices since

$$
118000(17/3)^3\left[(1+2\cdot10^{-14})^{5000}-1\right]<0.01.
$$

These bounds treat the two press shapes separately. The [variable duration study](03h-duration.md) concerns independent strings. An intermediate rise time on the moving bridge would need its own check.

### A general count

For $N$ slots, $n$ checks and $k$ exceptions write $m=N-k-1$. A band with more than $m$ members cannot give a false claim. If its size is $a\le m$, at most $\binom{a}{n}$ samples can give a false claim for it. Take the binomial coefficient to be zero for $a<n$.

The two disjoint bands together have at most $N$ members. To bound the total count ignore bands too large to make false claims. Maximise the sum of the two binomial coefficients by filling one eligible band to $m$ and giving the other up to $\min(m,N-m)$ members. Moving a member from the smaller nonempty band to the larger one, while the latter has room, never decreases the sum. The increment from adding a member to size $a$ is $\binom{a}{n-1}$, which increases or stays constant with $a$.

Divide by $\binom{N}{n}$ for the bound in `false_claim`. On the twenty-note examples in the player, six or more checks ensure that the smaller term vanishes. The album with $k+1$ early presses and all others late attains the bound.

| Exceptions allowed among twenty | Fewest checks for the rule at 5% | Chance of a false claim on the worst example |
|---:|---:|---:|
| 0 | 19 | 5.00% |
| 1 | 16 | 3.16% |
| 2 | 12 | 4.91% |
| 3 | 10 | 4.33% |
| 4 | 9 | 2.98% |

</details>

## What would we ask the recorder for?

The cleaner copy is a real cost. We gave it all fourteen frames at higher accuracy. Could we keep most of the ordinary report and ask for just **one or two** more accurate readings on each inspected note? The two possible explanations at slot 11 make different predictions at almost every frame. The harder question is whether a third performance can split the difference.

In [Two readings for the beat, three for the damper](02i-sparse.md) the answer depends on whether we want to classify the midpoint or the strength. Try two frames anywhere in the note against 67 rival performances.

*Research note developed with OpenAI Codex. The motions, recorder reports and albums are synthetic. The random sampling calculation is a count of possible subsets.*

[One press and another](02g-calibration.md) · [Changes in tuning](04-drift.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
