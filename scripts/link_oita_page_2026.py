#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
oita-from-fukuoka.html へのリンクを3か所に入れる (2026-11-29)。冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
  index.html       : エリアで絞る (佐賀の後)
  hub-traveler.html: 記事カード (ランチの前・JA)
  area-chikuho.html: 関連エリア (JA の福岡市カードの後)
Usage: python scripts/link_oita_page_2026.py [--apply]
"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- oita-link-v1 -->"
JOBS = [
    ("index.html", '<a href="saga-near-fukuoka.html"><!-- saga-near-link-v1 -->佐賀（鳥栖・三瀬）</a>', "after",
     '{ind}<a href="oita-from-fukuoka.html">' + MARKER + '大分（日田・別府）</a>'),
    ("hub-traveler.html", '<a class="article-card" href="gourmet-fukuoka-golf.html"><!-- gourmet-link-v1 -->', "before",
     '<a class="article-card" href="oita-from-fukuoka.html">' + MARKER + '{nl}'
     '        <div class="article-img" style="background-image:url(\'images/chisan-onga-play-1.webp\');"></div>{nl}'
     '        <div class="article-body">{nl}'
     '          <div class="article-tag">Oita</div>{nl}'
     '          <h3 class="article-title">福岡から行く大分のゴルフ場</h3>{nl}'
     '          <p class="article-excerpt">日帰りの日田・中津と、温泉と組み合わせる別府・湯布院・久住の10コース。</p>{nl}'
     '          <div class="article-arrow">読む →</div>{nl}'
     '        </div>{nl}'
     '      </a>{nl}{ind}'),
    ("area-chikuho.html", '<a href="area-fukuokacity.html" class="related-card"><span class="related-card-name">🌇 福岡市</span><span class="related-card-arrow">→</span></a>', "after",
     '{ind}<a href="oita-from-fukuoka.html" class="related-card">' + MARKER + '<span class="related-card-name">♨ 福岡から行く大分のゴルフ場</span><span class="related-card-arrow">→</span></a>'),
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
