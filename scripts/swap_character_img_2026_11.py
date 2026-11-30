#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提供写真を載せた4コースで、JA「魅力」セクションの写真 (.character-img・別の場所のイメージ写真) も実写に替える (2026-11-30・オーナー指示)。
  撮影者クレジットを右下に重ねる (同じページの「写真で見る」欄にも提供者を明記済み)。
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/swap_character_img_2026_11.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "character-photo-v1"
PAGES = {  # ページ: (旧画像, 新画像, background-position, 撮影者)
    "course-kitakyushu.html": ("island-view.webp", "kitakyushu-tree-lined.jpg", "center 60%", "hisatsugu.ueno.nkmr.desire"),
    "course-shimaseaside.html": ("itoshima-sea.webp", "shimaseaside-sea-hole.jpg", "78% center", "tommy.ebifly.golf"),
    "course-saitozaki.html": ("saitozaki-bridge.webp", "saitozaki-pine-tee.jpg", "center 65%", "kumizo118"),
    "course-fukuokakokusai.html": ("fukuoka-overview.webp", "fukuokakokusai-autumn.jpg", "center 75%", "k_trgrm"),
}
for root in ROOTS:
    for f, (old, new, pos, who) in PAGES.items():
        p = f"{root}/{f}"
        t = open(p, "rb").read().decode("utf-8")
        i = t.find('<div id="c-ja"'); j = t.find('<div id="c-en"')
        ja = t[i:j]
        if MARKER in ja:
            print(root[-6:], f, "already"); continue
        o = f"<div class=\"character-img\" style=\"background-image:url('images/{old}');\"></div>"
        n = (f"<div class=\"character-img\" style=\"background-image:url('images/{new}');background-position:{pos};position:relative;\" "
             f"role=\"img\" aria-label=\"コースの写真（撮影：@{who}）\"><!-- {MARKER} -->"
             f"<span style=\"position:absolute;right:10px;bottom:8px;font-size:11px;color:rgba(255,255,255,0.9);text-shadow:0 1px 3px rgba(0,0,0,0.6);\">写真：@{who}</span></div>")
        if o not in ja:
            print(root[-6:], f, "no_match"); continue
        ja = ja.replace(o, n, 1)
        print(root[-6:], f, "replaced")
        if APPLY:
            open(p, "wb").write((t[:i] + ja + t[j:]).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
