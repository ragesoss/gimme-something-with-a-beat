# Back in the pocket

[Play the four bands](../pocket.html)

You step out for a few bars. The guitarist is still playing one of the two parts you rehearsed. You’ve lost the downbeat. Can you come back in on the next upstroke?

Try **Hear A** and **Hear B** under the bluegrass guitar. Turn on **Hear just the dots**. The first eleven eighths of those clips match sample for sample. Then A leaves a space and B plays. Switch the band back in. Can the bass give away the answer?

You could remember one number from before you stepped out. In this example it buys you just over a second.

## What the listener keeps

Give the listener two possible scores and the length of an eighth note. Each score repeats unchanged. **A then B** in the player puts the two alternatives side by side for comparison.

* On an earlier repeat, take the [switch test](00f-parity.md). Each `x` in the test selects a pulse. Each `?` skips one. Start with the light off and flip it for each selected attack. Count the starts that end with the light on. Try all starts including those that wrap around the join. Store only that tally.
* On returning, read a few **fresh** eighths. Keep every position of either score consistent with those recent attacks and the old tally. If all the surviving positions agree about the next attack, call it. If both answers survive, say **either**.

The first column of numbers below is a span within a test applied over a **whole repeat**. The last two columns are how much recent history guarantees a correct call from **any position**. The prediction always concerns a new attack by the featured player. A slide can continue through a space.

