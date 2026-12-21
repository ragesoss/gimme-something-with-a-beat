# Forty samples and a disputed note

The drummer points to a beat. An A is already ringing. Did a new tone enter there?

[Play three possible histories](../audio/05-transfer.wav). Each lasts two seconds. Only the first adds a tone halfway through. Take four samples, 75 and 25 ms before the beat and 25 and 75 ms after. In all three clips they read

$$
(-12,\ -12,\ 12,\ 12).
$$

These are the same four counts as in [the earlier puzzle](03a-fresh.md). This time we can ask the rest of the album for evidence. Take nine readings apiece from four of [these five strikes](../audio/02-room.wav). Keep the frequencies, hammer motions and microphone settings hidden from the listener.

**What can those 36 readings change about the other four?**

| What travels from the other music | Could ringing alone explain the four counts? |
|---|---|
| Only the information that the sound lies between 439 and 441 Hz | Yes |
| Four measured resonances, each allowed to move 0.05 Hz | Yes, clip 2 |
| The same four resonances sharing 0.05 Hz of total motion | **No** |
| Shared allowance increased to 0.068 Hz | Yes, clip 3 |

There is a second, smaller effect. Give two listeners **the very same total allowance**. One keeps every possible frequency for each resonance. The other remembers which frequencies can occur together. At 0.06666 Hz they disagree. [How a pair of individually possible frequencies invents a piano](05b-joint.md) gives the proof.

## The deal with the listener

All the sounds are generated. The five strikes come from [a coupled three-string model](02a-three-strings.md). For the calibration we assume at most four shared steady frequencies in 439–441 Hz. Each can have a different amplitude and phase on every strike. A mode can even disappear on some strikes. Every reading has error at most half a recording count. The clock runs at 24 kHz.

On the disputed passage, the four frequencies may have moved. Match them in pitch order. Allow arbitrary phases and a sum of peak amplitudes at most $M=10\,000$ counts. As in [the four-reading study](03a-fresh.md), also allow an unchanged 440 Hz sinusoid of any amplitude. The candidate new tone is a 440 Hz cosine of amplitude $J\ge 0$ starting at its peak on the known beat.

