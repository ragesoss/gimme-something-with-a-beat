# Notebook · What one recording can tell another

## The problem we would like to solve

There is a piano in the next room. Someone plays an album's worth of music. You can listen to any finite collection of passages. In one chord a high note might be a new strike, a partial of the bass or a string ringing in sympathy. What could the rest of the music teach you that would settle it?

Consider three tasks separately.

1. Recover the tuning of every string, up to permutations we cannot hear.
2. Determine the notes of one performance, including where the instrument leaves two readings possible.
3. Choose an intervention. Ask for another note, a different microphone position, a muted partner string or a count-in. Pay for the time and equipment you use.

Success at one task need not imply success at another. [The album example](studies/05-album.md) settles the source of a line with one relation. [The bridge example](studies/02-bridge.md) lets two physically different instruments reproduce entire collections of sounds.

## A common language

For passage $i$ imagine a finite vector of observations

$$
y_i=F_i(P,S_i,U_i)+e_i.
$$

- $P$ carries shared structure, perhaps a stiffness law or bridge geometry.
- $S_i$ carries changing state, perhaps string tension, damping, the room and the sample clock. A microphone can move while the tuning stays put.
- $U_i$ carries what the musician did. A score might fix the keys but leave the timing and strength free. A drummer might set a beat grid or infer one.
- $F_i$ specifies what reaches us, including sampling and any processing. A table of exact partial frequencies grants a different observation from a short recording.
- $e_i$ includes measurement error and whatever discrepancy we admit between model and instrument.

A useful hypothesis specifies all five. Allow arbitrary input forces and a model might explain any output. Allow only perfectly labelled strikes and we might have supplied the answer by hand.

Let $\mathcal C(y)$ contain all joint histories that satisfy the observations and the declared error and continuity bounds. Its image under a question $Q$ gives all surviving answers. A singleton settles the question. An empty set rejects the assumptions or bounds. Keep that outcome separate from ambiguity.

For a tuning estimate in cents, one possible objective is the smallest worst error over $\mathcal C(y)$. For each key sort the pitches from low to high and compare equal ranks. This treats swapping strings on a key as invisible. With fixed counts and unrestricted sorted estimates, the minimax maximum absolute error is half the largest coordinate range. Every estimate must cover both ends of that range. Taking every coordinate midpoint attains the bound, since both the minima and the maxima are ordered by rank. Use infima and suprema for bounded open sets.

**Caution.** The midpoint vector need not come from a single compatible piano. For two coordinates that can only be $(-1,1)$ or $(1,-1)$ on two different keys, the midpoint $(0,0)$ has worst error 1. Requiring a possible piano as the estimate raises the error to 2. Saving only that midpoint also loses the relationship that the next track might exploit.

## Three entries to extend

### How much of the past must a listener keep?

Two histories give the same summary. Call them interchangeable for a question if every allowed future observation leaves the same set of answers, including failure to fit. Find the coarsest summary with that property in the two-sign album. Then put a budget on its length. Does a summary that estimates each string optimally today preserve what is needed after tomorrow's passage?

### Is the ambiguity in the sound or in our summary?

