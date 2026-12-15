#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
golf-wear.html の title・meta description・og を検索語に合わせる (2026-12-15・オーナー承認「title を変える」)。
GSC 28日 (11/15〜12/12): 676表示・9.7位・6クリック。「ゴルフ 服装 マナー」46表示22.0位・「ゴルフウェア決まり」37表示18.1位・
「ゴルフ初心者が最初に揃えるべきウェアは？」39表示8.2位。H1・本文は据え置き。sitemap の lastmod も更新。
冪等・--dry-run・両ディレクトリ・改行を含む置換は \\r?\\n 対応。
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
T = "ゴルフの服装マナーと決まり｜初心者が最初に揃えるウェア3点と冬の服装【2026年】"
D = "ゴルフ場の服装マナーと、初心者が最初に揃えるウェア3点を、ゴルフ歴15年・スコア100前後の運営者が解説。福岡の月別の気温と服装の目安、真冬の服装、運営者が選んだおすすめ6点も。"
REPL = [
    ("<title>初心者でも失敗しないゴルフウェア選び｜最低限必要なものとマナー【2026年最新版】</title>", f"<title>{T}</title>"),
    ("初ラウンド前に揃えるべきゴルフウェアを、ゴルフ歴15年・スコア100前後の運営者が解説。Tシャツ・デニムNGの理由から、ポロシャツ・パンツ・シューズの選び方、キャロウェイ・アディダス・ニューバランスの比較まで。", D),
    ('content="初心者でも失敗しないゴルフウェア選び【2026年最新版】"', f'content="{T}"'),
    ("清潔感とストレッチ性だけ見れば失敗しない。ゴルフ歴15年の運営者が教える最初に揃えるべき3点セットと安く済ませる裏ワザ。", "服装マナーと最初に揃える3点、福岡の月別の服装の目安を、ゴルフ歴15年の運営者がまとめました。"),
]
for root in ROOTS:
    p = f"{root}/golf-wear.html"
    raw = open(p, "rb").read(); t = t0 = raw.decode("utf-8")
    for old, new in REPL:
        if new in t and old not in t:
            continue
        assert t.count(old) == 1, (old, t.count(old))
        t = t.replace(old, new)
    assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
    sp = f"{root}/sitemap.xml"
    s0 = open(sp, "rb").read().decode("utf-8")
    s, n = re.subn(r"(<loc>https://fukuoka-golf-guide\.com/golf-wear\.html</loc>\r?\n\s*<lastmod>)[\d-]+", r"\g<1>2026-12-15", s0)
    print(root, "html:", "change" if t != t0 else "already", "| sitemap match:", n, "[dry-run]" if DRY else "")
    if not DRY:
        if t != t0: open(p, "wb").write(t.encode("utf-8"))
        if s != s0: open(sp, "wb").write(s.encode("utf-8"))
