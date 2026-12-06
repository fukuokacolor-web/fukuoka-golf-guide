#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
index.html を 12/2 のデータに揃える + タイトル変更 (2026-12-07 のトップ効果測定が終わってから --apply する)。

- title: 「福岡のゴルフ場一覧50コース＋佐賀・大分・熊本29コース｜料金・エリアで比較【2026年版】」(オーナー了承 12/3)
  ※ 熊本は南阿蘇 (番外編・area=aso) を足して9ページになったが、トップの「福岡から行ける」一覧は29コースのまま (阿蘇は遠い)
- コスパランキング Top5 (book-fukuoka-cheap.html と同じ 12/2 じゃらん総額):
  皐月竜王 ¥5,400 / フェザント ¥6,489 / かほ ¥6,990 / チサン遠賀 ¥6,990 (同額) / 北九州CC ¥7,490
- FAQ Q1 (JSON-LD + 本文)・筑豊カード・平日vs土日祝 (fees.html の 12/2 データ: 両方そろう28コースの中央値 1.75倍・1.3〜2.4倍)
- FAQ Q4 午後スルー: thru_plans_2026-12.json (じゃらん 12/3〜16・楽天GORA 12/4〜17) の5コース → book-fukuoka-afternoon.html へ
- 「11コース比較」→ 9 (格安ガイドの掲載数)
冪等 (置換元が無く置換後があれば already)・改行コードはそのまま (CRLF)・両ディレクトリ。
Usage: python scripts/fix_index_2026_12.py [--apply]
"""
import os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
NAME = "index.html"

THRU_LD = ("じゃらん（12/3〜16）と楽天GORA（12/4〜17）のプランで午後スルーを確認できたのは5コースで、平日は皐月GC 竜王コース・チサン遠賀CC・福岡レイクサイドCC・北九州CC、"
           "土日祝のみが久山CCでした（2026年12月3日確認）。設定はコースと時期で変わるので、予約サイトで最新をご確認ください。")
THRU_HTML = ('じゃらん（12/3〜16）と楽天GORA（12/4〜17）のプランで午後スルーを確認できたのは5コースで、平日は<a href="course-satsuki-ryuoh.html">皐月GC 竜王コース</a>・'
             '<a href="course-chisan-onga.html">チサン遠賀CC</a>・<a href="course-lakeside.html">福岡レイクサイドCC</a>・<a href="course-kitakyushu.html">北九州CC</a>、'
             '土日祝のみが<a href="course-hisayama.html">久山CC</a>でした（2026年12月3日確認）。設定はコースと時期で変わるので、予約サイトで最新をご確認ください。'
             '料金とプランは<a href="book-fukuoka-afternoon.html">午後スルーまとめ</a>に。')

R = [  # (旧, 新, 出現回数)
    ("<title>福岡のゴルフ場一覧・おすすめ50コース｜料金・エリア・アクセスで比較【2026年版】</title>",
     "<title>福岡のゴルフ場一覧50コース＋佐賀・大分・熊本29コース｜料金・エリアで比較【2026年版】</title>", 1),
    # FAQ Q1
    ('"text": "じゃらんの総額で比べると、平日の最安は皐月GC 竜王コース（¥5,600〜）、福岡フェザントCC（¥5,989〜）、鷹羽ロイヤルCC（¥6,690〜）の順でした（直近14日の18ホール・2026年11月1日確認）。',
     '"text": "じゃらんの総額で比べると、平日の最安は皐月GC 竜王コース（¥5,400〜）、福岡フェザントCC（¥6,489〜）、かほGC・チサン遠賀CC（各¥6,990〜）の順でした（直近14日の18ホール・2026年12月2日確認）。', 1),
    ('<a href="course-satsuki-ryuoh.html">皐月GC 竜王コース</a>（¥5,600〜）、<a href="course-pheasant.html">福岡フェザントCC</a>（¥5,989〜）、<a href="course-takaha.html">鷹羽ロイヤルCC</a>（¥6,690〜）の順でした（直近14日の18ホール・2026年11月1日確認）。料金は日々変わるので、詳細は<a href="book-fukuoka-cheap.html">平日¥8,000以下で回れる11コース比較</a>へ。',
     '<a href="course-satsuki-ryuoh.html">皐月GC 竜王コース</a>（¥5,400〜）、<a href="course-pheasant.html">福岡フェザントCC</a>（¥6,489〜）、<a href="course-kaho.html">かほGC</a>・<a href="course-chisan-onga.html">チサン遠賀CC</a>（各¥6,990〜）の順でした（直近14日の18ホール・2026年12月2日確認）。料金は日々変わるので、詳細は<a href="book-fukuoka-cheap.html">平日¥8,000以下で回れる9コース比較</a>へ。', 1),
    # FAQ Q4
    ('"text": "じゃらんの2026年11月2日〜15日のプランで午後スルーを確認できたのは、平日が福岡レイクサイドCC・北九州CC（各8日）、チサン遠賀CC（7日）、皐月GC 竜王コース（2日）、土日祝のみが久山CC（2日）でした。設定はコースと時期で変わるので、予約サイトで最新をご確認ください。"',
     f'"text": "{THRU_LD}"', 1),
    ('じゃらんの2026年11月2日〜15日のプランで午後スルーを確認できたのは、平日が<a href="course-lakeside.html">福岡レイクサイドCC</a>・<a href="course-kitakyushu.html">北九州CC</a>（各8日）、<a href="course-chisan-onga.html">チサン遠賀CC</a>（7日）、<a href="course-satsuki-ryuoh.html">皐月GC 竜王コース</a>（2日）、土日祝のみが<a href="course-hisayama.html">久山CC</a>（2日）でした。設定はコースと時期で変わるので、予約サイトで最新をご確認ください。',
     THRU_HTML, 1),
    # 筑豊カード
    ("10コース・平日¥5,600〜（総額・11/1確認）のコスパ穴場。", "10コース・平日¥5,400〜（総額・12/2確認）のコスパ穴場。", 1),
    # 平日 vs 土日祝
    ("じゃらんの総額で土日祝が平日の約1.6倍（30コースの中央値・2026年11月1日確認、コースにより1.3〜2.4倍）。",
     "じゃらんの総額で土日祝が平日の約1.75倍（28コースの中央値・2026年12月2日確認、コースにより1.3〜2.4倍）。", 1),
    ('<a href="course-satsuki-ryuoh.html">皐月GC 竜王コース ¥5,600</a>・<a href="course-pheasant.html">福岡フェザントCC ¥5,989</a>（総額）',
     '<a href="course-satsuki-ryuoh.html">皐月GC 竜王コース ¥5,400</a>・<a href="course-pheasant.html">福岡フェザントCC ¥6,489</a>（総額）', 1),
    ("（2026年11月前半のじゃらんで平日に確認できたのは4コース）", "（2026年12月前半のじゃらん・楽天GORAで平日に確認できたのは4コース）", 1),
    # ランキングの注記
    ("※じゃらん「総額」・直近14日の平日最安（2026年11月1日確認）。5位はかほ・ムーンレイク鞍手も同額。料金は日々変わります。",
     "※じゃらん「総額」・直近14日の平日最安（2026年12月2日確認）。3位と4位は同額。料金は日々変わります。", 1),
]

RANK = [("satsuki-ryuoh", "皐月GC 竜王コース", "¥5,400〜", "飯塚市"), ("pheasant", "福岡フェザントCC", "¥6,489〜", "田川郡"),
        ("kaho", "かほGC", "¥6,990〜", "飯塚市"), ("chisan-onga", "チサン遠賀CC", "¥6,990〜", "遠賀郡"), ("kitakyushu", "北九州CC", "¥7,490〜", "飯塚市")]


def rank_block():
    out = []
    for i, (slug, name, price, city) in enumerate(RANK, 1):
        out.append(f'            <li class="ranking-item">\n              <span class="rank-num">{i}</span>\n              <div class="rank-content">\n'
                   f'                <div class="rank-name"><a href="course-{slug}.html">{name}</a><span class="rank-badge">{price}</span></div>\n'
                   f'                <div class="rank-meta">{city}・平日18ホール最安（じゃらん総額）</div>\n              </div>\n            </li>\n')
    return "".join(out)


for root in ROOTS:
    p = os.path.join(root, NAME)
    src = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in src else "\n"
    t = src.replace("\r\n", "\n")
    st = {"replaced": 0, "already": 0}
    for old, new, n in R:
        k = t.count(old)
        if k == n:
            t = t.replace(old, new); st["replaced"] += 1
        elif k == 0 and t.count(new) >= n:
            st["already"] += 1
        else:
            raise SystemExit(f"NO_MATCH ({k}/{n}): {old[:90]}")
    # コスパランキングの <li> 5件 (「コスパランキング Top 5」の直後の <ol>) を入れ替え
    m = re.search(r'(<h3 class="ranking-title">コスパランキング Top 5</h3>\n          </div>\n          <ol class="ranking-list">\n)(.*?)(          </ol>)', t, re.S)
    assert m and m.group(2).count('<li class="ranking-item">') == 5
    st["rank"] = "already" if m.group(2) == rank_block() else "replaced"
    t = t[:m.start(2)] + rank_block() + t[m.end(2):]
    out = t.replace("\n", nl)
    assert out.count("G-PENH0Z4VT7") == src.count("G-PENH0Z4VT7") and "\r\r" not in out
    print(root[-6:], st, "変更あり" if out != src else "変更なし")
    if APPLY and out != src:
        open(p, "w", encoding="utf-8", newline="").write(out)
print("APPLIED" if APPLY else "DRY-RUN")
