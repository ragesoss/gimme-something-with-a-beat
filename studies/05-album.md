# 5 · An album of experiments

**Can two identical clips of different chords tell us more than two copies of the same chord?**

[The target](../audio/05-target.wav) has a low line and then a high one. [The other two tracks](../audio/05-duets.wav) each have the same pair of lines sounding together. The two duets are digitally identical. What matters is which keys the musician played.

## A piano with three keys

Imagine that the only band we can measure is near 880 Hz. Use one line per key.

| Key | Label | Line in the band |
|---|---|---|
| A3 | A | Fourth partial |
| A4 | B | Second partial |
| A5 | C | First partial |

Every key has a permanent sign. A minus sign puts its line at 879 Hz, a plus at 881 Hz. Each key can have either sign independently. We know which keys occur in the duets and the first target event, perhaps from a score. The last event is disputed. Assume no other source can make a line and exactly one key sounds in each solo event.

The target starts with A alone at 879 Hz. Then **either B or C** gives 881 Hz. On another track A and B together give both lines. On a third track B and C together give both lines.

Stop here and try to name the last key. Then remove either duet.

## The calculation

The two duets imply $A\ne B$ and $B\ne C$. With only two signs this forces $A=C$. Both $(-,+,-)$ and $(+,-,+)$ are possible before hearing the target. **Each individual key still has its entire original range.** Keeping just three lists of possible pitches discards everything the other tracks taught us.

A is low on the target. Therefore C is low and B is high. The last note was B.

| Evidence beside the target | Surviving (tuning, last key) pairs | Possible last keys |
|---|---:|---|
| None | 4 | B or C |
| AB alone | 3 | B or C |
| BC alone | 2 | B or C |
| AB and BC | 1 | B |
| AB twice | 3 | B or C |

The smallest fact needed from this pair of duets for the stated target is that A and C agree. A recipient needing to answer a different question may need more. If the labels of the duets are lost, two performances of AB also fit the samples. The recording alone cannot supply the missing labels here.

## What if one string moved?

Keep the two duet tracks on $(-,+,-)$. Raise C alone to plus for the target and let C give the high line. All three files are unchanged. Unconditional transfer now makes a confident error. Even a perfect check that the proposed explanation fits all the samples would miss it.

## A continuous version to work on

Fix an interpretation $h$ of the target. Let $T_h$ contain all its compatible tunings. For each other track let $D_j$ contain the tunings compatible with *some* performance allowed there. Assume nonempty compact sets in a common metric space and allow each other track to move independently within distance $\rho$ of the same target tuning.

$$
r_h=\min_{p\in T_h}\max_j\min_{q\in D_j}d(p,q).
$$

Then $h$ survives exactly when $\rho\ge r_h$. For necessity, any common explanation supplies every required neighbour. For sufficiency, take a minimising $p$ and the nearest point in each $D_j$. Compactness ensures the minima exist. A shared unknown microphone or tuning episode would require additional shared variables.

There is a subtle trap. Reversing the outer minimum and maximum lets each track choose a different target piano. With both duets and the wrong answer C, each duet separately admits that answer. In the discrete metric (distance one for unequal tunings), the reversed expression is zero while $r_C=1$.

## A continuous example with sound

In [Forty samples and a disputed note](05a-transfer.md) the other tracks give four intervals of possible resonant frequencies. [Two possible frequencies that cannot go together](05b-joint.md) uses the same observations to recover a joint constraint. A reader with only the separate ranges can put together a piano that could never have made the calibration recordings.

## Questions

- In the two-sign problem, which summaries suffice for **every** possible future solo anchor and disputed note? Try connected components with relative signs. What changes with a third pitch?
- Construct a continuous family for which each separate track admits an interval of possible target tunings yet the joint threshold is positive. Can a small subset of tracks certify the threshold?
- How many correctly identified notes per track are enough if the other chord labels are latent? State what is known about repertoire, repeated passages and retuning before counting data.

[Enumerate every possibility](../examples.py) · [Next · One more note](06-design.md) · [Index](../README.md)
