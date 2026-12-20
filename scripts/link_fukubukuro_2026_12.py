#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""福袋ページ golf-fukubukuro.html への内部リンクを golf-wear・年末年始ページ (HTML と builder) に入れ、sitemap.xml に追加 (2026-12-20・オーナー承認)。冪等。
Usage: python scripts/link_fukubukuro_2026_12.py <DIR> [<DIR>...] [--apply]"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
DIRS = [a for a in sys.argv[1:] if not a.startswith("--")]
APPLY = "--apply" in sys.argv
F = "golf-fukubukuro.html"
WEAR = f'      <a href="{F}" class="related-link">🎁 ゴルフの福袋2027まとめ（中身・サイズ・届く時期）</a>'
YEAR = f'    <a href="{F}" class="related-card"><span class="related-name">🎁 ゴルフの福袋2027まとめ</span><span class="related-arrow">→</span></a>'
JOBS = [("golf-wear.html", '      <a href="hub-business.html" class="related-link">', WEAR),
        ("book-fukuoka-yearend.html", '    <a href="book-fukuoka-tomorrow.html" class="related-card">', YEAR),
        ("scripts/build_yearend_page_2026.py", '    <a href="book-fukuoka-tomorrow.html" class="related-card">', YEAR)]
TODAY = "2026-12-20"
for root in DIRS:
    for f, anchor, line in JOBS:
        p = f"{root}/{f}"; t = t0 = open(p, "rb").read().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
        if F in t:
            print(f, "already"); continue
        assert t.count(anchor) == 1, (f, t.count(anchor))
        t = t.replace(anchor, line + nl + anchor)
        assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7") and "\r\r\n" not in t
        print(f, "link")
        if APPLY: open(p, "wb").write(t.encode("utf-8"))
    p = f"{root}/sitemap.xml"; t = open(p, "rb").read().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"; t0 = t
    for f in ("golf-wear.html", "book-fukuoka-yearend.html"):
        t, n = re.subn(rf"(/{re.escape(f)}</loc>\s*<lastmod>)[^<]+", rf"\g<1>{TODAY}", t); assert n == 1, (f, n)
    if F not in t:
        i = t.index("  <url>", 0); i = t.rindex("  <url>", 0, t.index("/golf-wear.html</loc>"))
        t = t[:i] + nl.join(["  <url>", f"    <loc>https://fukuoka-golf-guide.com/{F}</loc>", f"    <lastmod>{TODAY}</lastmod>", "    <changefreq>weekly</changefreq>", "    <priority>0.7</priority>", "  </url>", ""]) + t[i:]
    print("sitemap", "update" if t != t0 else "same", t.count("<loc>"))
    if APPLY: open(p, "wb").write(t.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
