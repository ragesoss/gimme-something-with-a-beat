# Which string is still ringing?

A low D rings on a dobro. An octave above it a second string may be sliding. Near D6 the eighth partial of the low string and the fourth of the high one share a band. A change in level there could come from either string or from the way the two vibrations add.

Can we follow the pitch and time the note with the same measurements?

[Try four windows](../listen.html#ringing) · [Python calculation](../ringing.py)

## A duration without a start time

We gave the listener twelve possible gestures for the upper string and the option of hearing the lower string alone. Here are **all** the explanations of one synthetic passage that survive our error allowance.

| Pitch | Start | End | Duration | Error of the best fit |
|---|---:|---:|---:|---:|
| Held | 30 ms | 180 ms | 150 ms | 0.07086 |
| Rising | 60 ms | 210 ms | 150 ms | 0.09781 |

The next best fit misses by 0.15521. The limit is 0.11.

**The note lasts 150 ms.** We can say that while we still have two possible starts, two possible ends and two paths through the band. File the starts and ends separately and we have invented a 120 ms note and a 180 ms note. File the pitches separately too and we have lost the fact that an early start implies a held note.

We listened to four 30 ms windows beginning at 30, 60, 150 and 180 ms. Where would you listen for another 30 ms?

| Extra window | Held | Rising | Surviving gesture |
|---|---:|---:|---|
| 0 to 30 ms | 0.08163 | 0.13937 | Held |
| 90 to 120 ms | 0.08680 | 0.10620 | Both |
| 120 to 150 ms | 0.08710 | 0.10933 | Both |
| 210 to 240 ms | 0.07958 | 0.12917 | Held |

**The two decisive windows contain none of the disputed note.** The rising explanation needed a different vibration of the low string to make the mixture fit. We can check that vibration on its own. A listener with a recording can go back to the opening. A player who kept only the four windows at 210 ms can still wait another 30 ms for the tail.

## The twelve gestures

This is a small model of one band. The input is a single real waveform at 24 kHz, with only two partials in it. We give the listener the motion allowed for each string. The two starting phases and strengths are free.

Take $t$ in seconds, $x=t-0.120$, and $f=440\cdot 2^{17/12}$ Hz. Write $q(u)=(\cos(2\pi u),\sin(2\pi u))$ for a row of two numbers. The low string contributes a linear combination of the two columns of

$$
B(t)=e^{-t} q(fx).
$$

For the upper string let $h=(p,a,b)$ specify its path, onset and end. Its two columns are

$$
U_h(t)=e^{-t}w_{ab}(t)\,q\left(f\,2^{c/1200}x+\frac{p}{2}x^2\right).
$$

* Choose $p$ from $-170,0,170$ Hz per second. The instantaneous frequency is $f\,2^{c/1200}+px$. Integrating the pitch gives a phase that stays connected across gaps in the observations.
* Choose $a$ from 30 and 60 ms and $b$ from 180 and 210 ms. The gate $w_{ab}$ is zero outside the note, rises linearly to one in its first 5 ms and falls linearly to zero in its last 5 ms. Duration runs from the start of the rise to the end of the fall.
* Supply $c$, the separation in cents at 120 ms. The opening example uses $c=1$. We repeat the design calculation with $c=0$. These are two known tunings. A listener unsure which tuning applies has more rivals to check.

Each explanation predicts $B\beta+U_h u$ for two independent real coefficient pairs $\beta,u$. Each pair stays fixed across **all** the selected windows. We also allow $B\beta$ alone. Fitting the old vibration afresh in every window would throw away the evidence that made the tail useful.

To reproduce the opening puzzle, use this deliberately ambiguous observation, with times in the subscripts in milliseconds,

$$
y=B(1,0)^\top+U_{0,30,180}(0.5,0)^\top
    +U_{170,60,210}(0.2,0.1)^\top .
$$

This constructs a point near two possible sounds. Each fit still gets only one upper note. Measure the shortest Euclidean distance from the observations to a fit, divided by $\sqrt{2880}$, the square root of the original sample count. Keep this divisor when adding a window so the total error allowance stays fixed. Even the old ring alone misses by 0.22551 on the first four windows.

## Eighteen signed readings and one energy

A useful report should let us change the question after hearing the passage. We may want the pitch, the duration, or the earliest start consistent with a rising pitch. We can keep the evidence for every fit in a small space.

First remove the best fit of the two low-string columns. Call this orthogonal projection $P$ onto the space perpendicular to $B$. Apply it to the proposed upper notes as well. With $N$ observed samples form

$$
E=\frac{\|Py\|^2}{N},\qquad
z_h=\frac{U_h^\top Py}{N},\qquad
G_h=\frac{U_h^\top P U_h}{N}.
$$

$G_h$ depends only on the proposed note and the experiment. The two numbers in $z_h$ measure how well the sound follows that note in each of two phases. Keep their signs. For any proposed strength and phase the mean squared error after fitting the low string is exactly

$$
E-2u^\top z_h+u^\top G_h u .
$$

Minimise this little quadratic for each note. A zero pair of projected columns explains nothing beyond the old ring and leaves the error at $E$. The twelve minima and $E$ give every comparison in the puzzle. An empty list of fits challenges the model or the error allowance.

We seem to need 24 signed readings. But for each pitch path,

$$
z_{p,60,210}=z_{p,30,210}+z_{p,60,180}-z_{p,30,180}.
$$

The extra sound at the start is the same whichever end we choose. The extra sound at the end is the same whichever start we choose. The identity holds sample by sample, including the ramps, then survives projection. Three pairs per path suffice. More generally, with $L$ starts and $R$ ends around a common interior and the same additive gate structure, we need at most $L+R-1$ pairs per path.

This saving relies on a common phase clock and decay law. It would need a new argument if a later pick changed the glide itself. The report summarises a fixed set of windows. To add one later we also need the old-string correlations or the recording, since the projection changes.

### Could seventeen do it?

For a fixed experiment let $S$ be the span of all the columns of $P U_h$, and let $d$ be its dimension. Keeping $E$ and $d$ linear readings along a basis of $S$ suffices. In this example the dimension is 18 on the whole passage and on the four opening windows.

Suppose we keep $E$ and fewer than $d$ fixed linear readings of the samples. Some unit vector $v$ in $S$ gives zero on all of them. There is ample room among the 2,880 samples for another unit vector $w$ perpendicular to $S$, the old columns and all the reading vectors. Both reports are identical, including $E$. Yet at least one proposed note fits $v$ better than the old ring alone, while none can improve the fit of $w$.

So $d$ is the minimum in this class for preserving **all the minimum errors**. A listener asked for just one verdict could use a different summary. We count real numbers, with no allowance for rounding the report.

<details>
<summary>How to verify the dimension with twenty samples</summary>

Take the two old columns and the eighteen retained columns before projection. [The rank check](../tests/test_ringing.py) gives twenty sample positions inside the four opening windows. Divide each row by its nonzero decay. This leaves a square matrix $A$ of gated sines and cosines.

For each tuning the check encloses the entries using rational arithmetic. Bound both frequencies to within $10^{-8}$ Hz by raising to the 1200th power. Remove whole turns and use 6.283185307 for two pi. Over 90 ms from the centre the angle error stays below $10^{-8}$ radians. Evaluate the Taylor polynomials through degree 24. The remainder is below $4^{25}/25!$. After rounding to millionths the total error is less than one millionth per entry.

Let $M$ be the resulting integer matrix in millionths and $s=10^6$. Choose an approximate inverse $W/s$ of $M/s$. The check verifies in integers that every row of $s^2 I-WM$ has absolute sum less than $s^2$ even after adding twenty times the absolute sum of the corresponding row of $W$. That addition pays for every entry error. Hence the maximum absolute row sum of $I-(W/s)A$ is less than one. A nonzero vector in the kernel of $A$ would be unchanged by this contraction.

The twenty columns are independent. Removing the two old directions leaves eighteen. These samples certify the dimension. Measuring them alone need not preserve the fit to the other samples.

</details>

## How far may the pitch wander?

Keep the four opening windows and the 0.11 RMS budget. Now let the frequency of the upper partial vary anywhere within $\delta$ Hz of each proposed path, including inside the gap between windows. Phase must follow the integral of frequency. The lower ring, gates and decay law stay fixed.

**At 0.20 Hz the duration is still forced to 150 ms. At 5 Hz a 180 ms note fits too.** The short report suffices for the first conclusion. To check the new rival in the second we return to the samples. [The next study](03p-bend.md) narrows the gap to 4.060 through 4.061 Hz. [A second look at the report](03q-reread.md) shows when we can recover the evidence for a new bend from the numbers we already kept.

<details>
<summary>A bound for every path in the allowance</summary>

Use RMS as the norm on sampled waves. Put $A=P U_h$, $\sigma=\sqrt{\lambda_{\min}(G_h)}$, $R=\sqrt{E}$ and let $r$ be this note's minimum RMS error before we allow the pitch to move. Consider a rejected duration, so $r>\epsilon=0.11$.

We may align the nominal and altered phases at any time $m$ because the two initial coefficients are free. At time $t$ the angles then differ by at most $2\pi\delta |t-m|$. A chord of a unit circle is at most its arc length. Projection cannot enlarge the error. For the altered columns $A'$ and every pair $u$ this gives

$$
\|(A'-A)u\| \le K\delta\|u\|_2,\qquad
K=2\pi\sqrt{\frac{1}{N}\sum_t e^{-2t} w_{ab}(t)^2(t-m)^2}.
$$

Choose $m$ as the mean sample time weighted by $e^{-2t} w_{ab}(t)^2$. This minimises the cost. Since $\|Au\|\ge \sigma\|u\|_2$, the angle between $Au$ and $A'u$ is at most $\arcsin(K\delta/\sigma)$ when $K\delta<\sigma$. Draw the ball about $Au$ with radius $K\delta\|u\|_2$ and take the tangent from the origin.

The least angle between $Py$ and the nominal subspace is $\arcsin(r/R)$. Any fit within budget must get within angle $\arcsin(\epsilon/R)$ of $Py$. Thus a sufficient condition to keep this note out is

$$
\delta < \frac{\sigma}{K}
\sin\left(\arcsin(r/R)-\arcsin(\epsilon/R)\right).
$$

The smallest right hand side over the six wrong-duration notes is about 0.20430 Hz, for the held pitch from 30 to 210 ms. The old ring alone still fails. The two original 150 ms fits remain possible.

</details>

<details>
<summary>A longer rival with a continuous pitch</summary>

Start with the held note from 30 to 210 ms. Lower its partial by 1 Hz until 140 ms. Over the next 10 ms bring the offset from $-1$ to $+5$ Hz along a half cosine, then hold it. The change in cycles at every observed time is

$$
-t+6\max(0,t-0.145).
$$

The formula uses a step at the middle of the transition. Both versions accumulate the same cycles outside it and we heard none of the intervening samples. With this phase added to the nominal cycles, take $\beta=(1.1371,0.3102)$ and $u=(0.2344,-0.4929)$. The original observations miss this single longer note and the low ring by 0.10647 RMS.

</details>

## Where should the four windows go?

Now choose the observations before we hear anything. Start each window on a 30 ms boundary from 0 through 210 ms. There are 70 choices of four. For each ask how much RMS error would first let a rival fit the same data. Larger is better.

| Optimise for | Window starts in ms | Pitch limit | Timing limit | Both |
|---|---|---:|---:|---:|
| Pitch path | 0, 60, 90, 150 | 0.11028 | 0.03317 | 0.03317 |
| Onset and duration | 0, 30, 60, 180 | 0.05601 | 0.09201 | 0.05601 |
| Entire gesture | 30, 60, 150, 180 | 0.07383 | 0.06730 | **0.06730** |

At one cent the last choice is the **only** one that protects both answers at 0.065 RMS. Its closest timing rival holds the pitch and starts at 30 ms in both readings. Does it end at 180 or 210 ms? The hardest pitch comparison instead puts both ends at 180 ms and both starts at 60 ms.

Change the midpoint to exact unison and the winning plan changes. Take the window at 0 ms in place of the one at 150 ms. The best joint limit is now 0.05621. The former winner gets 0.04914. A small tuning difference can change the value of hearing the old string alone.

### How to check the limit

Give the actual upper note unit peak amplitude at onset before the 5 ms gate, so $\|u\|=e^{a}$ with $a$ in seconds. The guarantee also holds for louder notes. Allow a rival **any** amplitude, including a very quiet one. We are asking when we can exclude it on the evidence. The opening puzzle used free amplitudes on both sides.

For an ordered pair of distinct notes $h,k$, project away the columns of $B$ and $U_k$. Call the projection $Q_k$. The smallest distance in RMS units from a unit note $h$ to any fit of $k$ is

$$
D(h,k)=e^a\sqrt{\lambda_{\min}\left(U_h^\top Q_k U_h/N\right)} .
$$

Indeed, for any phase the projection leaves exactly the part the rival cannot reproduce. The smaller eigenvalue of a two by two matrix gives the worst phase. The old ring alone is already included by setting the rival's upper coefficients to zero.

**The first common error is $D/2$.** Below it the triangle inequality separates the observations. At equality take the worst phase, the nearest rival waveform and their midpoint. Both can reach it. For pitch take the smallest limit over pairs with different slopes, allowing the times to change too. For timing require different starts or ends, allowing any slopes. The smaller of the two limits protects the entire gesture.

Run [the program](../ringing.py) with `python3 ringing.py` to check every ordered pair and window choice. [The tests](../tests/test_ringing.py) compare the compressed fits with direct time-domain projections, check the dimension and construct midpoint witnesses. The error thresholds use floating point without directed rounding. The optimisation covers the stated menu of paths and windows.

## What would make it useful on a dobro?

The first practical question is whether another partial can constrain the low string tightly enough. In the [stiff string model](01-strings.md), $x_j=(f_j/j)^2$ is a straight line in $j^2$. Two measurements bracketing the shared eighth give

$$
x_8=(17x_7+15x_9)/32 .
$$

The fifth and seventh instead give $x_8=(13x_7-5x_5)/8$. Errors in both readings can grow under extrapolation. A weak ninth partial might still make the first choice worse. Carry the allowed pairs of frequencies into the fit, as in the [joint tuning study](05b-joint.md). Keep the identity of the string attached to its [decay](03b-overlap.md).

Then let the candidate paths bend and the ringing partial beat. Compare a smooth pitch curve through the disputed region with a new excitation on that line and a pick on a neighbouring string. Count correct complete slides, invented picks, missed quiet picks and unresolved readings separately. An unexplained change could be a pick, a moving bar, a damping finger or a failure of the two-partial model.

A starting experiment would keep the generated performance fixed while exchanging the two strings' tunings. How far do the other partials move the threshold for an ambiguous duration? What if both strings can move?

*Research note developed with OpenAI Codex. The example uses generated observations only.*

[Notebook](../NOTEBOOK.md) · [Which string owns the unison?](03b-overlap.md) · [Index](../README.md)
