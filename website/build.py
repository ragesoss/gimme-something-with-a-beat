# SPDX-License-Identifier: GPL-3.0-only
"""Turn the checked-in essays and offline exercises into a GitHub Pages site."""

from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import unquote, urlsplit
import wave
from array import array
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "_site"
REPO = "https://github.com/ragesoss/gimme-something-with-a-beat"
NAME = "Gimme Something with a Beat"
TOPICS = ("Rhythm", "Tuning", "The bridge", "Notes and damping", "Drift", "The album", "Choosing an experiment")
GUIDES = {"RESULTS": "Results", "NOTEBOOK": "Notebook", "PROBES": "Compare readings",
          "READING": "Reading list", "CONTRIBUTING": "Contribute"}
STUDIES = sorted((ROOT/"studies").glob("*.md"))
TITLES = {p: re.sub(r"^# (?:\d+ · )?", "", p.read_text().splitlines()[0]) for p in STUDIES}
FALLBACK = {"02h": "variation", "03m": "nine", "03n": "eight", "05b": "t20"}
EXERCISES = ("one-more-bar.html", "pocket.html", "rhythm.html")
NODE = shutil.which("node")


def number(path):
    return path.stem.partition("-")[0]


def url(path):
    return "studies/"+path.stem+".html"


def topic(path):
    return int(path.name[:2])


def menu(prefix, active):
    links = [("essays.html", "Essays"), ("listen.html", "Listening room"),
             ("one-more-bar.html", "One more bar"), ("RESULTS.html", "Results"),
             ("NOTEBOOK.html", "Notebook")]
    nav = "".join(f'<a href="{prefix}{href}"'+(' aria-current="page"' if href == active else '')+
                  f'>{label}</a>' for href, label in links)
    return f'''<a class="skip" href="#content">Skip to content</a>
<nav class="mast" aria-label="Main"><div>
<a class="brand" href="{prefix}index.html"><img src="{prefix}mark.svg" width="35" height="35" alt="">{NAME}</a>
<button class="nav-toggle" aria-controls="site-links" aria-expanded="false" hidden>Menu</button>
<div id="site-links">{nav}</div></div></nav>'''


def foot(prefix):
    more = "".join(f'<a href="{prefix}{item}.html">{label}</a>' for item, label in GUIDES.items())
    return f'''<div class="site-end" role="navigation" aria-label="Further reading">
    <a href="{prefix}essays.html">All essays</a>{more}<a href="{REPO}">GitHub ↗</a>
    <a href="{REPO}/archive/refs/heads/main.zip">Offline ZIP ↓</a>
    <small>Original writing and audio · <a href="{REPO}/blob/main/LICENSE-CC-BY-4.0.txt">CC BY 4.0</a>
    &nbsp; Code · <a href="{REPO}/blob/main/LICENSE">GPL v3</a></small></div>'''


def assets(prefix):
    return f'''<link rel="icon" href="{prefix}mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}site.css"><script defer src="{prefix}site.js"></script>'''


