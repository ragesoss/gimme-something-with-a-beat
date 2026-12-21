# The drummer’s two jobs

The pianist plays D, F♯, A, E. The drummer can either listen to the pianist or set the pulse for the pianist. Same room, same four notes. Which way does the information flow?

[Listen first](../audio/jam-question.wav) · [Count in at 90](../audio/jam-90.wav) · [Count in at 120](../audio/jam-120.wav)

## When the drummer listens

Give the drummer only the four attack times in seconds,

$$
0,\quad 1/3,\quad 1,\quad 4/3.
$$

Suppose the first note is on a beat, tempo is constant and there are two proposed readings. Straight eighths divide a beat equally. Our idealised swing puts the offbeat two thirds of the way through a beat.

| Time | 90 BPM, straight | 120 BPM, swung |
|---|---|---|
| 0 | Beat 1 | Beat 1 |
| ⅓ | Offbeat after 1 | Offbeat after 1 |
| 1 | Offbeat after 2 | Beat 3 |
| 1⅓ | Beat 3 | Offbeat after 3 |

Every attack fits both grids. Even an exact clock leaves the third note in two different musical places. A listening drummer can prefer an interpretation based on experience. If the drummer derives a beat estimate entirely from those same four times, counting that estimate as a second, independent observation would use the evidence twice.

## When the drummer plays

Now the drummer chooses a tempo and plays an audible count. Assume the pianist agrees to that pulse, with the first beat at time zero. The next beat is either $2/3$ or $1/2$ second. One independent timestamp of that next beat, with absolute error at most $\epsilon$, guarantees a choice between these readings when

$$
2\epsilon < |2/3-1/2|=1/6.
$$

At $\epsilon=1/12$ second the report $7/12$ could belong to either. The boundary is sharp. This calculation assumes the first beat is known exactly and the report really is the *next* beat. A missed beat or a player who ignores the count changes the problem.

In the examples the reference pulse is a light pitched click mixed into an unchanged performance. A real musician might respond to a count by changing the performance itself.

## What changed when the music swung?

[Four bars with broken chords](../audio/jam-straight.wav) · [The same melody with a walking bass](../audio/jam-swing.wav)

Both versions have 27 melody notes in the same pitch order at 120 BPM. In the second version the offbeats move from one half to two thirds of a beat. Their accents, the accompaniment and the harmony change too. Can you keep tapping through the change?

Try [the score in Python](../phrase.py). Hold the accompaniment fixed and move only the melody's offbeats. Or play the bass alone. Which observation does the most to distinguish the pulse from its subdivisions?

## The other beat

[Sound A](../audio/00-a.wav) and [sound B](../audio/00-b.wav) both pulse twice per second. One uses two steady tones. The other plays the same half-second pulse eight times with the same starting phase.

$$
A(t)=\sin(2\pi t)\cos(2\pi 440t)
=\tfrac12[\sin(2\pi441t)-\sin(2\pi439t)]
$$

$$
B(t)=|\sin(2\pi t)|\cos(2\pi440t).
$$

![Signed gains for the two sounds. The first changes sign every half-second, the second stays positive. Squaring makes the curves identical.](../figures/beats.svg)

Their squares agree at every instant. **Any reader given only those squares, even at full sample rate, must give the same answer on both.** The claim also holds after averaging those squares in any windows. A reader that filters the waveform into bands before squaring may keep more information.

One signed comparison distinguishes the examples. At 24 kHz multiply a sample by the sample 12,000 places later and sum over the first half-second. On A the sum is negative and on B positive. The second half-second is exactly the negative or the repeat of the first. Zero samples contribute nothing.

This distinguishes the waveforms. It does not identify how many times a particular hammer moved. A controlled synthesiser could produce either signal with one key press.

## Questions for a listening drummer

- If you know the tempo but lose the downbeat, which ambiguity survives? Construct a pair with the same beat times and different bar lines.
- How much phase uncertainty can the signed comparison handle? Try a detuned carrier or a small error in the half-second lag.
- In an ambiguous chord, when does a reliable beat rule out a proposed attack? Separate a physical impossibility from a stylistic preference. A pianist can play off the beat.

[Next · Three strings and a missing fundamental](01-strings.md) · [Index](../README.md)