These are two different problems. Calibration estimates where the old modes can be. The test asks whether **any** allowed mixture can explain the four target readings. It does not need to assign modes to strings. A new peak-starting cosine is a simple model of a change in sound. A [hammer hitting the bridge system](03a-fresh.md#back-to-the-hammer) has a different response.

Run `python3 transfer.py` for the samples, bounds and rivals. The decoder opens the two WAV files and never imports the generator.

## Nine readings of a strike

Take the sample at 1.25 seconds and four pairs about it, at multiples of $h=5850/24000$ seconds. This puts the first and last readings 1.95 seconds apart. Add the members of each pair. For the middle reading, add it to itself.

The $k$th sum on strike $i$ has the form

$$
z_{ik}=\sum_{j=1}^4 b_{ij} \cos(2\pi k h f_j)
      =\sum_{j=1}^4 b_{ij}T_k(x_j),\qquad x_j=\cos(2\pi h f_j).
$$

Here $T_k(\cos t)=\cos kt$. The two samples cancel the sine component about the chosen middle. All the unknown phases, levels and microphone gains are absorbed into four real numbers per strike. The middle need not be at a special phase.

Choosing the spacing matters. At 440 Hz we advance $107\frac14$ cycles per step. Across 439–441 Hz we stay strictly inside the same decreasing half-cycle of cosine. One $x$ therefore names just one frequency in the band. Without the band restriction there are many aliases.

Find a quartic

$$
P(x)=T_4(x)+\sum_{k=0}^3 c_kT_k(x)
$$

with the four unknown $x_j$ as roots. Multiplying $P(x_j)=0$ by $b_{ij}$ and summing over modes gives one equation per strike,

$$
z_{i4}+\sum_{k=0}^3 c_k z_{ik}=0.
$$

Four independent rows determine $c$. This is a version of [Prony's method in a Chebyshev basis](https://num.math.uni-goettingen.de/plonka/pdfs/general-Prony-revised-sw.pdf#page=11). Here the four passages supply the four equations.

### The strike we might have discarded

Try strikes 1 through 4. The calculation refuses to name four frequencies. In this example the three string velocities give at most three independent rows through a fixed path at a common delay. Rounding can make a singular system look invertible.

Now replace strike 4 with strike 5. The same kick went through a different path. This was the bad comparison in [the room study](02b-room.md). Here it provides a fourth independent view. The sums in counts are

| Strike | Twice the middle | Pair 1 | Pair 2 | Pair 3 | Pair 4 |
|---|---:|---:|---:|---:|---:|
| 1 | 3892 | 11402 | 4265 | −1952 | 1722 |
| 2 | 3526 | 15880 | 5200 | −10933 | 1732 |
| 3 | 6074 | 13015 | 123 | 581 | 1848 |
| 5 | 10432 | 12443 | 15468 | −321 | 5075 |

Every entry is uncertain by one count. Allow all of them to err at once. The resulting **enclosures** for every consistent fit are

| Mode | Frequency in Hz | Width in Hz |
|---|---|---:|
| Outer, flat | 439.1626 to 439.1628 | 0.0002 |
| Inner, flat | 439.7753 to 439.7762 | 0.0009 |
| Inner, sharp | 440.2238 to 440.2245 | 0.0007 |
| Outer, sharp | 440.8352 to 440.8361 | 0.0009 |

<details>
<summary>How to certify the endpoints without assuming the true frequencies</summary>

Write the measured table as $[A\ b]$. Let $B=A^{-1}$, $\hat c=-Bb$, and let $e$ bound the error in each table entry. For any possible true quartic,

$$
\|Ac+b\|_\infty\le e(1+\|c\|_1).
$$

Since $c-\hat c=B(Ac+b)$, put $\eta=e\sum_{ij}|B_{ij}|$. For $\eta<1$ we obtain

$$
1+\|c\|_1 \le R=\frac{1+\|\hat c\|_1}{1-\eta}.
$$

The same inequality with zero right-hand data rules out a null vector for any allowed true first four columns. Thus the true matrix has rank four. Under the signal model this requires four distinct visible modes. For strikes 1 to 4, $\eta$ is about 28.18. Using strike 5 in place of 4 gives $\eta\approx0.00250$ and $R\approx1.430$.

Put $t(x)=(T_0,T_1,T_2,T_3)(x)$. At any point,

$$
|P(x)-\hat P(x)|\le eR\|t(x)B\|_1.
$$

Search the frequency band for four changes between certified opposite signs. Refine on a 0.0001 Hz grid, skipping points whose sign is uncertain. Four disjoint changes exhaust the degree. The frequencies themselves are continuous.

[The code](../transfer.py) uses fractions. For the two samplers the relevant sine arguments have magnitude below 1.54. The degree-17 Taylor polynomial with the zero degree-18 term has remainder at most $1.54^{19}/19!$. Including the approximation to $\pi$ and rounding, the input error is below $10^{-12}$. The derivative of each $T_k$ on $[-1,1]$ is bounded by $k^2$, so add $16R$ times that input error to the sign test.

The fitted polynomial itself has four roots in these brackets. It describes a possible calibration exactly. The [joint calculation](05b-joint.md) shows why its four equations suffice for all 36 individual readings.

</details>

## Can any old mixture reach 24 counts?

Call the near and far differences $D_1,D_3$, later minus earlier. Both are 24. An old tone of absolute detuning $a$ Hz has sine coordinate

$$
u=\sin(2\pi a T),\qquad T=0.025\ \mathrm{s}.
$$

Its contribution to $(D_1,D_3)$ is $2b(u,3u-4u^3)$. The sign of the detuning can be absorbed into $b$. The sum of $|b|$ is bounded by $M$. The central sinusoid drops out.

**Pair rule.** For any one possible tuning, it suffices to check pairs of its modes. For a pair with sine coordinates $p\le s$, put

$$
c=\frac{1}{2-4(s^2-sp+p^2)},\qquad
L(p,s)=2\{4Mcsp(s-p)+\epsilon(1+2c)\},
$$

where $\epsilon=1/2$ count. Over the ranges used here, the largest equal difference attainable by continued ringing is exactly the largest $L$ over coexisting pairs. This holds for any number of old modes under the same amplitude budget.

<details>
<summary>Why a third or fourth mode cannot help the rival</summary>

For any $c\ge0$ take $W_c=(1+c)D_1-cD_3$. When both differences agree, $W_c$ is their common value. Write $g(u)=2u(1-2u^2)$. The upper bound for continued ringing at a fixed tuning is the largest of

$$
h_u(c)=2\{M|u-cg(u)|+\epsilon(1+2c)\}
$$

over its modes. It costs the rival nothing to put all the amplitude on one mode. Here $0.1\le a\le1$ Hz, so $Mg(u)>2\epsilon$. Each graph falls to its minimum at $c=u/g(u)$ and then rises. The minima occur in increasing order of $u$.

For two modes, balance the rising arm for $p$ against the falling arm for $s$. Equating $cg(p)-p=s-cg(s)$ gives the displayed $c$ and $L$. For a proposed level, the $c$ values putting each graph at or below that level form an interval. At the largest pair minimum all these intervals meet pairwise, so the largest left endpoint lies in every interval. One choice of $c$ works for that entire tuning.

To attain $L$, use sine coordinates $s$ and $-p$. Split amplitude $M$ between them with

$$
\alpha=\frac{2\epsilon+Mg(p)}{g(s)+g(p)}
$$

on $s$. Give the positive-time samples errors $(\epsilon,-\epsilon)$ in near-to-far order and reflect the errors oddly. The two positive readings agree by construction and equal $L/2$. Their negatives occur before the beat. Scaling this history, errors included, gives every smaller nonnegative difference. For a single mode use the same coordinate twice with opposite signs.

Thus the pair test is exact for the symmetric four readings. The choice of weights may depend on which tuning we are testing. No phase measurement of the old sound was granted.

</details>

## One allowance or four?

Let $f_j$ denote calibration frequencies and $f'_j$ target frequencies. Compare two rules for a drift allowance $\rho$.

- Each mode may move by $\rho$ individually, so $\max_j|f'_j-f_j|\le\rho$.
- The four modes share $\rho$, so $\sum_j|f'_j-f_j|\le\rho$.

Either rule allows each single mode the same range. They differ in what can happen together.

![The 50 millihertz triangle misses the region where two old modes can explain the target. The box with 50 millihertz on each axis reaches it.](../figures/drift.svg)

The diagram shows only the two flat modes moving down. The dots use the midpoints of the calibration intervals. The coloured boundary illustrates the two-mode calculation. The next table covers **all** pairs, both directions of movement and every calibration in the intervals, even combinations that might be impossible.

| Total motion allowed | Two inner modes | Two outer modes | One of each | New amplitude at least |
|---|---:|---:|---:|---:|
| 0 Hz | 2.010 | 2.280 | 20.286 | 3.714 |
| 0.050 Hz | 3.191 | 14.888 | 23.043 | 0.957 |
| 0.066 Hz | 3.756 | 19.574 | 23.978 | 0.022 |

The first three results are upper bounds on the old difference, rounded up in counts. Subtract the largest from 24. A fresh central cosine contributes $J$ to both differences, so the last column is a lower bound on $J$.

For two modes in one band it suffices to use the expanded band for both. For a mixed pair slice the possible inner detunings into closed intervals of width 0.0001 Hz. Deduct the least movement needed to reach each slice from the allowance for the outer mode. Enclose $s,p$ and $s-p$ separately. In the formula for $L$, replace $s^2-sp+p^2$ with $s(s-p)+p^2$. The result increases with each of the three nonnegative inputs $s,p,s-p$ treated separately. This covers every frequency between grid points.

### Hear the rivals

- **Clip 1** uses the two original flat modes with a fresh cosine of about 5.776 counts. A small central cosine is already present before the beat.
- **Clip 2** puts the flat modes 0.887 and 0.273 Hz below 440. Each has moved by at most 0.0498 Hz. They can make a difference greater than 25.61 counts without a new tone.
- **Clip 3** puts them 0.894 and 0.235 Hz below 440. Total motion costs at most 0.068 Hz. They can make more than 24.022 counts without a new tone.

Both rivals scale the pair construction down to 24. Their exact samples round to the required integers. All clips have 8 ms edge fades. Each is a different complete waveform. Only the four chosen target readings enter the decision.

### Why consider total motion?

In a mass-normalised model write the stiffness matrix in squared Hz. A change $d vv^\top$ with $v$ a unit vector moves all ordered eigenvalues in the same direction by [eigenvalue monotonicity](https://nhigham.com/2021/03/09/eigenvalue-inequalities-for-hermitian-matrices/). Their sum changes by the trace $d$. Hence their **total absolute change** is $|d|$. For several such changes use the triangle inequality. If all endpoint frequencies are at least 439 Hz, then

$$
\sum_j |f'_j-f_j|\le\frac{\sum_k |d_k|}{878}.
$$

This gives a physical route to a shared upper bound. We have not measured a stiffness budget. Allowing every motion inside that bound relaxes the mechanics. The old-only rivals demonstrate feasibility in the frequency model. A particular piano need not realise their motions.

## How much should we trust the result?

Raise the calibration error from half a count to eight counts, keeping the target error fixed. At 0.05 Hz total motion the upper bound becomes 23.707 counts, still below 24. At sixteen counts this calculation becomes inconclusive. A mode-specific decay, an extra instrument or a changed sample clock can break the assumed model. In particular, a band learned from an album cannot exclude an unmodelled singer in the disputed passage.

The [next calculation](05b-joint.md) asks what was lost when we saved four intervals instead of one joint fit. The difference is small enough that keeping track of arithmetic error matters.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Program](../transfer.py) · [Checks](../tests/test_transfer.py) · [Album puzzle](05-album.md) · [Index](../README.md)
