#!/usr/bin/env python3
"""Pre-flight checks for the static site.

Usage:
    python scripts/check-site.py --allow-tokens        # source tree (tokens expected)
    python scripts/check-site.py _site                 # built bundle (tokens are errors)

Verifies, for every HTML file:
  * tags are balanced and the document parses,
  * every local href/src/data-full resolves to a file that exists,
  * no unreplaced build tokens (__BASE__, __SITE_URL__) survive,
  * required metadata is present (title, description, lang, viewport),
  * no accidental absolute "/assets" or "/css" links that break on a
    github.io project path (use ./assets/... instead).

Exits non-zero on any problem, so it can gate a GitHub Pages deploy.
"""

import os
import re
import sys
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}
SKIP_HREF = ("http:", "https:", "mailto:", "tel:", "javascript:", "data:", "#")
TOKENS = ("__BASE__", "__SITE_URL__")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.refs = []
        self.problems = []
        self.title = ""
        self.in_title = False
        self.metas = set()

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            d = dict(attrs)
            for key in ("name", "property"):
                if d.get(key):
                    self.metas.add(d[key].lower())
        for name, value in attrs:
            if name in ("href", "src", "data-full", "content") and value:
                if name == "content" and not value.startswith((".", "/")):
                    continue
                self.refs.append((name, value))

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "title":
            self.in_title = False
        if not self.stack:
            self.problems.append(f"line {self.getpos()[0]}: stray </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.problems.append(f"line {self.getpos()[0]}: unclosed <{self.stack.pop()}>")
            self.stack.pop()
        else:
            self.problems.append(f"line {self.getpos()[0]}: unexpected </{tag}>")


# Never scanned: the archived copy of the old site (references the previous site
# builder's server) and VCS/tooling folders.
EXCLUDE_DIRS = {".git", "node_modules", "original"}


def collect_html(root):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for f in filenames:
            if f.endswith(".html"):
                out.append(os.path.join(dirpath, f))
    return sorted(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    allow_tokens = "--allow-tokens" in sys.argv
    root = args[0] if args else "."
    if not os.path.isdir(root):
        print(f"check-site: '{root}' is not a directory")
        return 2

    pages = collect_html(root)
    if not pages:
        print("check-site: no HTML files found")
        return 1

    errors, warnings = [], []

    for page in pages:
        rel = os.path.relpath(page, root)
        raw = open(page, encoding="utf-8").read()
        parser = Page()
        try:
            parser.feed(raw)
            parser.close()
        except Exception as exc:                    # noqa: BLE001
            errors.append(f"{rel}: does not parse ({exc})")
            continue

        for problem in parser.problems:
            errors.append(f"{rel}: {problem}")
        if parser.stack:
            errors.append(f"{rel}: unclosed tags at EOF: {parser.stack}")

        # required metadata
        if not re.search(r"<html[^>]*\blang=", raw):
            warnings.append(f"{rel}: <html> has no lang attribute")
        if not parser.title.strip():
            errors.append(f"{rel}: missing <title>")
        if "description" not in parser.metas:
            warnings.append(f"{rel}: no meta description")
        if "viewport" not in parser.metas:
            warnings.append(f"{rel}: no meta viewport")

        # build tokens
        for token in TOKENS:
            if token in raw and not allow_tokens:
                errors.append(f"{rel}: unreplaced build token {token}")

        # local references
        # 404.html is the one page that must use root-relative links, because Pages
        # serves it for unmatched URLs at unknown depth. Its links are resolved
        # against BASE_PATH when that is known.
        base_path = os.environ.get("BASE_PATH", "").rstrip("/")
        is_404 = os.path.basename(page) == "404.html"
        for attr, value in parser.refs:
            if value.startswith(SKIP_HREF) or value.startswith("//"):
                continue
            if any(tok in value for tok in TOKENS):
                continue                            # checked as a raw token above
            if attr == "content":                   # og:url / canonical style values
                continue
            if value.startswith("/"):
                if is_404:
                    candidate = value[len(base_path):] if base_path and value.startswith(base_path) else value
                    value = "." + candidate
                    if base_path == "":             # default build: links are "/assets/.."
                        continue
                else:
                    errors.append(f"{rel}: root-relative link '{value}' breaks on a "
                                  f"github.io project path - use './...' instead")
                    continue
            target = value.split("?")[0].split("#")[0]
            if not target:
                continue
            path = os.path.normpath(os.path.join(os.path.dirname(page), target))
            if not os.path.exists(path):
                errors.append(f"{rel}: broken {attr} -> {value}")

    # text assets: sitemap / robots / css urls
    for extra in ("robots.txt", "sitemap.xml"):
        f = os.path.join(root, extra)
        if os.path.exists(f):
            text = open(f, encoding="utf-8").read()
            for token in TOKENS:
                if token in text and not allow_tokens:
                    errors.append(f"{extra}: unreplaced build token {token}")
            for url in re.findall(r"https?://[^\s<]+", text):
                if "symmetricmachining.ca" in url and "github.io" in root:
                    warnings.append(f"{extra}: {url} points at the production domain")

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    print(f"\ncheck-site: {len(pages)} page(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    if errors:
        print("check-site: FAILED")
        return 1
    print("check-site: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
