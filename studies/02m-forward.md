# No going back

[Move the second reading](../listen.html#forward) · [Check the pair](../forward_bridge.py) · [Check every other choice](../forward_rivals.py)

The [last listener](02l-look-back.md) starts near the end of a piano note, then uses the answer to decide how far back to look. What if the note is still being played?

**Read frames 32159 and 59977.** With two readings in time order, choosing the second after hearing the first buys **no extra tolerance for error**. Whenever any such rule guarantees the damping range, this fixed pair does too.

| How we can ask | Works through | Can fail at |
|---|---:|---:|
| Best fixed pair | 1.019 | 1.020 |
| Best rule going forward | 1.019 | 1.020 |
| Read the tail and go back, using the previous rule | 1.170 | 1.270 |

All entries are counts RMS over the two replies. The first two rows have the **same** limit, even inside the gap of one thousandth. We haven't located that limit exactly. At 1.019 only one of the 1,799,970,000 increasing pairs works for everyone.

## A choice that matters for one frame

Try the [listening room](../listen.html#forward). Take the late, light press in slot 17. At 1339.958 ms you get **−3714.655871**. Keep that first answer. Here are three ways to finish, each with a rival that presses harder.

| Second frame | Actual velocity | Rival velocity | Proposed second reply | Both errors below, RMS |
|---:|---:|---:|---:|---:|
| 59976 | −1571.181486 | −1573.074156 | −1572.070965 | 0.858 |
| **59977** | **−1732.780967** | **−1735.147912** | **−1733.964440** | **1.020** |
| 59978 | −1871.500764 | −1873.140178 | −1872.294579 | 0.810 |

At **1.019** the outer rows let the rival through. In the middle row the proposed answer costs about 1.019792 counts RMS. The interesting part is that **no other answer within budget can let any rival through** at that frame. One frame either way, about 42 microseconds, loses the guarantee.

At **1.020** the middle row works for the rival too. The true press is a step at 1100 ms with strength 4 per second, unchanged tuning and strike (10000, 10000, 10077). The three rivals use steps on A with unequal losses and strength **4.135**, just outside the required range. All four pass the ordinary test.

| Frame | Rival step, ms | Half-spread change | Initial string velocities |
|---:|---:|---:|---|
| 59976 | 1035 | 0 | 10000, 10090.2567, 10133.5594 |
| 59977 | 1030.653657 | −0.0012261032 | 10000, 10094.906627, 10115.967843 |
| 59978 | 1032 | −0.002 | 10000, 10093.2499, 10107.0514 |

The browser can find other examples. All positions count from zero at 24 kHz. Use the **raw bridge velocity**. Frame 59977 is at 2499.042 ms, just 23 frames from the end, inside the final 192 frames that we fade for playback. Reading the corresponding WAV sample would change the experiment.

## What must the listener guarantee?

Keep the [fourteen ordinary readings](02g-calibration.md#three-lines-of-evidence) at 25 counts RMS. They are identical for all [forty synthetic performances](02h-variation.md#an-album-we-can-check). We can even tell the listener that report in advance. In a live pass the fixed schedule can simply collect it as the note goes by. Its last frame is 58200.

Choose any first frame $i$, then any strictly later frame $j$ based on the first reply. Each new reply is a real number. Errors may conspire, including rounding, provided their squares sum to at most $2r^2$. The answer must hold for every allowed pair of replies from every one of the forty.

| Source of replies | Strength required of every fit, per second | Midpoint then lies |
|---|---|---|
| L, late press | $4\le\gamma<4.135$ | After the one-second beat |
| E, early press | $5.035<\gamma<5.29$ | Before the beat |

A fit must explain both reports on one motion. Allow the [full family](02g-calibration.md#what-goes-from-track-to-track) of explanations. Either piano, either loss profile, any half-spread change within ±0.004 and three independent hammer velocities from 10000 to 18000 are possible. The middle string gets a step or a 20 ms rise, with midpoint anywhere from 900 to 1100 ms and strength anywhere from 4 to 12 per second. The forty tell us where the replies come from. Restricting the fits to those same forty would make the problem much easier.

## Why a decision cannot rescue the pair

A bad example for each *fixed* pair wouldn't suffice. Suppose we showed you one first reply that made 59976 a bad choice, then a different first reply that made 59978 a bad choice. You could choose 59978 on hearing the first and 59976 on hearing the second. To defeat a decision we have to **hold the first answer still**.

Three checks do it. Write $e$ for the first reply minus the true velocity.

1. **Every start except 32159.** For each of the other 59,998 possible starts there is one true performance and one first reply that leaves a rival for **every** later frame at 1.019. The rival and the second reply may depend on the frame chosen.
2. **Start at 32159 and finish at 59977.** The pair works through 1.019. If it can fail anywhere through 1.020, the source must be L and the first error must lie between **+0.70 and +0.96** counts.
3. **Start at 32159 and change the finish.** For every L slot, every first error in that interval and every later frame except 59977, a rival can already get through at 1.019.

Now suppose the fixed pair fails somewhere in the narrow gap. Give the forward listener the same first reply from that very failure. If it asks for 59977, the original failure stands. If it asks for anything else, check 3 supplies another failure with the **same first reply**. The table gives a failure at 1.020 and increasing the budget keeps every counterexample available. Below 1.019 we can just use the fixed pair.

That's why the equality holds without knowing the precise cutoff. In this experiment the freedom to go back is worth at least **0.15 counts RMS**.

<details>
<summary>Check the continuous bounds and every possible decision</summary>

Run `python3 calibration.py` and `python3 sparse_reads.py` for the inherited exclusions, then `python3 forward_bridge.py` and `python3 forward_rivals.py`. See [the tests](../tests/test_forward_bridge.py). The first new program should give 28 regions and 120 comparisons needing the first-error interval. The second should give 59998 other starts and frames 32159 and 59977.

```python
from calibration import TARGET
from forward_bridge import read

# Notes 2 and 4 from Study 2g, rounded before the fade.
for pair in [(-3716, -1733), (-3681, -1819)]:
    print(tuple(map(float, read(TARGET, pair))))
```

The reader returns necessary strength bounds or `None` if these tests are inconclusive. Existence of a fit for arbitrary reports is a separate question.

### Bound the first error in a failure

Use PROFILE and CEILING on the ordinary readings. They leave A with unequal losses and $\gamma<5.29$. The [score file](../forward_scores.json) covers the remaining rival regions in 25 boxes for L and three for E. Each row stores the family (0 for L), midpoint limits in ms, half-spread changes in millionths, strengths in thousandths, time step in quarter frames, sixteen weights and a cut. Divide weights and cut by a million.

For L cover $[4.135,5.29]$ and for E cover $[4,5.035]$, both times with the entire midpoint and spread ranges. Check containment, disjoint interiors and the sum of volumes. Since these are finite unions of closed boxes there can be no missing boundary points. Include both laws and the entire hammer box at every stage.

Write $a$ for the ordinary report, $p$ for the true new pair and $v$ for a rival's predictions on those frames. The [same score bound as before](02k-late-pair.md#excluding-a-region) implies that a rival passing the ordinary test in a given box must satisfy

$$
w^\top a + 25\sqrt{14}\,\|w\|_2 + z^\top v \ \ge\ \mathrm{cut},
$$

where $w$ and $z$ are the fourteen and two weights respectively. If a reply $b$ fits both pairs at $r$ RMS, then both $b-p$ and $v-b$ have length at most $\sqrt{2}r$. So the last term is at most $z^\top p + 2\sqrt{2}r\|z\|_2$.

Substitute that upper bound and test strict separation by [exact squaring](02i-sparse.md#give-each-report-its-own-error-budget). For the computed $p$ add 0.00001 to $2r$ to allow for propagation. All 560 comparisons pass at $r_0=1.019$. All but 120 pass at $r_1=1.020$. Those 120 all concern L. The [ordinary LATER and EARLIER tests](02g-calibration.md#carry-one-inequality) give the side of the beat once we have the strength band.

Take one of the 120. Put $n=z/\|z\|_2$, $R=\sqrt{2}r_1$, $R_0=\sqrt{2}r_0$ and $u=b-p$. The strict separation at $r_0$ gives $n^\top(v-p)>2R_0$. Since the rival can contribute at most $R$ along $n$, we have $n^\top u>2R_0-R$. Hence

$$
\|u-Rn\|_2^2 < 4R(R-R_0) = 0.00816 < 0.1^2 .
$$

For every one of these rows the first coordinate of $Rn$ lies in $[0.80,0.86]$. Thus $u_1=e$ lies in $[0.70,0.96]$. The first reply could have been any real number. Only this short interval needs alternatives for all the other second frames.

### Check a cut between sample points

Use the [cubic Bernstein bounds](02g-calibration.md) in strength, midpoint and spread, with [two extra tail readings](02k-late-pair.md#excluding-a-region). Minimise each control over the three hammer velocities. Two refinements keep the allowances small.

* The absolute weight sum $S$ is at most 3.74. Bound the score scale by $118000 S/3.74$, since $1.01\cdot31200\cdot3.74<118000$. Multiply the three derivative allowances by $S/3.74$. For a spread interval of width $d$, also scale the spread term by $(d/0.008)^4$. The full-width bound through 2.5 seconds is still 0.001 count before the factor of four for joint interpolation.
* In [weighted_series](../before.py), if there are $N$ time increments, a path uses $k$ of them before the press and $N-k$ afterwards. The initial and final delays, at most 64 ramp pieces and at most eleven tail hops fit easily in 300 more transitions. Use $m=400$ when $N\le96$ and $m=3000$ otherwise, checking $N\le2400$. With the [fixed-point transition error](02f-before.md#how-to-guarantee-82-ms), $118000((1+2\cdot10^{-14})^m-1)(17/3)^3$ is below 0.0002 and 0.0017 counts respectively. The last factor pays for converting all three cubics to controls.

### Find a common second reply

Fix the true source, first frame and first error $e$. In the plane of the two velocities, put the origin at the **first reply** horizontally and the **true second velocity** vertically. The true motion permits second replies along the vertical segment from $-h$ to $h$, where $h=\sqrt{2r^2-e^2}$.

A rival fits some such reply precisely when its point is within $\sqrt{2}r$ of that segment. Two strikes on a common rival with the same tuning, step time and strength give a straight segment of rival points. All intermediate strikes remain in the hammer box and the ordinary error ball by convexity. Check intersections and distances from each segment's endpoints to the other segment. This includes the case of a single strike.

At 32159 require **the same strike segment** to work at both ends of the first-error interval for a given slot and second frame. The two winning strikes on it can differ. Interpolate those strikes and their second replies together. Both error balls are convex, so this proves the claim for every intervening first reply. Repeat for all twenty L slots and all 27,839 other finishes.

### Check the rest of the triangle

The [strike file](../forward_strikes.js) has 75 segments and 69 individual strikes for L, 46 segments and one individual strike for E. Rivals are at 4.135 for L and 5.035 for E. The main rows use whole milliseconds, spread changes in millionths and strikes in ten-thousandths. Check every true source and every endpoint against the original report, including 0.001 count RMS for arithmetic.

For most starts use L in slot 20 or E in slot 11. `lateL` and `lateE` select exceptions to the changeover at frame 40200. Use zero first error except for a group of L starts near 32159 and the `lateE` starts, where the reply shifts by 0.8 and 0.7 counts respectively towards zero. The `other` rows give specific starts, L slots and signed first errors in millionths, including the failure at 32159. Four `last` rows give strikes for frame 59977 with fractional step times. These rows give first frame, slot, time in millionths of a millisecond, spread change in units of $10^{-10}$ and strike in millionths. Use the mean second velocity for each and reduce its tested allowance by 0.00001.

For speed, try the [513 strikes per segment and interval masks](02l-look-back.md) on the large groups. If one strike has horizontal error at most $x$ and absolute vertical coordinate at most $y$, check $h+\sqrt{2r^2-x^2}\ge y$. Use $(x,y)=(1.17,1.89)$ for L and shifted E, and $(1.32,1.82)$ for unshifted E. Search only strictly later columns. Check remaining pairs by the segment distance test. Require all first frames 0 through 59998 to be covered, with the sole exception of the winning pair at 1.019.

The [fixed-point traces](02i-sparse.md#arithmetic-for-the-counterexamples) cost less than a millionth of a count per prediction. Round differences down to millionths, allowing one further such rounding when changing the reference slot. The resulting errors are below four millionths per coordinate, including after interpolation. Work at $r=1.018980$ for the integer comparisons and round square roots down. The 20 millionths in reserve covers these errors.

Numerical searches suggested frames, weights, first errors and rival strikes. Verification uses only the published data and Python's standard library. The listening room uses floating point to illustrate the counterexamples.

</details>

## Where is the last useful moment?

The [three-strings experiment](03n-eight.md) uses two replies to choose six readings for a different question about press duration. For the bridge the ability to revisit the note changes how much error two readings can bear. What happens if we have to finish **before the playback fade**? The best pair above is already out of reach, and [every fixed pair left](02l-look-back.md) can fail at one count. Could a forward decision help under that deadline?

*Research note developed with OpenAI Codex, including the search, proof, tests and listening controls. All motions and replies are synthetic.*

[Read the tail first](02l-look-back.md) · [Notebook](../NOTEBOOK.md) · [Index](../README.md)
