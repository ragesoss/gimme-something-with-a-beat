# Which two samples would you keep?

A pianist stops one of two strings sounding the same note. The other keeps ringing. You know when the extra damping took effect. Did it start suddenly or build up over 20 milliseconds?

[Listen to the second unison](../audio/03-contact.wav) · [Move one reading by a frame](../listen.html#phase) · [Run the calculation](../phase.py)

With the string phases and levels known, [one reading](03c-contact.md#where-would-you-take-one-more-reading) near the centre of the press was enough. Now you have to infer those phases and levels from 49 readings of the mixture. **Even one perfectly accurate extra reading can fail, wherever you take it. Two noisy readings can settle the question.**

Try subtracting the reading at 965.708 ms from the one at 974.792 ms. That is almost exactly four cycles of the 440 Hz tone and eight of its second harmonic. An error in the estimated phase affects the two readings much the same way. A gradual press affects them quite differently.

![Under each hypothesis the two readings occupy a narrow tilted oval. Their differences separate even with ten counts of error per reading.](../figures/phase.svg)

## What the listener gets

Use clip 2 of [the damper study](03c-contact.md#what-the-listener-knows), at 24 kHz. The two strings A and B each have a 440 and an 880 Hz component. Keep the pitches, free decay rates and **identity of the damped string A** fixed. Both hypotheses have the same effective change time, 975 ms, and final multiplier $q=2/3$ per 1/48 second.

* **Step.** The extra damping rate switches on at 975 ms.
* **Rise.** It increases linearly from zero at 965 ms to the same rate at 985 ms.

They differ in attenuation only inside those 20 ms. We want to tell these two laws apart. The task of estimating an unknown contact time is harder.

The original 49 signed counts start at frame 1200, then every 500 frames. Their total squared error can be at most $49\cdot25^2$. They include frame 23200. The 20 ms window gives us **480 other frames** to choose from, including the two endpoints. Each new reading has its own absolute error bound $\epsilon$ in counts. The predictions are real numbers before rounding. Any rounding must fit in that allowance. No independence or distribution of errors is assumed.

A guarantee has to cover every performance fitting the original observations. The step and rise explanations can use different phases and levels. Within each explanation the **same** phases and levels have to fit all readings.

## A decision you can make by hand

For now give the listener no phase or level information beyond the 49 observations. Take frame 23395, the best reading for the known waveform, and subtract frame 23177. Here are the ranges before adding any error on the new readings.

| Quantity in counts | Step | Rise |
|---|---:|---:|
| Frame 23395 | 2286.04 to 2406.11 | 2238.82 to 2360.88 |
| Frame 23177 | 2372.60 to 2492.49 | 2372.35 to 2492.25 |
| Later minus earlier | −88.60 to −84.35 | −135.20 to −129.70 |

Either reading alone can fall in the overlap. Subtracting the ranges in the first two rows would lose which values go together. Instead **subtract the waveforms first**, then find the range of that difference.

Allow 10 counts of error on each new reading. The difference can move by 20. A step stays above −109 and a rise stays below it. The actual WAV gives $2346-2433=-87$, a step. We used those two counts only to try the decision.

Among all subtractions keeping 23395 as the later reading, 23177 gives the greatest separation. Move the earlier reading one frame earlier still and this simple guarantee fails. The alignment of the two vibrations matters.

## How to choose readings with unknown phases

In each hypothesis write the old predictions as $Xc$. There are eight columns, cosine and sine for each component with the appropriate decay. Varying both coefficients freely allows every initial phase and level. The old design has full column rank. Write $\hat c$ for the least-squares fit, $y$ for the 49 counts and

$$
\rho^2=175^2-\|X\hat c-y\|_2^2.
$$

The residual is perpendicular to the columns. Thus all admissible coefficients satisfy $\|X(c-\hat c)\|_2\le\rho$. Let $Z$ predict any list of new frames. Pick weights $w$ and set $v=Z^\top w$. The exact range for the weighted sum is

$$
v^\top\hat c\ \pm\ \rho\sqrt{v^\top(X^\top X)^{-1}v}.
$$

To see this, write $X=QR$ with orthonormal columns in $Q$. The change in the sum is the dot product of $R^{-\top}v$ with a vector $R(c-\hat c)$ of length at most $\rho$. Point that vector in either direction along the first to attain the extremes. Run `python3 phase.py` from the project root. [The code](../phase.py) uses the same QR calculation as [the fading unison](03b-overlap.md).

Normalise the weights so $\sum_i |w_i|=1$. Then the new errors can shift the score by at most $\epsilon$. Call the lower end for a step minus the upper end for a rise the **gap**. A gap greater than $2\epsilon$ guarantees a decision. Reversing every sign reverses the ordering we test.

### Can a nonlinear rule do better?

For this question with free levels and phases, a weighted sum suffices. Let $S$ and $R$ now denote the two sets of predicted vectors on all candidate frames. Both are compact convex sets, being linear images of solid ellipsoids. Define

$$
D=\min_{s\in S,\ r\in R}\max_i |s_i-r_i|.
$$

If $D\le2\epsilon$, the midpoint of a closest pair is a possible observation of either performance. The entire list of readings can agree, even when the listener chooses each frame after seeing the earlier answers.

If $D>0$, the convex set of differences $S-R$ misses the open cube of radius $D$ about zero. [Separate them by a hyperplane](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf#page=60). Normalise its normal $w$ to have absolute weights summing to one. The supremum of the score on the cube is $D$, so every possible difference scores at least $D$. No normalised score beats $D$ on the closest pair. Thus **the largest gap equals $D$** when the predictions are disjoint.

This also limits how many readings we need in principle. The mixed signal differences use at most 12 columns, four for A under each law and four for B, whose law is unchanged. Any optimal score with more than 12 nonzero weights uses linearly dependent rows on these columns. Perturb the weights along a dependence, preserving every score difference. If the absolute weights could sum to less than one, normalising again would improve a positive optimum. So the sum stays constant until a weight hits zero. Repeat to obtain an optimal score with at most 12 readings, regardless of how densely the press was sampled on a finite grid.

### Five readings against all 480

Here is a short way to check near-optimality. The lower bound needs one good score. The upper bound needs two performances that are hard to distinguish.

| Frame | 23176 | 23177 | 23381 | 23395 | 23613 |
|---|---:|---:|---:|---:|---:|
| Weight before dividing by 999999 | −55368 | −349537 | −65 | 501414 | −93615 |

* **Lower bound.** These five weights give a gap above 22.3026998 counts. The simple two-reading difference, divided by two, gives 20.553699.
* **Upper bound.** The two coefficient vectors `RIVALS` in [phase.py](../phase.py) each miss the old data by less than 25 counts RMS. Across **all 480 frames**, their predictions differ by less than 22.3027023 counts.

That puts the critical error per new reading at about **11.15135 counts**. Five readings suffice at 11.15. Even the whole press can fail at 11.16. This comparison concerns the fixed window and the two stated laws. It leaves open how few readings attain the exact optimum.

To find the witnesses, minimise the largest discrepancy subject to the two original residual bounds. Start with the frame of largest disagreement between the least-squares fits. Refit, add the worst remaining frame and repeat. The signed multipliers on the active constraints suggest the weights. Round them, and move both rival fits slightly towards their least-squares centres so they fall inside the allowed sets. Checking the witnesses requires no optimiser. [The tests](../tests/test_phase.py) also rebuild the carriers, solve the Gram systems and check the two bounds with 40-digit decimal arithmetic. These are numerical checks. The separation argument is exact.

## Is uncertainty about phase alone enough?

Give the listener the four correct starting amplitudes, 8000, 2800, 6000 and 2100, in order A1, B1, A2, B2. The number gives the harmonic order. All phases here are at the start of the note, using $a\cos(2\pi f t+\phi)$ before decay. We can still make **any one new reading** ambiguous, even with zero error on it. The rival phases can depend on which frame the listener picks.

Here is a construction. Start from the generator's phases $\phi=(0,0.3,1.3,-0.2)$ in radians. For each hypothesis let $J$ be the Jacobian of the old predictions with respect to those phases and $g$ the gradient at the proposed frame. Choose $h$ in the direction $(J^\top J)^{-1}g$, scaled to give $\|Jh\|_2=160$. Follow the path $\phi+th$ for $-1\le t\le1$.

The linearisation only chooses a direction. We allow the direction to differ between the step and the rise. To check the path, let $a_{ij}$ be the decayed amplitude of component $j$ at old reading $i$. The remainder at that reading has magnitude at most $\frac12\sum_j a_{ij}h_j^2$ because the second derivative of cosine has magnitude at most one. Add the norm of this remainder bound to 160 and the original residual norm.

Across both paths for every candidate frame, the resulting RMS bound is below 24.38 counts. Evaluate the actual cosine sums at the two ends. By continuity each path covers the interval between its endpoints. The step and rise intervals overlap by at least 1.14 counts for each of the 480 choices. The two-reading rule above works even with unknown amplitudes, so it still works with these known.

## A sample almost a second away

Return to the previous study's allowance of **20 counts per new reading**. Keep the known starting amplitudes and suppose another measurement has already located each starting phase to within an independent **0.1 degree** of the generator's value. Can the whole press still fail?

Yes. For the step, shift the four phases by $(-1,-1,+1,-1)$ tenths of a degree. For the rise, reverse all four signs. Both fit the old readings within 6.4 counts RMS. The biggest difference anywhere on the new grid is 39.978 counts, so their average is within 20 counts of each. The two histories can share every observation there.

Now allow **frame 231**, just 9.625 ms into the note, after the playback fade while the strings are much louder. Use the score

$$
\frac{100\,y_{23395}+y_{231}}{101}.
$$

Its gap is **40.150 counts**. To check this, combine the frames first. Each component contributes a single sinusoid in its unknown phase. Take its extrema over the allowed arc, including any interior peak or trough, and add the four ranges. Dropping the old observations for this bound can only enlarge those ranges. The early frame tells us about phase while both candidate damping laws are still identical. No single earlier frame could distinguish the laws on its own, since the unshifted phases fit both.

This is a deliberately narrow example. Tighten the phase error to 0.099 degrees and frame 23395 alone works again. Without the tight phase information, even opening the whole note can fail at 20 counts per reading. Change just B's upper phase by $-0.007$ radians for the step and $+0.007$ for the rise. Both fit the old readings within 8.1 counts RMS. Inside the window the maximum difference on the new grid is 28.30 counts. Outside it only B differs, by at most $2\cdot2100\sin(0.007)<29.4$ counts.

## What changes if the instrument is less certain?

The four-cycle subtraction depends on the pitches, and our choice of frames depends on the midpoint. How much detuning or timing uncertainty can the pair tolerate? If different tunings give different ellipsoids, the union need no longer be convex. That is where a single weighted sum may start throwing away evidence.

[Let the strings move independently](03e-detuning.md) and see when every pair can fail.

*Research note developed with OpenAI Codex. All sounds are synthetic. No recorded piano was tested.*

[Damper contact](03c-contact.md) · [One more note](06-design.md) · [Index](../README.md)
