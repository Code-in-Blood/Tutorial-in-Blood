#!/usr/bin/env python3
"""Build the course pages from src/ into plain HTML. Standard library only.

    python3 tools/build.py           write the pages
    python3 tools/build.py --check   fail if a page on disk is out of date

Listings and compiler output are never typed into the text. A page asks for
them by name, and they come from the example files that tools/verify.py runs.
docs/authoring.md describes the source format.
"""
import html
import json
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
VERSION = "0.0.26"  # the Blood the examples were run with

# One page per error code, in the order of errors/. (code, what happened)
ERRORS = [
    ("use_after_move", "A value is used after it was given away"),
    ("live_view", "Something changes while a view of it is still in use"),
    ("view_escapes", "A view would outlive the value it looks at"),
    ("aliased_call_arguments", "Two arguments of one call reach the same value, and one may change it"),
    ("aliased_loop_source", "A list changes while a loop is walking through it"),
    ("cannot_mutate_immutable_borrow", "A function changes a parameter that it may only read"),
    ("convention_mismatch", "A call leaves out <code>mut</code> or <code>move</code>"),
    ("type_mismatch", "A value has another type than the one expected"),
    ("untyped_literal", "A number or an empty list does not say its type"),
    ("invalid_operator", "An operator such as <code>+</code> does not exist for this type"),
    ("unbound_name", "Nothing has this name"),
    ("missing_struct_field", "A struct is created without one of its fields"),
    ("non_exhaustive_match", "A <code>match</code> or <code>catch</code> leaves out a case"),
    ("trait_impl", "A type lacks an ability such as comparing or printing"),
    ("unhandled_failure", "A call can fail, and nothing answers that"),
    ("service_wiring", "A function uses a file, the terminal or another service without asking"),
    ("contract_violation_static", "A value breaks a <code>requires</code> or <code>where</code> rule"),
    ("traps", "Errors that stop a running program, such as <code>integer_overflow</code>"),
]
TRAPS = ["integer_overflow", "bounds_check", "division_by_zero", "utf8_boundary", "requires_violation"]
EXTRA = ["", "python", "errors", "why", "about", "accessibility"]
FOLDERS = EXTRA + [p[0] for p in PAGES] + [f"errors/{code}" for code, _ in ERRORS]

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


def plain(marked):
    """The words of a piece of HTML."""
    return html.unescape(re.sub(r"<[^>]*>", "", marked))


