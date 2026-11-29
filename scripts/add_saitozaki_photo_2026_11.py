#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
西戸崎シーサイドのページに、Threads ユーザー kumizo118 さんの写真1枚を載せる (2026-11-29)。
  許可: 2026-11-29 Threads の返信「どうぞどうぞ」(https://www.threads.com/@kumizo118/post/DfpLh6XGZq5)。申し出があれば即外す。
  投稿の2枚のうちスコア表示のある1枚目は使わない (オーナー指示)。
  - JA ヒーローのイメージ写真 (saitozaki-bridge.webp・コースの写真ではない) を実写に差し替え + 撮影者クレジット
  - JA の Threads 評判セクションの前に「写真で見る」セクション (1枚)
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/add_saitozaki_photo_2026_11.py [--apply]
"""
import sys, shutil
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "saitozaki-photos-v1"
F = "course-saitozaki.html"
IMG = "saitozaki-pine-tee.jpg"
ALT = "西戸崎シーサイドカントリークラブ。ティーグラウンドから松林の間を伸びるフェアウェイ"
WHO = '<a href="https://www.threads.com/@kumizo118" target="_blank" rel="noopener" style="color:inherit;">@kumizo118</a>'

OLD_HERO = '<img class="hero-photo" src="images/saitozaki-bridge.webp" alt="イメージ写真（西戸崎シーサイドカントリークラブの写真ではありません）" fetchpriority="high">'
NEW_HERO = (f'<img class="hero-photo" src="images/{IMG}" style="object-position:center 68%;" alt="{ALT}" fetchpriority="high">'
            f'<!-- {MARKER} --><div style="position:absolute;right:12px;bottom:10px;z-index:3;font-size:11px;color:rgba(255,255,255,0.85);text-shadow:0 1px 3px rgba(0,0,0,0.6);">写真：{WHO}（2026年11月）</div>')

SECTION = (f'<!-- {MARKER} -->\n  <section class="section">\n  <div class="container">\n'
           '    <div class="sec-eyebrow">— Photos</div>\n    <h2 class="sec-title">写真で見る西戸崎シーサイド</h2>\n'
           '    <p class="sec-desc">2026年11月にプレーした方の写真です。松林に挟まれたフェアウェイと、ところどころに立つヤシの木が見えます。</p>\n'
           f'    <figure style="margin:24px auto 0;max-width:640px;"><img src="images/{IMG}" alt="{ALT}" loading="lazy" width="1600" height="1600" '
           'style="width:100%;height:auto;border-radius:12px;display:block;">'
           '<figcaption style="font-size:12.5px;color:var(--muted);margin-top:8px;line-height:1.6;">ティーグラウンドから見たホール。両側を松林が囲む</figcaption></figure>\n'
           f'    <p style="font-size:12px;color:var(--muted);margin:10px auto 0;max-width:640px;">写真提供：{WHO}さん（Threads・掲載許可をいただいています）</p>\n'
           '  </div>\n  </section>\n')

for root in ROOTS:
    if root != ROOTS[0] and APPLY:
        shutil.copy2(f"{ROOTS[0]}/images/{IMG}", f"{root}/images/{IMG}")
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
