#!/usr/bin/env python3
"""Build the course pages from src/ into plain HTML. Standard library only.

    python3 tools/build.py           write the pages
    python3 tools/build.py --check   fail if a page on disk is out of date

Listings and compiler output are never typed into the text. A page asks for
them by name, and they come from the example files that tools/verify.py runs.
docs/authoring.md describes the source format.
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import figures

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = "https://github.com/anomalyco/blood"
SITE = "https://blood-lang.org/"
PUBLIC = "https://code-in-blood.github.io/Tutorial-in-Blood/"
REPO = "https://github.com/Code-in-Blood/Tutorial-in-Blood"

# Reading order. (folder, label, short title)
PAGES = [
    ("chapters/00-setup", "0", "Set up and run"),
    ("chapters/01-values", "1", "Values and tests"),
    ("chapters/02-lending", "2", "Lending a value"),
    ("chapters/03-shapes", "3", "Shapes of data"),
    ("reviews/a", "Review A", "Chapters 0 to 3"),
    ("chapters/04-giving", "4", "Giving a value away"),
    ("chapters/05-views", "5", "Looking inside a value"),
    ("chapters/06-fixing", "6", "Fixing ownership errors"),
    ("reviews/b", "Review B", "Chapters 2 to 6"),
    ("chapters/07-failures", "7", "When things fail"),
    ("chapters/08-services", "8", "Asking for services"),
    ("practice/agent", "Practice", "Reviewing an agent's changes"),
    ("chapters/09-word-counter", "9", "Build the word counter"),
    ("practice/bill", "Practice", "Splitting a bill"),
    ("reviews/c", "Review C", "The whole course"),
]
# Pages from here on are for readers who want to write Blood themselves.
FURTHER = "chapters/09-word-counter"
EXTRA = ["", "why", "about"]

# Codes that show Google and Bing who owns the site: add "google: CODE" or
# "bing: CODE" to the top of src/index.md.
PROOFS = {"google": "google-site-verification", "bing": "msvalidate.01"}

KEYWORDS = set(
    "assert break catch continue derive else enum fail fails false fn for if in is layer let loop "
    "match move mut namespace needs priv provide pub requires return service struct test true try type view "
    "where while".split()
)
TOKEN = re.compile(
    r'(?P<com>//[^\n]*)|(?P<str>"(?:\\.|\$\{(?:[^{}"]|"[^"]*")*\}|[^"\\])*")'
    r"|(?P<num>\b\d[\d_.]*\b)|(?P<word>@?[A-Za-z_]\w*)"
)


def esc(text):
    return html.escape(text, quote=False)


def highlight(code):
    out, at = [], 0
    for m in TOKEN.finditer(code):
        out.append(esc(code[at : m.start()]))
        kind, text = m.lastgroup, m.group()
        if kind == "word":
            kind = "kw" if text in KEYWORDS or text[0] == "@" else None
        out.append(f'<span class="{kind}">{esc(text)}</span>' if kind else esc(text))
        at = m.end()
    out.append(esc(code[at:]))
    return "".join(out)


def inline(text):
    """`code`, **strong**, *emphasis* and [links](url). Raw HTML passes through."""
    kept = []

    def keep(fragment):
        kept.append(fragment)
        return f"\0{len(kept) - 1}\0"

    text = re.sub(r"``(.+?)``|`([^`]+)`", lambda m: keep(f"<code>{esc(m[1] or m[2])}</code>"), text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: keep(f'<a href="{html.escape(m[2])}">') + m[1] + keep("</a>"), text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*", r"<em>\1</em>", text)
    while "\0" in text:
        text = re.sub(r"\0(\d+)\0", lambda m: kept[int(m[1])], text)
    return text


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"[`*]", "", text).lower()).strip("-")


class Examples:
    """The programs beside a page, with the output verify.py recorded for them."""

    COMMAND = {"run": "blood run", "trap": "blood run", "test": "blood test", "testfail": "blood test",
               "refuse": "blood check", "check": "blood check", "lint": "blood lint"}

    def __init__(self, folder):
        self.dir = folder / "examples"
        self.modes, self.source, self.used = {}, {}, set()
        manifest = self.dir / "manifest.txt"
        if manifest.exists():
            for line in manifest.read_text().splitlines():
                if line.strip() and not line.startswith("#"):
                    name, mode, *rest = line.split()
                    args = [a[5:] for a in rest if a.startswith("args=")]
                    source = [a[3:] for a in rest if a.startswith("of=")]
                    self.source[name] = source[0] if source else name
                    self.modes[name] = (mode, args[0].replace(",", " ") if args else "")

    def code(self, name):
        if name not in self.modes:
            raise SystemExit(f"{self.dir}: no example called {name}")
        self.used.add(name)
        return (self.dir / f"{self.source[name]}.blood").read_text().rstrip("\n")

    def output(self, name):
        self.used.add(name)
        return (self.dir / f"{name}.out").read_text().rstrip("\n")

    def command(self, name):
        mode, args = self.modes[name]
        return self.COMMAND[mode] + (f" -- {args}" if args else "")


class Page:
    def __init__(self, folder):
        self.folder = folder
        self.examples = Examples(ROOT / folder)
        self.sections, self.count = [], 0
        source = ROOT / "src" / f"{folder or 'index'}.md"
        text = source.read_text()
        _, head, body = text.split("---\n", 2)
        self.meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        self.root = "../" * (folder.count("/") + 1) if folder else ""
        self.lines = body.split("\n")
        self.body = self.blocks(self.lines)

    # -- block level -------------------------------------------------------
    def blocks(self, lines):
        out, i = [], 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif m := re.fullmatch(r"\{(quiz|predict|hint|solution|recall|optional|figure|try|deeper)\b ?(.*)\}", line):
                end = self.closing(lines, i, m[1])
                out.append(getattr(self, "b_" + m[1])(m[2], lines[i + 1 : end]))
                i = end + 1
            elif m := re.fullmatch(r"\{(code|output)\s+(.*)\}", line):
                out.append(getattr(self, "i_" + m[1])(m[2]))
                i += 1
            elif m := re.match(r"(##+) (.*)", line):
                level = len(m[1])
                anchor = slugify(m[2])
                if level == 2:
                    self.sections.append((anchor, inline(m[2])))
                out.append(f'<h{level} id="{anchor}">{inline(m[2])}</h{level}>')
                i += 1
            elif line.startswith("```"):
                end = next(j for j in range(i + 1, len(lines)) if lines[j].startswith("```"))
                body = "\n".join(lines[i + 1 : end])
                kind = line[3:].strip()
                out.append(self.terminal(body, copy=kind == "copy") if kind != "blood" else self.listing(body, None))
                i = end + 1
            elif line.startswith("<"):
                end = i
                while end < len(lines) and lines[end].strip():
                    end += 1
                out.append("\n".join(lines[i:end]).replace("{root}", self.root))
                i = end
            elif re.match(r"(- |\d+\. )", line):
                end = i
                while end < len(lines) and lines[end].strip():
                    end += 1
                tag = "ul" if line.startswith("- ") else "ol"
                items = re.split(r"\n(?=- |\d+\. )", "\n".join(lines[i:end]))
                items = [inline(re.sub(r"^(- |\d+\. )", "", x).replace("\n", " ").replace("{root}", self.root)) for x in items]
                out.append(f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>")
                i = end
            elif line.startswith("|"):
                end = i
                while end < len(lines) and lines[end].startswith("|"):
                    end += 1
                out.append(self.table(lines[i:end]))
                i = end
            else:
                end = i
                while end < len(lines) and lines[end].strip() and not lines[end].startswith("{"):
                    end += 1
                if end == i:
                    raise SystemExit(f"{self.folder}: cannot read {line!r}")
                out.append("<p>" + inline(" ".join(lines[i:end]).replace("{root}", self.root)) + "</p>")
                i = end
        return "\n".join(out)

    def closing(self, lines, start, tag):
        for j in range(start + 1, len(lines)):
            if lines[j].strip() == "{/" + tag + "}":
                return j
        raise SystemExit(f"{self.folder}: {{{tag}}} opened on line {start + 1} of a block is never closed")

    def table(self, rows):
        cells = [[inline(c.strip()) for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
        head = "".join(f'<th scope="col">{c}</th>' for c in cells[0])
        body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[2:])
        return f'<div class="scroll" tabindex="0" role="region" aria-label="Table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

    # -- listings ----------------------------------------------------------
    def listing(self, code, full, start=1, label="main.blood"):
        rows = "\n".join(f'<span class="ln">{line}</span>' for line in self.split_spans(highlight(code)))
        style = f' style="counter-reset:ln {start - 1}"' if start != 1 else ""
        link = f'<a href="examples/{full}.blood">whole file</a>' if full else ""
        return (f'<figure class="listing"><figcaption><span>{label}</span>{link}</figcaption>'
                f'<pre tabindex="0"{style}><code>{rows}</code></pre></figure>')

    @staticmethod
    def split_spans(marked):
        return marked.split("\n")

    def i_code(self, arg):
        """{code NAME}, or {code NAME @fn one..test "two} for part of the file."""
        spec, _, label = arg.partition("|")
        name, _, part = spec.partition("@")
        name, code = name.strip(), self.examples.code(name.strip())
        if not part.strip():
            return self.listing(code, name, label=label.strip() or "main.blood")
        lines = code.split("\n")
        first, _, last = part.strip().partition("..")
        a, b = self.item(name, lines, first)[0], self.item(name, lines, last or first)[1]
        return self.listing("\n".join(lines[a:b]), name, a + 1, label.strip() or "main.blood, part")

    def item(self, name, lines, wanted):
        """Where a top-level definition starts and ends, found by its first words."""
        wanted = "pub fn main(" if wanted == "main" else wanted
        for a, line in enumerate(lines):
            if line.startswith(wanted):
                one_line = line.endswith("}")
                b = a if one_line else next(j for j in range(a, len(lines)) if lines[j] == "}")
                while a and lines[a - 1].startswith(("@", "///")):
                    a -= 1
                return a, b + 1
        raise SystemExit(f"{self.folder}: {name} has no line starting with {wanted!r}")

    def terminal(self, text, copy=False, label=""):
        cap = f"<figcaption><span>{label}</span></figcaption>" if label else ""
        flag = " data-copy" if copy else ""
        return f'<figure class="term"{flag}>{cap}<pre tabindex="0">{esc(text)}</pre></figure>'

    def i_output(self, arg):
        arg, _, closed = arg.partition("|")
        if closed:
            return f'<details class="reveal"><summary>{inline(closed.strip())}</summary>{self.i_output(arg)}</details>'
        name, *rest = arg.split()
        text = self.examples.output(name)
        if rest and rest[0].startswith("first="):
            text = "\n".join(text.split("\n")[: int(rest[0][6:])])
        return self.terminal(text, label="$ " + self.examples.command(name))

    # -- exercises ---------------------------------------------------------
    def next_id(self, kind):
        self.count += 1
        return f"{kind}{self.count}"

    def b_quiz(self, title, lines):
        """Question, then '- wrong || feedback' and '* right || feedback'."""
        split = next(i for i, l in enumerate(lines) if re.match(r"[-*] .*\|\|", l))
        options = []
        for line in lines[split:]:
            if re.match(r"[-*] ", line):
                options.append(line)
            elif line.strip():
                options[-1] += " " + line.strip()
        if sum(o[0] == "*" for o in options) != 1:
            raise SystemExit(f"{self.folder}: quiz {title!r} needs exactly one right answer")
        q, rows = self.next_id("q"), []
        for n, option in enumerate(options):
            answer, feedback = option[2:].split("||")
            right = option[0] == "*"
            rows.append(
                f'<div class="opt"><label><input type="radio" name="{q}" value="{n}"{" data-right" if right else ""}>'
                f"<span>{inline(answer.strip())}</span></label>"
                f'<p class="why" hidden><strong>{"Right." if right else "Not this one."}</strong> {inline(feedback.strip())}</p></div>')
        return (f'<form class="quiz" id="{q}"><fieldset><legend>{inline(title or "Check yourself")}</legend>'
                f'{self.blocks(lines[:split])}{"".join(rows)}'
                f'<button type="submit">Check answer</button><div class="fb" role="status"></div></fieldset></form>')

    def b_predict(self, arg, lines):
        """{predict example | title}: the reader types the output of an example."""
        name, _, title = arg.partition("|")
        name = name.strip()
        split = next((i for i, l in enumerate(lines) if re.match(r"- .*\|\|", l)), len(lines))
        known = []
        for line in lines[split:]:
            if line.strip():
                wrong, feedback = line[2:].split("||")
                known.append(f'<li data-is="{html.escape(wrong.strip())}">{inline(feedback.strip())}</li>')
        q, expected = self.next_id("p"), self.examples.output(name)
        rows = expected.count("\n") + 1
        return (f'<form class="predict" id="{q}"><fieldset><legend>{inline(title.strip() or "Predict the output")}</legend>'
                f'{self.blocks(lines[:split])}<label for="{q}-in">What does it print?</label>'
                f'<textarea id="{q}-in" rows="{rows + 1}" spellcheck="false" autocapitalize="off" autocomplete="off"></textarea>'
                f'<ul class="known" hidden>{"".join(known)}</ul><button type="submit">Check prediction</button>'
                f'<div class="fb" role="status"></div></fieldset>'
                f'<details><summary>Show the real output</summary>{self.i_output(name)}</details></form>')

    def b_recall(self, title, lines):
        rows = []
        for line in lines:
            if line.strip():
                q, a = line.split("||")
                rows.append(f"<details><summary>{inline(q.strip())}</summary><p>{inline(a.strip())}</p></details>")
        lead = f'<p class="lead">{inline(title)}</p>' if title else ""
        return f'<div class="recall">{lead}{"".join(rows)}</div>'

    def b_hint(self, title, lines):
        return f'<details class="hint"><summary>{inline(title or "Hint")}</summary>{self.blocks(lines)}</details>'

    def b_solution(self, title, lines):
        return f'<details class="solution"><summary>{inline(title or "One solution")}</summary>{self.blocks(lines)}</details>'

    def b_optional(self, title, lines):
        return f'<details class="optional"><summary>Optional: {inline(title)}</summary>{self.blocks(lines)}</details>'

    def b_try(self, title, lines):
        return f'<section class="try" aria-label="Exercise: {html.escape(title)}"><h3>{inline(title)}</h3>{self.blocks(lines)}</section>'

    def b_deeper(self, title, lines):
        """An exercise off the main route, closed until the reader opens it."""
        return f'<details class="optional"><summary>Optional exercise. {inline(title)}</summary>{self.blocks(lines)}</details>'

    def b_figure(self, name, lines):
        caption = inline(" ".join(l for l in lines if l.strip()))
        return f'<figure class="diagram"><div class="panels">{figures.draw(name)}</div><figcaption>{caption}</figcaption></figure>'

    # -- the page around it ------------------------------------------------
    def contents(self):
        items = []
        for folder, label, title in PAGES:
            here = folder == self.folder
            if folder == FURTHER:
                items.append('<li class="part">Going further</li>')
            name = f"{label}. {title}" if label.isdigit() else f"{label}: {title}"
            sub = ""
            if here and self.sections:
                sub = "<ol>" + "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in self.sections) + "</ol>"
            cls = ' class="rev"' if not label.isdigit() else ""
            cur = ' aria-current="page"' if here else ""
            items.append(f'<li{cls}><a href="{self.root}{folder}/"{cur}>{name}</a>{sub}</li>')
        return "<ol>" + "".join(items) + "</ol>"

    def pager(self):
        order = [p[0] for p in PAGES]
        if self.folder not in order:
            return ""
        at, parts = order.index(self.folder), []
        for step, word, rel in ((-1, "Previous", "prev"), (1, "Next", "next")):
            if 0 <= at + step < len(order):
                folder, label, title = PAGES[at + step]
                name = f"{label}. {title}" if label.isdigit() else f"{label}: {title}"
                parts.append(f'<a rel="{rel}" class="{rel}" href="{self.root}{folder}/"><span>{word}</span> {name}</a>')
        return f'<nav class="pager" aria-label="Previous and next">{"".join(parts)}</nav>'

    def render(self):
        m, r = self.meta, self.root
        label = next((l for f, l, _ in PAGES if f == self.folder), None)
        kicker = f'<p class="kicker">{"Chapter " + label if label.isdigit() else label}</p>' if label else ""
        full = m["search"] if self.folder in ("", "why", "about") else f"{m['search']} · Tutorial in Blood"
        proofs = "".join(f'<meta name="{name}" content="{html.escape(m[key])}">\n' for key, name in PROOFS.items() if key in m)
        lede = f'<p class="lede">{inline(m["lede"])}</p>' if "lede" in m else ""
        home = ' aria-current="page"' if not self.folder else ""
        why = ' aria-current="page"' if self.folder == "why" else ""
        about = ' aria-current="page"' if self.folder == "about" else ""
        aside = f'<nav class="contents" id="contents" aria-label="Course contents"><h2>Contents</h2>{self.contents()}</nav>'
        script = f'<script src="{r}assets/course.js" defer></script>'
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{html.escape(m['description'])}">
{proofs}<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(m['description'])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{PUBLIC}{self.folder + '/' if self.folder else ''}">
<link rel="canonical" href="{PUBLIC}{self.folder + '/' if self.folder else ''}">
<link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}assets/style.css">
{script}
<noscript><style>.why[hidden]{{display:block!important}}form button{{display:none}}</style></noscript>
</head>
<body>
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><a class="name" href="{r or './'}"{home}>Tutorial in Blood</a>
<nav aria-label="Site"><a href="#contents">Contents</a><a href="{r}why/"{why}>Why Blood</a><a href="{r}about/"{about}>About</a><a href="{SITE}">Blood</a></nav></header>
<div class="layout">
<main id="main">
{kicker}<h1>{inline(m['title'])}</h1>
{lede}
{self.body}
{self.pager()}
</main>
{aside}
</div>
<footer class="foot">
<p>Blood is made by <a href="{UPSTREAM}">the Blood project</a> and published under the MIT license. This is an independent tutorial about it, not an official Blood resource. Its examples were run with Blood 0.0.26.</p>
<p><a href="{UPSTREAM}">Blood on GitHub</a> · <a href="{SITE}">blood-lang.org</a> · <a href="{REPO}">Source of this tutorial</a> · Text under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>
</footer>
</body>
</html>
"""


def sitemap():
    """The list of pages for search engines."""
    urls = (PUBLIC + (folder + "/" if folder else "") for folder in EXTRA + [p[0] for p in PAGES])
    rows = "".join(f"  <url><loc>{esc(url)}</loc></url>\n" for url in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')


def main():
    check, stale, files = "--check" in sys.argv, [], {}
    for folder in EXTRA + [p[0] for p in PAGES]:
        page = Page(folder)
        unused = set(page.examples.modes) - page.examples.used
        if unused:
            print(f"note: {folder}: examples not shown on the page: {', '.join(sorted(unused))}")
        files[ROOT / folder / "index.html"] = page.render()
    files[ROOT / "sitemap.xml"] = sitemap()
    for target, text in files.items():
        if check:
            if not target.exists() or target.read_text() != text:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
    if stale:
        raise SystemExit("out of date, run tools/build.py: " + ", ".join(stale))
    print("pages are up to date" if check else f"built {len(EXTRA) + len(PAGES)} pages")


if __name__ == "__main__":
    main()
