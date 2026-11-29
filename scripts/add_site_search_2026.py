#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
site-search.js の読み込みを全ページの </body> 直前に入れる (2026-11-29)。
  試験導入: index.html・course-fukuokakokusai.html (20b46ac)。
  対象外: 英語・韓国語だけのページ (en.html・ko.html・book-wakamiya-ko.html)、非公開の補助ページ (seo-meta.html)。
冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
Usage: python scripts/add_site_search_2026.py [--apply]
"""
import glob, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- site-search-v1 -->"
SKIP = {"en.html", "ko.html", "book-wakamiya-ko.html", "seo-meta.html"}

for root in ROOTS:
    st = {"insert": 0, "already": 0, "skip": 0, "no_body": 0}
    for p in sorted(glob.glob(os.path.join(root, "*.html"))):
        f = os.path.basename(p)
        if f in SKIP:
            st["skip"] += 1; continue
        b = open(p, "rb").read().decode("utf-8")
        if MARKER in b:
            st["already"] += 1; continue
        k = b.rfind("</body>")
        if k < 0:
            st["no_body"] += 1; print("  no_body", f); continue
        nl = "\r\n" if "\r\n" in b else "\n"
        b = b[:k] + MARKER + '<script src="site-search.js" defer></script>' + nl + b[k:]
        st["insert"] += 1
        if APPLY:
            open(p, "wb").write(b.encode("utf-8"))
    print(root[-6:], st)
print("APPLIED" if APPLY else "DRY-RUN")
