# Was that another pick?

A dobro slides up a whole tone towards D4. A low D keeps ringing. During the slide the player might pick either string, hammer onto the landing pitch or simply let the slide continue.

First predict what all four would sound like from the opening of the passage. **Which differences between the predictions should we measure as the rest comes in?**

[The synthetic experiment](../research/slide_transfer.py) · [When to choose a reading](03r-buffer.md)

## A right answer with the wrong time

Start with 256 generated hammer-ons. Give the listener the shape of the approaching slide. Ask it to name the action and place it within a quarter of a millisecond. That tight tolerance serves to expose failures of phase prediction.

| Difference between the two simulated strings and the listener's model | Hammer identified | Hammer timed |
|---|---:|---:|
| First partials shifted by one cent in opposite directions | 256 | **64** |
| Stiffness parameters shifted by 15% in opposite directions | 256 | 256 |
| Decay rates shifted by 10% in opposite directions | 256 | 256 |

Each row changes one thing. Both listeners below give these same counts. They can recognise the motion very reliably here while assigning it to the wrong instant.

One explanation is visible in the phase. A frequency error of $\delta f$ sustained for time $T$ adds $T\,\delta f$ turns. Delaying a step in frequency of size $\Delta f$ by $h$ seconds loses $h\,\Delta f$ turns after the step. One error can hide the other. Even a small tuning error can imitate a large timing change when the step is small. This calculation describes an ideal step. The experiment uses a moving pitch and a two-millisecond transition.

## Three readings per proposed time

Listen to the first 90 ms. Fit the strengths and phases of the modes of both strings. Use the fit to predict the remaining waveform $p_0$ if the slide continues. For each proposed time make three more predictions. Let $p_j$ be one and $d_j=p_j-p_0$.

The change in squared error on the observed tail $y$ is exactly

$$
\|y-p_0\|^2-\|y-p_j\|^2
=2\langle y-p_0,d_j\rangle-\|d_j\|^2 .
$$

Only $\langle y,d_j\rangle$ needs any new evidence. Take that weighted sum as samples arrive. The hammer prediction changes with the incoming vibration. The two fresh picks add specified oscillations, so their weights can be prepared as soon as we have an instrument setting and a time. Compare all the gains with zero, the score for continuing to slide.

This gives exactly the same ordering as comparing every predicted waveform in full. It works for any family of complete predictions fixed before hearing the tail. Refitting the strength of a new attack on the tail would be another problem.

For comparison, keep the same number of fixed readings for a given instrument setting. We choose the principal components of the prediction differences under the expected distribution of starting phases. Project the recording and the predictions into that space and compare there. These directions minimise average squared loss of the modelled differences. That objective can favour a loud distinction over a more important quiet one.

The counts below give the two listeners in the order **prediction differences / fixed components**. Both do the same initial calibration and use the same possible actions, times and score window. We count only the additional sums on the tail. With calibration inferred, even the fixed components depend on the estimated instrument, but they do not depend directly on the fitted starting phases.

## A millisecond can hide a pick

Take 256 openings and follow each with all four actions, including doing nothing new. The listener hears the opening through 90 ms and scores the sound from 120 to 210 ms. Give it the correct instrument parameters for now.

| Actual time | Proposed times in ms | Extra sums | Action correct out of 1,024 | Action and time correct |
|---|---|---:|---:|---:|
| 120 ms | 120 | 3 | 1,024 / 1,024 | 1,024 / 1,024 |
| 119 or 121 ms | 120 | 3 | 512 / 512 | 256 / 256 |
| 119 or 121 ms | 119, 120, 121 | 9 | 1,024 / 1,024 | 1,024 / 1,024 |

With the clock off by a millisecond **both readers missed the correct string on every new pick**. The prediction differences mistook all 512 for continued slides. Even the full waveform comparison fails that way with the same predictions. A pick produces several partials with a common time origin. Moving that origin changes their phases by different amounts.

The combined score counts an unchanged slide as correct without a timing condition. A change needs both the correct action and a time within 0.25 ms, inclusive.

## The instrument between two settings

Now put every event **between** the trial times. Use offsets of $-0.75,-0.25,0.25,0.75$ ms about 120 ms. Test three times spaced 1 ms apart or five spaced 0.5 ms apart, covering the same range. Both give a nearest proposal 0.25 ms away. The five-time test has two equally near choices for each event.

The listener has eight candidate instruments. The actual instruments are halfway from the central setting to these eight. The openings and disturbances are identical across the rows.

| Instrument used by the listener | Times | Action correct | Action and time correct |
|---|---:|---:|---:|
| Central setting | 3 | 1,001 / 987 | 809 / 795 |
| Best of eight on the opening | 3 | 1,009 / 989 | 836 / 801 |
| Central setting | 5 | 1,023 / 1,023 | 831 / 831 |
| Best of eight on the opening | 5 | 1,022 / 1,022 | 842 / 838 |
| One continuous correction from the opening | 5 | 1,024 / 1,024 | 1,024 / 1,024 |

