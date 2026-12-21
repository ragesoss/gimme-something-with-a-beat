# 2 · What the bridge conceals

You hear two resonances at 439 and 441 Hz. Could the underlying strings be tuned in perfect unison?

[Hear the two returns from a symmetric excitation](../audio/02-return.wav). The first sounds steady and the second pulses. Both instruments have exactly the same pair of normal frequencies.

## Two instruments

Let $q$ be the displacements of two unit masses. Work in squared hertz, so that displacement evolves according to $\ddot q=-(2\pi)^2 Kq$. Use a lossless spring between them.

$$
K=193601 I+176
\begin{pmatrix}u+g&-g\\-g&v+g\end{pmatrix}.
$$

Removing the joining spring means setting $g=0$ while keeping $u,v$ fixed. This defines the **uncoupled** tuning in this model. Muting a real neighbour can change the boundary conditions differently.

| Instrument | $u$ | $v$ | $g$ | Separation before coupling, in units of 176 Hz² |
|---|---:|---:|---:|---:|
| A | −5 | −5 | 5 | 0 |
| B | −7 | 1 | 3 | 8 |

The small matrices have trace zero and determinant $-25$. Both have eigenvalues $-5,5$. The full eigenvalues are $192721=439^2$ and $194481=441^2$. So perfect tuning and unequal tuning are both compatible with these frequencies.

There is a continuum of answers. In the small matrix the centre is $m=(u+v)/2+g$ and half the gap is

$$
r=\sqrt{((u-v)/2)^2+g^2}.
$$

Every $0\le g\le r$ gives a candidate pair $m-g\pm\sqrt{r^2-g^2}$, subject to positive physical squared frequencies.

## Could an entire album help?

Suppose a single sensor sees both modes with nonzero gain. Allow arbitrary initial position and velocity for each strike. Each normal coordinate supplies a cosine and a sine with freely chosen coefficients. Divide the desired output coefficients by the corresponding sensor gain, then transform the initial state back into string coordinates. Thus **every** finite list of free responses from A is attainable on B and conversely. Additional performances with those freedoms cannot distinguish them. A sensor reading the first coordinate sees both modes in this example.

A hammer that contacts both strings in a repeatable way might remove just that freedom.

## One controlled observation

Change the experiment. Release from rest at $q(0)=e=(1,1)/\sqrt2$ and measure $e^Tq(t)$. Let $w$ be the cosine coefficient of the low mode. Orthogonality gives coefficients $w,1-w$ equal to squared projections of $e$ onto the two eigenvectors. Write $M=(K-193601 I)/176$.

$$
e^T M e = w(m-r)+(1-w)(m+r)=(u+v)/2.
$$

Hence $g=r(2w-1)$. Given both frequencies and this coefficient, the unordered pair above is determined. Here $w=1$ on A and $w=0.8$ on B. The WAV plays these two returns with edge fades.

There is a catch on A. The symmetric return alone hides the high mode completely. The premise that both frequencies are known must come from somewhere else.

## Three strings

[Can the hammer hide a different tuning?](02a-three-strings.md) Add a moving bridge, keep the four resonances fixed and vary how evenly the hammer meets the strings. Two different tunings can give identical motion, even when every string receives a positive impulse.

## Questions to take away

- How tightly must the hammer direction and sensor weights be known to distinguish A from B? Give a worst-case bound on $|u-v|$ when $w$ is uncertain near 1.
- For three strings and a single bridge coordinate, which combinations of measured mode weights recover an unordered tuning? Construct an invisible mode.
- If each strike has unknown strength but a fixed direction, can ratios across modes replace calibration? What diversity of directions helps?

This spring is a calculation about inference. [Weinreich’s account of slightly mistuned piano strings](https://www.speech.kth.se/music/5_lectures/weinreic/mistuned.html) explains why the distinction matters on a piano, including effects left out here such as different decay rates.

[Reproduce the pair](../examples.py) · [Next · Ten short notes](03-duration.md) · [Index](../README.md)
