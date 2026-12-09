#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hub-beginner の title / og:title / description を検索する人の言葉に (2026-12-09)。
GSC 28日 (11/10〜12/7): 「福岡 ゴルフ場 初心者」97表示・6.1位・クリック0 /「福岡 簡単なゴルフ場」19表示・6.0位・0。
title の「入門ハブ」は社内用語。ショートコース系の検索は shortcourse-fukuoka.html (11/29 新設) へ寄せたいので、
説明文で「ショートコースだけのまとめ」があることを伝える。料金・日付は既存の記載のまま (12/2 じゃらん)。
冪等・改行コード維持・両ディレクトリ。Usage: python scripts/fix_hub_beginner_title_2026_12.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
T = "福岡の初心者向けゴルフ場6選｜フラットで回りやすいコースと料金【2026年版】"
R = [
    ("<title>初心者向け｜福岡ゴルフ場 6選 — ショート・フラット中心の入門ハブ | 福岡ゴルフ場ガイド</title>", f"<title>{T}</title>"),
    ('<meta property="og:title" content="初心者向け｜福岡ゴルフ場 6選 — ショート・フラット中心の入門ハブ">', f'<meta property="og:title" content="{T}">'),
    ('name="description" content="ゴルフ初心者のための福岡ゴルフ場ガイド。ショートコース・フラットレイアウト中心の初心者向け6コース。じゃらんの18H最安は平日¥6,489〜（2026年12月2日時点）。ドレスコードもやさしいクラブを厳選。"',
     'name="description" content="ゴルフを始めたばかりの人に向けて、福岡でフラットで回りやすいコースなど6コースを紹介。じゃらんの18H最安は平日¥6,489〜（2026年12月2日時点）。ショートコースと9ホールのゴルフ場だけをまとめたページもあります。"'),
]
for root in ROOTS:
    p = root + "/hub-beginner.html"
    s = open(p, encoding="utf-8", newline="").read(); t = s; st = []
    for a, b in R:
        if t.count(a) == 1: t = t.replace(a, b); st.append("replaced")
        elif t.count(a) == 0 and b in t: st.append("already")
        else: raise SystemExit(f"NO_MATCH: {a[:40]}")
    assert t.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7") and "\r\r" not in t
    print(root[-6:], st)
    if APPLY and t != s: open(p, "w", encoding="utf-8", newline="").write(t)
print("APPLIED" if APPLY else "DRY-RUN")
