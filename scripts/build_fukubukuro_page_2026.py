#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ゴルフの福袋まとめ golf-fukubukuro.html を作る (日本語のみ・2026-12-20・オーナー依頼)。
  情報源: 楽天市場の各商品ページ (価格・内容・サイズ在庫・発送・販売期間)、つるやゴルフ公式 (初売り sale/270102/・店舗情報 shop/)。すべて 2026-12-20 確認。
  商品リンク: A8 の楽天商品リンク作成画面で取得 (画像は取得した URL のまま・加工しない)。
  載せないもの: アルペン楽天市場店の福袋 (販売期間が 12/20 23:59 まで)、残りが数点のもの、中身が確認できずゴルフ用でないもの。
  在庫が切れたら ITEMS から外して作り直す。
Usage: python scripts/build_fukubukuro_page_2026.py <DIR> [<DIR>...] [--apply]
"""
import json, os, sys, urllib.parse as U
sys.stdout.reconfigure(encoding="utf-8")
DIRS = [a for a in sys.argv[1:] if not a.startswith("--")]
APPLY = "--apply" in sys.argv
OUT = "golf-fukubukuro.html"
CHECKED = "2026年12月20日"

# kind: known=中身が書かれている / random=中身はおまかせ
ITEMS = [
    dict(sex="m", kind="known", name="ブリヂストンゴルフ 4点セット", shop="GDOゴルフショップ", path="gdoshop/0000850215", mob="12415486", h="g00ru2m4.2bo1199e.g00ru2m4.2bo12ad7",
         img="gdoshop/cabinet/0215/0000850215_1.jpg", price=11990, what="中綿ブルゾン、裏フリースパンツ、ハーフジップフリース、長袖モックネックシャツ（バッグ付き）",
         size="M・L・LL・3L（ブラック・ネイビー・ホワイト）。全サイズ在庫あり", ship="1〜2日以内に発送予定",
         note="重ね着がひと通りそろう内容です。GDOが実際に測った寸法も載っているので、サイズを選びやすい福袋です。"),
    dict(sex="m", kind="known", name="フィラゴルフ 5点セット", shop="スポーツ プレスト", path="s-puresuto/fla-786100", mob="10037546", h="g00t2ic4.2bo11103.g00t2ic4.2bo12f56",
         img="s-puresuto/cabinet/cross336/fla7861001.jpg", price=11000, what="中綿ブルゾン、中綿パンツ、裏起毛のハイネックシャツ、ネックウォーマー、ソックス",
         size="M・L・LL・3L（ブラック）。全サイズ在庫あり", ship="12月23日以降に発送予定（予約販売）",
         note="上下とも中綿入りで、首元と足元までそろう防寒寄りのセットです。"),
    dict(sex="m", kind="known", name="ミズノ ブレスサーモ体感セット（4点）", shop="ミズノ公式オンライン 楽天市場店", path="mizunoshop/52jhd550", mob="10222468", h="g00s5hs4.2bo113a4.g00s5hs4.2bo12294",
         img="mizunoshop/cabinet/52jhd550/sh_52jhd55009.jpg", price=14300, what="中綿ブルゾン、中綿パンツ、アンダーシャツ、ネックウォーマー（全品にブレスサーモを使用）",
         size="S・M・L・LL（4色）。全サイズ在庫あり、Sは残り少なめ", ship="1〜5営業日で発送予定",
         note="メーカー公式店の福袋です。寒い日の練習場や移動にも使いやすい、防寒寄りのセットです。"),
    dict(sex="m", kind="known", name="KISS ON THE GREEN コーデ3点セット", shop="キスオンザグリーン", path="kissonthegreen/kotghb27m", mob="10004162", h="g00qpcz4.2bo1133b.g00qpcz4.2bo122a4",
         img="kissonthegreen/cabinet/yamada/fukubukuro_mn/imgrc0221299260.jpg", price=16500, what="トップス、ボトム、ベルト（A・Bの2タイプから選ぶ。ショップの表示で総額24,150〜26,650円相当）",
         size="M・L・LL。全サイズ在庫あり", ship="1〜2日以内に発送（土日祝を除く）",
         note="上下とベルトの組み合わせが決まっているので、届いたらそのまま着られます。"),
    dict(sex="m", kind="random", name="BACK SPIN! MYSTERY BAG S", shop="BACK SPIN!", path="backspingolf72/mystery2027-s", mob="10000268", h="g00txez4.2bo11366.g00txez4.2bo12b5e",
         img="backspingolf72/cabinet/biiino/item/main-image/20261204143344_1.jpg", price=11000, what="ウェア・アクセサリー・小物などを約5〜6点（内容・色・デザインはおまかせ）",
         size="S・M・L・XL。全サイズ在庫あり", ship="年内の注文は12月28日までに発送",
         note="何が入っているかは届いてからのお楽しみ、という昔ながらの福袋です。"),
    dict(sex="m", kind="random", name="DOCUS 4点セット（メンズ）", shop="SHOP DOCUS", path="golf-funk/dc-fukubukuro-2027-men", mob="10053264", h="g00qc524.2bo11166.g00qc524.2bo12e6d",
         img="golf-funk/cabinet/12631914/14246332/luckybag27-1.jpg", price=29800, what="ジャケット、トップス、パンツ、セーターを1点ずつ（2024年・2025年の秋冬物からおまかせ。ショップの表示で総額11万円相当）",
         size="M・L・XLに在庫あり（3Lは売り切れ）", ship="通常2〜4営業日でお届け。販売は12月31日23:59まで",
         note="何の服が入るかは決まっていて、柄と色がおまかせです。"),
    dict(sex="w", kind="known", name="マリ・クレール 5点セット", shop="ゴルフ プレスト", path="puresuto/mrc-736100", mob="10114370", h="g00pqq84.2bo110b9.g00pqq84.2bo12924",
         img="puresuto/cabinet/cross168/mrc7361001.jpg", price=11000, what="中綿ブルゾン、中綿パンツ、裏起毛のモックネックシャツ、ソックス、ネックウォーマー",
         size="M・L・LL。全サイズ在庫あり、LLは残り少なめ", ship="12月23日以降に発送予定（予約販売）",
         note="上下とも中綿入りで、小物までそろう防寒寄りのセットです。"),
    dict(sex="w", kind="known", name="meet tree golf 4点セット", shop="キスオンザグリーン", path="kissonthegreen/mthb27l", mob="10004161", h="g00qpcz4.2bo1133b.g00qpcz4.2bo122a4",
         img="kissonthegreen/cabinet/yamada/fukubukuro_mt/mt_mein.jpg", price=16500, what="ニット・ブルゾン・ワンピースのいずれかを主役に、ボトム、ソックス、小物を合わせた4点（3タイプから選ぶ）",
         size="S・M（AタイプのMは売り切れ）", ship="1〜2日以内に発送（土日祝を除く）",
         note="主役の服は選べて、色と小物がおまかせです。"),
    dict(sex="w", kind="random", name="アンダーアーマー ゴルフ 6点セット", shop="ヴィクトリア 楽天市場店", path="victoria-online/109378891011", mob="18783966", h="g00s78c4.2bo119b9.g00s78c4.2bo12170",
         img="victoria-online/cabinet/1/7020202/9378891_l.jpg", price=16500, what="6点（内容と色はおまかせ）",
         size="S・Mに在庫あり（L・LLは売り切れ）", ship="お届けは2027年1月1日以降。支払いはクレジットカードのみ",
         note="届くのが年明けなので、初打ちに着たい人は日程に注意してください。"),
    dict(sex="w", kind="random", name="アルチビオの福袋", shop="パワーゴルフ（福岡市南区の会社）", path="powergolf/2xwarchiviofuku", mob="10174493", h="g00pv014.2bo11c88.g00pv014.2bo12d16",
         img="powergolf/cabinet/2026/archivio/archivio-0.jpg", price=22000, what="ウェアや小物（内容と色はおまかせ。ショップの表示で総額約8万円相当）",
         size="3サイズに在庫あり。1サイズは残り少なめ", ship="12月下旬ごろ入荷予定（予約）。12月29日〜1月4日は休業",
         note="福岡市の会社が運営するショップの福袋です。年内に届くかは、注文前にショップへ確認してください。"),
    dict(sex="w", kind="random", name="DOCUS 4点セット（レディース）", shop="SHOP DOCUS", path="golf-funk/dc-fukubukuro-2027-lady", mob="10053265", h="g00qc524.2bo11166.g00qc524.2bo12e6d",
         img="golf-funk/cabinet/12631914/14246332/luckybag27-2.jpg", price=28800, what="ジャケット、トップス、パンツ、セーターを1点ずつ（2024年・2025年の秋冬物からおまかせ。ショップの表示で総額9万円相当）",
         size="S・M・L。全サイズ在庫あり", ship="通常2〜4営業日でお届け。販売は12月31日23:59まで",
         note="何の服が入るかは決まっていて、柄と色がおまかせです。"),
]
A8 = "4B1D5J+4P34KY+2HOM+BWGDT"


def item_url(x):
    pc = U.quote(U.quote(f"https://item.rakuten.co.jp/{x['path']}/", safe=""), safe="")
    shop = x["path"].split("/")[0]
    m = U.quote(U.quote(f"http://m.rakuten.co.jp/{shop}/i/{x['mob']}/", safe=""), safe="") if x["mob"] else pc
    return (f"https://rpx.a8.net/svt/ejp?a8mat={A8}&rakuten=y&a8ejpredirect=https%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2F{x['h']}"
            f"%2Fa26040498058_4B1D5J_4P34KY_2HOM_BWGDT%3Fpc%3D{pc}%26m%3D{m}%26rafcid%3Dwsc_i_is_a9f492a7-8ef9-40e2-ab89-4bc43a1ee283")


def search_url(kw):
    u = U.quote(U.quote(f"https://search.rakuten.co.jp/search/mall/{U.quote(kw)}/", safe=""), safe="")
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


REL = 'target="_blank" rel="nofollow sponsored noopener"'


def card(x):
    u = item_url(x)
    tag = '<span class="fb-tag fb-known">中身がわかる</span>' if x["kind"] == "known" else '<span class="fb-tag fb-random">中身はおまかせ</span>'
    return f"""    <article class="fb-card">
      <a class="fb-img" href="{u}" {REL}><img src="https://thumbnail.image.rakuten.co.jp/@0_mall/{x['img']}?_ex=240x240" width="240" height="240" alt="{x['name']}の商品画像（{x['shop']}）" loading="lazy"></a>
      <div class="fb-body">
        {tag}
        <h3>{x['name']}</h3>
        <div class="fb-price">¥{x['price']:,}<small>税込・{x['shop']}</small></div>
        <dl><dt>中身</dt><dd>{x['what']}</dd><dt>サイズ</dt><dd>{x['size']}</dd><dt>届く時期</dt><dd>{x['ship']}</dd></dl>
        <p>{x['note']}</p>
        <a class="fb-btn" href="{u}" {REL}>楽天市場で見る →</a>
      </div>
    </article>"""


men = sorted((x for x in ITEMS if x["sex"] == "m"), key=lambda x: (x["kind"] != "known", x["price"]))
women = sorted((x for x in ITEMS if x["sex"] == "w"), key=lambda x: (x["kind"] != "known", x["price"]))

# つるやゴルフ公式の店舗情報 (2026-12-20)
SHOPS = [
    ("福岡天神店", "福岡市中央区大名2-6-1 福岡国際ビル1F", "092-721-0035", "10:00〜18:00"),
    ("福岡東店", "福岡市東区箱崎4-7-55 ボックスタウン箱崎2F", "092-632-5557", "10:00〜19:00"),
    ("福岡西店", "福岡市早良区小田部1-18-18", "092-833-0001", "10:00〜19:00"),
    ("福岡南バイパス店", "大野城市御笠川4-12-15", "092-504-7878", "10:00〜19:00"),
    ("小倉店", "北九州市小倉北区霧ヶ丘3-18-25", "093-932-3338", "10:00〜19:00"),
    ("八幡西店", "北九州市八幡西区則松7-19-1", "093-691-3777", "10:00〜19:00"),
]
shop_rows = "".join(f'<tr><td><strong>{n}</strong><small>{a}</small></td><td>{h}</td><td><a href="tel:{t}">{t}</a></td></tr>' for n, a, t, h in SHOPS)

lo = min(x["price"] for x in ITEMS)
FAQ = [
    ("ゴルフの福袋はいくらくらいですか?", f"このページで紹介した楽天市場の福袋は、{CHECKED}時点で1つ{lo:,}円〜{max(x['price'] for x in ITEMS):,}円（税込）でした。つるやゴルフの店頭では、ボール10球の福袋が税込990円で販売される予定です。"),
    ("福袋は返品やサイズ交換ができますか?", "できない福袋がほとんどです。サイズ違いやイメージ違いの返品・交換は受けないと書いているショップが多いので、注文前に商品ページのサイズ表を確認してください。"),
    ("中身がわかるゴルフの福袋はありますか?", "あります。ブリヂストンゴルフ・フィラゴルフ・ミズノ・マリ・クレールのセットは、商品ページに入っている服の種類が書かれています。このページでは「中身がわかる」の印をつけています。"),
    ("福岡の店頭で買えるゴルフの福袋はありますか?", "つるやゴルフが1月2日（土）〜11日（月・祝）の初売りで、有名メーカーのボール10球の福袋を税込990円で販売すると案内しています。福岡県内には6店舗あります。数量限定で、一家族1袋までです。"),
]
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)
faq_html = "".join(f'<div class="fb-faq"><div class="q">Q. {q}</div><div class="a">{a}</div></div>' for q, a in FAQ)

title = f"ゴルフの福袋2027まとめ｜中身がわかるウェア福袋と、福岡の店頭で買える990円ボール福袋"
desc = (f"2027年のゴルフ福袋{len(ITEMS)}点を、中身・サイズ・届く時期で比べました。メンズ・レディース別に{lo:,}円から。"
        f"福岡のつるやゴルフ6店で1月2日から買えるボール福袋（990円）の情報も（{CHECKED}確認）。")

CSS = """
  <style>
    .fb-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(min(440px,100%),1fr)); gap:18px; }
    .fb-card { background:#fff; border:1px solid var(--line); border-radius:14px; padding:16px; display:grid; grid-template-columns:150px 1fr; gap:16px; align-items:start; }
    .fb-img img { width:100%; height:auto; display:block; border-radius:8px; }
    .fb-body h3 { font-family:var(--serif); font-size:17px; line-height:1.5; color:var(--forest-dark); margin:6px 0 4px; }
    .fb-tag { display:inline-block; font-size:11.5px; font-weight:700; border-radius:6px; padding:2px 8px; }
    .fb-known { background:#eef5ef; color:var(--forest-dark); }
    .fb-random { background:#f3efe6; color:#6b5b34; }
    .fb-price { font-family:var(--num); font-weight:700; font-size:22px; color:var(--orange-dark); }
    .fb-price small { display:block; font-size:12px; font-weight:400; color:var(--muted); font-family:inherit; }
    .fb-body dl { display:grid; grid-template-columns:64px 1fr; gap:4px 8px; font-size:13px; line-height:1.7; margin:10px 0; }
    .fb-body dt { color:var(--muted); } .fb-body dd { margin:0; }
    .fb-body p { font-size:13.5px; line-height:1.8; margin:0 0 12px; }
    .fb-btn { display:inline-block; color:#fff; font-weight:700; font-size:14px; padding:11px 18px; border-radius:8px; background:linear-gradient(135deg,#c81d1d,#8f0000); }
    .fb-box { background:#fff; border:1px solid var(--line); border-radius:14px; padding:18px 20px; font-size:14.5px; line-height:1.9; max-width:880px; }
    .fb-table { border-collapse:collapse; width:100%; max-width:880px; font-size:14px; background:#fff; margin-top:16px; }
    .fb-table th, .fb-table td { border:1px solid var(--line); padding:9px 12px; text-align:left; vertical-align:top; }
    .fb-table th { background:#f3efe6; white-space:nowrap; }
    .fb-table small { display:block; color:var(--muted); font-size:12px; line-height:1.6; }
    .fb-table a { white-space:nowrap; color:var(--ocean-dark); }
    .fb-list { font-size:14px; line-height:1.95; max-width:880px; padding-left:20px; }
    .fb-list a, .fb-box a { color:var(--ocean-dark); border-bottom:1px solid currentColor; }
    .fb-faq { background:#fff; border:1px solid var(--line); border-radius:12px; padding:16px 20px; margin-bottom:12px; max-width:880px; }
    .fb-faq .q { font-family:var(--serif); font-weight:700; color:var(--forest); margin-bottom:6px; }
    .fb-faq .a { font-size:14px; line-height:1.85; color:#4b5563; }
    @media (max-width:600px){ .fb-card { grid-template-columns:104px 1fr; gap:12px; padding:14px; } .fb-body dl { grid-template-columns:1fr; gap:0; } .fb-body dd { margin-bottom:6px; } .fb-table { font-size:13px; } .fb-table th, .fb-table td { padding:8px; } }
  </style>"""


def build(root):
    tpl = open(os.path.join(root, "book-fukuoka-tomorrow.html"), encoding="utf-8").read()
    shared_head = tpl[tpl.index("  <!-- Google Analytics -->"):tpl.index("</style>", tpl.index("  <style>")) + len("</style>")]
    bs = tpl.index("<body>") + len("<body>")
    disclosure = tpl[bs:tpl.index('<a href="/" class="back-link">')]
    footer = tpl[tpl.index("<footer>"):]
    url = f"https://fukuoka-golf-guide.com/{OUT}"
    nl = "\n"
    html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <link rel="preconnect" href="https://www.google-analytics.com">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@400;600;700&family=Noto+Sans+JP:wght@300;400;500;700&family=Playfair+Display:ital,wght@0,500;1,400&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
  <meta charset="UTF-8">
<meta name="referrer" content="no-referrer-when-downgrade">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{desc}">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <title>{title}</title>
  <link rel="canonical" href="{url}" />
  <link rel="alternate" hreflang="ja" href="{url}">
  <link rel="alternate" hreflang="x-default" href="{url}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="福岡ゴルフ場ガイド">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/chisan-onga-play-5.webp">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {{"@type":"ListItem","position":1,"name":"福岡ゴルフ場ガイド","item":"https://fukuoka-golf-guide.com/"}},
    {{"@type":"ListItem","position":2,"name":"ゴルフの福袋2027","item":"{url}"}}]}}
  </script>
  <script type="application/ld+json">{faq_ld}</script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="/" class="back-link">← Top</a>

<section class="hero">
  <img class="hero-photo" src="images/chisan-onga-play-5.webp" alt="イメージ写真（福岡県のチサンカントリークラブ遠賀・編集部撮影）" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Golf Lucky Bags 2027</div>
    <h1 class="hero-title">ゴルフの福袋2027、<br>中身で選ぶ。</h1>
    <p class="hero-sub">いま楽天市場で買えるゴルフウェアの福袋{len(ITEMS)}点を、中身・サイズ・届く時期で比べました。福岡の店頭で買えるボール福袋もまとめています。</p>
    <div class="hero-badges">
      <span class="hero-badge">👔 メンズ {len(men)}点</span>
      <span class="hero-badge">👚 レディース {len(women)}点</span>
      <span class="hero-badge">📅 {CHECKED}確認</span>
    </div>
  </div>
</section>

<section class="section">
  <div class="sec-eyebrow">— Before You Buy</div>
  <h2 class="sec-title">選ぶ前に、3つだけ。</h2>
  <ul class="fb-list">
    <li><strong>失敗したくないなら「中身がわかる」福袋。</strong>入っている服の種類が商品ページに書かれています。「中身はおまかせ」は、何が届くかを楽しみたい人向きです。</li>
    <li><strong>サイズは商品ページの表で確認。</strong>返品・交換を受けない福袋がほとんどです。同じLでも、ブランドによって寸法が違います。</li>
    <li><strong>初打ちで着るなら、届く時期を見る。</strong>年明けに届く福袋もあります。年末は発送を休むショップもあるので、早めの注文が安心です。</li>
  </ul>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Men's</div>
  <h2 class="sec-title">メンズの福袋{len(men)}点。</h2>
  <p class="sec-desc">中身がわかるものから順に、価格の安い順で並べています。価格・在庫・発送は{CHECKED}の表示です。</p>
  <div class="fb-grid">
{nl.join(card(x) for x in men)}
  </div>
</section>

<section class="section">
  <div class="sec-eyebrow">— Women's</div>
  <h2 class="sec-title">レディースの福袋{len(women)}点。</h2>
  <p class="sec-desc">並び順はメンズと同じです。価格・在庫・発送は{CHECKED}の表示です。</p>
  <div class="fb-grid">
{nl.join(card(x) for x in women)}
  </div>
  <p style="margin-top:22px;"><a class="fb-btn" href="{search_url('ゴルフ 福袋 2027')}" {REL}>楽天市場でほかのゴルフ福袋を探す →</a></p>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— In Fukuoka Stores</div>
  <h2 class="sec-title">福岡の店頭なら、990円のボール福袋。</h2>
  <div class="fb-box">
    <p><strong>つるやゴルフの初売り：1月2日（土）〜11日（月・祝）、あさ10時から</strong></p>
    <p>有名メーカーの新品ボール10球が入った福袋を、税込990円で販売すると案内しています（メーカー希望小売価格で3,000〜6,000円相当）。ボールの種類は選べず、お一人様（一家族様）1袋まで。数量限定で、オンラインショップは対象外です。混雑によっては開店を早める場合があります。</p>
    <p>出典：<a href="https://www.tsuruyagolf.co.jp/sale/270102/" target="_blank" rel="noopener">つるやゴルフの初売り2027</a>・<a href="https://www.tsuruyagolf.co.jp/shop/" target="_blank" rel="noopener">店舗情報</a>（{CHECKED}確認）</p>
  </div>
  <table class="fb-table">
    <thead><tr><th>福岡県内の6店</th><th>1月2日・3日</th><th>電話</th></tr></thead>
    <tbody>{shop_rows}</tbody>
  </table>
  <p class="sec-desc" style="margin-top:12px;">6店とも12月30日〜1月1日は休みです。店ごとの福袋の数は公表されていないので、行く前に電話で確認すると確実です。ゴルフ5の2027年の店頭福袋は、{CHECKED}時点で公式サイトに案内が見つかりませんでした。</p>
</section>

<section class="section">
  <div class="sec-eyebrow">— On the Course</div>
  <h2 class="sec-title">福袋の服で、コースに出る前に。</h2>
  <ul class="fb-list">
    <li>襟やハイネックのあるトップスを1枚用意しておくと、服装の決まりがあるコースでも合わせやすくなります。決まりはコースごとに違うので、<a href="golf-dresscode.html">ゴルフのドレスコード</a>も見ておくと安心です。</li>
    <li>中綿の上下は、寒い朝の練習やカート移動で活躍します。暑くなったら脱げるように、中に着るものも考えておくと快適です。福岡の月別の気温は<a href="golf-wear.html">ゴルフウェアの選び方</a>にまとめています。</li>
    <li>初打ちの予約がまだなら、<a href="book-fukuoka-yearend.html">年末年始に予約できる福岡のゴルフ場</a>から探せます。</li>
  </ul>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— FAQ</div>
  <h2 class="sec-title">よくある質問。</h2>
  {faq_html}
</section>

<section class="section">
  <div class="sec-eyebrow">— Notes</div>
  <h2 class="sec-title">情報について。</h2>
  <ul class="fb-list">
    <li>価格・中身・在庫・発送は、{CHECKED}に各商品ページで確認したものです。福袋は早くなくなることがあるので、注文前に商品ページで最新の内容を見てください。</li>
    <li>「総額◯円相当」は、ショップが商品ページに書いている金額です。当サイトで計算したものではありません。</li>
    <li>編集部が実際に買って試した福袋ではありません。商品ページの情報を比べて選んでいます。</li>
    <li>楽天市場へのリンクはアフィリエイト広告です。</li>
  </ul>
</section>

<section class="section">
  <div class="sec-eyebrow">— Related Pages</div>
  <h2 class="sec-title">関連ページ。</h2>
  <div class="related-grid">
    <a href="book-fukuoka-yearend.html" class="related-card"><span class="related-name">🎍 年末年始に予約できるゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="golf-wear.html" class="related-card"><span class="related-name">🧥 ゴルフウェアの選び方と冬の服装</span><span class="related-arrow">→</span></a>
    <a href="golfwear-brands.html" class="related-card"><span class="related-name">👕 人気のゴルフウェアブランド</span><span class="related-arrow">→</span></a>
  </div>
</section>

{footer}"""
    assert html.count("G-PENH0Z4VT7") == tpl.count("G-PENH0Z4VT7")
    body = html.split("</style>")[-1].split("<footer>")[0]
    for w in ("ランキング", "No.1", "完売必至", "絶対", "お得すぎ"):
        assert w not in body, w
    return html


for root in DIRS:
    html = build(root)
    p = os.path.join(root, OUT)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    print(root, "new" if old is None else ("same" if old == html else "update"))
    if APPLY:
        open(p, "w", encoding="utf-8", newline="\n").write(html)
print(len(title), title); print(len(desc), desc)
print("APPLIED" if APPLY else "DRY-RUN")
