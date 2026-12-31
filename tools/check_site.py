#!/usr/bin/env python3
"""Check the built pages: links, anchors, ids, headings, labels, page metadata.

    python3 tools/check_site.py             local checks only
    python3 tools/check_site.py --external  also request every outside link
"""
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

ROOT = Path(__file__).resolve().parent.parent
# top-level-site/ is a separate website, and tools/ is not published.
PAGES = sorted(p for p in ROOT.glob("**/index.html") if p.relative_to(ROOT).parts[0] not in ("top-level-site", "tools"))
VOID = set("area base br col embed hr img input link meta source track wbr path line rect circle polyline polygon use ellipse".split())
# Hosts that refuse scripts but work in a browser.
REFUSES_SCRIPTS = ("doi.org",)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path, self.problems = path, []
        self.ids, self.links, self.refs, self.headings, self.tags = [], [], [], [], {}
        self.open, self.names = [], []  # names: [tag, line, has a name]
        self.lang = self.title = None
        self.metas = set()
        self.feed(path.read_text())
        self.close()
        for tag, line in self.open:
            self.problems.append(f"line {line}: <{tag}> is never closed")

    def handle_starttag(self, tag, attrs):
        a, line = dict(attrs), self.getpos()[0]
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if len(a) != len(attrs):
            self.problems.append(f"line {line}: <{tag}> repeats an attribute")
        if "id" in a:
            self.ids.append(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.links.append((line, a[key]))
        for key in ("for", "aria-labelledby", "aria-describedby", "aria-controls"):
            self.refs += [(line, key, one) for one in a.get(key, "").split()]
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta":
            self.metas.add(a.get("name"))
        if re.fullmatch("h[1-6]", tag):
            self.headings.append((line, int(tag[1])))
        if tag == "img" and "alt" not in a:
            self.problems.append(f"line {line}: image without alt text")
        if tag == "svg" and not (a.get("role") == "img" and (a.get("aria-labelledby") or a.get("aria-label"))) and a.get("aria-hidden") != "true":
            self.problems.append(f"line {line}: drawing without a text alternative")
        if tag in ("a", "button", "summary"):
            self.names.append([tag, line, bool(a.get("aria-label"))])
        if tag not in VOID:
            self.open.append((tag, line))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.open.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.open or self.open[-1][0] != tag:
            self.problems.append(f"line {self.getpos()[0]}: </{tag}> does not match {self.open[-1:]}")
        else:
            self.open.pop()
        if self.names and self.names[-1][0] == tag:
            _, line, named = self.names.pop()
            if not named:
                self.problems.append(f"line {line}: <{tag}> without a name")

    def handle_data(self, data):
        if data.strip():
            for one in self.names:
                one[2] = True


def check(page, pages):
    found = page.problems
    if page.lang != "en":
        found.append("no lang")
    for name in ("viewport", "description"):
        if name not in page.metas:
            found.append(f"no {name}")
    for tag in ("title", "main", "h1"):
        if page.tags.get(tag) != 1:
            found.append(f"{page.tags.get(tag, 0)} <{tag}> elements")
    found += [f"id {i} is used twice" for i in {i for i in page.ids if page.ids.count(i) > 1}]
    found += [f"line {n}: {key} points to missing id {i}" for n, key, i in page.refs if i not in page.ids]
    level = 0
    for line, now in page.headings:
        if now > level + 1:
            found.append(f"line {line}: h{now} after h{level}")
        level = now
    for line, link in page.links:
        if re.match(r"[a-z]+:", link):
            continue
        target, anchor = urldefrag(link)
        file = (page.path.parent / unquote(target)).resolve() if target else page.path
        if file.is_dir():
            file = file / "index.html"
        if not file.exists():
            found.append(f"line {line}: {link} does not exist")
        elif anchor and file in pages and anchor not in pages[file].ids:
            found.append(f"line {line}: {link} has no such anchor")
    text = page.path.read_text()
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text):
        try:
            json.loads(block)
        except ValueError as error:
            found.append(f"structured data cannot be read: {error}")
    if re.search(r"\b(TODO|FIXME|TBD|lorem)\b", text):
        found.append("unfinished text")
    return found


def check_search(pages):
    """Every page is in the sitemap once, under its canonical address, with its own title."""
    listed = re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text())
    canonical = [re.search(r'rel="canonical" href="([^"]*)"', p.read_text())[1] for p in pages]
    titles = [re.search(r"<title>(.*?)</title>", p.read_text())[1] for p in pages]
    found = [] if sorted(listed) == sorted(canonical) else ["sitemap.xml: does not match the canonical addresses"]
    return found + [f"title used twice: {t}" for t in set(titles) if titles.count(t) > 1]


def request(url):
    try:
        ask = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 link check"})
        return url, urllib.request.urlopen(ask, timeout=30).status
    except urllib.error.HTTPError as error:
        return url, error.code
    except OSError as error:
        return url, str(error)


def main():
    pages = {path: Page(path) for path in PAGES}
    bad = 0
    for path, page in pages.items():
        for problem in check(page, pages):
            bad += 1
            print(f"{path.relative_to(ROOT)}: {problem}")
    for problem in check_search(pages):
        bad += 1
        print(problem)
    links = sum(len(p.links) for p in pages.values())
    print(f"{len(pages)} pages, {links} links, {bad} problems")
    if "--external" in sys.argv:
        urls = {urldefrag(u)[0] for p in pages.values() for _, u in p.links if u.startswith("http")}
        with ThreadPoolExecutor(8) as pool:
            for url, status in sorted(pool.map(request, urls)):
                if status != 200:
                    note = " (this host refuses scripts; open it by hand)" if any(h in url for h in REFUSES_SCRIPTS) else ""
                    print(f"{status}  {url}{note}")
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
