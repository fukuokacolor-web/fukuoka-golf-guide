#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Google 検索のサイト名が「fukuoka-golf-guide.com」と出る件 (2026-12-08 オーナー指摘) と、トップの説明文の社内用語。
- WebSite JSON-LD の alternateName からドメインを外す (name「福岡ゴルフ場ガイド」を選んでもらいやすく)
- og:site_name を追加 (トップだけ無かった・他ページは「福岡ゴルフ場ガイド」)
- サイトマップ欄の「5列で総覧」「4ペルソナハブ」を読者向けの言葉に (検索結果の説明文に使われていた)
冪等・改行コード維持・両ディレクトリ。Usage: python scripts/fix_index_sitename_2026_12.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
OGT = '<meta property="og:title" content="福岡のゴルフ場一覧50コース＋佐賀・大分・熊本29コース｜料金・エリアで比較">'
R = [
    ('"alternateName":["Fukuoka Golf Guide","fukuoka-golf-guide.com"]', '"alternateName":["Fukuoka Golf Guide"]'),
    (OGT, OGT + '\n<meta property="og:site_name" content="福岡ゴルフ場ガイド">'),
    ("福岡ゴルフ場ガイドの全コンテンツを5列で総覧。50コース紹介・50アクセス情報・5エリアガイド・4ペルソナハブ・主要記事まで網羅。",
     "福岡のゴルフ場50コースの紹介とアクセス、エリア別ガイド、目的別（コスパ・初心者・旅行・接待）の特集、主な記事へのリンクをまとめています。"),
    ("<h4>🎯 4ペルソナハブ</h4>", "<h4>🎯 目的別ガイド</h4>"),
]
for root in ROOTS:
    p = root + "/index.html"
    s = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    t = s.replace("\r\n", "\n"); st = []
    for a, b in R:
        if t.count(a) == 1 and t.count(b) == 0:
            t = t.replace(a, b); st.append("replaced")
        elif t.count(b) == 1:
            st.append("already")
        else:
            raise SystemExit(f"NO_MATCH: {a[:50]}")
    out = t.replace("\n", nl)
    assert out.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7") and "\r\r" not in out
    print(root[-6:], st)
    if APPLY and out != s:
        open(p, "w", encoding="utf-8", newline="").write(out)
print("APPLIED" if APPLY else "DRY-RUN")
