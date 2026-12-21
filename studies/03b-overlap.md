# Which string owns the unison?

[Listen to the mixture, then A and B alone](../audio/03-overlap.wav). Each clip lasts 1.5 seconds. Both strings sound at exactly 440 Hz. A starts louder. B fades more slowly. **When does B take over?**

Imagine a player stopping a string while another string keeps ringing through the same spectral peak. Following the peak might make the first string seem to last far too long. Throwing the peak away might leave us with no evidence for the stop.

Start with a simpler question about one moment. What do all explanations of the sound agree on? Open [the listening page](../listen.html) for a slider, or run `python3 dominance.py`. The calculation reads only the mixture.

![Each bar shows the full interval of possible margins. With known decay rates the short fit leaves six times ambiguous. The longer fit leaves just one.](../figures/overlap.svg)

At 550 ms a longer fit settles the answer. But allowing each voice a little more freedom can undo the gain. [One explicit rival](03b-overlap.md#how-two-strings-hide-a-transfer) changes B's share from 77% to 31% with less than three counts of root mean square error.

## What we measure

Call the real samples around the moment of interest $y$. In the central 2,048 samples apply a periodic Hann window and take the three Fourier bins nearest 440 Hz at 24 kHz. Call this operation $H$ and the result $z=Hy$. Store real and imaginary parts as six real numbers so ordinary dot products include phase. Use the unnormalised discrete Fourier transform.

Let $p$ be B's proposed contribution in those same bins. A useful rule is to stop trusting this band as a measurement of A when B accounts for at least half the following power sum,

$$
q=\frac{\|p\|^2}{\|p\|^2+\|z-p\|^2}.
$$

The residual $z-p$ includes noise and model error. Later we compare B with the actual modelled A as well. Neither convention divides by the power of the mixture, which can be very small under cancellation.

For $z\ne0$ define the margin

$$
m=\frac{\|p\|^2-\|z-p\|^2}{\|z\|^2}
  =\frac{2z^\top p}{\|z\|^2}-1.
$$

The sign tells us which side of half we are on. The numerical value of $m$ can lie outside the range of a power fraction. The important simplification is that a linear function of $p$ plus a constant suffices. This cancellation uses the threshold of one half.

## The exact finite-sample question

Suppose the two voices together have waveform $Ac$, where $A$ is a known matrix of sampled waveforms and $c$ contains unknown real amplitudes. Write $p=Pc$ for the part attributed to B in the measured band. Assume a total error allowance $\|y-Ac\|_2\le\epsilon$. This is a deterministic bound on a whole block. The errors can be coordinated.

With $\ell=2P^\top z/\|z\|^2$ the question becomes the range of $\ell^\top c-1$. Take any least squares solution $\hat c$, and put $r=\|y-A\hat c\|$.

1. If $r>\epsilon$, reject the assumed model or error allowance.
2. If $A^\top w=\ell$ has no solution, the margin can be arbitrarily positive or negative. A coefficient change invisible in the samples can change the answer.
3. Otherwise choose the solution $w$ of smallest norm. The **complete interval** of possible margins is

$$
\boxed{\quad m_0 \ \pm\ \|w\|\sqrt{\epsilon^2-r^2},
\qquad m_0=w^\top y-1.\quad}
$$

Report a strict winner only if the interval excludes zero. At a tie the original half-power rule would cut the band. Here we distinguish a tie from evidence that B leads.

### Proof

If $\ell$ is outside the row space of $A$, it has a nonzero component in the null space. Add any multiple of that component to a fit. The samples stay fixed.

Otherwise the minimum-norm $w$ lies in the column space of $A$. Least squares splits the squared error into $r^2+\|A(c-\hat c)\|^2$. Also $w^\top(y-A\hat c)=0$. The margin therefore changes by the dot product of $w$ with a vector of norm at most $\sqrt{\epsilon^2-r^2}$ in the column space. Both extreme vectors along $w$ are available. If $w=0$ the margin is constant.

Thus a decision can survive even if some individual coefficients are impossible to recover. For example, two identical columns assigned to A can trade amplitude without affecting B. An identical column shared between A and B is dangerous when it has a nonzero projection on the measured $z$.

For $N$ samples and $w\ne0$, the least RMS allowance admitting a tie follows immediately,

$$
\sigma_*=\frac{1}{\sqrt N}\sqrt{r^2+\frac{m_0^2}{\|w\|^2}}.
$$

This is a quantity to compare with a credible error floor when deciding whether to use a previously excluded harmonic. The code uses a [thin QR factorisation](https://see.stanford.edu/materials/lsoeldsee263/08-min-norm.pdf#page=8) and declines a numerically suspect rank. Silently deleting a weak direction can remove the very rival we need to test.

## The same frequency, with two clocks

For this experiment each voice has two columns,

$$
e^{-\gamma t}\cos(2\pi f t),\qquad e^{-\gamma t}\sin(2\pi f t).
$$

Time $t$ is relative to the centre of the block. Both voices have $f=440$ Hz. A has decay rate 4 per second and B has rate 1 per second. The four exponential nodes from the two radii and the two conjugate phases are distinct. Four consecutive noiseless samples already give an invertible Vandermonde system. Stability with finite errors is a different matter.

At elapsed time $u$ in seconds, the generated voices in counts are

$$
10\,000 e^{-4u}\cos(2\pi\,440u),\qquad
3\,500 e^{-u}\cos(2\pi\,440u+0.3).
$$

The listener gets the rates and frequencies. Initial strengths and phases are withheld. The mixture is rounded to 16-bit samples. The 8 ms fades at both ends stay outside the fits. We allow **25 counts RMS**, deliberately much larger than rounding alone. No artificial noise is added. Each time is evaluated separately.

At 550 ms, both fits score precisely the same middle frame. The longer fit uses more surrounding sound on both sides and assumes uninterrupted decay throughout.

| Samples in the fit | Margin at best fit | Half-width | First tie, RMS counts |
|---:|---:|---:|---:|
| 2,048 | +0.29653 | 0.31113 | 23.83 |
| 8,192 | +0.29648 | 0.08364 | 88.61 |

The two best fits almost agree. Only the longer block forces a winner at the chosen tolerance. A new attack inside the longer block could invalidate that comparison.

**What if we know both rates but forget which string has which?** Exchange the labels. Every mixture sample stays the same. The long fit now favours the other string. This is a concrete reason to keep the association of decay rate with string when learning a model from other music.

## How two strings hide a transfer

To allow for a changing sound, give both the sine and cosine coefficients a free slope in time. In complex notation each voice becomes

$$
\operatorname{Re}\{(a+bt)e^{\lambda t}\},\qquad
\lambda=-\gamma+2\pi i f.
$$

Even with fixed $\lambda$ the extra freedom has a cost. Try moving a complex amplitude $C$ from one string to the other. Set $s=(\lambda_B-\lambda_A)t$. Add the real parts of the following two changes,

$$
\Delta A=C e^{\lambda_A t}(1+s/2),\qquad
\Delta B=-C e^{\lambda_B t}(1-s/2).
$$

At the centre the two changes cancel exactly. Over the whole block the total change is the real part of

$$
C e^{\lambda_A t}\left[1+s/2-(1-s/2)e^s\right]
=C e^{\lambda_A t}\frac{s^3}{2}\int_0^1 v(1-v)e^{vs}\,dv .
$$

Integrate by parts twice to check the identity. The bracket starts at $s^3/12$. Without the slopes it would be $1-e^s$, starting at $-s$. The exchange therefore changes each voice substantially while its effect on the mixture can shrink **cubically** in the product of block duration and separation of the complex rates.

There is a length trade-off here. Very short blocks make a local linear envelope plausible. They also make it especially easy for two such envelopes to hide a transfer.

### Check it without solving a least squares problem

At 550 ms set $C=800$ counts, real. Now $s=3t$. The change adds $800(1+1.5t)e^{-4t}\cos(2\pi\,440t)$ to A and subtracts $800(1-1.5t)e^{-t}\cos(2\pi\,440t)$ from B. Apply these to the generated signals on the block only.

| Explanation of the same 8,192 samples | RMS mismatch in counts | B versus residual | B versus actual A |
|---|---:|---:|---:|
| Original voices | 0.289 | 76.78% | 76.78% |
| Exchanged voices | 2.768 | 30.86% | 30.86% |

Both fit comfortably within 25 counts RMS. On the 2,048-sample block the exchanged voices miss by only 0.291 counts RMS. These figures compare with the rounded mixture. The RMS allowances permit errors larger than half a count at individual samples.

Add both slope columns per voice to the matrix and repeat the exact calculation. The first tie now occurs at **0.2893 counts RMS** for the short fit and **0.6178** for the long one. A least squares split alone can conceal the ambiguity.

### How much freedom is too much?

Bound the Euclidean norm of each voice's two slope coefficients by $L$ counts per second. This is extra slope on top of the specified exponential decay. Keep the original, constant-coefficient dual $w$. Let $A_j$ denote the two columns for voice $j$ and $S_j$ those columns multiplied by time in seconds. Put $h=2H^\top z/\|z\|^2$.

A lower bound on the margin for every such fit is

$$
m_0-\epsilon\|w\|-L\left(\|S_A^\top w\|+\|S_B^\top(h-w)\|\right).
$$

To see this, substitute the two sloped voices and the error into $w^\top y$. The constant components cancel against the desired score by the defining equations for $w$. Bound each remaining dot product by the product of the norms.

At 550 ms in the long fit the lower bound is positive at $L=487$. At $L=488$ we can actually change the decision. Point the slopes against the two signed margin gradients. Subtract those slope contributions, fit the remaining constant components and spend the remaining error allowance along $w$. Keep the **original** measured $z$ in the score. [The implementation](../dominance.py) leaves a little numerical slack. The resulting pair gives

- **49.981%** to B against the measured residual,
- **50.637%** to B against the actual A in this explanation.

The measurement error belongs to the residual in the first calculation. It can change a close decision. The 487–488 bracket concerns the residual rule in this particular block. Its value depends on the recording gain, the block and the assigned rates.

## Uncertain pitch and damping

Now return to pure exponentials. Allow each frequency to vary continuously by 0.01 Hz and each rate by 0.02 per second, independently. Keep the association of the faster rate with A. These are assumed tolerances for the example. A separate calibration would have to justify them.

| Centre | Exact parameters | Uncertain, B versus residual | Uncertain, B versus actual A |
|---:|---|---|---|
| 250 ms | A | A | A |
| 300 ms | A | Open | Open |
| 350 ms | Open | Open | Open |
| 400 ms | B | Open | Open |
| 450 ms | B | B | Open |
| 500 ms | B | B | B |
| 550 ms | B | B | B |

The long fit is used throughout. For exact parameters the interval is attained. With uncertain parameters the following bounds are conservative. **Open** in those columns means the bound does not settle the question. It need not mean two opposite answers exist.

<details>
<summary>Covering a continuous range of frequencies and rates without a grid</summary>

Write $\delta_f,\delta_\gamma$ for the two tolerances, $d=\sqrt{(2\pi\delta_f)^2+\delta_\gamma^2}$, and $E_j(t)=\exp(-\gamma_j t+\delta_\gamma |t|)$. A change in either complex rate is at most $d$ in modulus. Integrating the derivative of the exponential along the straight segment to the changed rate gives

$$
\|\Delta A_j\|_F\le L_j=d\sqrt{\sum_t t^2 E_j(t)^2}.
$$

One complex exponential supplies exactly the two real columns. Let $Q$ be the Frobenius norm of the nominal least squares inverse $A^+$, and put $L_*=\sqrt{L_A^2+L_B^2}$. For any feasible coefficient vector $c$ under the changed parameters, apply $A^+$ to $y=Ac+\Delta A c+e$. Since the nominal columns have full rank,

$$
\|c\|\le C_*=\frac{\|\hat c\|+Q\epsilon}{1-QL_*}
$$

when $QL_*<1$. Otherwise this bound abstains. No bound on the initial loudness was supplied.

Set $a_A=w$ and $a_B=w-h$. Keep the signed first derivative of each projected exponential and bound the Taylor remainder. With $t a_j$ denoting entrywise multiplication,

$$
B_j=d\|A_j^\top(t a_j)\|+
\frac{d^2}{2}\sum_t |a_j(t)|t^2 E_j(t)
\quad\Longrightarrow\quad
\|\Delta A_j^\top a_j\|\le B_j.
$$

Hence every feasible residual margin lies within $\epsilon\|w\|+C_*\sqrt{B_A^2+B_B^2}$ of $m_0$. The code requires a compatible nominal fit, so the uncertainty set is nonempty.

For the separate-voice comparison write $z=x+p+\eta$ with $x$ the true A bins and $\eta=He$. The separate-voice margin differs by $(2x^\top\eta+\|\eta\|^2)/\|z\|^2$. By Parseval and conjugate symmetry the operator norm of $H$ is at most $K=\sqrt{2048/2}$. The Hann weights have magnitude at most one and none of the three bins are DC or Nyquist. Use $\|\eta\|\le K\epsilon$ and $\|x\|\le C_*(\|HA_A\|_F+K L_A)$ to enlarge the radius accordingly.

</details>

## What a listener might keep

For a crowded harmonic, save the allowed voices, their association with strings, the error allowance and the range of the decision. A run of undecided frames is a gap in evidence. Treating the first one as the permanent end of a track can lose the only later evidence that a string stopped.

The [next experiment](03c-contact.md) keeps the other string ringing and puts an unknown change of damping inside the block. Which stop times can reproduce every sample? Does a second partial with the same stop time remove the ambiguity of the first one? This study assumes uninterrupted decays and supplied modes. It estimates neither a stop time nor the number of strings.

The numerical examples use floating point. The [tests](../tests/test_dominance.py) construct both endpoint waveforms and remeasure their Fourier bins independently. Machine roundoff is not enclosed. A separate synthetic double-stop experiment on the dobro motivated the question. This example uses a new two-tone signal and a real time-domain fit.

*Research note developed with OpenAI Codex. Independent checks and counterexamples are welcome.*

[Program](../dominance.py) · [Audio](../audio/03-overlap.wav) · [Four readings](03a-fresh.md) · [Album constraints](05b-joint.md) · [Index](../README.md)
