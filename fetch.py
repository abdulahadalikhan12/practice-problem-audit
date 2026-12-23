"""Save the public Common Core practice pages listed in Infinilearn's standards sitemap.

One request every 0.7 s, pages cached in _pages/, so a second run makes no requests.
"""
import html
import json
import pathlib
import re
import time
import urllib.request

SITEMAP = "https://www.infinilearn.com/sitemap-standards.xml"
CACHE = pathlib.Path(__file__).parent / "_pages"


def get(url):
    # The file name comes from a remote page, so accept nothing but a plain slug on this site.
    slug = re.fullmatch(r"https://www\.infinilearn\.com/standards/common-core/([a-z0-9-]+)", url)
    if not slug:
        raise ValueError(f"unexpected URL in the sitemap: {url!r}")
    path = CACHE / f"{slug[1]}.html"
    if not path.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "practice-problem-audit"})
        with urllib.request.urlopen(request, timeout=30) as r:
            path.write_bytes(r.read())
        time.sleep(0.7)
    return path.read_text(encoding="utf-8")


def text(fragment):
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def parse(url, page):
    for block in re.split(r'<div class="std-problem">', page)[1:]:
        label = text(re.search(r'std-problem-label">(.*?)</p>', block, re.S)[1])
        options = re.search(r'<ol class="std-options">(.*?)</ol>', block, re.S)
        answer = re.search(r"<strong>Answer[^<]*:</strong>(.*?)</p>", block, re.S)
        answer, _, why = text(answer[1]).partition("\n")
        yield {
            "url": url,
            "n": int(re.search(r"Problem (\d+)", label)[1]),
            "skill": label.split("·", 1)[-1].strip(),
            "question": text(re.search(r'<p class="std-q">(.*?)</p>', block, re.S)[1]),
            "options": [text(o) for o in re.findall(r"<li>(.*?)</li>", options[1], re.S)]
            if options else [],
            "answer": answer.strip(),
            "why": why.strip(),
        }


def main():
    CACHE.mkdir(exist_ok=True)
    with urllib.request.urlopen(SITEMAP, timeout=30) as r:
        urls = re.findall(r"<loc>([^<]+/common-core/[^<]+)</loc>", r.read().decode())
    urls = [u for u in urls if not re.search(r"/(grade-\d|algebra-1)$", u)]
    problems = [p for u in urls for p in parse(u, get(u))]
    out = pathlib.Path(__file__).parent / "_problems.json"
    out.write_text(json.dumps(problems, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(urls), "pages,", len(problems), "problems")


if __name__ == "__main__":
    main()
