#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
北九州CCのページに、Threads ユーザー hisatsugu.ueno.nkmr.desire さんの写真2枚を載せる (2026-11-30)。
  許可: 2026-11-30 Threads の返信「大丈夫ですよ。」(https://www.threads.com/@hisatsugu.ueno.nkmr.desire/post/DgXOCq-n7G7)。
        依頼は「風景の画像」。申し出があれば即外す。投稿4枚のうち人物が写る2枚は使わない。
  - JA ヒーローのイメージ写真 (island-view.webp・コースの写真ではない) を実写に差し替え + 撮影者クレジット
  - JA の Threads 評判セクションの前に「写真で見る」セクション (2枚)
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/add_kitakyushu_photos_2026_11.py [--apply]
"""
import sys, shutil
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "kitakyushu-photos-v1"
F = "course-kitakyushu.html"
IMGS = ["kitakyushu-mountain-view.jpg", "kitakyushu-tree-lined.jpg"]
ALT1 = "北九州カントリー倶楽部。山並みに囲まれたホール"
ALT2 = "北九州カントリー倶楽部。両側を木立が囲むまっすぐなホール"
WHO = '<a href="https://www.threads.com/@hisatsugu.ueno.nkmr.desire" target="_blank" rel="noopener" style="color:inherit;">@hisatsugu.ueno.nkmr.desire</a>'

OLD_HERO = '<img class="hero-photo" src="images/island-view.webp" alt="イメージ写真（北九州カントリー倶楽部の写真ではありません）" fetchpriority="high">'
NEW_HERO = (f'<img class="hero-photo" src="images/{IMGS[0]}" style="object-position:center 58%;" alt="{ALT1}" fetchpriority="high">'
            f'<!-- {MARKER} --><div style="position:absolute;right:12px;bottom:10px;z-index:3;font-size:11px;color:rgba(255,255,255,0.85);text-shadow:0 1px 3px rgba(0,0,0,0.6);">写真：{WHO}（2026年11月）</div>')


def fig(src, alt, cap):
    return (f'<figure style="margin:0;"><img src="images/{src}" alt="{alt}" loading="lazy" width="1200" height="1600" '
            f'style="width:100%;height:auto;border-radius:12px;display:block;">'
            f'<figcaption style="font-size:12.5px;color:var(--muted);margin-top:8px;line-height:1.6;">{cap}</figcaption></figure>')


SECTION = (f'<!-- {MARKER} -->\n  <section class="section">\n  <div class="container">\n'
           '    <div class="sec-eyebrow">— Photos</div>\n    <h2 class="sec-title">写真で見る北九州CC</h2>\n'
           '    <p class="sec-desc">2026年11月にプレーした方の写真です。山に囲まれた、木立の多いコースです。</p>\n'
           '    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:16px;margin:24px auto 0;max-width:820px;">'
           + fig(IMGS[0], ALT1, "ティーから見たホール。奥に山並みが広がる")
           + fig(IMGS[1], ALT2, "両側を木立が囲む、まっすぐなホール")
           + f'</div>\n    <p style="font-size:12px;color:var(--muted);margin:10px auto 0;max-width:820px;">写真提供：{WHO}さん（Threads・掲載許可をいただいています）</p>\n'
           '  </div>\n  </section>\n')

for root in ROOTS:
    if root != ROOTS[0] and APPLY:
        for img in IMGS:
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
