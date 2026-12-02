#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
未インデックスの予約可コース (夜須高原・八女上陽) へ、近隣コースページの
「近くのコースも見る」(日本語ブロックのみ) からリンクを1枚ずつ足す (2026-12-02)。
GSC URL 検査で未登録・ほかのコースページからの被リンク 0 だった2ページが対象。
冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
Usage: python scripts/add_related_unindexed_2026_12.py [--apply]
"""
import os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- related-add-v1 -->"

PLAN = [
    ("course-ogori.html", "course-yasukogen.html", "夜須高原CC"),
    ("course-chikushino.html", "course-yasukogen.html", "夜須高原CC"),
    ("course-century.html", "course-yasukogen.html", "夜須高原CC"),
    ("course-kurume.html", "course-yamejoyo.html", "八女上陽GC"),
    ("course-ukiha.html", "course-yamejoyo.html", "八女上陽GC"),
]

for root in ROOTS:
    for page, target, name in PLAN:
        p = os.path.join(root, page)
        b = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in b else "\n"
        i = b.find('<div id="c-ja"'); j = b.find('<div id="c-en"')
        ja = b[i:j] if j > i else b[i:]
        if f'href="{target}"' in ja and MARKER in ja:
            print(root[-6:], page, "already"); continue
        if f'href="{target}" class="related-card"' in ja:
            print(root[-6:], page, "already_linked"); continue
        k = b.find('<div class="related-cards">', i)
        e = b.find("</div>", k)
        if i < 0 or k < 0 or (j > 0 and e > j):
            print(root[-6:], page, "no_match"); continue
        # 閉じタグの行頭インデントの直前 (= 直前カード行の末尾) に挿入
        ls = b.rfind(nl, k, e)
        card = (f'        <a href="{target}" class="related-card">{MARKER}<span class="related-card-name">{name}</span>'
                '<span class="related-card-arrow">→</span></a>')
        b = b[:ls] + nl + card + b[ls:]
        print(root[-6:], page, "insert", target)
        if APPLY:
            open(p, "wb").write(b.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
