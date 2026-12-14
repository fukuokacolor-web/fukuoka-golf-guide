#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
golf-wear.html の作り直し 第1弾 (2026-12-14・12/13 専門家会議 Tier 1・GOLF_WEAR_REWRITE_PLAN.md)。
  1. NG①「ほぼすべてのゴルフ場で襟付きシャツが必須」→ 根拠のない断定をやめ「多くのゴルフ場で求められる・公式で確認」
  2. 3点セットの後に「運営者のパンツと真冬の服装」(オーナー回答 12/14: オークリー・アディダスが多い / 伸縮性がよくてメッチャ動きやすい /
     真冬はかなりあったかくしたいのでワークマンのダウンパンツ / 上はフーディーが多い) ＋ オークリーのパンツの楽天市場ボタン
  3. 同じ所に「福岡の月別の服装」表 (気象庁 福岡 平年値 1991〜2020 の月平均・日最高・日最低。12/14 に気象庁のページで確認)
  4. 裏ワザの「感動パンツ 約3,000円」→ 価格を外す (未確認)
  5. 関連リンクに hub-business (名門のドレスコード)・owner-gear (運営者の愛用ギア)
  title・meta は据え置き (GSC の検索語を見てから)。ワークマンは楽天市場の公式売り場を確認していないのでボタンなし。写真の追加なし (オーナーの写真は載せない)。
