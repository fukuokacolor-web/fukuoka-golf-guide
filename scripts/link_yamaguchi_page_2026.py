#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
yamaguchi-from-fukuoka.html へのリンクを入れる (2026-12-09)。冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
  index.html          : エリアで絞る (熊本の後)
  area-kitakyushu.html: 関連ページ (JA・筑後カードの後)
Usage: python scripts/link_yamaguchi_page_2026.py [--apply]
"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- yamaguchi-link-v1 -->"
JOBS = [
    ("index.html", '<a href="kumamoto-from-fukuoka.html"><!-- kumamoto-link-v1 -->熊本（荒尾・玉名・山鹿）</a>',
     '<a href="yamaguchi-from-fukuoka.html">' + MARKER + '山口（下関・宇部）</a>'),
    ("area-kitakyushu.html", '<a href="area-chikugo.html" class="related-card"><span class="related-card-name">🌾 筑後・久留米エリアガイド</span><span class="related-card-arrow">→</span></a>',
     '<a href="yamaguchi-from-fukuoka.html" class="related-card">' + MARKER + '<span class="related-card-name">⛳ 関門海峡をこえて 山口のゴルフ場</span><span class="related-card-arrow">→</span></a>'),
]
for root in ROOTS:
    for fn, anchor, new in JOBS:
        p = os.path.join(root, fn)
        b = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in b else "\n"
        if MARKER in b:
            print(root[-6:], fn, "already"); continue
        i = b.find(anchor)
        if i < 0:
            print(root[-6:], fn, "NO_MATCH"); continue
        ls = b.rfind("\n", 0, i) + 1
        ind = b[ls:i]
        e = i + len(anchor)
        t = b[:e] + nl + ind + new + b[e:]
        assert "\r\r" not in t and t.count("G-PENH0Z4VT7") == b.count("G-PENH0Z4VT7")
        print(root[-6:], fn, "inserted")
        if APPLY:
            open(p, "wb").write(t.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
