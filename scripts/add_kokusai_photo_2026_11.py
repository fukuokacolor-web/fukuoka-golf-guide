#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
福岡国際CCのページに、Threads ユーザー k_trgrm さんの写真1枚を載せる (2026-11-29)。
  許可: 2026-11-29 Threads の返信「どぞどぞ！！」(https://www.threads.com/@k_trgrm/post/DgUfTqIgf4v)。申し出があれば即外す。
  投稿の2枚のうちキャラクターのヘッドカバーが主役の2枚目は使わない。
  - JA ヒーローのイメージ写真 (fukuoka-overview.webp・コースの写真ではない) を実写に差し替え + 撮影者クレジット
  - JA の「魅力」セクションの後 (アクセスの前) に「写真で見る」セクション (1枚)
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/add_kokusai_photo_2026_11.py [--apply]
"""
import sys, shutil
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "kokusai-photos-v1"
F = "course-fukuokakokusai.html"
IMG = "fukuokakokusai-autumn.jpg"
ALT = "福岡国際カントリークラブ。紅葉した木々に囲まれたフェアウェイ"
WHO = '<a href="https://www.threads.com/@k_trgrm" target="_blank" rel="noopener" style="color:inherit;">@k_trgrm</a>'

OLD_HERO = '<img class="hero-photo" src="images/fukuoka-overview.webp" alt="イメージ写真（福岡国際カントリークラブの写真ではありません）" fetchpriority="high">'
NEW_HERO = (f'<img class="hero-photo" src="images/{IMG}" style="object-position:center 80%;" alt="{ALT}" fetchpriority="high">'
            f'<!-- {MARKER} --><div style="position:absolute;right:12px;bottom:10px;z-index:3;font-size:11px;color:rgba(255,255,255,0.85);text-shadow:0 1px 3px rgba(0,0,0,0.6);">写真：{WHO}（2026年11月）</div>')

SECTION = (f'<!-- {MARKER} -->\n  <section class="section">\n  <div class="container">\n'
           '    <div class="sec-eyebrow">— Photos</div>\n    <h2 class="sec-title">写真で見る福岡国際CC</h2>\n'
           '    <p class="sec-desc">2026年11月にプレーした方の写真です。晴れた日の、紅葉した木々に囲まれたフェアウェイです。</p>\n'
           f'    <figure style="margin:24px auto 0;max-width:820px;"><img src="images/{IMG}" alt="{ALT}" loading="lazy" width="1600" height="1200" '
           'style="width:100%;height:auto;border-radius:12px;display:block;">'
           '<figcaption style="font-size:12.5px;color:var(--muted);margin-top:8px;line-height:1.6;">フェアウェイ脇の木々が色づいた11月下旬のコース</figcaption></figure>\n'
           f'    <p style="font-size:12px;color:var(--muted);margin:10px auto 0;max-width:820px;">写真提供：{WHO}さん（Threads・掲載許可をいただいています）</p>\n'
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
    a = ja.find('<h2 class="sec-title">アクセス</h2>')
    k = ja.rfind("<section", 0, a) if a > 0 else -1
    k = ja.rfind("\n", 0, k) + 1 if k > 0 else -1
    if k > 0:
        ja = ja[:k] + SECTION.replace("\n", nl) + ja[k:]; st.append("section")
    print(root[-6:], st or "no_match")
    if APPLY and st:
        open(p, "wb").write((t[:i] + ja + t[j:]).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
