#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
トップページのヒーロー下の文言と「完全網羅」を直す (2026-11-29・オーナー了承)。H1 とタイトルは 12/7 の効果測定まで変えない。
  index.html:
    説明文: 雰囲気だけの文 (「福岡の朝、海からの光。日本の一日を…」) → 何のサイトかが分かる文
    数字: 50 Courses / 3 Languages / 30min From Airport (根拠なし) → 50 福岡県のコース / 29 佐賀・大分・熊本 / 毎月 料金を確認
    「コースを探す →」ボタン → サイト内検索の差し込み口 (<div class="ss-mount">)
    帯: 「福岡県全域50コースを完全網羅・3言語対応」(秋月・不知火など未掲載コースがある) → 事実どおりに
    エリア見出し・フッターの「完全網羅」「3言語対応」も同様
  area-chikuho.html: 社内向けの「全5エリア・29コース完全網羅 — Plan A 完結編」バッジを削除
冪等・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/fix_home_hero_2026_11.py [--apply]
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
NEAR = "29"  # 佐賀11・大分10・熊本8

JOBS = {"index.html": [
    ('<p class="hero-sub">福岡の朝、海からの光。日本の一日を、ゴルフで始める。— 50コースの料金・アクセス・設備を比較できる、地元目線の独立系ガイド。</p>',
     '<p class="hero-sub">福岡県の50コースを、料金・エリア・予約のしやすさで比べられます。料金はじゃらん・楽天GORAの予約カレンダーで毎月確かめています。</p>'),
    ('<div class="hero-stat"><strong>50</strong><span>Courses</span></div>\n        <div class="hero-stat"><strong>3</strong><span>Languages</span></div>\n        <div class="hero-stat"><strong>30min</strong><span>From Airport</span></div>',
     f'<div class="hero-stat"><strong>50</strong><span>福岡県のコース</span></div>\n        <div class="hero-stat"><strong>{NEAR}</strong><span>佐賀・大分・熊本</span></div>\n        <div class="hero-stat"><strong>毎月</strong><span>料金を確認</span></div>'),
    ('<a href="#pickup-ja" class="hero-cta">コースを探す　→</a>', '<div class="ss-mount"></div>'),
    ('<div class="coverage-headline">福岡県全域<strong>50コース</strong>を完全網羅<br>3言語対応・<strong>独立系ガイド</strong></div>\n        <div class="coverage-tagline">第三者目線で運営／特定企業の影響を受けない／最新公式情報基準</div>',
     f'<div class="coverage-headline">福岡県の<strong>50コース</strong>と、<br>佐賀・大分・熊本の<strong>{NEAR}コース</strong></div>\n        <div class="coverage-tagline">料金は予約サイトのカレンダー、コース情報は公式サイトと予約サイトで確認しています（アフィリエイト広告を含みます）</div>'),
    ('<div class="cov-stat"><strong>50</strong><span>Courses</span></div>\n        <div class="cov-stat"><strong>5</strong><span>Areas</span></div>\n        <div class="cov-stat"><strong>3</strong><span>Languages</span></div>\n        <div class="cov-stat"><strong>100%</strong><span>Independent</span></div>',
     f'<div class="cov-stat"><strong>50</strong><span>福岡県</span></div>\n        <div class="cov-stat"><strong>5</strong><span>エリア</span></div>\n        <div class="cov-stat"><strong>{NEAR}</strong><span>近県</span></div>\n        <div class="cov-stat"><strong>毎月</strong><span>料金確認</span></div>'),
    ("🏁 福岡県全域を<strong>全5エリア・50コースに完全網羅</strong>。あなたの滞在先から近いコースが、すぐ見つかります。",
     "🏁 福岡県の<strong>5エリア・50コース</strong>を、エリアごとにまとめています。滞在先から近いコースを探せます。"),
    ("福岡・九州のゴルフ場を、迷わず選ぶ。<br>50コース完全網羅 ・ 3言語対応 ・ 独立系ガイド",
     f"福岡・九州のゴルフ場を、迷わず選ぶ。<br>福岡県の50コース ・ 佐賀・大分・熊本の{NEAR}コース"),
], "area-chikuho.html": [
    ('  <!-- SERIES COMPLETION BADGE -->\n  <section class="section">\n    <div class="series-complete">\n      <div class="badge-eyebrow">— Plan A Series Complete —</div>\n      <div class="badge-title">🏁 全5エリア・29コース完全網羅 — Plan A 完結編</div>\n    </div>\n  </section>\n\n', ""),
]}

for root in ROOTS:
    for f, reps in JOBS.items():
        p = f"{root}/{f}"
        b = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in b else "\n"
        b = b.replace("\r\n", "\n")
        st = {"replaced": 0, "already": 0, "no_match": 0}
        for old, new in reps:
            if old in b:
                assert b.count(old) == 1, old[:40]
                b = b.replace(old, new); st["replaced"] += 1
            elif new and new in b:
                st["already"] += 1
            elif not new:
                st["already"] += 1
            else:
                st["no_match"] += 1; print("  no_match", f, old[:50])
        print(root[-6:], f, st)
        if APPLY:
            open(p, "wb").write(b.replace("\n", nl).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