def day(iso):
    """2026-12-31 as 31 December 2026."""
    year, month, date = iso.split("-")
    names = "January February March April May June July August September October November December".split()
    return f"{int(date)} {names[int(month) - 1]} {year}"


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
        for need in ("title", "search", "description", "published", "updated"):
            if need not in self.meta:
                raise SystemExit(f"{source}: no {need}: line at the top")
        self.lines = body.split("\n")
        self.body = self.blocks(self.lines)

    # -- block level -------------------------------------------------------
    def blocks(self, lines):
        out, i = [], 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif m := re.fullmatch(r"\{(quiz|predict|hint|solution|recall|optional|figure|try|deeper|errors)\b ?(.*)\}", line):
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
        cells = [[inline(c.strip().replace("\\|", "|")) for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
        if not all(cells[0]):
            raise SystemExit(f"{self.folder}: a table has an empty heading: {rows[0]}")
        head = "".join(f'<th scope="col">{c}</th>' for c in cells[0])
        # With three columns or more, the first one names the row.
        first = ('<th scope="row">', "</th>") if len(cells[0]) > 2 else ("<td>", "</td>")
        body = "".join("<tr>" + first[0] + r[0] + first[1] + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in cells[2:])
        label = html.escape(f"Table: {plain(self.sections[-1][1]) if self.sections else plain(inline(self.meta['title']))}")
        return f'<div class="scroll" data-name="{label}"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

    # -- listings ----------------------------------------------------------
    def listing(self, code, full, start=1, label="main.blood"):
        rows = "\n".join(f'<span class="ln">{line}</span>' for line in self.split_spans(highlight(code)))
        style = f' style="counter-reset:ln {start - 1}"' if start != 1 else ""
        file = f"{full}.blood" if full else ""
        link = f'<a href="examples/{file}">whole file<span class="vh">, {file}</span></a>' if full else ""
        name = f"Program {file}" if full else "Program fragment"
        return (f'<figure class="listing" aria-label="{name}"><figcaption><span>{label}</span>{link}</figcaption>'
                f'<pre data-name="{name}"{style}><code>{rows}</code></pre></figure>')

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
        name = html.escape("Commands to type" if copy else f"Output of {label[2:]}" if label.startswith("$ ") else "Text")
        return f'<figure class="term" aria-label="{name}"{flag}>{cap}<pre>{esc(text)}</pre></figure>'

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
        panels = figures.draw(name)
        words = "".join(f"<dt>{esc(title)}</dt><dd>{esc(desc)}</dd>" for _, title, desc in panels)
        about = f'<span class="vh">: {esc("; ".join(title for _, title, _ in panels))}</span>'
        return (f'<figure class="diagram"><div class="panels">{"".join(drawing for drawing, _, _ in panels)}</div>'
                f'<figcaption>{caption}</figcaption>'
                f'<details class="words-for"><summary>The drawing in words{about}</summary><dl>{words}</dl></details></figure>')

    def b_errors(self, _, lines):
        rows = "".join(f'<li><a href="{self.root}errors/{code}/">{"Traps" if code == "traps" else f"<code>{code}</code>"}</a><p>{what}</p></li>'
                       for code, what in ERRORS)
        return f'<ul class="toc codes">{rows}</ul>'

    def errors_here(self):
        """Links to the pages about the error codes that this chapter's examples show."""
        if not self.folder.startswith("chapters/"):
            return ""
        manifest = (ROOT / self.folder / "examples/manifest.txt").read_text().split("\n")
        shown = {line.split()[2] for line in manifest if re.match(r"\w+ (refuse|trap) ", line)}
        links = [f'<a href="{self.root}errors/{code}/"><code>{code}</code></a>' for code, _ in ERRORS if code in shown]
        links += [f'<a href="{self.root}errors/traps/#{slugify(code)}"><code>{code}</code></a>' for code in TRAPS if code in shown]
        if not links:
            return ""
        return ('<h2 id="errors-in-this-chapter">Errors in this chapter</h2><p>Each of these has a page with its cause and its fix: '
                + ", ".join(links) + ".</p>")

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

    def data(self, full):
        """The page described for search engines, in schema.org's terms."""
        m, url = self.meta, PUBLIC + (self.folder + "/" if self.folder else "")
        makers = {"@type": "Organization", "name": "Tutorial in Blood contributors", "url": REPO}
        course = {"@type": "Course", "@id": PUBLIC + "#course", "name": "Tutorial in Blood", "url": PUBLIC}
        page = {"@type": "TechArticle", "headline": full}
        if not self.folder:
            page = {**course, "provider": makers}
        page.update({
            "url": url, "description": m["description"], "inLanguage": "en", "datePublished": m["published"], "dateModified": m["updated"],
            "author": makers, "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
            "about": {"@type": "ComputerLanguage", "name": "Blood", "url": SITE}, "image": PUBLIC + "assets/share.png"})
        graph = [page]
        if self.folder:
            page["isPartOf"] = course
            trail = [("Tutorial in Blood", PUBLIC)]
            if self.folder.startswith("errors/"):
                trail.append(("Compiler errors", PUBLIC + "errors/"))
            trail.append((re.sub("[`*]", "", m["title"]), url))
            graph.append({"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": n, "name": name, "item": where} for n, (name, where) in enumerate(trail, 1)]})
        return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")

    def render(self):
        m, r = self.meta, self.root
        label = next((l for f, l, _ in PAGES if f == self.folder), None)
        kicker = f'<p class="kicker">{"Chapter " + label if label.isdigit() else label}</p>' if label else ""
        if self.folder.startswith("errors/"):
            kicker = f'<p class="kicker"><a href="{r}errors/">Compiler errors</a></p>'
        full = m["search"] if self.folder in EXTRA else f"{m['search']} · Tutorial in Blood"
        summary = (f'<details class="summary"><summary>Summary of this chapter, for looking things up (gives away some answers)</summary>'
                   f'<p>{inline(m["summary"])}</p></details>') if "summary" in m else ""
        checked = f'<p class="checked">Last checked with Blood {VERSION}. Page updated <time datetime="{m["updated"]}">{day(m["updated"])}</time>.</p>'
        proofs = "".join(f'<meta name="{name}" content="{html.escape(m[key])}">\n' for key, name in PROOFS.items() if key in m)
        lede = f'<p class="lede">{inline(m["lede"])}</p>' if "lede" in m else ""
        home = ' aria-current="page"' if not self.folder else ""
        why = ' aria-current="page"' if self.folder == "why" else ""
        about = ' aria-current="page"' if self.folder == "about" else ""
        python = ' aria-current="page"' if self.folder == "python" else ""
        errors = ' aria-current="page"' if self.folder == "errors" else ""
        access = ' aria-current="page"' if self.folder == "accessibility" else ""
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
<meta property="og:type" content="{'website' if not self.folder else 'article'}">
<meta property="og:site_name" content="Tutorial in Blood">
<meta property="og:image" content="{PUBLIC}assets/share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Tutorial in Blood: a free course in the Blood programming language for people who know Python">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:url" content="{PUBLIC}{self.folder + '/' if self.folder else ''}">
<link rel="canonical" href="{PUBLIC}{self.folder + '/' if self.folder else ''}">
<link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}assets/style.css">
<script type="application/ld+json">{self.data(full)}</script>
{script}
<noscript><style>.why[hidden]{{display:block!important}}form button{{display:none}}</style></noscript>
</head>
<body>
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><a class="name" href="{r or './'}"{home}>Tutorial in Blood</a>
<nav aria-label="Site"><a href="#contents">Contents</a><a href="{r}python/"{python}>From Python</a><a href="{r}errors/"{errors}>Errors</a><a href="{r}why/"{why}>Why Blood</a><a href="{r}about/"{about}>About</a><a href="{SITE}">Blood</a></nav></header>
<div class="layout">
<main id="main">
{kicker}<h1>{inline(m['title'])}</h1>
{lede}
{checked}
{summary}
{self.body}
{self.errors_here()}
{self.pager()}
</main>
{aside}
</div>
<footer class="foot">
<p>Blood is made by <a href="{UPSTREAM}">the Blood project</a> and published under the MIT license. This is an independent tutorial about it, not an official Blood resource. Its examples were run with Blood {VERSION}.</p>
<p><a href="{UPSTREAM}">Blood on GitHub</a> · <a href="{SITE}">blood-lang.org</a> · <a href="{REPO}">Source of this tutorial</a> · <a href="{r}accessibility/"{access}>Accessibility</a> · Text under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>
</footer>
</body>
</html>
"""


def sitemap(pages):
    """The list of pages for search engines, with the day each one last changed."""
    rows = "".join(f"  <url><loc>{PUBLIC}{p.folder + '/' if p.folder else ''}</loc><lastmod>{p.meta['updated']}</lastmod></url>\n" for p in pages)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')


def llms(pages):
    """An index of the course in Markdown, for coding assistants (llmstxt.org)."""
    by = {p.folder: p for p in pages}

    def row(folder, name=None):
        m = by[folder].meta
        return f"- [{name or re.sub('[`*]', '', m['title'])}]({PUBLIC}{folder}/): {m['description']}\n"

    rows = [row(f, f"{'Chapter ' if l.isdigit() else ''}{l}: {t}") for f, l, t in PAGES]
    cut = [f for f, _, _ in PAGES].index(FURTHER)
    return (f"# Tutorial in Blood\n\n> {by[''].meta['description']}\n\n"
            f"Independent of the Blood project. Every program was run with Blood {VERSION}, an early pre-alpha version, and others may behave differently. "
            f"Blood's own documentation is at {UPSTREAM}.\n\n## Reference\n\n{row('python')}{row('errors')}"
            f"\n## Compiler errors\n\n{''.join(row('errors/' + code) for code, _ in ERRORS)}"
            f"\n## Course: reading and judging Blood\n\n{''.join(rows[:cut])}\n## Going further: writing Blood\n\n{''.join(rows[cut:])}\n## Optional\n\n{row('why')}{row('about')}{row('accessibility')}")


def main():
    check, stale, files = "--check" in sys.argv, [], {}
    pages = [Page(folder) for folder in FOLDERS]
    for page in pages:
        folder = page.folder
        unused = set(page.examples.modes) - page.examples.used
        if unused:
            print(f"note: {folder}: examples not shown on the page: {', '.join(sorted(unused))}")
        files[ROOT / folder / "index.html"] = page.render()
    files[ROOT / "sitemap.xml"] = sitemap(pages)
    files[ROOT / "llms.txt"] = llms(pages)
    for target, text in files.items():
        if check:
            if not target.exists() or target.read_text() != text:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
    if stale:
        raise SystemExit("out of date, run tools/build.py: " + ", ".join(stale))
    print("pages are up to date" if check else f"built {len(pages)} pages")


if __name__ == "__main__":
    main()
