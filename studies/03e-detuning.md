# What if the two strings are slightly out of tune?

Count back four vibrations from a sample of concert A. At 24 kHz you land **between** samples. Last time we used the nearer one. This time it pays to keep its neighbour too.

[Listen to the second unison](../audio/03-contact.wav) · [Change the tuning allowance](../listen.html#detuning) · [Run the checks](../detuning.py)

The task is to hear whether a damper came down suddenly or over 20 ms. With the same 49 observations as [the previous study](03d-phase.md), we can draw a surprisingly fine line.

* Allow each string to be off by **0.00549 Hz** either way. Two extra readings suffice.
* Allow **0.00550 Hz**, about 0.022 cent. Every pair can fail, even if the listener chooses the second reading after seeing the first.
* **Three readings suffice** all the way out to our search limit of ±1.28 Hz, a little over five cents.

We keep the recording fixed and widen the list of explanations we must consider. The original 49 observations themselves rule out most of the wider range. A new recording made five cents sharp would give us different observations and a new problem.

## Where to listen

![Four cycles at 440 Hz span 218 and two elevenths frames. From frame 23395 that lands nine elevenths of the way from 23176 to 23177.](../figures/detuning.svg)

Four cycles at 440 Hz take $4\cdot24000/440=218+2/11$ frames. Subtract that from 23395. At the earlier instant we would like to hear $2/11$ of frame 23176 plus $9/11$ of frame 23177. That is ordinary linear interpolation. Subtract this estimate from the later reading and multiply through by 11.

$$
S=11y_{23395}-9y_{23177}-2y_{23176}.
$$

**Above −531 choose the step. Below −531 choose the rise.** The three counts in that order are 2346, 2433 and 2098. They give $S=-287$, a step. Each reading can be off by ten counts in either direction. The check includes all 220 counts of possible movement in the score. No admissible reading lands on the dividing line.

Interpolation suggests the weights. For the guarantee we evaluate the two harmonics of both strings at the three actual sample times, with their own phases, tunings and losses. We never need the signal between samples to be a straight line.

## What is held fixed?

Use clip 2 of [the contact experiment](03c-contact.md). Count frames from zero within the clip. The strings ring independently. Give string $s$ a constant fundamental $440+\delta_s$ Hz and its exact octave. Allow $\delta_A$ and $\delta_B$ to vary independently in $[-D,D]$. Each of the four components has free sine and cosine coefficients. The free amplitude multipliers per 1/48 second are 0.92 and 0.96 on A, 0.98 and 0.99 on B, in increasing harmonic order.

Only A gets extra damping. In the step its extra decay rate switches on at 975 ms. In the rise it increases linearly from zero at 965 ms to the same rate at 985 ms. At full strength the extra multiplier is $2/3$ per 1/48 second. The midpoint and final strength are given.

* The old signed counts are at frames $1200+500k$ for $k=0,\ldots,48$. Their combined error has Euclidean norm at most 175 counts, or 25 RMS.
* Pick new frames from 23160 through 23640, omitting 23200, which we already have. That leaves 480 choices. Each new report is real valued with at most 10 counts of error, including any rounding. The errors can conspire.
* Each explanation must fit all the observations with one tuning and one set of coefficients. The competing explanations can use different values.

## Which part of the pair fails first?

Write $L=y_{23395}$ and $E=y_{23177}$. Use the greater side of each cutoff for a step. Each success covers the whole square of tunings up to the listed half-width. Each failure is an example that remains available in every larger square.

| Decision | Works through $D$ in Hz | Can fail at $D$ in Hz |
|---|---:|---:|
| $L-E$ against −109 | 0.00317 | 0.00318 |
| $L-E$ against −109.2746 | 0.00548 | 0.00549, even moving the cutoff |
| $(499825L-500175E)/1000000$ against −55.46867 | 0.00549 | 0.00550, even changing both frames |
| [The previous five weights](03d-phase.md#five-readings-against-all-480) divided by 999999 against 0.96094 | 0.02159 | 0.02160, even moving the cutoff |
| $S$ against −531 | 1.28 | Open beyond the search |

The five weights were chosen for the largest tolerable reading error at exact tuning. The three interpolation weights survive a wider tuning range. A listener allowed five readings can of course use just those three.

For comparisons divide every score by the sum of its absolute weights. Then a new error moves it at most ten counts. The [fixed-tuning calculation](03d-phase.md#how-to-choose-readings-with-unknown-phases) gives the full noiseless interval of each score. A gap of 20 counts or less between the closest step and rise values allows a common report here.

* At $(\delta_A,\delta_B)=(0.00036,-0.00318)$ a step can report $(L-E)/2=-54.500377\ldots$, below the first cutoff after normalisation.
* At $(0.00028,-0.00549)$ for the step and $(0.00269,-0.00549)$ for the rise the normalised difference has a gap of only 19.999872 counts.
* At $(0.00426,-0.02160)$ for the step and $(0.00659,0.00069)$ for the rise the five weights give 19.999724 counts.

These are limits of individual scores. To defeat every possible pair we need a different argument.

## What if the listener can change their mind?

At exact tuning just **two** of the 114,960 unordered pairs work. They are (23176, 23394) and (23177, 23395). Both work by subtraction. For the rest we can give the listener a first reading that leaves an ambiguous second reading.

At $D=0.00550$ use the following two tunings in Hz.

| Law | $\delta_A$ | $\delta_B$ |
|---|---:|---:|
| Step | 0.00028 | −0.00550 |
| Rise | 0.00269 | −0.00550 |

If the listener starts at 23177, answer **2430**. If they go next to 23395, answer **2320.725**. There are two actual waveforms that fit all 51 reports, one for each law. This is the tightest case. The intervals for the second report overlap by only 0.001053 count. The fractional report matters here. Requiring integer reports would be a different experiment.

The same first answer leaves a possible common report at **every** second frame. We can do this for all 480 starting frames. So the listener cannot escape by choosing the next frame based on the first answer. At $D=0.006$ we can even give both laws **the same tuning**, $(0.00120,-0.00600)$, and still defeat every pair.

<details>
<summary>How to check all 229,920 ordered choices</summary>

Fix the law and tuning. Let $X$ predict the old observations from the eight coefficients $c$, let $\hat c$ minimise $\|Xc-y\|$, and put $\rho^2=175^2-\|X\hat c-y\|^2$. A negative value rules out that tuning. Otherwise the allowed set is $\|X(c-\hat c)\|\le\rho$. For a new row $z_i^\top$ the prediction is $m_i+b_i^\top u$ for a common vector $\|u\|\le1$, where

$$
m_i=z_i^\top\hat c,\qquad
b_i^\top b_j=\rho^2 z_i^\top(X^\top X)^{-1}z_j.
$$

This follows by taking orthonormal coordinates in the columns of $X$. For each first frame $i$, try the mean of the two centres $m_i$. For the two detuned examples replace that answer at 23177 by 2430 and at 23395 by 2320.

With answer $a$, the coordinate $x$ of $u$ along $b_i$ must lie in $[-1,1]$ intersected with

$$
[(a-m_i-10)/\|b_i\|,\ (a-m_i+10)/\|b_i\|].
$$

Check nonemptiness under each law. For a possible second frame $j$ split $b_j$ into a signed component $k$ along the same direction and a perpendicular part of length $p$. At fixed $x$ the extreme reports are

$$
m_j+kx\ \pm\ (p\sqrt{1-x^2}+10).
$$

Clamp $\pm k/\|b_j\|$ to the allowed interval of $x$ for the maximum and minimum respectively. The whole interval between the extrema is attainable by convexity at this tuning. Compare the two laws. The minimum overlap is positive for both detuned examples. Different second choices may require different waveforms. The first answer stays put.

At exact tuning this construction leaves only the two pairs above to check separately. Their normalised subtraction gaps exceed 20.30 and 20.55 counts respectively. The earlier [one-reading construction](03d-phase.md#is-uncertainty-about-phase-alone-enough) still applies throughout since every tuning square includes its centre.

</details>

## How do we cover all intermediate pitches?

Changing a pitch rotates both sine and cosine. Over a small square we can bound the rotation, including the part missed by a linear approximation. We split a square whenever the bound leaves the decision open. This handles continuously varying pitches without assuming that the possible readings form one ellipsoid across all tunings.

Start from ±1.28 Hz. Under **either** law the old observations alone force $|\delta_A|\le0.012$ and $|\delta_B|\le0.027$ Hz. These are enclosing bounds. The check of $S$ then needs only the square of half-width 0.027 Hz. For the other rows in the table we check the listed square directly.

<details>
<summary>A lower bound for each square</summary>

Give the normalised score and cutoff a positive sign for a step and a negative sign for a rise. Call the signed noiseless score $z^\top c$ and add ten counts to the signed cutoff to give $q$. Any counterexample has $z^\top c\le q$ and fits the old data. Thus for every $\lambda\ge0$ it satisfies

$$
F=\|Xc-y\|^2-175^2+2\lambda(z^\top c-q)\le0.
$$

One strictly positive lower bound excludes it. At the square centre use the least squares fit $\hat c$ and the pseudoinverse $X^+$. Choose

$$
\lambda=\max\left(0,\frac{z^\top\hat c-q}{\|(X^+)^\top z\|^2}\right),\qquad
c_0=\hat c-\lambda(X^\top X)^{-1}z.
$$

Use $\lambda=0$ for the old data alone or when the centre already misses them by more than 350 counts in norm. Write $r=Xc_0-y$, $b=X^\top r+\lambda z$ and $F_0=F(X,z,c_0)$. In exact arithmetic $b=0$.

At any other point write $X+E$, $z+e$ and $c_0+v$. With $g=E^\top r+\lambda e$ the exact expansion is

$$
F=F_0+2g^\top c_0+2(g+b)^\top v+\|(X+E)v+Ec_0\|^2.
$$

Bound $|g^\top c_0|$ by $L$, $\|g+b\|$ by $G$, $\|Ec_0\|$ by $C$ and the smallest singular value of $X+E$ from below by $s>0$. Put $t=\|(X+E)v+Ec_0\|$. Since $\|v\|\le(t+C)/s$, completing the square in $t$ gives

$$
F\ge F_0-2L-(G/s)^2-2CG/s.
$$

Here is how [the calculation](../detuning.py) obtains the bounds. For component $m$ of harmonic order $h$, a shift in Hz rotates the column pair at time $T$ by $2\pi h(T-0.5)$ radians per Hz. The phase origin is arbitrary because both coefficients are free. The lengths of the first and second derivatives are the pair length times the absolute rotation rate and its square respectively.

* Write $a_m=\|X'_m\|_F$ for the old column pair. For a square of half-width $d$, take $C=d\sum_m a_m\|c_{0m}\|$ and $s=1/\|X^+\|_F-d\|a\|$. Split if $s\le0$.
* Write $p_m=(X'_m)^\top r+\lambda z'_m$. The first-order change in $g_m$ is $p_m$ times the shift of its string from the square centre. Bound the remainder by $R_m$ using $d^2/2$ times the sum of second derivative lengths, weighted by $|r_i|$ for old rows and $\lambda|w_i|$ for new rows of normalised weight $w_i$.
* Take $G=\|b\|+\sqrt{\sum_m(d\|p_m\|+R_m)^2}$. For $L$ keep both harmonics of a string together. They rotate with the same fundamental shift.

$$
L=d\sum_{\text{strings }j}\left|\sum_{m\text{ on }j}p_m^\top c_{0m}\right|+\sum_m R_m\|c_{0m}\|.
$$

The code accepts a square if the lower bound exceeds $10^{-6}$ in squared counts. It raises an error at the depth limit. The inequalities hold in exact arithmetic. The tuning results are numerical checks using floating point without directed rounding. [Separate tests](../tests/test_detuning.py) rebuild the sinusoids from the start of the note, check the boundary waveforms and fit the tightest pair of replies directly.

</details>

## What carries over to a moving bridge?

The [coupled strings](02d-fading.md) give us a different problem. The time of contact is unknown and a damper changes the motion of the whole instrument. On that experiment's first note, even the three raw readings behind $S$ leave two contacts **200 ms apart** possible. [A different pair](03f-bridge-probes.md) only 14 frames apart narrows the window on both notes.

For the independent strings, the next assumption to test is our knowledge of the midpoint. How precisely must the drummer place that beat for one set of measurements to work?

[Let the midpoint move](03g-joint-press.md) and try to identify both the shape and the time of the press.

*Research note developed with OpenAI Codex. The examples use synthetic sound. The code, numerical bounds and waveform checks are open for review.*

[Two samples](03d-phase.md) · [Quarter of a cycle](03f-bridge-probes.md) · [Index](../README.md)
