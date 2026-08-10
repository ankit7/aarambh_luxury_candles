#!/usr/bin/env python3
"""
Pre-flight check for the generated site. Run after build.py.

Validates the SEO, accessibility and performance rules in DESIGN-GUIDELINES.md
against the actual HTML on disk, and verifies that every internal link and image
resolves to a real file. Exits non-zero if anything fails.
"""

import glob
import gzip
import json
import os
import re
import sys
from urllib.parse import urlparse, unquote

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_TITLE = 60
MAX_DESC = 155
CSS_BUDGET_KB = 15   # gzipped, as served
JS_BUDGET_KB = 8     # gzipped, as served
IMG_BUDGET_KB = 100  # per decorative/product asset

errors, warnings = [], []


def err(page, msg):
    errors.append(f"{page}: {msg}")


def warn(page, msg):
    warnings.append(f"{page}: {msg}")


def check_page(path):
    rel = "/" + os.path.relpath(path, ROOT)
    src = open(path, encoding="utf-8").read()

    def one(pattern, flags=re.I | re.S):
        m = re.search(pattern, src, flags)
        return m.group(1).strip() if m else None

    title = one(r"<title>(.*?)</title>")
    if not title:
        err(rel, "missing <title>")
    elif len(title) > MAX_TITLE:
        warn(rel, f"title {len(title)} chars (>{MAX_TITLE}): {title}")

    desc = one(r'<meta name="description" content="(.*?)">')
    if not desc:
        err(rel, "missing meta description")
    elif len(desc) > MAX_DESC:
        warn(rel, f"description {len(desc)} chars (>{MAX_DESC})")

    if not one(r'<link rel="canonical" href="(.*?)">'):
        err(rel, "missing canonical")
    for tag in ("og:title", "og:description", "og:image", "og:url"):
        if f'property="{tag}"' not in src:
            err(rel, f"missing {tag}")
    if 'name="twitter:card"' not in src:
        err(rel, "missing twitter:card")

    h1s = re.findall(r"<h1[^>]*>", src)
    if len(h1s) != 1:
        err(rel, f"{len(h1s)} <h1> tags (must be exactly 1)")

    levels = [int(m) for m in re.findall(r"<h([1-6])[^>]*>", src)]
    for prev, cur in zip(levels, levels[1:]):
        if cur > prev + 1:
            warn(rel, f"heading level jumps h{prev} -> h{cur}")
            break

    if 'lang="' not in src[:400]:
        err(rel, "missing lang on <html>")

    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
        try:
            json.loads(block)
        except json.JSONDecodeError as exc:
            err(rel, f"invalid JSON-LD: {exc}")

    for tag in re.findall(r"<img\b[^>]*>", src, re.I):
        if 'alt=' not in tag:
            err(rel, f"img without alt: {tag[:80]}")
        if 'width=' not in tag or 'height=' not in tag:
            warn(rel, f"img without explicit dimensions: {tag[:80]}")

    # internal links and assets must resolve
    for attr in re.findall(r'(?:href|src)="(/[^"#?]*)', src):
        target = unquote(attr)
        if target.endswith("/"):
            target += "index.html"
        full = os.path.join(ROOT, target.lstrip("/"))
        if not os.path.exists(full):
            err(rel, f"broken link/asset -> {target}")

    # in-page anchors must exist on the page they point at
    for anchor in re.findall(r'href="/?([a-z0-9\-./]*)#([a-z0-9\-]+)"', src, re.I):
        page, frag = anchor
        if frag in ("main",):
            continue
        target_file = os.path.join(ROOT, page if page else "index.html")
        if page.endswith("/") or not page:
            target_file = os.path.join(ROOT, "index.html")
        if os.path.exists(target_file):
            body = open(target_file, encoding="utf-8").read()
            if f'id="{frag}"' not in body:
                err(rel, f"anchor #{frag} does not exist in {page or 'index.html'}")

    return len(src)


def main():
    pages = sorted(glob.glob(os.path.join(ROOT, "*.html")) +
                   glob.glob(os.path.join(ROOT, "candles", "*.html")))
    if not pages:
        print("No pages found — run build.py first.")
        return 1
    total = sum(check_page(p) for p in pages)

    # asset budgets
    def gz(paths):
        return sum(len(gzip.compress(open(f, "rb").read())) for f in paths)

    css = gz(glob.glob(os.path.join(ROOT, "css", "*.css")))
    js = gz(glob.glob(os.path.join(ROOT, "js", "*.js")))
    if css / 1024 > CSS_BUDGET_KB:
        warn("css", f"{css / 1024:.1f} KB over {CSS_BUDGET_KB} KB budget")
    if js / 1024 > JS_BUDGET_KB:
        warn("js", f"{js / 1024:.1f} KB over {JS_BUDGET_KB} KB budget")
    for f in glob.glob(os.path.join(ROOT, "assets", "**", "*.*"), recursive=True):
        if f.endswith((".html", ".md")):
            continue
        kb = os.path.getsize(f) / 1024
        if kb > IMG_BUDGET_KB:
            warn("assets", f"{os.path.basename(f)} is {kb:.0f} KB (>{IMG_BUDGET_KB} KB)")

    for f in ("robots.txt", "sitemap.xml", "404.html"):
        if not os.path.exists(os.path.join(ROOT, f)):
            errors.append(f"missing {f}")

    print(f"Checked {len(pages)} pages ({total // 1024} KB HTML), "
          f"CSS {css / 1024:.1f} KB gzipped, JS {js / 1024:.1f} KB gzipped")
    for w in warnings:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  FAIL  {e}")
    print(f"\n{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
