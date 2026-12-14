#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
golf-wear.html に「運営者が選んだ、冬のおすすめ6点」(楽天市場の画像付き商品リンク) を入れる (2026-12-14・オーナー「写真1個もない・おすすめの商品ピックアップして」)。
  リンクコードは A8.net の楽天商品リンク作成で生成したものをそのまま使う (golfwear_picks_2026_12.json・楽天の規約: 生成HTMLを改変しない・画像を保存して使わない)。
  運営者が着ているのはブランド (オークリー・アディダス) までで、この商品そのものではない → ページにそう書く (偽の体験談にしない・CLAUDE.md §8)。
  位置: 「運営者のパンツ選びと、真冬の服装」の2枚のカードの後・「福岡の月別の気温と服装の目安」の前。
冪等 (MARKER)・--dry-run・両ディレクトリ・改行コードはファイルに合わせる・GA4 タグ数不変を assert。
"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
MARKER = "golfwear-picks-v1"
data = json.load(open(f"{ROOTS[0]}/golfwear_picks_2026_12.json", encoding="utf-8"))
ANCHOR = '  <div class="h2">福岡の月別の気温と服装の目安</div>'


def block(nl):
    cards = []
    for it in data["items"]:
        assert "a8mat=4B1D5J" in it["code"] and "128x128" in it["code"]
        cards.append(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px;">'
                     f'<div style="font-size:12px;font-weight:700;color:#1a5c38;text-align:center;max-width:170px;">{it["label"]}</div>{it["code"]}</div>')
    return nl.join([
        f"<!-- {MARKER} -->",
        '  <div class="h2">運営者が選んだ、冬のおすすめ6点</div>',
        '  <p class="lead">パンツはオークリーとアディダス、真冬は暖かさ優先、上はフーディー。運営者の好みに近いものを楽天市場から選びました。</p>',
        '  <p style="font-size:12px;color:#777;margin:-4px 0 12px;">※ 運営者がふだん着ているのはブランド（オークリー・アディダス）までで、下の商品そのものではありません。サイズ・色・価格・在庫は楽天市場の商品ページで確認してください。【PR】楽天市場のアフィリエイトリンクです。</p>',
        '  <div style="display:flex;flex-wrap:wrap;gap:14px 6px;justify-content:center;margin:0 -8px 22px;">' + "".join(cards) + "</div>",
        f"<!-- /{MARKER} -->",
    ]) + nl


for root in ROOTS:
    p = f"{root}/golf-wear.html"
    raw = open(p, "rb").read(); t = raw.decode("utf-8"); t0 = t
    if MARKER in t:
        print(root, "already"); continue
    nl = "\r\n" if "\r\n" in t else "\n"
    assert t.count(ANCHOR) == 1, t.count(ANCHOR)
    t = t.replace(ANCHOR, block(nl) + ANCHOR)
    assert t[:t.index("</head>")] == t0[:t0.index("</head>")]
    assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
    out = t.encode("utf-8"); assert out.count(b"\r\r\n") == raw.count(b"\r\r\n")
    print(root, "[dry-run] would insert" if DRY else "inserted", len(data["items"]), "items")
    if not DRY:
        open(p, "wb").write(out)
