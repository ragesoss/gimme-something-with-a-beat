# What changes the answer?

[Try the listening room](listen.html) · [One more bar](one-more-bar.html) · [Run a comparison](PROBES.md) · [Research notebook](NOTEBOOK.md)

A bass note comes back louder. Was it struck again? A string goes quiet. When did the player touch it? In both questions we can make progress by finding **two performances that disagree on the answer and still fit what we heard**. The useful next observation is one that prevents them from agreeing.

## Start with a pair you can hear

[Listen to two duets](audio/05-duets.wav). The samples are identical. Label one duet AB and the other BC. If each key has one of two fixed pitches, both duets require A and C to agree. Every key individually can still have either pitch. That single relation [settles a disputed solo](studies/05-album.md). Retune C between takes and all the audio can stay the same while the answer changes.

Protonk’s [Seven Beats](https://protonk.github.io/Dovetail/) reaches the question from the other side. A score puts a hidden choice into the distance between two bass notes. In [our response](studies/06a-one-more-bar.md) the drummer can slip by a beat without telling us. A repeat can leave the question open indefinitely. Give one player a different part and three bass positions identify both decisions and both delays in all **112** possible histories.

For a repeating [binary rhythm](studies/00a-rhythm.md), the drummer can forget the bar line and count shapes of up to four hits anywhere in the loop. At length $n\ge 6$, a span of $\lfloor 2n/3\rfloor$ consecutive pulses suffices for those shapes. [One pulse less can fail](studies/00b-window.md) even if we keep counts of every exact passage. Once we know the rhythm, [finding our place again](rhythm.html) can take as many as $n-1$ recent pulses.

## Three results worth trying

| Question | What worked | Where it fails |
|---|---|---|
| [Did a new tone enter?](studies/05b-joint.md) | Four strikes constrain which resonances can move together. At 0.06666 Hz of total allowed drift the target needs a new tone. | Keep only four exact individual ranges and ringing alone fits. At 0.06667 Hz even the joint test allows ringing alone. |
| [When did the damper touch?](studies/02d-fading.md) | Thirteen measurements of a moving bridge identify the damped string in two examples. | Contacts 200 ms apart still fit. [A reference performance](studies/02g-calibration.md) can put the disputed press on either side of a beat, conditional on how much the final damping strength can change. |
| [How long did the press take?](studies/03n-eight.md) | For two independent strings in unison, eight extra readings put duration within 8 ms with up to seven counts of error per reading. | [Choosing everything in advance takes 26](studies/03k-minimum.md). The shorter rule needs a stored note and can ask for earlier samples after later ones. |

These are different questions and instruments. In the bridge study a measurement is signed bridge velocity. In the independent unison it is a signed sample of the sum. Their error budgets differ. Samples chosen for one model [can fail on the other](studies/03f-bridge-probes.md).

## Why earlier samples help

First touch, midpoint of a rise in loss rate, full damping and the last audible sound can all occur at different times. In the [linear rise model](studies/03h-duration.md#where-is-the-information-about-duration), the step and a gradual press centred at the same instant accumulate exactly the same extra loss after the rise. Listening longer to that tail alone cannot recover duration. An earlier reading can constrain the unknown vibration and make a small difference inside the rise decisive.

On the [coupled bridge](studies/02k-late-pair.md), a pair of late readings can determine a **strength range** and a **timing window** for forty synthetic performances. Move just one sample and a different strength can explain both readings. Even here the result depends on the family of strikes, the given coarse report and how precisely we read.

On a [dobro with two overlapping partials](studies/03p-bend.md), allowing a bend of 4.061 Hz admits a 180 ms note alongside a 150 ms one. [One more sample](listen.html#bend) before either note can start settles the duration. When a new slide comes to mind after we have summarised the recording, [the missing part of its predicted sound](studies/03q-reread.md) gives the weights for another reading.

In a [second dobro example](studies/03r-buffer.md), waiting until 210 ms to choose a reading requires the last 1,430 samples. Choosing from [sixteen possibilities at 65 ms](listen.html#buffer) needs no replay. The [multi-partial experiment](studies/03s-transfer.md) tests a separate practical question. Can the listener tell when a hammer-on happened if the two strings have drifted together?

## What is it worth to go back?

Suppose we know the same fourteen noisy measurements for each of those forty performances. We can ask for two more signed bridge velocities. How much error can we allow across the two replies and still pin down the damping strength range and the side of the beat?

* **As the note plays.** Read frames 32159 and 59977. This works through **1.019 counts RMS**. At 1.020, even a listener who waits for the first reply before choosing a later frame can fail. [Move the second reading by one frame](listen.html#forward) and watch a stronger press fit at 1.019.
* **With the note stored.** Start at frame 59787. If the reply is below 1900, go back to 48359. Otherwise go back to 31533. [Try the two paths](listen.html#rewind). This rule works through **1.17 counts RMS**, a gain of at least 0.15.

Why can’t a forward decision rescue a failed pair? For each possible starting frame, [No going back](studies/02m-forward.md#why-a-decision-cannot-rescue-the-pair) shows how to defeat every later choice with **the same first reply** whenever the best fixed pair can fail. The rival strike may change with the choice. [Read the tail first](studies/02l-look-back.md) makes two earlier frames available for the decision.

The exact forward limit is still open between 1.019 and 1.020. The winning pair uses the raw motion inside the final playback fade. The stored rule finishes its measurements before the fade. Use the model velocities for this comparison. The WAV file attenuates the final samples.

## What the eight-reading result buys

We already have 49 signed observations at 24 kHz, with 25 counts RMS error allowed. Tuning, clock, free decays, the damped string and final extra loss are given. The eight starting sine and cosine coefficients, effective midpoint and rise duration are unknown. Each extra reading costs one waveform sample with a separate seven-count error bound.

| Allowed choice | Extra readings for an 8 ms worst error |
|---|---:|
| Fix every frame in advance | 26 necessary and sufficient |
| Read frames 22631 and 23831, then choose together from a particular list of 61 | 8 necessary and sufficient |
| Same first two, then choose together anywhere in the note | At least 6, at most 8 |

[Compare the rules](listen.html#choose). The eight-reading rule returns just 8, 9.5 or 12 ms for any press between 0 and 20 ms. On a 10 ms example it gives 8 ms, where the nine-reading rule gives 9.5 ms. Saving a measurement while keeping a worst-case bound can cost accuracy on an individual note.

Two checks serve different purposes. The lower bounds use explicit pairs, integer waveform enclosures and coverage of possible frame choices. The upper bounds use numerical bounds over continuous timing intervals with floating point and no directed rounding. The [portable checker](PROBES.md) asks a narrower finite question. Which pairs can still give identical reports under a proposed choice of readings?

## What to take to another instrument

* **Name the event.** A level crossing, a damping command and a fresh excitation need separate truth labels.
* **Keep the shared facts.** One clock or one tuning must explain the observations together. Show what breaks if it moves.
* **Test the observation rule.** Compare the best fixed option at the same cost. Let the errors affect the choice as well as the answer. Include deliberate ties and impossible reports.
* **Leave room for an unknown answer.** A good fit gives one explanation. To claim a unique answer we must exclude alternatives that change it.

All examples here are synthetic. The numbers measure what follows from stated models. An instrument, room and microphone need their own tests. The [notebook](NOTEBOOK.md) collects open questions, including where the relation between passages can be established independently.

*Research synthesis developed with OpenAI Codex. See the linked studies for inputs, limitations and checks.*
