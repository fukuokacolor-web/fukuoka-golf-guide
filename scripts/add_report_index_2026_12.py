#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
report-index.html (編集部のラウンドレポート一覧) に、コースページ内の体験記2本を追加する (2026-12-06)。
  - かほゴルフクラブ (course-kaho.html#report・2026-10-09 プレー・オーナーの感想「女性と初心者にやさしい・広くOBになりにくい」)
  - トライアルゴルフ＆リゾート 南阿蘇コース (course-kumamoto-trial-minamiaso.html#report・2026-12-05 プレー・写真15枚)
  難易度の点はオーナーが付けていないので出さない。ItemList と「5コース」の表記も7に。
冪等 (MARKER)・改行コードはそのまま・両ディレクトリ。Usage: python scripts/add_report_index_2026_12.py [--apply]
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- report-add-2026-12 -->"


def card(href, tag_cls, tag, title, chips, desc, date):
    ch = "".join(f'\n            <span class="report-meta-chip">{c}</span>' for c in chips)
    return f'''      <a href="{href}" class="report-card">
        <div class="report-card-header">
          <span class="report-card-tag {tag_cls}">{tag}</span>
          <h3 class="report-card-title">{title}</h3>
        </div>
        <div class="report-card-body">
          <div class="report-card-meta">{ch}
          </div>
          <p class="report-card-desc">{desc}</p>
          <div class="report-card-footer">
            <span class="report-card-date">{date}</span>
            <span class="report-card-link">レポートを読む →</span>
          </div>
        </div>
      </a>

'''


CARDS = (MARKER + "\n" +
         card("course-kaho.html#report", "tag-nature", "初心者向け", "かほゴルフクラブ", ["筑豊エリア・飯塚市", "18H", "📷 写真あり"],
              "レディースティーがかなり前にあり、女性が距離に苦しまず回れる。フェアウェイが広く、多少曲げてもOBになりにくい。コースデビューや女性と一緒のラウンドに。", "2026-10-09 ラウンド") +
         card("course-kumamoto-trial-minamiaso.html#report", "tag-nature", "紅葉・絶景", "トライアルゴルフ＆リゾート 南阿蘇コース", ["熊本県・南阿蘇村", "18H Par72", "📷 写真15枚"],
              "紅葉がきれいで、去年と比べてグリーンの整備がしっかりできていた。全体的にフェアウェイは狭い印象なので、ティーショットの方向に気をつけたい。", "2026-12-05 ラウンド"))
LD = [{"@type": "ListItem", "position": 6, "name": "かほゴルフクラブ 編集部実プレーレビュー(写真付)", "url": "https://fukuoka-golf-guide.com/course-kaho.html#report"},
      {"@type": "ListItem", "position": 7, "name": "トライアルゴルフ＆リゾート 南阿蘇コース 編集部実プレーレビュー(写真15枚)", "url": "https://fukuoka-golf-guide.com/course-kumamoto-trial-minamiaso.html#report"}]
TXT = [("福岡ゴルフ場ガイド編集部が実際にラウンドした5コースの一次体験レポート一覧。チサン遠賀(写真付)・小倉カンツリー倶楽部(4ラウンド)・久留米CC・福岡レイクサイドCC・ミッションバレーGCを",
        "福岡ゴルフ場ガイド編集部が実際にラウンドした7コースの一次体験レポート一覧。チサン遠賀(写真付)・小倉カンツリー倶楽部(4ラウンド)・久留米CC・福岡レイクサイドCC・ミッションバレーGC・かほGC・南阿蘇(熊本)を"),
       ("<title>編集部 現地ラウンドレポート一覧【5コース】", "<title>編集部 現地ラウンドレポート一覧【7コース】"),
       ('content="編集部 現地ラウンドレポート一覧【5コース】', 'content="編集部 現地ラウンドレポート一覧【7コース】'),
       ("編集部が実際にラウンドした5コースの一次体験レポート。チサン遠賀・小倉カンツリー倶楽部・久留米CC・レイクサイドCC・ミッションバレーGC。",
        "編集部が実際にラウンドした7コースの一次体験レポート。チサン遠賀・小倉カンツリー倶楽部・久留米CC・レイクサイドCC・ミッションバレーGC・かほGC・南阿蘇。")]

for root in ROOTS:
    p = os.path.join(root, "report-index.html")
    src = open(p, encoding="utf-8", newline="").read()
    if MARKER in src:
        print(root[-6:], "already"); continue
    nl = "\r\n" if "\r\n" in src else "\n"
    t = src.replace("\r\n", "\n")
    for a, b in TXT:
        assert t.count(a) == 1, a[:60]
        t = t.replace(a, b)
    a = "    </div><!-- /reports-grid -->"
    assert t.count(a) == 1
    t = t.replace(a, CARDS + a)
    m = re.search(r'("@type": "ItemList",.*?"itemListElement": \[)(.*?)(\n    \]\n)', t, re.S)
    assert m and '"position": 5' in m.group(2)
    add = "".join(",\n      " + json.dumps(x, ensure_ascii=False) for x in LD)
    t = t[:m.end(2)] + add + t[m.end(2):]
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        json.loads(b)
    out = t.replace("\n", nl)
    assert out.count("G-PENH0Z4VT7") == src.count("G-PENH0Z4VT7") and "\r\r" not in out
    print(root[-6:], "add 2 cards")
    if APPLY:
        open(p, "w", encoding="utf-8", newline="").write(out)
print("APPLIED" if APPLY else "DRY-RUN")
