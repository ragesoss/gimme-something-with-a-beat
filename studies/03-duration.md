# 3 · Ten short notes

You have two seconds of A4. Would you rather have one sustained note or ten separate notes of 200 ms each? A rival tuning puts the line at 440.25 Hz instead of 440 Hz.

[Hear what the rival leaves behind](../audio/03-residual.wav). First it gets one amplitude and phase for the long tone. Then it gets ten fresh attempts. Both residuals use the same playback gain.

## The best possible wrong fit

Use a complex tone of unit modulus sampled at rate $R$. This grants access to both quadratures. Take $N$ consecutive samples. The rival can choose one complex coefficient $b$, allowing any amplitude and initial phase. After removing the common rotation, its least possible fraction of unexplained energy is

$$
E_N(\Delta)=\min_b \frac{1}{N}\sum_{k=0}^{N-1}
|1-b\exp(2\pi i\Delta k/R)|^2 .
$$

Rotate each difference back by the rival phase. The best constant is the average of the resulting unit phasors. Subtracting that average leaves variance equal to one minus its squared magnitude. Sum the geometric progression to obtain

$$
E_N(\Delta)=1-\left(\frac{\sin(\pi N\Delta/R)}{N\sin(\pi\Delta/R)}\right)^2.
$$

At an integer multiple of $R$ the sampled tones coincide, so use zero. Shifting a block in time rotates its average without changing its magnitude. With ten independently fitted equal blocks, the total energy fraction therefore equals that for a single short block.

| Observation at 24 kHz | Samples per fit | Complex gains fitted | Residual energy at 0.25 Hz |
|---|---:|---:|---:|
| One sustained A | 48,000 | 1 | 59.4715% |
| Ten short As | 4,800 | 10 | 0.8198% |

The short-note model can hide most of the frequency error in a new phase at each attack. The audio plays the real part of these complex residuals with 8 ms fades at block edges. The numbers use the original complex samples without fades. They measure separation between hypotheses, **not** the probability of a listener answering correctly.

## What exactly did we lose?

Near zero mismatch a Taylor expansion gives

$$
E_N(\Delta)=\frac{\pi^2(N^2-1)}{3R^2}\Delta^2+O(\Delta^4).
$$

For $m$ equal blocks the ratio of long to short quadratic coefficients is $(m^2N^2-1)/(N^2-1)$, about $m^2$ for large $N$. If all blocks belong to one continuous tone with known sample times and a shared phase law, the ten cuts cost nothing. Concatenate the observations and fit a single coefficient.

For arbitrary sample times $t_k$ and known positive weights $p_k$ summing to one, averaging the same phasors gives the exact weighted error

$$
1-\left|\sum_k p_k e^{2\pi i\Delta t_k}\right|^2.
$$

Its quadratic coefficient is $4\pi^2$ times the weighted variance of the sample times. With a free phase and gain per block, the between-block part of that variance disappears. This tells us precisely what connecting the phases would buy near zero mismatch.

## Did the phase actually reset?

A sustained tone with a slightly different frequency can leave a residual that looks like a fresh note. [Four readings around the beat](03a-fresh.md) give a sharp limit in a model with real samples, a whole band of old tones and a new tone starting at its peak. The same calculation shows why a test for a hammer strike needs careful timing.

[Which string owns the unison?](03b-overlap.md) gives two tones different decay rates. The same three Fourier bins are scored using 85 ms and 341 ms of surrounding sound. When can a listener assign the louder voice even if the pitches coincide?

## Open experiments

- Give the long note an exponentially falling envelope. Restart the short notes at full strength. Compare at fixed elapsed time and at fixed total energy. Which comparison best suits a pianist economising on practice time?
- Allow each new phase to differ from the predicted one by at most $\alpha$. Bound the minimum residual as a function of $\alpha$. Can a record of phase *intervals* suffice?
- Add a second, almost coincident tone with an unknown complex amplitude. For finite real-valued microphone samples, which parameter combinations remain stable as the separation tends to zero?

The classical statistical problem of estimating a sinusoid in noise is treated by [Rife and Boorstyn](https://doi.org/10.1109/TIT.1974.1055282). Here the deterministic minimisation makes the freedom in the rival explanation explicit.

[Check the sums](../examples.py) · [Next · The same piano twice](04-drift.md) · [Index](../README.md)