def page(name, title, body, kind, active):
    prefix = "../" if "/" in name else ""
    title = (escape(title)+" · " if title else "")+NAME
    (OUT/name).write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>{assets(prefix)}</head><body class="book {kind}">
{menu(prefix, active)}<main id="content">{body}</main>{foot(prefix)}</body></html>
''')


def convert(path):
    # Older texmath readers reject the plain-TeX switch used in some subscripts.
    source = re.sub(r"\{\\rm ([a-zA-Z]+)\}", r"{\\mathrm{\1}}", path.read_text())
    command = ["pandoc", "-f", "gfm+tex_math_dollars", "-t", "html5", "--wrap=none",
               "--no-highlight", "--mathml"]
    html = subprocess.run(command, input=source, text=True, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if 'class="math ' in html.stdout:
        raise ValueError(f"Unconverted maths in {path.name}\n{html.stderr}")
    # Scroll long equations without changing the browser's native MathML layout.
    return re.sub(r'<math display="(inline|block)".*?</math>',
                  lambda m: f'<span class="equation {m[1]}">{m[0]}</span>', html.stdout, flags=re.S)


def links(text, base):
    def fix(m):
        href = m[1]
        if href.startswith(("#", "https:", "http:", "mailto:")):
            return m[0]
        raw, mark, anchor = href.partition("#")
        target = (base / raw).resolve().relative_to(ROOT)
        if target.name == "README.md":
            href = raw[:-len("README.md")]+"essays.html"
        elif raw.endswith(".md"):
            href = raw[:-3]+".html"
        elif raw.endswith((".py", ".cpp", ".js", ".json", ".txt")) or raw == "LICENSE":
            href = f"{REPO}/blob/main/{target.as_posix()}"
        else:
            return m[0]
        return f'href="{href}{mark}{anchor}"'
    return re.sub(r'href="([^"]+)"', fix, text)


def player_link(path):
    source = path.read_text()
    for name in EXERCISES:
        match = re.search(re.escape(name) + r"(?:#[\w-]+)?", source)
        if match:
            return match[0]
    anchors = re.findall(r"listen\.html#([\w-]+)", source)
    clips = re.findall(r"audio/([\w-]+\.wav)", source)
    dest = FALLBACK.get(number(path)) or next(iter(anchors), None)
    if not dest and clips:
        dest = CLIPS.get(clips[0])
    return "listen.html#"+(dest or f"part-{topic(path)}")


def article(path):
    study = path in TITLES
    prefix = "../" if study else ""
    name = url(path) if study else path.stem+".html"
    html = links(convert(path), path.parent)
    if "<!-- pocket-downloads -->" in html:
        html = html.replace("<!-- pocket-downloads -->", pocket_downloads(prefix) if NODE else "")
    heading = re.match(r'<h1 id="([^"]+)">(.+?)</h1>\n', html)
    title = TITLES[path] if study else unescape(heading[2])
    html = html[heading.end():].replace("<table>", '<div class="scroll-table" tabindex="0"><table>')
    html = html.replace("</table>", "</table></div>")
    # Preserve the file links as a fallback. JS enhances them with playback.
    html = html.replace('<a href="../audio/', '<a class="sample" href="../audio/')
    html = html.replace('<a href="audio/', '<a class="sample" href="audio/')
    sections = re.findall(r'<h2 id="([^"]+)">(.+?)</h2>', html)
    contents = ''.join(f'<a href="#{key}">{label}</a>' for key, label in sections)
    sidebar = (f'<details class="contents" open><summary>On this page</summary>{contents}</details>'
               if contents else "")
    if study:
        j = STUDIES.index(path)
        family = TOPICS[topic(path)]
        crumb = f'<a href="../essays.html#part-{topic(path)}">{escape(family)}</a> / {number(path)}'
        activity = f'<a class="activity" href="../{player_link(path)}">Try the exercise ↗</a>'
        prev = STUDIES[j-1] if j else None
        nxt = STUDIES[j+1] if j+1 < len(STUDIES) else None
        bottom = "".join(f'<a href="{p.stem}.html"><small>{label}</small>{escape(TITLES[p])}</a>'
                         if p else '<a href="../essays.html"><small>Index</small>All essays</a>'
                         for p, label in ((prev, "← Previous"), (nxt, "Next →")))
    else:
        crumb = f'<a href="index.html">Home</a> / {GUIDES[path.stem]}'
        activity = '<a class="activity" href="listen.html">Listening room ↗</a>'
        bottom = '<a href="essays.html">Browse all essays →</a>'
    body = f'''<div class="reader"><article>
    <div class="trail">{crumb}</div><h1 id="{heading[1]}">{escape(title)}</h1>
    <div class="tools">{activity}<a href="{REPO}/blob/main/{path.relative_to(ROOT)}">Source ↗</a></div>
    <div class="prose">{html}</div><nav class="turn" aria-label="Continue">{bottom}</nav>
    </article><aside>{sidebar}<a class="back" href="#content">Back to top ↑</a></aside></div>'''
    page(name, title, body, "essay", "essays.html" if study else name)


def library():
    groups, jumps = [], []
    for i, label in enumerate(TOPICS):
        entries = []
        for p in STUDIES:
            if topic(p) == i:
                entries.append(f'''<li><a href="{url(p)}"><span>{number(p)}</span>{escape(TITLES[p])}</a>
                <a class="try" href="{player_link(p)}" aria-label="Try {escape(TITLES[p])}">Try ↗</a></li>''')
        groups.append(f'<section id="part-{i}"><h2>{label}</h2><ol>{"".join(entries)}</ol></section>')
        jumps.append(f'<a href="#part-{i}">{label}</a>')
    body = f'''<div class="library"><div class="trail">Index / {len(STUDIES)} essays</div>
    <h1>Find a question</h1><p>Read an essay or go straight to its listening example or experiment.</p>
    <div class="find" hidden><label for="filter">Filter by title or topic</label>
    <input type="search" id="filter" placeholder="Try “bridge” or “damper”"><output for="filter" id="matches"></output></div>
    <div class="shelves"><nav aria-label="Topics">{"".join(jumps)}</nav><div>{"".join(groups)}</div></div></div>'''
    page("essays.html", "Essays", body, "index", "essays.html")


def pocket_downloads(prefix=""):
    return (f'<p><a download href="{prefix}downloads/pocket.html">Download the offline player</a>'
            f' · <a download href="{prefix}downloads/pocket.wav">Download the 50-second sampler (WAV)</a></p>')


def players():
    for name in ("listen.html", *EXERCISES):
        text = links((ROOT/name).read_text(), ROOT)
        text = text.replace("</head>", assets("")+"</head>") if "</head>" in text else text.replace(
            "<main>", assets("")+'<body><main>')
        text = text.replace("<body>", '<body class="player">'+menu("", name))
        text = text.replace("<main>", '<main id="content">')
        if name == "pocket.html" and NODE:
            subprocess.run([NODE, ROOT/"research/pocket_export.cjs", OUT/"downloads"], check=True)
            text = text.replace("</footer>", pocket_downloads()+"</footer>")
        if name == "listen.html":
            jumps = "".join(f'<a href="#part-{i}">{t}</a>' for i, t in enumerate(TOPICS))
            sections = iter(range(len(TOPICS)))
            def add_section(m):
                i = next(sections)
                p = next(p for p in STUDIES if topic(p) == i)
                return f'<section id="part-{i}"><a class="read-part" href="{url(p)}">Read the essay ↗</a>'
            text = re.sub("<section>", add_section, text)
            text = text.replace('<main id="content">', f'<main id="content"><nav class="jump" aria-label="Topics">{jumps}</nav>')
            text = text.replace('Gimme Something with a <em>Beat</em>', 'Listening room')
            targets = {}
            for p in STUDIES:
                dest = player_link(p)
                if "#" in dest:
                    targets.setdefault(dest.split("#")[1], []).append(p)
            def related(m):
                pages = targets.get(m[1], [])
                links = " · ".join(f'<a href="{url(p)}">{escape(TITLES[p])}</a>' for p in pages)
                return m[0]+(f'<p class="related">Read &nbsp; {links}</p>' if links else "")
            text = re.sub(r'<details id="([\w-]+)"><summary>.*?</summary>', related, text)
            text = re.sub(r'<audio id="(t\d+)".*?</audio></div>', related, text)
        text = text.replace("</main>", '</main>'+foot(""))
        text = text.replace(f"{REPO}/blob/main/studies/06-design.md", "studies/06-design.html")
        (OUT/name).write_text(text)


def waveform():
    with wave.open(str(ROOT/"audio/jam-question.wav")) as f:
        samples = array("h", f.readframes(f.getnframes()))
    if sys.byteorder == "big":
        samples.byteswap()
    peak = max(map(abs, samples))
    result = []
    for j in range(240):
        part = samples[j*len(samples)//240:(j+1)*len(samples)//240]
        height = round(49*max(map(abs, part))/peak, 2)
        result.append(f'M{20+2*j} {94-height}v{2*height}')
    return "".join(result)


CLIPS = dict((file, key) for key, file in re.findall(r'<audio id="(t\d+)".*?src="audio/([^"]+)"',
                                                    (ROOT/"listen.html").read_text()))


class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr == "id":
                if value in self.ids:
                    raise ValueError("duplicate id "+value)
                self.ids.add(value)
            if attr in ("href", "src"):
                self.urls.append(value)


def verify():
    pages = {}
    for path in OUT.rglob("*.html"):
        pages[path] = parser = Check()
        parser.feed(path.read_text())
    missing = []
    for path, parser in pages.items():
        for href in parser.urls:
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            dest = (path.parent/unquote(url.path)).resolve() if url.path else path
            if not dest.is_relative_to(OUT) or not dest.is_file() or (
                    dest in pages and url.fragment and unquote(url.fragment) not in pages[dest].ids):
                missing.append(f"{path.name} → {href}")
    if missing:
        raise ValueError("\n".join(missing))
    print(f"Checked {len(pages)} pages, {len(STUDIES)} essays and {sum(len(p.urls) for p in pages.values())} links and assets.")


def main():
    OUT.mkdir(exist_ok=True)
    (OUT/"studies").mkdir(exist_ok=True)
    for folder in ("audio", "figures"):
        shutil.copytree(ROOT/folder, OUT/folder, dirs_exist_ok=True)
    for path in [*ROOT.glob("*.js"), ROOT/"dialogue.html", HERE/"site.css", HERE/"site.js", HERE/"mark.svg"]:
        shutil.copy(path, OUT/path.name)
    for p in [*STUDIES, *(ROOT/(name+".md") for name in GUIDES)]:
        article(p)
    library()
    players()
    home = (HERE/"home.html").read_text().replace("@wave@", waveform())
    page("index.html", "", home.replace("@count@", str(len(STUDIES))), "start", "index.html")
    verify()


if __name__ == "__main__":
    main()
