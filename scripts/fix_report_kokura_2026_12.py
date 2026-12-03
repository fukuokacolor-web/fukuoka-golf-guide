#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
report-kokura.html の料金と予約方法を course-kokura.html (公式で確認済み) にそろえる (2026-12-03)。
  - ¥13,769 (根拠不明) → 公式の料金表 平日¥18,800 (3〜4バッグ・キャディ/カート込み・2026-11-29 確認 kokura-cc.com/price/)
  - 「予約はじゃらんゴルフ・楽天GORAから」(誤り・CLAUDE.md §9.4) → 会員の紹介を受けてから電話予約 (kokura-cc.com/reserve/)
  体験記の本文は触らない。冪等・改行コードはそのまま・両ディレクトリ。Usage: python scripts/fix_report_kokura_2026_12.py [--apply]
"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
F = "report-kokura.html"
PRICE = '<a href="https://kokura-cc.com/price/" target="_blank" rel="noopener">公式の料金表</a>'
RULES = [
    ('<div class="stats-band-num">¥13,769<span class="unit">+</span></div>\n      <div class="stats-band-label">平日目安</div>',
     '<div class="stats-band-num">¥18,800</div>\n      <div class="stats-band-label">平日（公式・キャディ込）</div>'),
    ("平日 13,769 円〜という価格も、この内容であれば納得感があります。",
     f"{PRICE}では平日¥18,800（3〜4バッグ・キャディ／カート込み・2026年11月29日確認）。この内容であれば納得感があります。"),
    ("最新の料金・予約状況は公式サイト・じゃらんゴルフ・楽天 GORA でご確認ください。", "最新の料金・予約方法は公式サイトでご確認ください。"),
    ('<h2 class="sec-title">予約はじゃらんゴルフ・楽天 GORA から。</h2>', '<h2 class="sec-title">予約は会員の紹介を受けてから電話で。</h2>'),
    ("<p>ビジター予約は <strong>じゃらんゴルフ</strong> から空き状況を確認するのが確実です。キャンセル料・最低人数などの条件は予約画面でご確認ください。</p>",
     '<p>公式サイトの<a href="https://kokura-cc.com/reserve/" target="_blank" rel="noopener">ご予約案内</a>によると、ビジターは<strong>会員の紹介を受けたうえで、倶楽部へ電話で予約</strong>します。'
     'じゃらんゴルフ・楽天GORAではオンライン予約を受け付けていません。ネットで予約できる近くのコースは<a href="course-kokura.html">コース詳細ページ</a>で紹介しています。</p>'),
    ("最新の料金・予約状況・コース状態は公式サイトおよびじゃらんゴルフ・楽天 GORA の予約画面でご確認ください。", "最新の料金・予約方法・コース状態は公式サイトでご確認ください。"),
]
for root in ROOTS:
    p = os.path.join(root, F)
    src = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in src else "\n"
    s = src.replace("\r\n", "\n")
    st = []
    for a, b in RULES:
        st.append(s.count(a) if a in s else ("already" if b in s else "NO_MATCH"))
        s = s.replace(a, b)
    out = s.replace("\n", nl)
    assert out.count("G-PENH0Z4VT7") == src.count("G-PENH0Z4VT7") and "\r\r" not in out
    left = [k for k in ("13,769", "じゃらん", "GORA") if k in out]
    print(root[-6:], st, "残り", left, "変更あり" if out != src else "変更なし")
    if APPLY and out != src:
        open(p, "w", encoding="utf-8", newline="").write(out)
print("APPLIED" if APPLY else "DRY-RUN")
