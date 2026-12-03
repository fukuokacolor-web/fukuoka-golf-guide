#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hub-business の「公式のみコースの代わり枠」(hub_business_exit_2026_11.py・MARKER hub-business-exit-v1) を、
公式のみコースのカードがある他のページへ広げる (2026-12-03 準備・**12/13 の判定で基準を満たしたときだけ --apply**)。
  判定 (NEXT_SESSION「hub-business の出口」・事前確定): GA4 で hub-business の click_affiliate を 11/29〜12/12 と 10/26〜11/22 の2週換算で比較。
    2週で 8クリック以上 or クリック率 3% 以上 → このスクリプトで横展開 / それ未満 → 位置 (カード末尾→一覧の上) を再検討 (このスクリプトは使わない)
  対象ページ (2026-12-03 に公式のみコースのカードを数えた): airport-access-top5 (福岡CC・クイーンズヒル)・area-fukuokacity (福岡CC・古賀)・
    area-itoshima (芥屋・クイーンズヒル・雷山)・area-kitakyushu (小倉・門司・若松・玄海・クラシック)・hub-munakata (玄海)・hub-traveler (芥屋・クイーンズヒル)
  公式のみコース自体には予約ボタンを付けない (CLAUDE.md §9.4)。案内先は楽天GORA で予約できる近くのコース。
  **--apply の前に** 案内先の空きを確かめる: `python scripts/gora_floor.py 400026 400010 400025 400035 400020 400038 400040 400052 400051 400013 400037 400006 --days 14`
    (日数=0 のコースがあれば ALT から外す)
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/expand_official_alt_2026_12.py [--apply] [--only file.html]
"""
import re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
MARKER = "official-alt-v1"
OLD_MARKER = "hub-business-exit-v1"  # hub-business に入っている同じ枠
PAGES = ["airport-access-top5.html", "area-fukuokacity.html", "area-itoshima.html", "area-kitakyushu.html", "hub-munakata.html", "hub-traveler.html"]

C = {  # 表示名, 楽天 c_id (hub_business_exit_2026_11.py と同じ)
    "seitanomori": ("瀬板の森北九州", "400026"), "kitakyushu": ("北九州CC", "400010"), "suonada": ("周防灘CC", "400025"),
    "chisan-onga": ("チサン遠賀", "400035"), "saitozaki": ("西戸崎シーサイド", "400020"), "hisayama": ("久山CC", "400038"),
    "fukuokakokusai": ("福岡国際CC", "400040"), "newui": ("NEWユーアイ", "400052"), "wakamiya": ("WAKAMIYA", "400051"),
    "moonlake": ("ムーンレイク鞍手", "400013"), "nijo": ("二丈CC", "400037"), "ito": ("伊都GC", "400006"),
}
ALT = {"kokura": ["seitanomori", "kitakyushu"], "moji": ["kitakyushu", "suonada"], "wakamatsu": ["kitakyushu", "chisan-onga"],
       "fukuokacc": ["saitozaki", "hisayama"], "genkai": ["fukuokakokusai", "newui"], "classic": ["wakamiya", "moonlake"],
       "koga": ["newui", "hisayama"], "queenshill": ["nijo", "ito"],
       "keya": ["nijo", "ito"], "raizan": ["nijo", "ito"]}  # 芥屋・雷山 (糸島) は 12/3 追加・同じ糸島の二丈・伊都


def rakuten_url(cid):
    u = f"https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


def block(slug):
    links = "".join(
        f'<a href="{rakuten_url(C[a][1])}" target="_blank" rel="nofollow sponsored noopener" style="flex:1;min-width:140px;text-align:center;padding:8px 10px;border-radius:999px;background:#bf0000;color:#fff;font-weight:700;font-size:12.5px;text-decoration:none;">{C[a][0]}を楽天GORAで</a>'
        for a in ALT[slug])
    more = "・".join(f'<a href="course-{a}.html" style="color:#1a5fa0;">{C[a][0]}</a>' for a in ALT[slug])
    return (f'<!-- {MARKER} --><div style="margin-top:12px;padding:10px 12px;background:#f4f1ea;border-radius:10px;font-size:12.5px;line-height:1.7;color:#4b4b4b;">'
            f'このコースはネット予約サイトで予約できません。ネットで予約したい日は、近くの予約できるコース（{more}）も候補に。'
            f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">{links}</div></div>')


for root in ROOTS:
    for f in PAGES:
        if ONLY and f != ONLY:
            continue
        p = f"{root}/{f}"
        t0 = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in t0 else "\n"
        i = t0.find('<div id="c-ja"')
        j = t0.find('<div id="c-en"')
        if i < 0:
            i, j = 0, len(t0)
        elif j < 0:
            j = len(t0)
        ja = t0[i:j]
        st = {"insert": [], "already": []}

        def rep(m):
            card = m.group(0)
            h = re.search(r'href="course-([a-z-]+)\.html"', card)
            if not h or h.group(1) not in ALT:
                return card
            if MARKER in card or OLD_MARKER in card:
                st["already"].append(h.group(1)); return card
            st["insert"].append(h.group(1))
            k = card.rfind("</article>")
            return card[:k] + block(h.group(1)) + nl + "      " + card[k:]

        ja2 = re.sub(r'<article class="[^"]*card[^"]*".*?</article>', rep, ja, flags=re.S)
        new = t0[:i] + ja2 + t0[j:]
        assert new.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
        print(root[-6:], f, st)
        if APPLY and new != t0:
            open(p, "wb").write(new.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
