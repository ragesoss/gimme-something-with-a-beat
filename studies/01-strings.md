# 1 · Three strings and a missing fundamental

A pianist plays A4. Three strings vibrate. The microphone gives you three perfectly resolved frequencies in each of the third, fifth and seventh partials. Someone has cut out the rest of the spectrum. Can you tell whether the middle of the three first partials was sharp or flat of 440 Hz?

[Hear the nine surviving tones](../audio/01-upper.wav) · [Compare the missing fundamentals](../audio/01-first.wav) · [Ask for the second partial](../audio/01-second.wav)

## Turn a string into a line

Use a stiff, **uncoupled** string model. For string $i$ and positive integer order $h$, write

$$
f_{i,h}=h F_i\sqrt{1+B_i h^2}.
$$

$F_i$ is the ideal flexible-string parameter. Its actual first partial is $F_i\sqrt{1+B_i}$. The two make different tuning targets.

Set $x=h^2$. After dividing out the harmonic number and a reference of 440 Hz, the squared frequency is affine in $x$. Use a common reference line to magnify small differences.

$$
\left(\frac{f_{i,h}}{440h}\right)^2
=1+\frac{4(x-1)+d_i(x)}{10\,000}.
$$

For tuning A choose the following deviations. For tuning B change the sign of every deviation.

$$
d_1=-12+(x-1)/4,\quad
d_2=-3+3(x-1)/8,\quad
d_3=15-5(x-1)/8.
$$

In both cases the **full** lines have positive intercept and positive slope. If the full line is $a+bx$, take $F_i=440\sqrt a$ and $B_i=b/a$. Thus both tunings belong to the model.

![The three lines in each panel hit identical triplets at orders 3, 5 and 7. Their open circles at order 1 differ.](../figures/strings.svg)

| Order | Tuning A, sorted deviations | Tuning B, sorted deviations |
|---|---|---|
| 3 | −10, 0, 10 | −10, 0, 10 |
| 5 | −6, 0, 6 | −6, 0, 6 |
| 7 | −15, 0, 15 | −15, 0, 15 |
| 1 | −12, −3, 15 | −15, 3, 12 |

**Even the sign of the middle pitch is undecided.** The three first partials have the same mean and variance in these transformed coordinates. Their products have opposite signs. Give the nine surviving tones identical amplitudes and phases in frequency order and the two recordings agree sample for sample.

## One number from a fourth order

For each observed order construct the monic polynomial with the three deviations as its roots.

$$
P(x,z)=\prod_{i=1}^3 (z-d_i(x))=z^3-c_1(x)z^2+c_2(x)z-c_3(x).
$$

A permutation of the roots changes none of the coefficients. Each $c_j$ is a sum of products of $j$ affine functions, so its degree is at most $j$. Three complete rows already determine $c_1$ and $c_2$. To recover $c_3$ we need only **the product of the three transformed deviations** at any fourth distinct order.

Interpolate, then evaluate at $x=1$. The two answers are $z^3-189z-540$ and $z^3-189z+540$. Their roots give the missing rows. This recovers an unordered triple, with repetitions counted. A physical left-to-right assignment would need another observation.

For $m$ strings the same argument gives sufficiency of $m+1$ complete distinct orders. The example proves failure for the particular three orders above. The general reconstruction principle belongs to the [Rényi–Heppes projection problem](https://arxiv.org/abs/2201.07628).

## Try to break it

1. **By hand.** At order 2 the deviations for A are $-45/4,-15/8,105/8$. Which single comparison separates A from B? Would that comparison recover an arbitrary unknown triple?
2. **With error.** Allow each measured deviation to move by at most $\eta$. Find the smallest $\eta$ at which the two second-order rows can give the same measurement. Then allow *all* candidate tunings, including nearly coincident roots. Bound the error on the middle pitch.
3. **With missing peaks.** Give the reader only two of three values in each row, with no string labels. What visibility condition permits recovery? Consider a string missing at every order before counting equations.

The extra product is an algebraic observation. A short waveform need not yield it accurately. [Study 3](03-duration.md) starts that question.

[Check the arithmetic](../examples.py) · [Next · What the bridge conceals](02-bridge.md) · [Index](../README.md)
