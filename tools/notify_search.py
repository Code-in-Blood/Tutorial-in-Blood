#!/usr/bin/env python3
"""Tell Bing and the other IndexNow search engines which pages changed.

    python3 tools/notify_search.py OLD_SITEMAP           wait until the site is live, then send
    python3 tools/notify_search.py OLD_SITEMAP --dry-run only print the addresses

A page counts as changed if its line in sitemap.xml is new or has another date.
KEY is public: it only shows that whoever sends the list can also publish the site.
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

KEY = "f962cb48147de49524e286606b9a7a12"
PUBLIC = "https://code-in-blood.github.io/Tutorial-in-Blood/"
ROOT = Path(__file__).resolve().parent.parent


def entries(text):
    return dict(re.findall(r"<loc>(.*?)</loc>(?:<lastmod>(.*?)</lastmod>)?", text))


def wait_until_live(sitemap):
    for _ in range(40):
        try:
            with urllib.request.urlopen(f"{PUBLIC}sitemap.xml?{time.time()}", timeout=30) as answer:
                if answer.read().decode() == sitemap:
                    return
        except OSError as error:
            print(error)
        time.sleep(15)
    raise SystemExit("the new sitemap is not online after ten minutes, so nothing was sent")


def main():
    now, before = (ROOT / "sitemap.xml").read_text(), Path(sys.argv[1])
    old = entries(before.read_text()) if before.exists() else {}
    changed = [url for url, date in entries(now).items() if old.get(url) != date]
    print("\n".join(changed) or "no page changed")
    if not changed or "--dry-run" in sys.argv:
        return
    wait_until_live(now)
    body = {"host": "code-in-blood.github.io", "key": KEY, "keyLocation": f"{PUBLIC}{KEY}.txt", "urlList": changed}
    ask = urllib.request.Request("https://api.indexnow.org/indexnow", json.dumps(body).encode(), {"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(ask, timeout=60) as answer:
        print("IndexNow answered", answer.status)


if __name__ == "__main__":
    main()
