#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
トップ (index.html・JA 本文のみ) に山口14コースを足す (2026-12-13・オーナー「今やる(title据え置き)」)。
  - 近県一覧 (near-courses-list-v1) に「山口（14）→」の列 (yamaguchi_courses.json の名前・市)
  - 見出し・ヒーロー/カバレッジの数字・フッターの「佐賀・大分・熊本の29コース」→「佐賀・大分・熊本・山口の43コース」
  - **title・meta description・og:title・og:description は据え置き** (12/7 の title 変更の効果を 12/21〜1/4 に測るため)
  - price-watch への案内文は据え置き (price-watch の山口は 1/1 の月次更新で入る)
冪等 (MARKER)・--dry-run・両ディレクトリ・改行コードはファイルに合わせる・GA4 タグ数不変を assert。
Usage: python scripts/add_yamaguchi_top_2026_12.py [--dry-run]
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
MARKER = "yamaguchi-top-v1"
REPO = ROOTS[0]

data = json.load(open(f"{REPO}/yamaguchi_courses.json", encoding="utf-8"))["courses"]
items = []
for slug, c in data.items():
    if slug.startswith("_"):
        continue
    page = f"course-yamaguchi-{slug}.html"
    assert os.path.exists(f"{REPO}/{page}"), page
    items.append((page, c["name"], c["city"]))
N_YAMA = len(items)
assert N_YAMA == 14, N_YAMA
TOTAL = 29 + N_YAMA

LI = ('              <li style="padding:5px 0;border-bottom:1px dashed var(--line);"><a href="{p}" style="color:var(--ink);text-decoration:none;">{n}</a>'
      ' <span style="color:var(--ink-soft);font-size:11.5px;">{c}</span></li>')


def column(nl):
    lines = [f"          <div><!-- {MARKER} -->",
             f'            <h4 style="font-size:14px;margin:0 0 8px;padding-bottom:6px;border-bottom:2px solid var(--fairway);"><a href="yamaguchi-from-fukuoka.html" style="color:var(--forest);text-decoration:none;">山口（{N_YAMA}）→</a></h4>',
             '            <ul style="list-style:none;margin:0;padding:0;font-size:13.5px;line-height:1.5;">']
    lines += [LI.format(p=p, n=n, c=c) for p, n, c in items]
    lines += ["            </ul>", "          </div>"]
    return nl.join(lines) + nl


REPL = [  # (old, new) 本文のみ。各1回
    ('<div class="hero-stat"><strong>29</strong><span>佐賀・大分・熊本</span></div>',
     f'<div class="hero-stat"><strong>{TOTAL}</strong><span>佐賀・大分・熊本・山口</span></div>'),
    ('佐賀・大分・熊本の<strong>29コース</strong></div>', f'佐賀・大分・熊本・山口の<strong>{TOTAL}コース</strong></div>'),
    ('<div class="cov-stat"><strong>29</strong><span>近県</span></div>', f'<div class="cov-stat"><strong>{TOTAL}</strong><span>近県</span></div>'),
    ('福岡から行ける 佐賀・大分・熊本のゴルフ場 29コース</h3>', f'福岡から行ける 佐賀・大分・熊本・山口のゴルフ場 {TOTAL}コース</h3>'),
    ('福岡県の50コース ・ 佐賀・大分・熊本の29コース</p>', f'福岡県の50コース ・ 佐賀・大分・熊本・山口の{TOTAL}コース</p>'),
]

for root in ROOTS:
    p = f"{root}/index.html"
    raw = open(p, "rb").read()
    t = raw.decode("utf-8")
    if MARKER in t:
        print(root, "already")
        continue
    nl = "\r\n" if "\r\n" in t else "\n"
    head_before = t[:t.index("</head>")]
    for old, new in REPL:
        assert t.count(old) == 1, (old, t.count(old))
        t = t.replace(old, new)
    # 熊本の列の後ろ (グリッドの閉じ) に山口の列
    anchor = "course-kumamoto-kahoku.html"
    i = t.index(anchor)
    j = t.index("</ul>", i)
    k = t.index("</div>", j) + len("</div>")
    k = t.index(nl, k) + len(nl)
    t = t[:k] + column(nl) + t[k:]
    assert t[:t.index("</head>")] == head_before, "head (title/meta) changed"
    assert t.count("G-PENH0Z4VT7") == raw.decode("utf-8").count("G-PENH0Z4VT7")
    out = t.encode("utf-8")
    assert out.count(b"\r\r\n") == raw.count(b"\r\r\n")
    print(root, "[dry-run] would update" if DRY else "updated", f"| 山口{N_YAMA}・近県計{TOTAL}・置換{len(REPL)}")
    if not DRY:
        open(p, "wb").write(out)