| Featured part | Shortest reach | Test | On in A / B | Fresh eighths alone | With tally |
|---|---:|---|---|---:|---:|
| [Bluegrass guitar](../pocket.html#bluegrass) | 7 | `x??xxxx` | 10 / 6 | 12 | 7 |
| [Dobro waltz](../pocket.html#dobro) | 7 | `x???xxx` | 4 / 8 | 10 | 6 |
| [Bossa guitar](../pocket.html#bossa) | 4 | `xxxx` | 6 / 8 | 10 | 8 |
| [Guitar in seven](../pocket.html#seven) | No split | Every shape ties | Equal | 6 | 6 |
| Same guitar, count meetings with the kick | 1 | `x` | 2 / 3 | 6 | 6 |

These shortest tests are specific to the two rehearsed parts. To recover **any** loop up to rotation, the [general guarantee](00g-halves.md#the-exact-answer) uses the whole family of tallies through a given width. The first four rows need widths 9, 7, 10 and 4 respectively for that guarantee, given the parity of their attack counts. In the fourth row the two takes belong to a single rotation class.

## Ugly Duckling · The missing upstroke

[Play the two bars](../pocket.html#bluegrass) at 144 quarter notes per minute. The bass goes G, D, C, D. There’s a chop between each pair. The guitarist plays 31 individual string attacks in each take. Grouping strings by stroke leaves twelve.

```text
       G       | C   D
       1+2+3+4+|1+2+3+4+
A      x.x.x.xx|x.xxxxxx
B      x.x.x.xx|xxxxx.xx
```

Move the light stroke after the D in the second bar back to the C. All single stretches tie, even if you listen across both bars. Reversing the order of the strokes and spaces in A gives a rotation of B. Reversing any single stretch keeps its number of attacks, and pairs up the starts.

Try **One stretch only**. Then turn it off, set the reach to seven and count the first pulse and the last four. Across all sixteen starts the light comes on ten times in A and six in B. At pulse ten the eleven eighths just heard are `xxx.x.x.xxx` in either take. The tally now tells you whether to expect an upstroke. Turn on **Downstrokes only** and that clue disappears.

The benefit depends on the player repeating the part. A guitarist who improvises the upstroke afresh every time could make the old tally positively misleading.

## Ugly Duckling · Did the player pick again?

[Play the dobro waltz](../pocket.html#dobro). Both takes visit the same ten pitches on one string. In each take six notes get picked and four are reached by sliding. Listen to the third pitch with the backing off. In **Trace the pitches and the picks**, look for the dot in A where the line in B bends up into the same note.

```text
                 G     | D
Pitch arrivals   x.xxxx|xxxx.x
A picks          x.xx..|xx...x
B picks          x...xx|..xx.x
```

The two picking patterns are the [hard pair from the half-turn proof](00g-halves.md#how-to-make-a-hard-pair). Even complete six-pulse passages have identical counts. Reach seven and skip pulses two through four. At the first start A gives two selected picks, B three. The total number of odd starts is four against eight.

Choose **All pitch arrivals**. The player still picks in different places. A listener treating every destination as an attack can no longer tell which hand it heard.

Now keep the picks and turn on **Also track pitch arrivals**. The diamonds mark a second sequence of events. With the old pick tally, following both streams reduces the worst wait from six to five eighths. Without any useful tally the reduction is from ten to seven. The distinction between a pitch arrival and an excitation matters twice, first for identifying the hand and again for finding our place.

For Ugly Duckling this suggests an audit. Run the [slide listener](03s-transfer.md) on repeated synthetic phrases. Keep two outputs, evidence for each pick and evidence for each arrival. Hide the phase, ask for the next pick before the next eighth begins, and score errors separately from abstentions. The figures here describe perfect event labels. They give us a baseline for that experiment.

## Mode Collapse · The chord that comes early

[Play the bossa](../pocket.html#bossa). Follow the top notes of the guitar. B anticipates the change to G7 by an eighth. A waits until the next bar. Both lean ahead of the grid by a few milliseconds. **Snap to grid** removes the small offsets and keeps the written anticipation.

```text
       Dm7     | G7
A      x..x..x.|x.x..x.x
B      x.x..x.x|..x..x.x
Brush  xxxxxxxx|xxxxxxxx
```

A single stretch of four eighths suffices here. Choose **Any instrument** and every slot fills. The accompanying brush has erased the distinction for a listener that merges attacks across parts.

### One missed or extra chord

Suppose the listener can make at most one mistake in the earlier guitar pattern. That gives 17 readings of each take, including the clean one. Compare every reading of A with every reading of B. We want a test that works without knowing which pulse, if any, was wrong.

| Use all shapes through reach | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Comparisons still tied out of 289 | 131 | 75 | 50 | 9 | 1 | 0 |

Try **the hardest pair** in the bossa exercise. Add a false attack at pulse 6 in A and at pulse 10 in B. All fifteen tests through reach five still agree. At reach six, `x?xxxx` gives ten against six.

In fact, keep just **three** tallies, `xxxx`, `x???x` and `x?xxxx`. The sets of possible three-number reports for A and B are disjoint. Among all shapes of reach at most six, every choice of two leaves at least one tie. The [finite check](../tests/test_pocket.py) tests both claims. Only the old report gets corrupted in this example. The live forecast above uses clean events.

Why can’t we promise the same for the bluegrass guitar or dobro? After the best rotation those two pairs differ in only two positions each. Filling one hole in each can give **the very same circle**. Even keeping every attack with perfect relative timing on the grid leaves no way to choose. The bossa pair differs in at least four positions at every rotation.

## Mode Collapse · The hole in seven

[Play four plus three](../pocket.html#seven). The kit keeps its sixteenths. Follow the guitar in eighths.

```text
         1234|567
A        xxxx|.xx
B        x.xx|xxx
Kick     x..x|x..
```

Each part has exactly one hole. Counting any shape over every start forgets where the hole sits. Listen for the kick on five. It sits in the gap in A and doubles a note in B. Counting guitar and kick **together on the same pulse** tells the takes apart, two meetings against three.

Now suppose you know which part is playing. Five fresh guitar attacks in a row can lead to either a sixth attack or a gap. The old count has identified the part and saved **no time at all**. Switch on **Also track the kick**. Four recent pairs of guitar and kick observations always suffice to predict the guitar. That’s two eighths saved even if we throw the old count away.

The useful question for an accompanist is sometimes *which part should I follow while I’m playing?*

## Where the performances come from

These are original exercises using two sibling projects. The [score builder](../research/pocket_scores.py) saves the actual [event lists](../pocket_scores.js), with written pulse, timing offset, pitch, gain, duration and slide paths where present.

* **Ugly Duckling String Band** (`dobro-transcription`, `72030c8dd8a989853ae40a050e02affb57c2f71c`). The guitar uses `ud.bandvoice.shape_strokes` with three boom-chuck choices, a swing ratio of 1.35 and the pushed pocket from `ud.bandpocket`, seed 41. Bass and chop use `play_notes`. The waltz uses `break_moves` and `transcribe.idiom.bends.pitch_moves` to connect pitches through a pick.
* **Mode Collapse** (`ambient-synth`, `b2855ab0c621e55b631e653df6cafc2d43fc1075`). The nylon guitar uses `ambient.bossa.BATIDA` entries `begin` and `again` with `held` voicings. The bass and drums come from `ambient.perform.perform` on a fresh two-bar chart, seed 17, recordings disabled. The seven uses the first two `ambient.mathrock.FIGURES[7]` with an Em7 shape, the first fourteen sixteenths of drum pattern `a`, the kit’s timing offsets with seed 73 and a fixed bass line.

The [synthesizer](../pocket_audio.js) makes the sounds here. Plucked strings have decaying partials, pick noise and a short room tail. A slide carries phase across its whole path. Drums use oscillators and filtered noise. Each pair shares a backing, instrument levels and a common gain. All voices wrap across joins. Playback starts 35 ms before the first pulse, with a 10 ms fade in and a 25 ms fade out on the short clips.

The [counter](../pocket_math.js) reads the **score** on a known grid. Soloing and straightening the audio leave the experiment fixed. The pitch display draws individual strings up to their release, leaving out vibrato and room sound. **Hear just the dots** plays a short low tap for each fresh attack. A high tick marks any extra voice being tracked, only up to the point of prediction. No recordings, microphone, external samples or sibling checkout are needed to play.

## Check or take away

<!-- pocket-downloads -->

Open `pocket.html` beside its scripts, or make a portable copy. The export writes `research/_site/pocket.html` and a mono 24 kHz, 16-bit `pocket.wav` reel. The four bands play in page order, twice through A and twice through B. Each band has the short playback fades, with three quarters of a second of silence between bands.

```sh
python3 -B -m unittest discover -s tests -p 'test_pocket.py'
node research/pocket_export.cjs
```

The tests compare the player’s tallies with [independent bit counts](../rhythm.py) when Node is present. To verify the stored events with both sibling engines installed at the revisions above, run `python3 -B research/pocket_scores.py --check`.

*Developed with OpenAI Codex. The finite results concern these exact exercises. How well we can hear the events is a separate question.*

[Why an even rhythm saves a pulse](00g-halves.md) · [Next · Three strings and a missing fundamental](01-strings.md) · [Index](../README.md)
