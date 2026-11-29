#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
オーナー作成のロゴ・ファビコン (2026-11-29) を組み込む。
  画像: favicon.svg (オーナーのファビコンを128pxで埋め込んだSVG・全ページが既に読み込んでいる)・favicon.ico・apple-touch-icon.png・icon-192/512.png・images/logo.png (Webロゴ)
  このスクリプト: アイコン指定の無い index.html・en.html・ko.html に link を追加し、index.html に Organization (logo) の構造化データを追加。
冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
Usage: python scripts/add_brand_icons_2026.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- brand-icons-v1 -->"
LINKS = MARKER + '<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="favicon.ico"><link rel="apple-touch-icon" href="apple-touch-icon.png">'
ORG = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"福岡ゴルフ場ガイド",'
       '"url":"https://fukuoka-golf-guide.com/","logo":"https://fukuoka-golf-guide.com/images/logo.png"}</script>')
for root in ROOTS:
    for f in ("index.html", "en.html", "ko.html"):
        p = f"{root}/{f}"
        b = open(p, "rb").read().decode("utf-8")
        if MARKER in b:
            print(root[-6:], f, "already"); continue
        nl = "\r\n" if "\r\n" in b else "\n"
        k = b.find("<link rel=\"canonical\"")
        k = b.rfind("\n", 0, k) + 1
        add = LINKS + nl + (ORG + nl if f == "index.html" else "")
        b = b[:k] + add + b[k:]
        print(root[-6:], f, "insert")
        if APPLY:
            open(p, "wb").write(b.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
