#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
名門・接待ハブ (hub-business.html) の「出口」を直す (2026-11-29・専門家会議 Tier1)。
  背景: 流入1位 (PVの17%) なのに 350ビューで予約クリック5。掲載10コースのうち8コースは会員制・公式のみで、カードに「コース詳細」「公式」しかない。
  対応: 公式のみ8コースのカードの末尾に「ネットで予約したい日は、近くのこのコースも」の1行を入れる (楽天GORA)。
        そのコース自体には予約ボタンを付けない (CLAUDE.md §9.4)。案内先は 2026-11-29 に gora_floor.py で直近14日の空きを確認したコース。
  ついでに: 福岡CC・若松・玄海の「今すぐ予約できる近くのコース」枠で、説明文のコース名とボタンが食い違っていたのを直す
        (福岡CC: 古賀 (ネット予約不可) → 削除 / 若松: 小倉CC・九州GC八幡 → チサン遠賀 / 玄海: 久山 → 削除)。
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/hub_business_exit_2026_11.py [--apply]
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "hub-business-exit-v1"

C = {  # 表示名, 楽天 c_id, コースページ
    "seitanomori": ("瀬板の森北九州", "400026"), "kitakyushu": ("北九州CC", "400010"), "suonada": ("周防灘CC", "400025"),
    "chisan-onga": ("チサン遠賀", "400035"), "saitozaki": ("西戸崎シーサイド", "400020"), "hisayama": ("久山CC", "400038"),
    "fukuokakokusai": ("福岡国際CC", "400040"), "newui": ("NEWユーアイ", "400052"), "wakamiya": ("WAKAMIYA", "400051"),
    "moonlake": ("ムーンレイク鞍手", "400013"), "nijo": ("二丈CC", "400037"), "ito": ("伊都GC", "400006"),
}
ALT = {"kokura": ["seitanomori", "kitakyushu"], "moji": ["kitakyushu", "suonada"], "wakamatsu": ["kitakyushu", "chisan-onga"],
       "fukuokacc": ["saitozaki", "hisayama"], "genkai": ["fukuokakokusai", "newui"], "classic": ["wakamiya", "moonlake"],
       "koga": ["newui", "hisayama"], "queenshill": ["nijo", "ito"]}


def rakuten_url(cid):
    u = f"https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


def block(slug):
    links = "".join(
        f'<a href="{rakuten_url(C[a][1])}" target="_blank" rel="nofollow sponsored noopener" class="course-btn btn-rakuten-s" style="flex:1;justify-content:center;min-width:140px;">{C[a][0]}を楽天GORAで</a>'
        for a in ALT[slug])
    more = "・".join(f'<a href="course-{a}.html" style="color:#1a5fa0;">{C[a][0]}</a>' for a in ALT[slug])
    return (f'<!-- {MARKER} --><div style="margin-top:12px;padding:10px 12px;background:#f4f1ea;border-radius:10px;font-size:12.5px;line-height:1.7;color:#4b4b4b;">'
            f'このコースはネット予約サイトで予約できません。ネットで予約したい日は、近くの予約できるコース（{more}）も候補に。'
            f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">{links}</div></div>')


FIX = {  # 個別ページの「近くの予約できるコース」枠の説明文 (ボタンと合わせる)
    "course-fukuokacc.html": [("各コース（西戸崎・久山・古賀）", "各コース（西戸崎・久山）")],
    "course-wakamatsu.html": [("各コース（北九州CC・小倉CC・九州GC八幡）", "各コース（北九州CC・チサン遠賀）")],
    "course-genkai.html": [],
}

for root in ROOTS:
    p = f"{root}/hub-business.html"
    b = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in b else "\n"
    st = {"insert": 0, "already": 0, "no_match": 0}
    i = b.find('<div id="c-ja"'); j = b.find('<div id="c-en"')
    ja = b[i:j]
    def rep(m):
        card = m.group(0)
        href = re.search(r'href="course-([a-z-]+)\.html"', card).group(1)
        if href not in ALT:
            return card
        if MARKER in card:
            st["already"] += 1; return card
        st["insert"] += 1
        k = card.rfind("</article>")
        return card[:k] + block(href) + nl + "      " + card[k:]
    ja2 = re.sub(r'<article class="course-card.*?</article>', rep, ja, flags=re.S)
    b = b[:i] + ja2 + b[j:]
    print(root[-6:], "hub-business", st)
    if APPLY:
        open(p, "wb").write(b.encode("utf-8"))
    for f, reps in FIX.items():
        p = f"{root}/{f}"
        t = open(p, "rb").read().decode("utf-8")
        i = t.find('<div id="c-ja"'); j = t.find('<div id="c-en"')
        ja = t[i:j]
        if f == "course-genkai.html":
            m = re.search(r"各コース（[^）]*）", ja[ja.find("今すぐ予約できる") - 200:] if "今すぐ予約できる" in ja else ja)
            reps = [(m.group(0), "各コース（福岡国際CC・NEWユーアイGC）")] if m and "久山" in m.group(0) else []
            print("  genkai text:", m.group(0) if m else None)
        n = 0
        for o, nw in reps:
            if o in ja:
                ja = ja.replace(o, nw, 1); n += 1
        print(root[-6:], f, "fixed" if n else "no_change")
        if APPLY and n:
            open(p, "wb").write((t[:i] + ja + t[j:]).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