冪等 (MARKER)・--dry-run・両ディレクトリ・改行コードはファイルに合わせる・GA4 タグ数不変を assert。
Usage: python scripts/rewrite_golfwear_2026_12.py [--dry-run]
"""
import re, sys
from urllib.parse import quote

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
MARKER = "golfwear-rewrite-v1"
JMA = "https://www.data.jma.go.jp/stats/etrn/view/nml_sfc_ym.php?prec_no=82&block_no=47807&year=&month=&day=&view="

# 気象庁 福岡 (福岡管区気象台) 平年値 1991〜2020: 月, 平均, 日最高, 日最低, 服装の目安
MONTHS = [
    ("1月", "6.9", "10.2", "3.9", "いちばん寒い時期。防寒インナー＋防風アウター、下は暖かいパンツ。ネックウォーマー・手袋も"),
    ("2月", "7.8", "11.6", "4.4", "1月と同じく真冬の装備で"),
    ("3月", "10.8", "15.0", "7.2", "朝は冬、昼は春。脱ぎ着しやすい重ね着で"),
    ("4月", "15.4", "19.9", "11.5", "長袖ポロ＋薄手のベストやウインドブレーカー"),
    ("5月", "19.9", "24.4", "16.1", "半袖ポロで回れる日が増える。朝用に1枚羽織るもの"),
    ("6月", "23.3", "27.2", "20.3", "梅雨（月の雨量の平年値 約250mm）。レインウェアを必ず"),
    ("7月", "27.4", "31.2", "24.6", "暑さ対策。吸汗速乾の半袖・帽子・日焼け止め"),
    ("8月", "28.4", "32.5", "25.4", "1年でいちばん暑い。7月と同じく暑さ対策を"),
    ("9月", "24.7", "28.6", "21.6", "まだ夏の服装。朝夕は少し涼しくなる"),
    ("10月", "19.6", "23.7", "16.0", "長袖ポロが基本。朝は1枚羽織るもの"),
    ("11月", "14.2", "18.2", "10.6", "ベストやセーターを足す。朝はかなり冷える"),
    ("12月", "9.1", "12.6", "5.8", "真冬の装備に切り替え。防寒インナー・アウター・暖かいパンツ"),
]


def oakley_button(t):
    btns = re.findall(r'<!-- rakuten-wear-v1 --><a [^>]*>[^<]*</a>', t)
    src = [b for b in btns if "アディダス パンツを楽天市場で見る" in b]
    assert len(src) == 1, len(src)
    b = src[0]
    old_kw, new_kw = quote(quote(quote("アディダス"))), quote(quote(quote("オークリー")))
    assert b.count(old_kw) == 2, b.count(old_kw)  # pc= と m= の2か所
    b = b.replace(old_kw, new_kw).replace("アディダス パンツを楽天市場で見る", "オークリー パンツを楽天市場で見る")
    return b.replace("<!-- rakuten-wear-v1 -->", f"<!-- {MARKER} -->")


def section(t, nl):
    rows = "".join(
        f'<tr><td style="padding:6px 8px;border-bottom:1px solid #eee;white-space:nowrap;font-weight:700;">{m}</td>'
        f'<td style="padding:6px 8px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;">{a}℃</td>'
        f'<td style="padding:6px 8px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;">{hi}℃ / {lo}℃</td>'
        f'<td style="padding:6px 8px;border-bottom:1px solid #eee;font-size:12.5px;line-height:1.6;">{w}</td></tr>'
        for m, a, hi, lo, w in MONTHS)
    parts = [
        f"<!-- {MARKER} -->",
        '  <div class="h2">運営者のパンツ選びと、真冬の服装</div>',
        '  <p class="lead">ここからは、ゴルフ歴15年・スコア100前後の運営者が実際に着ているものの話です。</p>',
        '  <div class="tip-card">',
        '    <div class="tip-title">👖 パンツはオークリーとアディダスが多い</div>',
        '    <div class="tip-desc">どちらも<strong>伸縮性がよくて、メッチャ動きやすい</strong>。最初の1本で迷ったら、ブランドより「よく伸びるか」で選ぶのがおすすめです。<br>',
        "    " + oakley_button(t),
        '    <p class="aff-note">※ 楽天市場の検索結果が開きます（アディダスのパンツは下のブランド紹介に）</p>',
        "    </div>",
        "  </div>",
        '  <div class="tip-card">',
        '    <div class="tip-title">🧥 真冬は「かなりあったかく」</div>',
        '    <div class="tip-desc">真冬はとにかく暖かくしたいので、下は<strong>ワークマンのダウンパンツ</strong>。上はフーディー（パーカー）を着ることが多いです。<br><br>'
        '      ただし、服装の決まりはコースごとに違います。名門・会員制のコースは、来場時のジャケット着用などの決まりがあるところも。フーディーで行く前に、公式サイトの服装の案内を確認してください。名門コースの決まりは<a href="hub-business.html" style="color:#1a5fa0;">福岡の名門ゴルフ場のページ</a>にまとめています。</div>',
        "  </div>",
        '  <div class="h2">福岡の月別の気温と服装の目安</div>',
        '  <p class="lead">福岡市（福岡管区気象台）の平年値です。コースは郊外や山あいにあることが多いので、これより少し寒いつもりで準備すると安心です。</p>',
        '  <div style="overflow-x:auto;margin:10px 0 6px;"><table style="width:100%;border-collapse:collapse;font-size:13.5px;background:#fff;">'
        '<thead><tr style="background:#f4f1ea;"><th style="padding:6px 8px;text-align:left;">月</th><th style="padding:6px 8px;text-align:right;">平均</th>'
        '<th style="padding:6px 8px;text-align:right;white-space:nowrap;">最高 / 最低</th><th style="padding:6px 8px;text-align:left;">服装の目安</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></div>",
        f'  <p style="font-size:11.5px;color:#777;margin:0 0 18px;">出典: <a href="{JMA}" target="_blank" rel="noopener" style="color:#777;">気象庁「平年値（年・月ごとの値）福岡」</a>（1991〜2020年の平均。最高・最低は日最高気温・日最低気温の平年値）</p>',
        f"<!-- /{MARKER} -->",
    ]
    return nl.join(parts) + nl


REPL = [
    ("ほぼすべてのゴルフ場で<strong>襟付きシャツが必須</strong>です。",
     "多くのゴルフ場で<strong>襟付きシャツが求められます</strong>。決まりはコースごとに違うので、迷ったら公式サイトの服装の案内を確認してください。"),
    ("ユニクロ「感動パンツ」で代用OK（ストレッチ性あり・約3,000円）", "ユニクロ「感動パンツ」などストレッチのあるパンツで代用OK"),
]
RELATED_ANCHOR = '<a href="beginner-cards.html">'


for root in ROOTS:
    p = f"{root}/golf-wear.html"
    raw = open(p, "rb").read()
    t = raw.decode("utf-8")
    if MARKER in t:
        print(root, "already")
        continue
    nl = "\r\n" if "\r\n" in t else "\n"
    head0 = t[:t.index("</head>")]
    for old, new in REPL:
        assert t.count(old) == 1, (old, t.count(old))
        t = t.replace(old, new)
    anchor = "  <!-- ブランド比較 -->"
    assert t.count(anchor) == 1
    t = t.replace(anchor, section(t, nl) + nl + anchor)
    # 関連リンク: 「あわせて読みたい」の先頭に2本
    m = re.search(r'(\s*)<a href="golfwear-brands\.html"', t)
    assert m, "related anchor"
    ind = m.group(1)
    extra = (f'{ind}<a href="hub-business.html" class="related-link"><!-- {MARKER} -->🧥 福岡の名門ゴルフ場（ドレスコード・ジャケット着用）</a>'
             f'{ind}<a href="owner-gear.html" class="related-link"><!-- {MARKER} -->🎒 運営者の愛用ギア（Malbon ほか）</a>')
    t = t[:m.start()] + extra + t[m.start():]
    assert t[:t.index("</head>")] == head0, "head changed"
    assert t.count("G-PENH0Z4VT7") == raw.decode("utf-8").count("G-PENH0Z4VT7")
    out = t.encode("utf-8")
    assert out.count(b"\r\r\n") == raw.count(b"\r\r\n")
    print(root, "[dry-run] would update" if DRY else "updated", "| 置換", len(REPL), "+ 新節2 + 関連2 + 楽天ボタン1")
    if not DRY:
        open(p, "wb").write(out)
