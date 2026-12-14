#!/usr/bin/env python3
"""Pre-deploy quality and accuracy verifier for AerospaceQuant.

Checks built dist/ HTML pages for:
1. Em dashes (\u2014 or &mdash;)
2. Broken internal links (href="/...")
3. Rendered NaN / undefined tokens in <main>
4. SEC EDGAR defense_primes.json consistency
5. Evergreen page word counts in <main> (flags <500w stubs)
"""

import json
import pathlib
import re
import sys
from html.parser import HTMLParser


UTILITY_PATHS = {
    "/",
    "/404.html",
    "/about/",
    "/contact/",
    "/editorial-policy/",
    "/methodology/",
    "/privacy/",
    "/search/",
    "/terms/",
}


class MainTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_main = False
        self.skip_depth = 0
        self.chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "main":
            self.in_main = True
        elif self.in_main and tag in ("script", "style", "noscript"):
            self.skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "main":
            self.in_main = False
        elif self.in_main and tag in ("script", "style", "noscript"):
            self.skip_depth = max(0, self.skip_depth - 1)

    def handle_data(self, data: str) -> None:
        if self.in_main and self.skip_depth == 0:
            self.chunks.append(data)


def main() -> int:
    strict_words = "--strict-words" in sys.argv
    root = pathlib.Path(__file__).resolve().parent.parent
    dist = root / "dist"
    if not dist.exists():
        print("ERROR: dist/ not found. Run npm run build first.")
        return 1

    html_files = sorted(dist.rglob("*.html"))
    em_hits: list[str] = []
    broken_links: list[tuple[str, str]] = []
    nan_hits: list[tuple[str, str]] = []
    thin_evergreen: list[tuple[int, str]] = []
    all_word_counts: list[tuple[int, str]] = []

    href_re = re.compile(r'href="(/[^"#?]*)"')
    bad_token_re = re.compile(r"\b(NaN|undefined)\b")

    for html_path in html_files:
        raw = html_path.read_text(encoding="utf-8", errors="ignore")
        rel = "/" + str(html_path.relative_to(dist)).replace("index.html", "")

        if "\u2014" in raw or "&mdash;" in raw:
            em_hits.append(rel)

        for m in href_re.finditer(raw):
            target = m.group(1)
            rel_t = target.lstrip("/")
            if rel_t == "":
                cand = dist / "index.html"
            elif rel_t.endswith("/"):
                cand = dist / rel_t / "index.html"
            else:
                cand = dist / rel_t
                if not cand.exists():
                    cand = dist / rel_t / "index.html"
            if not cand.exists():
                broken_links.append((rel, target))

        parser = MainTextExtractor()
        parser.feed(raw)
        main_text = " ".join(" ".join(parser.chunks).split())
        words = len(main_text.split())
        all_word_counts.append((words, rel))

        bad_match = bad_token_re.search(main_text)
        if bad_match:
            nan_hits.append((rel, bad_match.group(1)))

        is_news = rel.startswith("/news/")
        if rel not in UTILITY_PATHS and not is_news and words < 500:
            thin_evergreen.append((words, rel))

    # Validate defense_primes.json integrity
    primes_path = root / "src" / "data" / "defense_primes.json"
    primes = json.loads(primes_path.read_text(encoding="utf-8"))
    sum_rev = round(sum(c["revenue"] for c in primes["companies"])/1e9, 1)
    rev_drift = sum_rev != primes["combinedRevenueB"] or round(sum(c["income"] for c in primes["companies"])/1e9,1)!=primes["combinedNetIncomeB"]

    print(f"Total HTML pages: {len(html_files)}")
    print(f"Em-dash violations: {len(em_hits)}")
    print(f"Broken internal links: {len(broken_links)}")
    print(f"Rendered NaN/undefined tokens: {len(nan_hits)}")
    print(f"SEC defense_primes.json sum check: {sum_rev}B vs {primes['combinedRevenueB']}B ({'DRIFT' if rev_drift else 'OK'})")
    print(f"Evergreen pages under 500 words: {len(thin_evergreen)}")
    for w, rel in sorted(thin_evergreen):
        print(f"  THIN {w:4d}w  {rel}")

    if em_hits:
        print("FAIL: Em dashes found in:", em_hits[:10])
    if broken_links:
        print("FAIL: Broken links:", broken_links[:10])
    if nan_hits:
        print("FAIL: Rendered NaN/undefined:", nan_hits[:10])

    failed = bool(em_hits or broken_links or nan_hits or rev_drift)
    if strict_words and thin_evergreen:
        failed = True
        print("FAIL: --strict-words enabled and thin evergreen pages remain.")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
