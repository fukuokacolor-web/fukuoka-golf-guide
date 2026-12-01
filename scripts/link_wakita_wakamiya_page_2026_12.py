#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
onsen-wakita-wakamiya.html へのリンクを入れ、sitemap.xml に追加する (2026-12-01)。
  book-fukuoka-onsen.html: 「ゴルフ場から近い温泉地」の脇田温泉カードの、WAKAMIYA の行の直後に1行
  course-wakamiya.html: 日本語ブロックの SNS 評判欄の直後 (<!-- /course-voices-v1 -->) に1行
  sitemap.xml: 新ページを priority 0.7 で追加・リンクを入れた2ページの lastmod を 2026-12-01 に
冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
Usage: python scripts/link_wakita_wakamiya_page_2026_12.py [--apply]
"""
import os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- wakita-link-v1 -->"
PAGE = "onsen-wakita-wakamiya.html"
TODAY = "2026-12-01"

ONSEN_ANCHOR = 'トライアルゴルフ＆リゾート WAKAMIYA</a> から車で約6分（3.2km）</li>'
ONSEN_LINE = (f'          <li style="padding:6px 0;border-top:1px dashed #e6ddc8;">{MARKER}📖 <a href="{PAGE}" style="color:#BF0000;font-weight:700;">'
              '脇田温泉の宿5軒とコースからの距離を詳しく見る →</a></li>')
WK_ANCHOR = "<!-- /course-voices-v1 -->"
WK_BOX = (f'  {MARKER}<div style="max-width:1100px;margin:0 auto;padding:0 20px 8px;">'
          f'<a href="{PAGE}" style="display:block;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px;font-size:14px;line-height:1.7;color:var(--forest-dark);">'
          '♨️ <strong>プレーのあとは脇田温泉へ</strong> — コースから車で2〜6分の温泉宿5軒（楽天トラベルの料金・お風呂）をまとめました →</a></div>')

for root in ROOTS:
    # book-fukuoka-onsen.html
    p = os.path.join(root, "book-fukuoka-onsen.html")
    b = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in b else "\n"
    if MARKER in b:
        print(root[-6:], "onsen already")
    else:
        k = b.find(ONSEN_ANCHOR, b.find('id="onsen-near"'))
        if k < 0:
            print(root[-6:], "onsen no_match")
        else:
            k += len(ONSEN_ANCHOR)
            b = b[:k] + nl + ONSEN_LINE + b[k:]
            print(root[-6:], "onsen insert")
            if APPLY:
                open(p, "wb").write(b.encode("utf-8"))
    # course-wakamiya.html (日本語ブロックだけ)
    p = os.path.join(root, "course-wakamiya.html")
    b = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in b else "\n"
    if MARKER in b:
        print(root[-6:], "wakamiya already")
    else:
        i = b.find('<div id="c-ja"'); j = b.find('<div id="c-en"')
        k = b.find(WK_ANCHOR, i)
        if i < 0 or k < 0 or (j > 0 and k > j):
            print(root[-6:], "wakamiya no_match")
        else:
            k += len(WK_ANCHOR)
            b = b[:k] + nl + WK_BOX + b[k:]
            print(root[-6:], "wakamiya insert")
            if APPLY:
                open(p, "wb").write(b.encode("utf-8"))
    # sitemap
    p = os.path.join(root, "sitemap.xml")
    s = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in s else "\n"
    st = []
    if PAGE not in s:
        entry = nl.join(["  <url>", f"    <loc>https://fukuoka-golf-guide.com/{PAGE}</loc>",
                         f"    <lastmod>{TODAY}</lastmod>", "    <changefreq>monthly</changefreq>", "    <priority>0.7</priority>", "  </url>"]) + nl
        k = s.rfind("</urlset>")
        s = s[:k] + entry + s[k:]
        st.append("add")
    for f in ["book-fukuoka-onsen.html", "course-wakamiya.html"]:
        s2 = re.sub(r"(<loc>https://fukuoka-golf-guide\.com/" + re.escape(f) + r"</loc>\s*<lastmod>)[0-9-]+(</lastmod>)", r"\g<1>" + TODAY + r"\g<2>", s)
        if s2 != s:
            st.append("lastmod:" + f); s = s2
    print(root[-6:], "sitemap", st or "already", "urls", s.count("<loc>"))
    if APPLY and st:
        open(p, "wb").write(s.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
