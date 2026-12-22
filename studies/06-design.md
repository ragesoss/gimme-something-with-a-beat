# 6 · One more note

A pianist is leaving. You can ask for one more second of playing. Would you use it on the part of the piano you know least about?

[Listen to three possible requests](../audio/06-probes.wav) · [Recover the setup](05-album.md)

## What should the last second buy?

Take keys B and C from the previous study. Together they give 879 and 881 Hz. In the disputed passage one key alone gave 881 Hz. The question is whether C was struck. A bass resonance elsewhere on the piano has four possible frequencies, 109, 110, 111 or 112 Hz, independent of the assignment to B and C.

Give the eight possibilities equal probability. Suppose the frequency reports are exact, the tuning stays fixed and all three requests cost one second. Choose before looking at the table.

| Request | Distinct reports | Information about the whole setup | Worst number of possible answers to “was it C?” |
|---|---:|---:|---:|
| Play the bass alone | 4 | 2 bits | 2 |
| Play C alone | 2 | 1 bit | 1 |
| Play B and C together again | 1 | 0 bits | 2 |

The bass splits eight possibilities into four equal pairs. Each pair contains both answers. Playing C divides the possibilities into two groups of four. Every member of each group gives the same answer. The WAV illustrates the three choices on the setup with a 111 Hz bass and C low.

## Make the objective explicit

Let $\Omega$ be a finite set of possible setups, $a(\omega)$ the answer of interest, and $g_p(\omega)$ the observation produced by request $p$. An answer is determined exactly when it is constant within every nonempty group giving the same observation. Equivalently, every pair with different answers must be separated by the request.

For a uniform prior and deterministic observations, a group of size $k$ leaves $\log_2 k$ bits of uncertainty about the setup. The mean gain is the average, over setups, of $\log_2(|\Omega|/k)$. The two rankings in the table come from different objectives.

For several fixed requests, give each request the set of disagreeing pairs it separates. A successful list covers all such pairs. This turns the minimum-cost, nonadaptive, exact problem into weighted set cover. It also gives an impossibility check. A pair missed by **every** available request cannot be settled by any sequence of them if the setup remains fixed.

## A margin for real measurements

Let a request now give a vector corrupted by an additive error of norm at most $\epsilon$. For finite $\Omega$ and noiseless vector predictions, define

$$
s(p)=\min_{a(\omega)\ne a(\omega')} \|g_p(\omega)-g_p(\omega')\|.
$$

The request guarantees the answer exactly when $s(p)>2\epsilon$. The triangle inequality separates the allowed balls above that threshold. Otherwise the midpoint of a closest disagreeing pair fits both explanations. For the isolated C reported in hertz, the gap is 2 Hz. Even an error bound of exactly 1 Hz permits an ambiguous report of 880 Hz.

In [One more bar](06a-one-more-bar.md), the drummer can slip by one beat on every request. Giving one player a different part separates all the histories that an exact repeat can miss.

## Try designing a better experiment

- Compare a fixed pair of requests to two adaptive requests, where the pianist hears the first answer before choosing the second. Find a small example where adaptivity saves one strike in the worst case.
- Replace a frequency report by the finite samples of [Study 3](03-duration.md). Bound the margin with unknown gain, phase and decay. What happens if an allowed strike is arbitrarily quiet?
- Instead of the isolated key, allow a duet known to excite a coupled mode. Decide which observation would reduce the worst remaining tuning error over **all** strings, then compare it with the request most useful for one disputed chord.

For a wider view of choosing observations under different objectives, see [Huan, Jagalur and Marzouk on optimal experimental design](https://arxiv.org/abs/2407.16212).

[Check the partitions](../examples.py) · [Research notebook](../NOTEBOOK.md) · [Index](../README.md)