With five times and the centre setting the listeners got every hammer-on right as an action. They missed the timing on 192. We varied tuning, stiffness and decay separately to make the opening table.

The continuous correction estimates how far the nominal instrument should move. Start at the centre. Let $C$ contain the mode columns on the opening, $u$ be their least-squares coefficients and $P$ remove those columns. For an instrument parameter $q$, form

$$
g_q=P\,\frac{\partial C}{\partial q}u .
$$

Refitting the amplitudes can absorb any change inside the original column space. The projection retains the change that still needs explaining. Fit the opening residual with the $g_q$ together, take one step within the allowed parameter ranges and refit the coefficients. The experiment estimates each derivative by a symmetric difference at offsets of 0.01 in the scaled parameter.

### What if both strings go sharp?

Repeat the five-time test after sharpening **both** strings by another cent. Initially the correction can tune the strings only in opposite directions. It gets 1,021 actions right but just 829 joint answers. Hammer timing falls back to 64 out of 256.

Allow one more derivative for a shared pitch shift. Both listeners recover 1,024 joint answers. The useful coordinates here are the change in tuning they share and the change in their separation. A [joint tuning model](05b-joint.md) must allow the motions that actually occurred.

## What the experiment suggests for Ugly Duckling

Carry the slide and competing attacks on the same clock. Estimate the common tuning and string separation before turning a phase discrepancy into an onset correction. Score a small neighbourhood of times for each proposed action. Keep the action and the timing verdicts separate when reporting uncertainty.

The strongest gain here came from improving the predictions. The adaptive readings preserved every relative waveform score and sometimes beat the chosen fixed basis at a small reading budget. Once the predictions were good, the fixed basis often matched the decisions. Keep that baseline. Neither the count of readings nor this experiment measures the running cost of a live implementation.

For a harder test, let the incoming slide itself be uncertain. Add missed neighbours, several pick strengths and contact sounds. Make a hammer and a new pick arrive at the same post-event vibration. A listener that lost the transient then has to allow both histories.

<details>
<summary>What was generated and what the listener was told</summary>

* Each case is a mono array at 24 kHz. A D3 ring begins at zero. The upper string begins at 30 ms two semitones below D4. Between 65 and 155 ms its offset in cents moves to zero along $3s^2-2s^3$. A hammer takes the remaining offset to zero over 2 ms with continuous phase. A new pick adds a separately timed vibration on the specified string while the other vibrations continue.
* For the low and high strings take ten and five modes respectively. With first frequency $f_1(t)$ use $f_j(t)=jf_1(t)\sqrt{(1+Bj^2)/(1+B)}$, following the [stiff string model](01-strings.md). Integrate frequency by trapezoids. Central $B$ values are 0.00004 and 0.00014. The central decay rate is $2+0.35j$ per second. Use a two-millisecond smooth attack and initial modal amplitudes $j^{-0.85}$ with independent uniform phases.
* A pick adds a sine starting at the proposed time with amplitude $0.65j^{-0.85}\sin(\pi jx)$. The listener uses $x=0.22$ of the string length. The generator balances 0.205 and 0.235 across event times. Add zero-mean Gaussian sample noise with standard deviation 0.015. The four actions on one opening share the same disturbance.
* Three parameters vary independently over the eight sign combinations. At full scale the high string's tuning, stiffness and decay change by ±2 cents, ±30% and ±20%. The low string takes the opposite signs. Half scale halves those changes. The optional reference shift moves both strings together. There are 32 initial states per sign combination. The trials reuse states, so their totals should not be pooled.
* Fit all 30 incoming mode coefficients from the first 90 ms. The opening onsets, slide shape, string choices and location of the possible intervention to within a millisecond are supplied. The experiment forces a choice. There is no room response, body coupling, real contact noise or search for notes in an unlabelled take. Exact recovery on this small synthetic grid cannot establish accuracy on musicians.
* For the fixed comparison, collect the two pick waveforms and the ten hammer difference columns per time. Multiply the latter by $j^{-0.85}/\sqrt 2$ for their coefficient standard deviations. Take the leading left singular vectors, three per proposed time in total. The full difference bank on the 120–210 ms window has numerical ranks 12, 36 and 60 for one, three and five proposed times, at a relative cutoff of $10^{-10}$.

</details>

Run `OPENBLAS_NUM_THREADS=1 python3 research/slide_transfer.py` with NumPy installed. The program checks every score difference and decision against the full time-domain calculation. In the printed confusion matrices, rows are actual actions and columns are answers, in order of slide, hammer, upper pick and low pick. Run `python3 -m unittest discover -s research` for [additional checks](../research/test_slide_transfer.py) of the common opening, tuning correction and timing score.

*Research note developed with OpenAI Codex. All counts are floating-point results on generated signals. The timing and tuning variants were explored after the first test.*

[Notebook](../NOTEBOOK.md) · [How much of the slide must we keep?](03r-buffer.md) · [Index](../README.md)
