#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kumamoto-from-fukuoka.html へのリンクを2か所に入れる (トップのエリア・筑後エリアの関連。大分ページは build_oita_page_2026.py に直接書く) (2026-11-29)。冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
  index.html       : エリアで絞る (佐賀の後)
  hub-traveler.html: 記事カード (ランチの前・JA)
  area-chikuho.html: 関連エリア (JA の福岡市カードの後)
Usage: python scripts/link_kumamoto_page_2026.py [--apply]
"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- kumamoto-link-v1 -->"
JOBS = [
    ("index.html", '<a href="oita-from-fukuoka.html"><!-- oita-link-v1 -->大分（日田・別府）</a>', "after",
     '{ind}<a href="kumamoto-from-fukuoka.html">' + MARKER + '熊本（荒尾・玉名・山鹿）</a>'),
    ("area-chikugo.html", '<a href="saga-near-fukuoka.html" class="related-card"><!-- saga-near-link-v1 --><span class="related-card-name">⛳ 福岡から近い佐賀のゴルフ場</span><span class="related-card-arrow">→</span></a>', "after",
     '{ind}<a href="kumamoto-from-fukuoka.html" class="related-card">' + MARKER + '<span class="related-card-name">⛳ 福岡から行く熊本のゴルフ場</span><span class="related-card-arrow">→</span></a>'),
]
for root in ROOTS:
    for fn, anchor, pos, tmpl in JOBS:
        p = os.path.join(root, fn)
        b = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in b else "\n"
        if MARKER in b:
            print(root[-6:], fn, "already"); continue
        k = b.find(anchor)
        if k < 0:
            print(root[-6:], fn, "no_match"); continue
        ls = b.rfind("\n", 0, k) + 1
        ind = b[ls:k]
        if pos == "after":
            e = k + len(anchor)
            b = b[:e] + nl + tmpl.format(ind=ind, nl=nl) + b[e:]
        else:
            b = b[:k] + tmpl.format(ind=ind, nl=nl) + b[k:]
        assert "\r\r" not in b
        print(root[-6:], fn, "insert")
        if APPLY:
            open(p, "wb").write(b.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
