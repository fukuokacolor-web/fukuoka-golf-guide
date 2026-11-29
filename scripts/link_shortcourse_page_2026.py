#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
shortcourse-fukuoka.html へのリンクを入れ、sitemap.xml に追加する (2026-11-29)。
  hub-beginner.html: 日本語ブロックのコース一覧 (<!-- COURSE LIST -->) の直前に1行
  course-aburayama.html: 日本語ブロックの SNS 評判欄の直後 (<!-- /course-voices-v1 -->) に1行
  sitemap.xml: shortcourse を priority 0.7 で追加・今日直したページの lastmod を 2026-11-29 に
冪等 (MARKER)・改行コードはファイルに合わせる・両ディレクトリ。
Usage: python scripts/link_shortcourse_page_2026.py [--apply]
"""
import os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "<!-- shortcourse-link-v1 -->"
BOX = ('{m}<div style="max-width:1100px;margin:0 auto;padding:{pad};">'
       '<a href="shortcourse-fukuoka.html" style="display:block;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px;font-size:14px;line-height:1.7;color:var(--forest-dark);">'
       '⛳ <strong>福岡のショートコースと9ホールのゴルフ場</strong> — {text} →</a></div>')
TARGETS = {
    "hub-beginner.html": ("  <!-- COURSE LIST -->", "before", "24px 20px 0",
                          "大岳ショートコース（予約なし・1人でも可）や秋月CC・不知火ゴルフ場など、短いコースだけをまとめました。"),
    "course-aburayama.html": ("<!-- /course-voices-v1 -->", "after", "0 20px 8px",
                              "福岡市東区の大岳ショートコースなど、ほかの短いコースもくらべられます。"),
}
TODAY = "2026-11-29"
TOUCHED = ["course-fukuokakokusai.html", "course-kokura.html", "hub-beginner.html", "course-aburayama.html"]

for root in ROOTS:
    for f, (anchor, where, pad, text) in TARGETS.items():
        p = os.path.join(root, f)
        b = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in b else "\n"
        if MARKER in b:
            print(root[-6:], f, "already"); continue
        i = b.find('<div id="c-ja"'); j = b.find('<div id="c-en"')
        k = b.find(anchor, i)
        if k < 0 or (j > 0 and k > j):
            print(root[-6:], f, "no_match"); continue
        block = BOX.format(m=MARKER, pad=pad, text=text)
        if where == "before":
            b = b[:k] + "  " + block + nl + nl + b[k:]
        else:
            k += len(anchor)
            b = b[:k] + nl + "  " + block + b[k:]
        print(root[-6:], f, "insert")
        if APPLY:
            open(p, "wb").write(b.encode("utf-8"))
    # sitemap
    p = os.path.join(root, "sitemap.xml")
    s = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in s else "\n"
    st = []
    if "shortcourse-fukuoka.html" not in s:
        entry = nl.join(["  <url>", "    <loc>https://fukuoka-golf-guide.com/shortcourse-fukuoka.html</loc>",
                         f"    <lastmod>{TODAY}</lastmod>", "    <changefreq>weekly</changefreq>", "    <priority>0.7</priority>", "  </url>"]) + nl
        k = s.rfind("</urlset>")
        s = s[:k] + entry + s[k:]
        st.append("add")
    for f in TOUCHED:
        s2 = re.sub(r"(<loc>https://fukuoka-golf-guide\.com/" + re.escape(f) + r"</loc>\s*<lastmod>)[0-9-]+(</lastmod>)", r"\g<1>" + TODAY + r"\g<2>", s)
        if s2 != s:
            st.append("lastmod:" + f); s = s2
    print(root[-6:], "sitemap", st or "already", "urls", s.count("<loc>"))
    if APPLY and st:
        open(p, "wb").write(s.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
