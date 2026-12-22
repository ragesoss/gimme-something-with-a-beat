# Web edition

[Open the site](https://ragesoss.github.io/gimme-something-with-a-beat/). The opening page lets you count the same four notes at either tempo. Search by title or topic under **Essays**. **Try** takes you to the corresponding sound or experiment.

## Preview locally

From the repository root with Python 3.10 or later and Pandoc 3.11 on your path, run

~~~sh
python3 website/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
~~~

Open [the preview](http://127.0.0.1:8000/). The build checks the generated pages for missing local files, broken section links, duplicate IDs and unconverted maths. GitHub Actions builds from a clean checkout on every push to main and deploys the checked output to GitHub Pages.

## Adding an essay

Edit the Markdown in `studies/`. The filename supplies the topic and reading order, and the first heading supplies the title. The index, previous and next links and essay count follow automatically. The first listening room link or recognised audio clip selects the exercise. Use the mapping in [build.py](build.py) to give another exercise priority. The builder adds navigation to copies of the two interactive pages, so the original HTML files still work offline with the downloaded assets.

The site uses native MathML and serves its own audio, figures, styles and scripts. OpenAI Codex developed the web edition. See [licences and credit](../CONTRIBUTING.md#licences-and-credit).
