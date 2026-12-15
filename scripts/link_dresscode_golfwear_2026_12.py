#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
golf-dresscode.html (服装の OK/NG・名門のドレスコード) と golf-wear.html (何を揃えるか・月別の服装) を相互にリンクする (2026-12-15)。
golf-wear の title を「服装マナーと決まり」に変えたため役割が近くなった。役割分担: dresscode = OK/NG と決まりの詳細 / wear = 揃えるもの。
冪等 (MARKER)・--dry-run・両ディレクトリ・改行コードはファイルに合わせる・GA4 タグ数不変を assert。
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
M = "dresscode-wear-link-v1"
WEAR_P = f'  <p class="lead"><!-- {M} -->服装のOK・NGを一覧で見たい方は<a href="golf-dresscode.html" style="color:#1a5fa0;">ゴルフのドレスコード完全ガイド</a>へ。</p>'
DRESS_P = f'    <p><!-- {M} -->1月〜12月の福岡の気温と服装の目安、最初に揃えるウェア3点は<a href="golf-wear.html">ゴルフウェアの選び方</a>にまとめています。</p>'
CARD = [f'        <a href="golf-wear.html" class="rel-card"><!-- {M} -->', '          <div class="rel-name">🧥 最初に揃えるウェア3点と冬の服装</div>',
        '          <div class="rel-desc">福岡の月別の気温と服装の目安、運営者が選んだ6点。</div>', '        </a>']


def before(t, anchor, lines, nl):
    assert t.count(anchor) == 1, (anchor, t.count(anchor))
    return t.replace(anchor, nl.join(lines) + nl + anchor)


for root in ROOTS:
    for f in ("golf-wear.html", "golf-dresscode.html"):
        p = f"{root}/{f}"
        t = t0 = open(p, "rb").read().decode("utf-8")
        if M in t:
            print(root, f, "already"); continue
        nl = "\r\n" if "\r\n" in t else "\n"
        if f == "golf-wear.html":
            t = before(t, "  <!-- 3点セット -->", [WEAR_P, ""], nl)
        else:
            m = re.search(r'[ \t]*<h2[^>]*>5\. 女性のゴルフウェア</h2>', t)
            assert m
            t = t[:m.start()] + DRESS_P + nl + nl + t[m.start():]
            t = before(t, '        <a href="golfwear-brands.html" class="rel-card">', CARD, nl)
        assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7") and "\r\r\n" not in t
        print(root, f, "[dry-run] would link" if DRY else "linked")
        if not DRY:
            open(p, "wb").write(t.encode("utf-8"))
