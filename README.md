# Gimme Something with a Beat

**What can we learn about a piano from a roomful of people playing music?**

A pianist plays [four notes](audio/jam-question.wav). The drummer listens. Was that a straight eighth note at 90 beats per minute, or a swung eighth at 120? Now swap roles. The drummer counts the band in. Give the same notes [one pulse](audio/jam-90.wav), then [the other](audio/jam-120.wav). The third note changes its place in the bar without moving a single sample.

Even a piano left to ring can keep time. Two steady tones at 439 and 441 Hz swell together twice a second. A beat tracker could mark 120 BPM on a single sustained sound.

[**Play and read online**](https://ragesoss.github.io/gimme-something-with-a-beat/) · [**Try the opening puzzles**](studies/00-beat.md) · [**Download the listening examples and studies**](https://github.com/ragesoss/gimme-something-with-a-beat/archive/refs/heads/main.zip) · [**Join the investigation**](CONTRIBUTING.md)

[**What changes the answer?**](RESULTS.md) A short guide to the results, the assumptions they need and a [comparison you can run on your own predictions](PROBES.md).

[**One more bar**](studies/06a-one-more-bar.md) Our response to Protonk’s [Seven Beats](https://protonk.github.io/Dovetail/). The drummer can be a beat late and keep it a secret. [Choose what to ask Bob to play.](one-more-bar.html)

[**Does a rhythm have an arrow of time?**](studies/00a-rhythm.md) A hit, three rests, a hit. What comes next? Two loops agree on every triangle of hits and give opposite replies. [Turn a fourth point around the circle](rhythm.html) · [Why a window of two thirds suffices](studies/00b-window.md)

[**Two pairs on a folded circle**](studies/00d-pairs.md) If we already know the triangle counts, the fourth hit can be much closer. The difference between two rhythms can have a symmetry that neither rhythm has. [What if that symmetry fails?](studies/00e-delays.md)

[**Two stretches and a switch**](studies/00f-parity.md) Each attack flips a light. Can we recover a rhythm by counting how often the light ends up on? [Turn the arcs](rhythm.html#parity) · [Why an even rhythm saves a pulse](studies/00g-halves.md)

[**Back in the pocket**](pocket.html) You’ve lost the downbeat. Follow a bluegrass upstroke, a dobro slide, an early bossa chord or the kick in seven. How soon can you call the next attack? [Four exercises from Ugly Duckling and Mode Collapse](studies/00h-pocket.md)

## Can you recover the piano’s tuning from the album?

Imagine an entire album made on one piano. The player strikes different keys in every piece. Sometimes we know the notes, often we don't. Could we recover the tuning of each string, including the three strings struck by a single hammer? Would that help us hear a disputed note in another piece?

Start with three strings. You get nine exact frequencies, three in each of three upper partials. The two tunings below give **exactly the same nine readings**. In one, the middle first partial is sharp of 440 Hz. In the other, it's flat.

![Two sets of three straight lines give the same readings at orders 3, 5 and 7 and different readings at order 1.](figures/strings.svg)

[Why one more number suffices](studies/01-strings.md#one-number-from-a-fourth-order) · [Hear the surviving tones](audio/01-upper.wav)

## Six investigations

These are short mathematical studies with worked examples and open ends. Each states what the listener gets to know. All sounds are synthetic. The results hold in the stated models. How much carries over to recorded pianos is an open question.

| Start with a musical question | Try the maths |
|---|---|
| [1. Three strings and a missing fundamental](studies/01-strings.md) · Can we put unlabelled partials back together? | Recover unordered frequencies by polynomial interpolation. |
| [2. What the bridge conceals](studies/02-bridge.md) · Could two different tunings sound the same for an entire album? | Find two coupled systems with equal resonances and a measurement that separates them. |
| [3. Ten short notes](studies/03-duration.md) · What does a fresh attack cost us? | Calculate the exact error of the best rival tone when phase can reset. |
| [4. The same piano twice](studies/04-drift.md) · How far can the tuning drift before a disputed note becomes possible again? | Derive a sharp bound from a graph of pitch differences. |
| [5. An album of experiments](studies/05-album.md) · Can two identical clips settle a note that neither settles alone? | Keep a relationship that disappears from every individual pitch estimate. |
| [6. One more note](studies/06-design.md) · What would you ask the pianist to play? | Choose a measurement for a particular question and find its noise limit. |

The [notebook](NOTEBOOK.md) connects the six problems and sets out the larger inverse problem. The [reading list](READING.md) points to the mathematical, acoustic and musical antecedents.

**Further investigation** · [Can the hammer hide a different tuning?](studies/02a-three-strings.md) Three strings and one moving bridge give four frequencies. Two different instruments share all four. Find the smallest hammer imbalance that can also hide the difference in their amplitudes.

[Can three strikes tell us what the room did?](studies/02b-room.md) A zero in the bridge motion lets us undo an unknown frequency response. Try the five-strike recording, then start one measurement late and see how a timing error can imitate a changed room.

[Can one damper reveal the tuning of three strings?](studies/02c-damper.md) Seven notes start with the same sound. One local change can reveal the whole instrument. Then let the bridge take the damper and try two readings of the past just one frame apart.

[Which string, and when?](studies/02d-fading.md) The strings are already losing energy and the drummer gives us a 200 ms window. Thirteen readings identify the damped string while leaving both ends of the window possible.

[Which two moments before the press?](studies/02e-pair.md) Two early readings narrow the window even when the damper takes time to press down. Move both readings by 14 frames and the advantage disappears.

[Choose before the hammer strikes](studies/02f-before.md) Pick two frames for a whole family of hammer strikes and tunings. Two performances set an 80 ms limit. A fixed pair gets within 2 ms of it.

[Can one press date another?](studies/02g-calibration.md) Keep fourteen readings of a disputed note fixed. Swap the earlier note and the press moves across the beat. How much can damping strength change between tracks before the answer breaks down?

[How steady was the damper?](studies/02h-variation.md) Bound the variation between two recorded presses. Twenty notes can give identical readings. Find out why checking twelve cleaner copies can settle a question about the whole album.

[Two readings for the beat, three for the damper](studies/02i-sparse.md) Pick any two frames of a note. A rival can still hide the strength of the press. Two well-placed readings settle its timing to within 35 ms.

[When three readings beat fourteen](studies/02j-precision.md) How precise must the second copy be? Three readings tolerate the most error for the side of the beat, five for a narrower time window and six for damping strength.

[Three frames in the tail](studies/02k-late-pair.md) With the whole note available, two extra readings can settle both strength and timing. [Move one by a single frame](listen.html#late) and a different damper can give the same answers.

[Read the tail first](studies/02l-look-back.md) Let the first reply choose how far back to look. Two readings then recover damping strength through 1.17 counts RMS. [Try any fixed pair](listen.html#rewind) and it can fail at 1.03.

[No going back](studies/02m-forward.md) When the second reading must come later, a fixed pair is as good as any decision. [Move the second frame](listen.html#forward) and see why only one pair works at 1.019 counts RMS.

[How faint a new note can four readings reveal?](studies/03a-fresh.md) A ringing A can imitate a fresh attack. Find the exact limit when the old frequencies are uncertain. Then let the drummer miss the beat by a millisecond and try the test on the moving bridge.

[Which string owns the unison?](studies/03b-overlap.md) Two strings at exactly 440 Hz fade at different rates. Find which measurements force a winner, then give each voice an extra amplitude slope and see how one can hide the other.

[When did the damper touch?](studies/03c-contact.md) Try timing a change in one string while its partner keeps ringing. Three readings from another performance can put you within 25 ms. What if the damper takes time to press down?

[Which two samples would you keep?](studies/03d-phase.md) An exact reading can leave a damper change ambiguous. Two noisy readings taken four cycles apart can settle it. Try moving one by a single frame.

[What if the two strings are slightly out of tune?](studies/03e-detuning.md) A pitch uncertainty of 0.022 cent can defeat every pair. Keep one more reading to catch the return of a vibration between samples.

[What can a quarter of a cycle tell us?](studies/03f-bridge-probes.md) Try those three readings on the moving bridge. Two contacts 200 ms apart still fit. A different pair puts both notes within 65 ms of one estimate.

[When and how did the damper come down?](studies/03g-joint-press.md) Two presses give the same 49 readings. Three more reveal the difference on these notes. Choose 26 to cover every fitting performance, then see how a small increase in error can hide the difference throughout a note.

[How long did the damper take?](studies/03h-duration.md) Let the press last anywhere from 0 to 20 ms. Hear the change in a 10 ms press, then find two durations 16.96 ms apart that can give the same answers.

[Can you catch a rise between readings?](studies/03i-adaptive.md) Go back to a stored note. Eight readings recover the strings, one locates the press and the tenth can catch a change that 26 fixed readings miss.

[Which of the 26 readings could you spare?](studies/03j-fixed.md) Fix all 26 before the first new answer and still guarantee 8 ms. Move the last reading one frame earlier and two presses can give the same replies.

[Can 25 readings ever suffice?](studies/03k-minimum.md) Try a schedule that distinguishes 93 pairs of presses. The next pair defeats it and every remaining choice of 25.

[Two readings to choose eight more](studies/03l-choosing.md) Let the first two replies decide where to look next. Ten readings give the same 8 ms guarantee that takes 26 with a fixed schedule.

[Nine readings, one choice](studies/03m-nine.md) Choose seven readings after the first two. Try seven pairs that each need a different frame, then find one frame outside the list that settles six of them.

[Six more after two](studies/03n-eight.md) Use eight readings to match the error bound of 26 chosen in advance. [Try ten pairs](listen.html#eight) that can all give exactly the same two opening replies.

[Which string is still ringing?](studies/03o-ringing.md) A held note and a slide can both explain a shared harmonic. Their starts and ends disagree, yet the duration is certain. [Choose four windows](listen.html#ringing) to protect the pitch and timing together.

[How far can a pitch bend hide the end of a note?](studies/03p-bend.md) Find the first bend that can turn a 150 ms note into a 180 ms one. [Move one sample](listen.html#bend) of the lower string to tell the durations apart.

[What should we measure a second time?](studies/03q-reread.md) Two recordings agree on all nineteen numbers we kept. Use a proposed slide to choose one new reading that gives opposite answers.

[How much of the slide must we keep?](studies/03r-buffer.md) Choosing a reading at the end takes 1,430 stored samples. [Turn the phase](listen.html#buffer) and see how choosing at 65 ms can save the whole buffer.

[Was that another pick?](studies/03s-transfer.md) A one-cent tuning error can hide the timing of a hammer-on. Compare a continuing slide, a hammer and a new pick on either string across several possible times.

[Forty samples and a disputed note](studies/05a-transfer.md) Use 36 readings on other music to locate the four resonances. Find how far the tuning can move before a fresh tone becomes optional in the remaining four readings. Then give a second listener [every possible frequency for each resonance](studies/05b-joint.md) and see what disappears when the lists travel separately.

## Listen and reproduce

Extract the ZIP and open **`listen.html`** in a browser. It works offline. Choose a sound to play. Each study also links directly to the WAV files.

With Python 3.10 or newer, from the project directory, run

```sh
python3 examples.py
python3 -m unittest discover -s tests -v
```

The first command prints the six calculations. The second checks the examples, including the sounds. Neither plays audio. To regenerate the WAV files and SVG figures in place, run `python3 render.py`. These commands use the Python standard library. Building the [web edition](website/README.md) also uses Pandoc.

Run `python3 buffer.py` for the live and stored listeners and `python3 buffer_bounds.py` to check their mathematical limits. The separate [slide and pick experiment](research/slide_transfer.py) and its checks in `research/` use NumPy.

## Come play

A counterexample, a more realistic boundary condition or four well-chosen notes would all be welcome. [Pick a starter problem](CONTRIBUTING.md#three-places-to-start) or [open a discussion in an issue](https://github.com/ragesoss/gimme-something-with-a-beat/issues).

The title borrows [Donald’s request](https://www.imdb.com/title/tt0052751/quotes/) at the [Pythagoreans’ jam session](https://d23.com/doing-the-math-donald-in-mathmagic-land/) in *Donald in Mathmagic Land* (1959). The musical examples were made for this project.

**Provenance.** [@ragesoss](https://github.com/ragesoss) proposed the project and its musical questions. OpenAI Codex developed the initial exposition, mathematical examples, code, figures and synthetic music. The arguments are open for review.

**Licences.** [GPL v3.0](LICENSE) for code and [CC BY 4.0](LICENSE-CC-BY-4.0.txt) for original text, figures and audio. See [how to credit and contribute](CONTRIBUTING.md#licences-and-credit).
