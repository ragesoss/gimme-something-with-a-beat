# Bring a counterexample

Pick a problem, tell us which assumptions you used and show us where the answer changes. A short argument in an issue is welcome. No code is required to ask a good question.

## Three places to start

- **By ear.** Take the [four notes](studies/00-beat.md). Write one more attack time that fits exactly one of the proposed grids. How much timing error could your example tolerate? Say whether the drummer leads or listens.
- **On paper.** In [Study 1](studies/01-strings.md), replace the measured orders 3, 5, 7 with another triple. Can you always make a pair of physically allowed tunings with the same three rows and distinct first partials? Check what happens if order 1 is already observed.
- **With code.** Extend [Study 5](studies/05-album.md) to three pitch choices. Find two collections of passages with identical per-key possibilities and different answers to the same target. Include the smallest case you can find and the script that checks it.

## Sending work

Open an issue for a sketch, a failed argument, a reference or a listening observation. For a pull request, link your study from the index or notebook. Keep a mathematical claim, a computation on finite cases and a listening impression distinguishable. Mark conjectures as such. Cite prior work where it applies. If you use AI assistance, please describe what it produced and what you checked.

This first collection works with generated signals. Use reproducible synthetic examples that you can share. Leave commercial audio, personal recordings, private transcriptions and proprietary samples out of issues and commits. No application install or audio hardware is needed.

```sh
python3 examples.py
python3 -m unittest discover -s tests -v
```

If you change the sounds or diagrams, run `python3 render.py` and check the generated files. Audio is mono 16-bit PCM at 24 kHz. Keep listening opt-in. Explain the signal before any playback edits such as fades.

## Licences and credit

Code, including Python, tests and the HTML player's markup, CSS and JavaScript, is distributed under the [GNU General Public License, version 3 only](LICENSE) (GPL-3.0-only). Original prose, including the words in the player, mathematical exposition, scores, figures and synthetic audio are distributed under [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0.txt) (CC BY 4.0). Quoted material and linked works remain under their respective terms.

Please contribute material you can offer under the applicable licence. To credit an adapted study or sound, give the study title, its contributors, [the repository](https://github.com/ragesoss/gimme-something-with-a-beat), the [licence](https://creativecommons.org/licenses/by/4.0/) and a note of your changes. Authors may add a credit to the relevant study.

[Back to the studies](README.md)