Keep a pair of histories through successive reductions. Compare the pressure samples, signed frequency coefficients, powers, detected peaks and finally the selected notes. Find the first step that makes the histories identical. The [two beats](studies/00-beat.md#the-other-beat) collide on squaring. [Two bridges](studies/02-bridge.md) can already collide at the sensor. Additional arithmetic after the collision cannot undo it.

### Can a better piano improve a transcription?

Start with a synthetic instrument and known performance. Give a reader the exact tuning, then the exact coupling and finally the true strike times, one change at a time. Measure which wrong notes disappear and which correct notes are lost. Then replace each supplied quantity with what independent passages can establish. Compare joint constraints against per-key estimates. Include a retuned string, an unchanged instrument with a different room and a completely unrelated instrument.

A useful return to recorded music would begin with a specific predicted correction and a way to catch false corrections. Keep the target performance separate when learning what the other tracks say. Verify continuity rather than assuming it from an album cover. Test the same reader with the information withheld and supplied. Check disputed notes independently. A closer waveform fit alone cannot decide which keys were struck.

[Compare a fixed choice with a conditional one](PROBES.md) on 8,836 possible pairings of sudden and gradual presses. The example has just two labels. How much does the best request change when we ask for a timing window instead?

## A shared unknown can help

In [the three-string calculation](studies/02a-three-strings.md#two-bands-one-hammer), either of two hammer profiles can fit one frequency band. The same is true of a second band. Requiring both bands to agree on one unknown fraction of the impulse selects a single tuning in each. The calculation gives a sharp tolerance for disagreement in that fraction. A physical question comes first now. Which, if any, aspects of excitation really do persist across partial orders or repeated notes?

## When can the drummer lose count?

[Does a rhythm have an arrow of time?](studies/00a-rhythm.md) Remembering one four-hit count saves two pulses of live listening in a pair of twelve-pulse loops. For a known length of at least six pulses, [two thirds of the circle](studies/00b-window.md) rounded down suffices for the span of the shapes we tally over a full cycle. If we already know all the triples, [three changes](studies/00c-switches.md) force a reach of just over a third of an even circle of at least twelve pulses. Is that always enough? Which small set of counts buys the biggest reduction in the history needed for the next attack?

[One more bar](studies/06a-one-more-bar.md) returns to the drummer after Protonk’s [Seven Beats](https://protonk.github.io/Dovetail/). A shared count can settle two players’ decisions. Two unknown one-beat delays still permit full recovery with a different request for the third bar. What other requests work if the players can remember only their own decisions? What if the drummer can be early as well as late?

[Two pairs on a folded circle](studies/00d-pairs.md) gives the exact four-hit width for all powers of two from 16 on. At 24 pulses, two pairs escape both the half-turn rule and reduction to a shorter loop. [A delayed copy](studies/00e-delays.md) handles these and every even length from 12 on whose odd part is prime. The first lengths left after the finite checks are 36 and 42.

[Two stretches and a switch](studies/00f-parity.md) recovers a whole loop by counting how often a light ends up on. For the two six-hit loops, [one count across several bars](studies/00f-parity.md#what-the-drummer-could-keep) tolerates any mixture of missed and extra hits as long as there are fewer errors than bars. Which other pairs have a single count this good?

[Why an even rhythm saves a pulse](studies/00g-halves.md) uses the fact that the parity of half a bar repeats after a half-turn when both the loop length and attack count are even. For the [Changes pair](rhythm.html#halves), one seven-pulse test accumulated over a complete repeat saves four pulses of fresh listening. How many of the possible tests does a listener need if the aim is just to predict the next attack?

[Back in the pocket](studies/00h-pocket.md) takes those counts to four instrumental parts. In the [bossa](pocket.html#bossa), three tallies spanning at most six eighths identify the guitar pattern despite a missed or extra attack. In [seven](pocket.html#seven), knowing the part saves no time, while following the kick live saves two eighths. Given several voices, which ones are worth keeping separate to predict the next pick?

## The moment before a note

[Three strikes in an unknown room](studies/02b-room.md) use a single shared constraint. In the model the bridge starts stationary on every isolated note, so the signed amplitudes of its modes sum to zero. A passage under the pedal challenges this premise. At a fresh strike the bridge can already be moving. Continuity gives the same constraint on the *change* in its motion. The synthetic example remembers four complex amplitudes and a clock from the previous sound. How much room is left for timing error before that memory invents a strike?

## How much tuning information is enough?

In the [four-reading test](studies/03a-fresh.md), knowing an interval of possible frequencies gives a sharp limit on how much of a new tone can hide in an old one. A recording that narrows the interval can improve the decision without identifying any individual string. On a coupled instrument, narrowing each of four intervals separately can leave the full span almost unchanged. Compare three listeners who inherit the same album as a single enclosing interval, four small intervals or a joint set of possible instruments. How much can they each guarantee about the next strike?

## When can we stop at pairs?

[Forty samples](studies/05a-transfer.md) give an example in which we can derive the tuning constraints from other music. The answer to the disputed note depends on which **pairs** of frequencies can coexist. Even exact individual ranges can allow an impossible explanation. [The joint calculation](studies/05b-joint.md) gives a small representation using four polynomial coefficients and eight inequalities. The critical assumption is freedom to choose the phases and levels of the old modes under one total amplitude limit. How does the required information change when the player has only one hammer and its motion must explain several frequency bands?

## What if two notes share a harmonic?

[Which string owns the unison?](studies/03b-overlap.md) separates two questions about an overlapping band. Which string has more power among the two modelled voices? Does one account for more power than everything left after subtracting it from the measured sound? Close to a tie, even a small measurement error can give different answers. The unison example shows how the association of each string with its decay rate could be as important to keep as the pitches themselves.

## Can a slide tell us how long a note lasted?

[Which string is still ringing?](studies/03o-ringing.md) keeps the pitch path, onset and end together. In a twelve-gesture example, eighteen signed readings and one energy preserve every fit. The duration can be certain while the pitch and both endpoints are still in doubt. The quietest place to check the slide may be before the upper note starts.

[How far can a pitch bend hide the end of a note?](studies/03p-bend.md) brackets the first possible change in duration between 4.060 and 4.061 Hz of freedom in the upper partial. Near that limit, [one sample of the low D](listen.html#bend) can settle the duration. How much does a limit on bar speed help? Which other partials constrain the old string enough to rule out a false pick at a crossing?

[What should we measure a second time?](studies/03q-reread.md) gives a way to check a new pitch curve against an old report. The part of the predicted sound missing from the report tells us how to weight the samples on a second pass. How many slides can share that reading?

[How much of the slide must we keep?](studies/03r-buffer.md) gives a sharp answer for a held note with unknown phase. Waiting until the end costs 1,430 stored samples. At 65 ms the differences between two proposed starts already tell us which of [sixteen sums](listen.html#buffer) to begin. Can we still choose in time when the bar moves during the attack?

[Was that another pick?](studies/03s-transfer.md) tests a prediction for each action and time. In a synthetic example the listener identifies every hammer-on and mistimes three quarters of them. A common tuning shift and a change in string separation can both matter. Can neighbouring partials constrain them soon enough when we also need to discover the slide?

## Which instant do we want to hear?

[When did the damper touch?](studies/03c-contact.md) gives two histories whose first touches are over 52 ms apart. Both fit the target and the same three calibration readings. If the extra damping rate rises linearly, every sample after the rise remembers its midpoint. [Choosing one more reading](studies/03c-contact.md#where-would-you-take-one-more-reading) during the rise can help when we know the phases. Where should we measure when the phases are uncertain? Could a second track help if we trust the final rate but each player presses differently?

[Which two samples would you keep?](studies/03d-phase.md) asks what survives when the phases have to be inferred. In one example a reading near the start of the note resolves a question that the entire 20 ms press leaves open. What timing and tuning uncertainty could the simpler four-cycle subtraction survive?

[Allowing the tuning to vary](studies/03e-detuning.md) makes the difference between two readings and three. Linear interpolation gives useful weights because the nominal vibration returns between two samples. Could one set of weights survive uncertainty about the midpoint as well?

[When and how did the damper come down?](studies/03g-joint-press.md) finds both the time and shape using differences four, five and nine cycles apart. With larger errors the midpoint can remain well determined while first touch is ambiguous. How much does the answer change if the press can take any duration between 0 and 20 ms?

[How long did the damper take?](studies/03h-duration.md) puts the best worst error between 8.48 and 8.50 ms at seven counts per extra reading. Even with perfect readings a short rise can hide between samples. Could we use some readings to locate the midpoint and save the rest for a closer look?

[Choosing the tenth reading](studies/03i-adaptive.md) after the first nine matches the precision of the entire note with exact answers. Even at one sixteenth of a count it beats every fixed set of 26. At seven counts, can any fixed schedule match the 8 ms guarantee of the adaptive rule?

[A new set of 26 fixed readings](studies/03j-fixed.md) does match it. Removing any one lets two durations more than 16 ms apart give the same replies. A family of 41 pairs rules out every set of 24. Can a different set of 25 work?

[The minimum is 26](studies/03k-minimum.md) when the frames have to be chosen in advance. A family of 94 pairs forces that many. What if the listener can choose the next frame after each answer? Different pairs could lead to different choices.

[Two readings to choose eight more](studies/03l-choosing.md) save 16 readings at seven counts of error. Even when either of two plans can follow the same performance, both must work. Could a listener who chooses again after the third reading get by with nine?

[Nine readings, one choice](studies/03m-nine.md) saves another reading by using the first two replies more precisely. One of the plans needs seven follow-up frames even if we let it borrow any other plan’s frames. Could we split the plans differently and use six?

[Six more after two](studies/03n-eight.md) splits the difficult interval. Eight readings are enough and are necessary if we choose the six together from the 61 follow-up frames used so far. Keep the same first two frames and one decision, but allow the whole note. The minimum is now between six and eight. Can we rule out every choice of four follow-ups for one particular pair of opening replies?

## Can the end of a note identify its source?

In [the damped bridge](studies/02c-damper.md) an entire tail can belong to two instruments. They disagree about the motion leading into it. One well-placed earlier reading separates them in clip 5. There are also preparations for which both past and future agree. If a listener can save only a few moments before contact, how should they choose them when they have only a rough beat and the sound is already fading?

[Which string, and when?](studies/02d-fading.md) shows how much can still be learned when the change time is unknown. With unequal natural losses a before spectrum and an after spectrum can recover a tuning even if the recording of the change itself is lost. What kinds of movement between tracks would make their difference unreliable?

[A quarter cycle](studies/03f-bridge-probes.md) gives a way to spend two more readings inside the drummer’s window. The pair narrows the window on both generated notes. How much of that improvement could be guaranteed before we hear the hammer strike?

[Two readings before the press](studies/02e-pair.md) help time a change even when its shape is uncertain. Moving the quarter-cycle pair exactly 88 cycles earlier loses the timing information it gave us inside the window. Which parts of the slower beating should a listener remember when the damper might come down at any moment?

[Choose before the hammer strikes](studies/02f-before.md) gives a pair that works across a family of tunings and strikes if the final damping strength is already known quite closely. With a wider range even a listener who chooses the second frame after hearing the first can lose the entire advantage. What could an independent passage tell us about the strength of a future press?

[Can one press date another?](studies/02g-calibration.md) gives two earlier performances that put the very same target readings on opposite sides of the beat. A third permits both extremes even if damping strength stays fixed. Which other observations could test how much that strength actually changes from press to press?

[How steady was the damper?](studies/02h-variation.md) measures the difference between two presses and shows how to check a group of disputed notes at random. A particular unchecked press can still surprise us. If only some recordings have a cleaner copy, what would make them representative of the passages we most want to understand?

[Two readings for the beat, three for the damper](studies/02i-sparse.md) cuts the cost of inspecting an album. At five counts RMS any pair of frames can still leave the damping range in doubt, even when we can choose the second after reading the first. Is it worth buying a little more precision on those two readings to save the third?

[When three readings beat fourteen](studies/02j-precision.md) finds that even two exact readings can leave the strength in doubt at the original fourteen positions. Among fixed subsets, six readings tolerate the most error for strength. What changes if the listener can put the probes anywhere in the note?

[Three frames in the tail](studies/02k-late-pair.md) finds two late readings that settle both questions. Fix the first at frame 31667 and at least 59,856 choices for the second can fail even with perfect readings. Can we find a pair that tolerates a full count RMS for every possible reply?

[Read the tail first](studies/02l-look-back.md) gets past one count by letting the first reply choose the other frame. Every fixed pair before the final fade can fail at one count. The rule needs a stored performance. Could a listener choosing the next frame as the note sounds keep the advantage?

[No going back](studies/02m-forward.md) finds one fixed pair that works whenever any forward rule can. The second reading comes less than a millisecond from the end. Could a forward decision help if both readings had to come before the final fade?

## A page to add

Give the listener a question. Write down two possible instruments or performances. Say what the listener observes and what is withheld. Prove where the answers coincide or separate. Change one assumption. Include the example that defeated your first idea.

[Studies](README.md) · [Sources and related work](READING.md) · [Contributing](CONTRIBUTING.md)
