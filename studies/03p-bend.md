# How far can a pitch bend hide the end of a note?

Two strings of a dobro are sounding in the same narrow band. Did the upper string ring for 150 ms or for 180 ms? Give the player a little more freedom to move the bar and the answer can change.

[Move one sample](../listen.html#bend) · [Check the bounds](../bend.py) · [Trial paths](../bend_paths.json)

## The answer for one passage

In [Which string is still ringing?](03o-ringing.md) we could tell how long a note lasted even though we disagreed about its pitch, its start and its end. We tried allowing the upper partial to depart from any proposed pitch path by up to 0.20 Hz. The duration was still certain. At 5 Hz a longer note fitted too.

Here is where that first becomes possible. We use the very same four windows and the same error allowance.

| Maximum departure of the upper partial | Possible durations |
|---|---|
| Up to and including 4.060 Hz | 150 ms |
| 4.061 Hz | 150 and 180 ms |

**The change happens within a thousandth of a hertz.** The bend itself is about six cents near D6. The precision belongs to the calculation on this synthetic passage. A player need never control a pitch to a thousandth of a hertz.

At the lower end we have to rule out every way the pitch might move, even in the 60 ms we never heard. At the upper end we need only play back one set of numbers through the equations. A rapid succession of pitch changes works. A gentler example works at 4.25 Hz.

## Listen to the low string alone

Keep the allowance at 4.061 Hz. Buy **one** extra sample, anywhere before the upper note can start or after it must have ended. In each row we go back to the same four windows and add just that sample.

| Sample | Time in ms | Miss of one 180 ms fit on that sample | Possible durations after refitting everything |
|---:|---:|---:|---|
| 29 | 1.2083 | 0.00155 | 150 and 180 ms |
| 30 | 1.2500 | 0.13142 | 150 ms |
| 5096 | 212.3333 | 0.00103 | 150 and 180 ms |
| 5097 | 212.3750 | 0.10619 | 150 ms |

The longer explanation borrows a different strength and phase from the low D. At sample 29 the two proposed vibrations almost cross. By sample 30 one has moved more than five times as far as the other. Only 42 microseconds have passed.

The particular long fit has about 0.00765 of error left to spend on one sample. The last column takes more work. Even if we change the bend and refit both strings, **no** 180 ms fit survives sample 30 or sample 5097. A 150 ms fit works even on the entire 240 ms passage.

For Ugly Duckling this suggests a test. Keep a short stretch of the old vibration before an uncertain pick. If that has already gone by, try the tail. Choose a stretch where the proposed old vibrations disagree. A live listener at 210 ms would have to wait another 2.375 ms to use sample 5097. A listener with stored audio could already use sample 30. The single-sample result depends on a tightly spent error budget and a known decay law. A real test should vary the tuning and timing and measure the benefit of a whole stretch.

## What is allowed to move?

Here is the full experiment. Time $t$ is in seconds, $x=t-0.120$ and $q(u)=(\cos(2\pi u),\sin(2\pi u))$. The old partial is the eighth of D3. The moving one is the fourth of D4. Their nominal separation at 120 ms is one cent.

$$
f=440\cdot 2^{17/12},\quad F=f\,2^{1/1200},\quad B(t)=e^{-t}q(fx).
$$

For an onset $a$ and end $b$, the gate $w_{ab}$ rises from zero to one in 5 ms, stays there, then falls to zero in the final 5 ms. Both ramps are linear. Write

$$
U_{p,a,b}(t)=e^{-t}w_{ab}(t)\,q(Fx+px^2/2).
$$

Take $p$ from $-170,0,170$ Hz per second, $a$ from 30 and 60 ms, and $b$ from 180 and 210 ms. For the observation mix two of these upper notes into the low ring,

$$
y=B(1,0)^\top+U_{0,30,180}(0.5,0)^\top
    +U_{170,60,210}(0.2,0.1)^\top.
$$

The listener gets one old ring and **one** upper note to explain $y$. Fit $B\beta+U_{p,a,b}u$ with free real pairs $\beta,u$ shared across all windows. In the upper note only, add $\int_a^t e(s)\,ds$ turns to the argument of $q$, with $|e(s)|\le\delta$ Hz. Any constant phase can be absorbed into $u$. A bend never resets the phase. There is no speed limit on changes in $e$.

At 24 kHz, keep samples 720 through 2159 and 3600 through 5039. The sum of squared errors may be at most $2880(0.11)^2$. Divide the error norm by $\sqrt{2880}$ throughout, even when adding samples. Giving each extra sample a fresh allowance would change the experiment.

## Constructing the two durations

For 150 ms use the held path from 30 to 180 ms with no bend. Take $\beta=(0.95767,-0.03631)$ and $u=(0.69473,0.01620)$. The error on all 5,760 samples is below 0.104212 in our fixed units.

For 180 ms keep the same nominal pitch and extend the end to 210 ms. Here is the **smooth** bend. The offsets specify frequency, so we integrate the curve before evaluating the waveform.

| Time in ms | 30 | 60 | 90 | 120 | 150 | 180 | 210 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Offset in Hz | −3.75 | 0.50 | −4.25 | −0.25 | 4.25 | 4.25 | 4.25 |

Join successive values $l,r$ by $l+(r-l)(3s^2-2s^3)$ with $s$ running from zero to one. The pitch has zero slope at each join. Starting the extra phase at zero at 30 ms, use $\beta=(1.11592,0.38270)$ and $u=(0.23569,-0.55617)$. The error on our four windows is below 0.109713. This gives one scale for the cost of asking for gentler motion. We have no matching lower bound for bends of this particular shape.

<details>
<summary>How to replay the sharper 4.061 Hz example</summary>

Use the `witness` entry of [the path file](../bend_paths.json). The coefficients are $\beta=(1.1076328376,0.4161261058)$ and $u=(0.2206811862,-0.5923497004)$. Set the extra phase to zero at sample 721. Sample 720 has zero upper gain.

Take consecutive pairs of retained samples from 721 onwards. A signed integer in `steps` applies the full positive or negative frequency allowance for that many intervals in succession. A pair $[n,k]$ uses $k/10^7$ times the allowance for $n$ intervals. Hold each frequency offset constant over the interval. One interval lasts $1441/24000$ seconds, crossing the gap. Extend the end offsets to the note boundaries. The phase reference at 721 is free.

The error is below 0.109999907609. The frequency offset changes 307 times. This is a demanding test of what the model permits.

Even requiring continuous frequency leaves this example possible. Replace each jump by a straight ramp beginning $h=10^{-9}$ seconds before the jump and ending $h$ seconds after. Each ramp preserves the integral across it. At its centre the phase changes by at most $\delta h/2$ turns. The upper amplitude is below one, so the waveform changes by at most $\pi\delta h$ per sample. Even after adding sample 29 or 5096 the error grows by less than $1.3\cdot10^{-8}$, within the remaining margin. Such fast changes say little about the speed of a player's hand.

</details>

## Ruling out every other duration

The 120 ms note runs from 60 to 180 ms. Where its gate is zero, including the sample exactly at 60 ms, even the best low string alone misses by about 0.14727 in our fixed units. All three short paths fail regardless of the bend. The old string alone also fails.

That leaves the three 180 ms paths. The useful observation is that **a change in pitch turns a pair of coefficients without changing its length**. We can keep both the onset information in the gate and the pitch information in the angle. At each retained time let $h_i$ be the nominal upper row written as a column. The bent upper sound is $h_i^\top v_i$, where $v_i$ is a rotated copy of $u$.

The $v_i$ have equal lengths. Between consecutive active samples the rotation is at most $\alpha_i=2\pi\delta(t_{i+1}-t_i)$, less than half a turn even across the gap. Therefore

$$
\cos(\alpha_i)\big(\|v_i\|^2+\|v_{i+1}\|^2\big)
       -2v_i^\top v_{i+1}\le 0.
$$

For an ordinary pair of samples this permits very little motion. Across the gap it permits nearly a quarter turn. We keep the constraint in both places.

<details>
<summary>Turning the angle constraints into a lower bound</summary>

Put $z=(\beta_1,\beta_2,-1)^\top$ and $\ell_i=(B_{i1},B_{i2},y_i)^\top$. Subtract the budget from the squared error and make the result homogeneous,

$$
L=\sum_i(\ell_i^\top z+h_i^\top v_i)^2-2880(0.11)^2 z_3^2.
$$

Omit the upper term on samples where its gate is zero. A valid fit has $L\le 0$.

Add each angle inequality's left side times a nonnegative number $\mu_i$. Also add $\sum_i\lambda_i\|v_i\|^2$ with $\sum_i\lambda_i=0$. The first change can only decrease $L$ on legal paths. The second changes nothing. Now minimise the modified expression over **unrestricted** $v_i$.

Only neighbours interact. Eliminate one pair at a time by completing the square. For a positive definite pivot $A$ of size two, with coupling $C$ to the remaining variables, subtract $C^\top A^{-1}C$ from their matrix. Only the next pair and the three entries of $z$ are affected. After the last step a three by three matrix $M$ remains. Every legal path satisfies

$$
L\ge z^\top M z.
$$

Different weights give different lower bounds, all valid simultaneously. A positive definite $M$ settles each of the rising and falling paths at both tested allowances. The short-note check uses just the three columns $\ell_i$ on the silent samples.

For the held path we use 23 matrices. It suffices that for each nonzero $z$ **some** matrix gives a positive value. Divide by a largest coordinate in absolute value, including its sign. We now need to cover only three squares, one coordinate fixed at one and the other two between $-1$ and $1$.

Bisect both free coordinates whenever a square remains in doubt. Scale the whole triple so the square has half-width one. With centre $c$ and free coordinates $j,k$, a sufficient test by expansion is

$$
c^\top M c >
2\big(|(Mc)_j|+|(Mc)_k|\big)
+|M_{jj}|+2|M_{jk}|+|M_{kk}|.
$$

At 4.060 Hz the test covers the three faces in 345 squares with at most twelve subdivisions along a branch. At 4.061 Hz an extra sample of the old string simply adds $\ell_i\ell_i^\top$ to each lower bound, with the budget unchanged. Sample 30 gives a cover with 249 squares and 5097 with 279. All inequalities are strict. A failed cover on its own would leave the question open.

</details>

<details>
<summary>Finding weights and checking roundoff</summary>

The search fitted offsets between sample times with bounds on each offset. Trial fits at different old-string coefficients suggested the weights. In [the checker](../bend.py), `multipliers` uses the residual times the trial upper sound for the length constraint. It uses a reverse sum of angular derivatives for the rotation constraint, since changing one increment turns all later pairs. The extra weights on short intervals help keep the pivots positive. The 22 held trials are joined by one choice using just those short intervals.

Nothing depends on the search finding a minimum. After rounding, the program checks the sum of the length weights, the signs of the edge weights, every pivot and every square. Only the suggestions use floating point. Witness coefficients are rounded once to fixed integers, defining the actual fits.

* The two frequencies are enclosed by integer powers of order 1200. The checker bounds $2\pi$ by adjacent alternating sums for $32\arctan(1/5)-8\arctan(1/239)$. The internal scale is $T=10^{24}$. Each nominal phase and each integrated offset needs just one final floor. Reduction modulo a turn gives an angle of magnitude below four and an angle error below $100/T$ modulo a turn.
* Use Taylor polynomials through degree 36 for sine and cosine and 19 for decay. The remainders are at most $4^{37}/37!$ and $0.24^{20}/20!$. A floor in a term costs at most $1/T$ and contributes at most $e^4/T$ to the sum including all later terms. After the gates and mixing, errors are below $10^{-16}$. Rounding to scale $S=10^{14}$ therefore costs less than $1/S$ in all. The checker rounds the edge cosine down by one more unit.
* Each row has at most five entries of magnitude below two. Its outer product has entry errors below $5/S$. Subtracting $25/S$ on each diagonal gives a lower bound as a quadratic form. The matrices use units of $1/S^2$. Each elimination rounds entries of a block of size at most five by less than one such unit. Subtract five units from its diagonal. For a proposed fit use the opposite precaution, adding the sum of absolute coefficient magnitudes divided by $S$ to each absolute residual before squaring.

Run `python3 bend.py`. The [tests](../tests/test_bend.py) also replay the bend with the original waveform code, check the cubic integral and verify all 38 choices in the listening room.

</details>

Can we still do this if we saved only eighteen readings and an energy? [What should we measure a second time?](03q-reread.md) gives two different answers depending on the sound.

*Research note developed with OpenAI Codex using synthetic observations. The program checks the bounds. No instrument recordings were used.*

[Notebook](../NOTEBOOK.md) · [Which string is still ringing?](03o-ringing.md) · [Index](../README.md)
