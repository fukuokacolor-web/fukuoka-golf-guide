#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
志摩シーサイドのページに、Threads ユーザー tommy.ebifly.golf さんの写真2枚を載せる (2026-11-29)。
  許可: 2026-11-29 Threads の返信で掲載OK (https://www.threads.com/@tommy.ebifly.golf/post/DfT8zMfmZg8)。
        「志摩シーサイド側が問題なければ」との条件付き。コース側から申し出があれば即外す。
  - JA ヒーローのイメージ写真 (itoshima-sea.webp・別の場所の写真) を実写に差し替え + 撮影者クレジット
  - JA「魅力」セクションの後に「写真で見る」セクション (2枚・クレジット付き)
  スコア画面の画像は載せない。冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/add_shima_photos_2026_11.py [--apply]
"""
import sys, shutil, os
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "shima-photos-v1"
F = "course-shimaseaside.html"
WHO = '<a href="https://www.threads.com/@tommy.ebifly.golf" target="_blank" rel="noopener" style="color:inherit;">@tommy.ebifly.golf</a>'

OLD_HERO = '<img class="hero-photo" src="images/itoshima-sea.webp" alt="イメージ写真（志摩シーサイドカンツリークラブの写真ではありません）" fetchpriority="high">'
NEW_HERO = ('<img class="hero-photo" src="images/shimaseaside-palm-tee.jpg" style="object-position:center 88%;" alt="志摩シーサイドカンツリークラブ。ヤシの木の並ぶフェアウェイの先に海" fetchpriority="high">'
            f'<!-- {MARKER} --><div style="position:absolute;right:12px;bottom:10px;z-index:3;font-size:11px;color:rgba(255,255,255,0.85);text-shadow:0 1px 3px rgba(0,0,0,0.6);">写真：{WHO}（2026年11月）</div>')


def fig(src, alt, cap):
    return (f'<figure style="margin:0;"><img src="images/{src}" alt="{alt}" loading="lazy" width="1600" height="1200" '
            f'style="width:100%;height:auto;border-radius:12px;display:block;">'
            f'<figcaption style="font-size:12.5px;color:var(--muted);margin-top:8px;line-height:1.6;">{cap}</figcaption></figure>')


SECTION = (f'<!-- {MARKER} -->\n  <section class="section">\n  <div class="container">\n'
           '    <div class="sec-eyebrow">— Photos</div>\n    <h2 class="sec-title">写真で見る志摩シーサイド</h2>\n'
           '    <p class="sec-desc">2026年11月にプレーした方の写真です。海沿いの起伏と、コースのあちこちに立つヤシの木が印象的です。</p>\n'
           '    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:16px;margin-top:24px;">'
           + fig("shimaseaside-sea-hole.jpg", "志摩シーサイドカンツリークラブ。ティーグラウンドから見下ろすフェアウェイと海岸", "ティーから見下ろすホール。右手はすぐ海岸")
           + fig("shimaseaside-palm-tee.jpg", "志摩シーサイドカンツリークラブ。ヤシの木の並ぶフェアウェイの先に海", "ヤシの木の並ぶホール。グリーンの奥に海が見える")
           + f'</div>\n    <p style="font-size:12px;color:var(--muted);margin-top:10px;">写真提供：{WHO}さん（Threads・掲載許可をいただいています）</p>\n'
           '  </div>\n  </section>\n')

for root in ROOTS:
    if root != ROOTS[0]:
        for img in ("shimaseaside-sea-hole.jpg", "shimaseaside-palm-tee.jpg"):
            if APPLY:
                shutil.copy2(f"{ROOTS[0]}/images/{img}", f"{root}/images/{img}")
    p = f"{root}/{F}"
    t = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    i = t.find('<div id="c-ja"'); j = t.find('<div id="c-en"')
    ja = t[i:j]
    if MARKER in ja:
        print(root[-6:], "already"); continue
    st = []
    if OLD_HERO in ja:
        ja = ja.replace(OLD_HERO, NEW_HERO, 1); st.append("hero")
    k = ja.find("<!-- course-voices-v1 -->")
    if k > 0:
        ja = ja[:k] + SECTION.replace("\n", nl) + ja[k:]; st.append("section")
    print(root[-6:], st or "no_match")
    if APPLY and st:
        open(p, "wb").write((t[:i] + ja + t[j:]).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
