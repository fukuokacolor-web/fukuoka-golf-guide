#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ゴルフの福袋まとめ golf-fukubukuro.html を作る (日本語のみ・2026-12-20・オーナー依頼)。
  情報源: 楽天市場の各商品ページ (価格・内容・サイズ在庫・発送・販売期間)、つるやゴルフ公式 (初売り sale/270102/・店舗情報 shop/)。すべて 2026-12-20 確認。
  商品リンク: A8 の楽天商品リンク作成画面で取得 (画像は取得した URL のまま・加工しない)。
  2026-12-28: 在庫を見直し (ブリヂストンは残り2サイズ)。
  2026-12-25: ゴルフ5の店頭福袋 (公式 2027_fukubukuro ページと店別チラシ PDF) を追加・在庫を見直し。
  2026-12-23 見直し: アンダーアーマー (ヴィクトリア) は商品ページが削除されたため外した。
  載せないもの: アルペン楽天市場店の福袋 (販売期間が 12/20 23:59 まで)、残りが数点のもの、中身が確認できずゴルフ用でないもの。
  在庫が切れたら ITEMS から外して作り直す。
Usage: python scripts/build_fukubukuro_page_2026.py <DIR> [<DIR>...] [--apply]
"""
import json, os, sys, urllib.parse as U
sys.stdout.reconfigure(encoding="utf-8")
DIRS = [a for a in sys.argv[1:] if not a.startswith("--")]
APPLY = "--apply" in sys.argv
OUT = "golf-fukubukuro.html"
CHECKED = "2026年12月28日"

# kind: known=中身が書かれている / random=中身はおまかせ
ITEMS = [
    dict(sex="m", kind="known", name="ブリヂストンゴルフ 4点セット", shop="GDOゴルフショップ", path="gdoshop/0000850215", mob="12415486", h="g00ru2m4.2bo1199e.g00ru2m4.2bo12ad7",
         img="gdoshop/cabinet/0215/0000850215_1.jpg", price=11990, what="中綿ブルゾン、裏フリースパンツ、ハーフジップフリース、長袖モックネックシャツ（バッグ付き）",
         size="ブラックのLと、ネイビーの3Lだけ在庫あり（ほかは売り切れ）", ship="1〜2日以内に発送予定",
         note="重ね着がひと通りそろう内容です。ほしいサイズがない人は、同じ内容の福袋をゴルフ5の福岡8店が1月1日から同じ価格で販売します。"),
    dict(sex="m", kind="known", name="フィラゴルフ 5点セット", shop="スポーツ プレスト", path="s-puresuto/fla-786100", mob="10037546", h="g00t2ic4.2bo11103.g00t2ic4.2bo12f56",
         img="s-puresuto/cabinet/cross336/fla7861001.jpg", price=11000, what="中綿ブルゾン、中綿パンツ、裏起毛のハイネックシャツ、ネックウォーマー、ソックス",
         size="M・L・LL・3L（ブラック）。全サイズ在庫あり", ship="1〜2日以内に発送予定（店休日を除く）",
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
         size="M・L・XLに在庫あり、Lは残り少なめ（3Lは売り切れ）", ship="通常2〜4営業日でお届け。販売は12月31日23:59まで",
         note="何の服が入るかは決まっていて、柄と色がおまかせです。"),
    dict(sex="w", kind="known", name="マリ・クレール 5点セット", shop="ゴルフ プレスト", path="puresuto/mrc-736100", mob="10114370", h="g00pqq84.2bo110b9.g00pqq84.2bo12924",
         img="puresuto/cabinet/cross168/mrc7361001.jpg", price=11000, what="中綿ブルゾン、中綿パンツ、裏起毛のモックネックシャツ、ソックス、ネックウォーマー",
         size="M・L・LL。全サイズ在庫あり、MとLLは残りわずか", ship="1〜2日以内に発送予定（店休日を除く）",
         note="上下とも中綿入りで、小物までそろう防寒寄りのセットです。"),
    dict(sex="w", kind="known", name="meet tree golf 4点セット", shop="キスオンザグリーン", path="kissonthegreen/mthb27l", mob="10004161", h="g00qpcz4.2bo1133b.g00qpcz4.2bo122a4",
         img="kissonthegreen/cabinet/yamada/fukubukuro_mt/mt_mein.jpg", price=16500, what="ニット・ブルゾン・ワンピースのいずれかを主役に、ボトム、ソックス、小物を合わせた4点（3タイプから選ぶ）",
         size="S・M（AタイプのMは売り切れ）", ship="1〜2日以内に発送（土日祝を除く）",
         note="主役の服は選べて、色と小物がおまかせです。"),
    dict(sex="w", kind="random", name="アルチビオの福袋", shop="パワーゴルフ（福岡市南区の会社）", path="powergolf/2xwarchiviofuku", mob="10174493", h="g00pv014.2bo11c88.g00pv014.2bo12d16",
         img="powergolf/cabinet/2026/archivio/archivio-0.jpg", price=22000, what="ウェアや小物（内容と色はおまかせ。ショップの表示で総額約8万円相当）",
         size="36（S）・38（M）に在庫あり、36は残り少なめ（40（L）は売り切れ）", ship="営業日の12時までの注文は当日出荷。12月29日〜1月4日は休業",
         note="福岡市の会社が運営するショップの福袋です。年内に受け取りたい人は、休業に入る前の注文が安心です。"),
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
    tag = '<span class="fb-tag">中身がわかる</span>' if x["kind"] == "known" else '<span class="fb-tag fb-random">中身はおまかせ</span>'
    return f"""    <article class="fb-card">
      <a class="fb-img" href="{u}" {REL}><img src="https://thumbnail.image.rakuten.co.jp/@0_mall/{x['img']}?_ex=500x500" width="500" height="500" alt="{x['name']}の商品画像（{x['shop']}）" loading="lazy"></a>
      <div class="fb-head">
        {tag}
        <h3>{x['name']}</h3>
        <div class="fb-price">{x['price']:,}<span>円</span></div>
        <div class="fb-shop">{x['shop']}</div>
      </div>
      <div class="fb-body">
        <dl><dt>中身</dt><dd class="fb-what">{x['what']}</dd><dt>サイズ</dt><dd>{x['size']}</dd><dt>届く時期</dt><dd>{x['ship']}</dd></dl>
        <p>{x['note']}</p>
      </div>
      <a class="fb-btn" href="{u}" {REL}>楽天市場で見る</a>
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
G5_URL = "https://store.alpen-group.jp/store/golf5/flyer/2027_fukubukuro/"
G5_BAGS = [  # 性別, 名前, 点数, 価格, 中身, 置いている店の種類数の区分 (この数以上の種類を売る店にある)
    ("メンズ", "ブリヂストンゴルフ", "4点", 11990, "中綿ブルゾン、ハーフジップフリース、長袖モックネックシャツ、裏フリースパンツ", 6),
    ("メンズ", "ルコック ゴルフ", "4点", 16500, "中綿ジャケット、裏起毛モックネックシャツ、裏起毛パンツ、ネックウォーマー", 6),
    ("メンズ", "フィラゴルフ", "6点", 16500, "中綿ブルゾン、ボンディングブルゾン、ハイネックシャツ、裏毛クルーネックスウェット、中綿パンツ、ソックス", 6),
    ("メンズ", "ピン", "4点", 16500, "アウター、シャツ、パンツ、ソックス", 6),
    ("メンズ", "アンダーアーマー", "5点", 16500, "チラシに記載なし", 11),
    ("メンズ", "キャロウェイ", "4点", 19999, "防寒ブルゾン、長袖シャツ、防寒パンツ、アクセサリー", 6),
    ("メンズ", "トラヴィスマシュー", "4点", 24999, "シャツ、トップス、ボトムス、アクセサリー", 7),
    ("レディース", "フィラゴルフ", "6点", 11000, "トップス、ボトムス、アクセサリー等", 9),
    ("レディース", "マリ・クレール スポール", "6点", 11000, "トップス、ボトムス、アクセサリー等", 9),
    ("レディース", "キャロウェイ", "4点", 19999, "トップス、ボトムス、アクセサリー等", 6),
    ("レディース", "キャロウェイ", "6点", 24999, "中綿ジャケット、中綿ボトムス、トップス、アクセサリー", 11),
]
G5_SHOPS = [  # 店, 住所, 種類数, チラシ
    ("キャナルシティ博多店（Alpen FUKUOKA）", "福岡市博多区住吉1-2-74", 11, 8), ("福岡香椎店", "福岡市東区香椎団地1-20", 9, 6),
    ("木の葉モール橋本店", "福岡市西区橋本2-27-2", 6, 3), ("太宰府インター店", "大野城市御笠川3-6-1", 9, 6),
    ("久留米櫛原店", "久留米市東櫛原町370-3", 7, 4), ("宗像店", "宗像市石丸3-8-5", 6, 3),
    ("小倉東インター店", "北九州市小倉南区上葛原2-18-17", 7, 4), ("スペースワールド駅前店", "北九州市八幡東区東田2-3-9", 7, 4),
]
for _n, _a, k, _p in G5_SHOPS:
    assert k == sum(b[5] <= k for b in G5_BAGS), (_n, k)
G5_WHERE = {6: "8店すべて", 7: "木の葉モール橋本・宗像を除く6店", 9: "キャナルシティ・香椎・太宰府インター", 11: "キャナルシティのみ"}
g5_bags = "".join(f'<tr><td><strong>{n}</strong><small>{sx}・{c}セット</small></td><td class="p">{y:,}円</td><td>{w}</td><td>{G5_WHERE[k]}</td></tr>' for sx, n, c, y, w, k in G5_BAGS)
g5_shops = "".join(f'<li><a href="{G5_URL}pdf/2701_{p}.pdf" target="_blank" rel="noopener">{n}</a><span>{k}種類</span><small>{a}</small></li>' for n, a, k, p in G5_SHOPS)
shop_rows = "".join(f'<tr><td><strong>{n}</strong><small>{a}</small></td><td>{h}</td><td><a href="tel:{t}">{t}</a></td></tr>' for n, a, t, h in SHOPS)

lo = min(x["price"] for x in ITEMS)
FAQ = [
    ("ゴルフの福袋はいくらくらいですか?", f"このページで紹介した楽天市場の福袋は、{CHECKED}時点で1つ{lo:,}円〜{max(x['price'] for x in ITEMS):,}円（税込）でした。つるやゴルフの店頭では、ボール10球の福袋が税込990円で販売される予定です。"),
    ("福袋は返品やサイズ交換ができますか?", "できない福袋がほとんどです。サイズ違いやイメージ違いの返品・交換は受けないと書いているショップが多いので、注文前に商品ページのサイズ表を確認してください。"),
    ("中身がわかるゴルフの福袋はありますか?", "あります。ブリヂストンゴルフ・フィラゴルフ・ミズノ・マリ・クレールのセットは、商品ページに入っている服の種類が書かれています。このページでは「中身がわかる」の印をつけています。"),
    ("福岡の店頭で買えるゴルフの福袋はありますか?", "あります。ゴルフ5は福岡県内の8店で、1月1日10時からウェアの福袋（税込11,000〜24,999円）を販売します。店によって種類が違い、お一人様1つまでです。つるやゴルフは1月2日（土）〜11日（月・祝）の初売りで、有名メーカーのボール10球の福袋を税込990円で販売します。福岡県内には6店舗あります。数量限定で、こちらは一家族1袋までです。"),
]
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)
faq_html = "".join(f'<div class="fb-faq"><div class="q">Q. {q}</div><div class="a">{a}</div></div>' for q, a in FAQ)

title = "ゴルフの福袋2027まとめ｜福岡のゴルフ5・つるやの店頭福袋と、中身がわかる通販の福袋"
desc = (f"2027年のゴルフ福袋を、福岡の店頭と通販に分けてまとめました。ゴルフ5は県内8店で1月1日から11,000円〜、つるやゴルフは1月2日から990円のボール福袋。"
        f"楽天市場の{len(ITEMS)}点は中身・サイズ・届く時期で比較（{CHECKED}確認）。")

CSS = """
  <style>
    /* 正月の売り場ののれん: 赤い帯に縦書きの題。赤は帯・価格・ボタンだけに使う */
    :root { --shu:#B0201A; --shu-dark:#8C1712; }
    body { background:#fff; }
    .fb-hero { position:relative; height:min(68vh,600px); min-height:440px; overflow:hidden; background:var(--forest-dark); }
    .fb-hero > img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:35% center; }
    .fb-noren { position:absolute; top:0; bottom:0; right:max(24px,calc(50% - 526px)); width:clamp(118px,17vw,196px); background:var(--shu); color:#fff; display:flex; justify-content:center; align-items:center; box-shadow:0 0 0 6px #fff,0 0 0 9px var(--shu); }
    .fb-noren h1 { writing-mode:vertical-rl; font-family:var(--serif); font-weight:700; font-size:clamp(50px,min(8.2vw,10.4vh),84px); line-height:1.1; letter-spacing:.06em; margin:0; white-space:nowrap; }
    .fb-noren h1 span { font-size:.3em; font-weight:600; letter-spacing:.28em; line-height:2; }
    .fb-wrap { max-width:1100px; margin:0 auto; padding:72px 24px; }
    .fb-intro { display:grid; grid-template-columns:1.15fr 1fr; gap:20px 56px; align-items:end; padding-top:48px; padding-bottom:0; }
    .fb-intro p { font-size:16px; line-height:2; margin:0; }
    .fb-intro small { display:block; font-size:13px; color:var(--muted); margin-top:6px; }
    .fb-jump { display:grid; grid-template-columns:repeat(3,1fr); border-top:3px solid var(--forest-dark); }
    .fb-jump a { padding:14px 4px 12px; font-weight:700; font-size:15px; color:var(--forest-dark); border-bottom:1px solid #d5dad6; }
    .fb-jump a:hover { color:var(--shu); }
    .fb-jump span { display:block; font-weight:400; font-size:12.5px; color:var(--muted); }
    .fb-h2 { font-family:var(--serif); font-weight:700; font-size:clamp(25px,3.6vw,36px); line-height:1.35; color:var(--forest-dark); margin:0 0 28px; }
    .fb-h2 span { font-family:var(--sans); font-size:.45em; font-weight:500; color:var(--muted); margin-left:12px; }
    .fb-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:56px 36px; }
    .fb-grid.fb-two { grid-template-columns:repeat(4,1fr); gap:48px 24px; }
    .fb-card { display:grid; grid-template-rows:auto auto 1fr auto; align-content:start; }
    .fb-img { display:block; background:#fff; border:1px solid #e3e6e3; }
    .fb-img img { width:100%; aspect-ratio:1; height:auto; object-fit:contain; }
    .fb-head { padding-top:16px; }
    .fb-tag { display:inline-block; font-size:12px; font-weight:700; padding:2px 9px; background:var(--forest-dark); color:#fff; border:1px solid var(--forest-dark); }
    .fb-random { background:#fff; color:var(--forest-dark); }
    .fb-card h3 { font-size:17px; font-weight:700; line-height:1.5; margin:10px 0 2px; }
    .fb-price { font-family:var(--num); font-weight:700; font-size:34px; line-height:1.25; letter-spacing:-.02em; color:var(--shu); }
    .fb-price span { font-family:var(--sans); font-size:14px; letter-spacing:0; margin-left:3px; }
    .fb-shop { font-size:12.5px; color:var(--muted); }
    .fb-body dl { margin:14px 0 12px; font-size:13.5px; line-height:1.75; }
    .fb-body dt { font-size:12px; font-weight:700; color:var(--forest); border-top:1px solid #e3e6e3; padding-top:8px; }
    .fb-body dd { margin:0 0 8px; }
    .fb-body p { font-size:13.5px; line-height:1.85; color:#4b5563; margin:0 0 18px; }
    .fb-btn { display:block; text-align:center; background:var(--shu); color:#fff; font-weight:700; font-size:15px; padding:14px 18px; }
    .fb-btn:hover { background:var(--shu-dark); }
    .fb-btn:focus-visible, .fb-img:focus-visible, .fb-jump a:focus-visible { outline:3px solid var(--ocean); outline-offset:3px; }
    .fb-more { display:inline-block; margin-top:48px; font-weight:700; color:var(--shu); border-bottom:2px solid var(--shu); padding-bottom:3px; }
    .fb-g5 { background:#f1f4f2; }
    .fb-g5l, .fb-g5n { font-size:15px; line-height:1.95; max-width:820px; margin:-10px 0 22px; } .fb-g5n { font-size:12.5px; color:var(--muted); margin:18px 0 0; } .fb-g5n a { border-bottom:1px solid currentColor; }
    .fb-tw { overflow-x:auto; } .fb-gt { border-collapse:collapse; width:100%; font-size:14px; background:#fff; border-top:3px solid var(--forest-dark); }
    .fb-gt th, .fb-gt td { border-bottom:1px solid #d5dad6; padding:12px 14px; text-align:left; vertical-align:top; line-height:1.65; } .fb-gt th { font-size:12.5px; font-weight:500; color:var(--muted); white-space:nowrap; }
    .fb-gt strong { font-size:15.5px; white-space:nowrap; } .fb-gt small { display:block; font-size:12px; color:var(--muted); white-space:nowrap; } .fb-gt .p { font-family:var(--num); font-weight:700; font-size:19px; color:var(--shu); white-space:nowrap; }
    .fb-h3 { font-size:17px; color:var(--forest-dark); margin:34px 0 10px; }
    .fb-gs { list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(2,1fr); gap:0 36px; } .fb-gs li { display:grid; grid-template-columns:1fr auto; gap:0 12px; border-top:1px solid #c9d1cc; padding:11px 0; font-size:15px; } .fb-gs a { font-weight:700; color:var(--forest-dark); text-decoration:underline; text-underline-offset:4px; } .fb-gs span { font-weight:700; } .fb-gs small { grid-column:1/-1; font-size:12.5px; color:var(--muted); }
    @media (max-width:700px){ .fb-gs { grid-template-columns:1fr; } .fb-gt thead { display:none; } .fb-gt tr { display:grid; grid-template-columns:1fr auto; border-bottom:1px solid #d5dad6; padding:12px 14px; } .fb-gt td { border:0; padding:0; } .fb-gt td:nth-child(n+3) { grid-column:1/-1; font-size:13px; padding-top:4px; } .fb-gt td:nth-child(4)::before { content:"売る店："; color:var(--muted); } }
    .fb-dark { background:var(--forest-dark); color:#fff; }
    .fb-dark .fb-h2 { color:#fff; }
    .fb-store { display:grid; grid-template-columns:minmax(0,5fr) minmax(0,6fr); gap:36px 64px; align-items:start; }
    .fb-990 { font-family:var(--num); font-weight:700; font-size:clamp(92px,13vw,156px); line-height:.95; letter-spacing:-.05em; margin:0 0 18px; white-space:nowrap; }
    .fb-990 span { font-family:var(--serif); font-size:.3em; letter-spacing:0; margin-left:8px; }
    .fb-store p { font-size:14.5px; line-height:1.95; margin:0 0 12px; }
    .fb-store .fb-src { font-size:12.5px; opacity:.8; }
    .fb-dark a { border-bottom:1px solid rgba(255,255,255,.55); }
    .fb-table { border-collapse:collapse; width:100%; font-size:14px; }
    .fb-table th, .fb-table td { border-bottom:1px solid rgba(255,255,255,.22); padding:12px 10px 12px 0; text-align:left; vertical-align:top; }
    .fb-table th { font-size:12.5px; font-weight:500; opacity:.8; white-space:nowrap; }
    .fb-table strong { font-size:15.5px; } .fb-table small { display:block; font-size:12px; line-height:1.6; opacity:.78; }
    .fb-table a, .fb-table td:nth-child(2) { white-space:nowrap; }
    .fb-list { font-size:15px; line-height:1.95; max-width:820px; padding-left:20px; }
    .fb-list li { margin-bottom:10px; }
    .fb-list a { color:var(--ocean-dark); border-bottom:1px solid currentColor; }
    .fb-pre { padding-bottom:0; }
    .fb-faq { max-width:820px; border-top:1px solid #d5dad6; padding:18px 0; }
    .fb-faq .q { font-weight:700; color:var(--forest-dark); margin-bottom:6px; }
    .fb-faq .a { font-size:14.5px; line-height:1.9; color:#4b5563; }
    .fb-notes { background:#f1f4f2; } .fb-notes .fb-h2 { font-size:20px; margin-bottom:14px; } .fb-notes .fb-list { font-size:13px; }
    .fb-rel { display:grid; grid-template-columns:repeat(3,1fr); gap:0 32px; }
    .fb-rel a { border-top:3px solid var(--forest-dark); padding:14px 0; font-weight:700; color:var(--forest-dark); }
    .fb-rel a:hover { color:var(--shu); border-color:var(--shu); }
    @media (max-width:980px){ .fb-grid.fb-two { grid-template-columns:repeat(2,1fr); gap:52px 32px; } .fb-store { grid-template-columns:1fr; } }
    @media (max-width:820px){ .fb-grid { grid-template-columns:repeat(2,1fr); } .fb-intro { grid-template-columns:1fr; gap:28px; } }
    @media (max-width:600px){
      .fb-wrap { padding:52px 20px; } .fb-intro { padding-top:32px; padding-bottom:0; } .fb-pre { padding-bottom:0; }
      .fb-hero { height:58vh; min-height:400px; max-height:480px; } .fb-noren { right:20px; width:112px; } .fb-noren h1 { font-size:46px; } .fb-noren h1 span { line-height:1.7; }
      .fb-h2 { font-size:23px; margin-bottom:24px; } .fb-h2 span { display:block; margin:4px 0 0; font-size:12.5px; }
      .fb-grid, .fb-grid.fb-two { grid-template-columns:1fr; gap:44px; }
      .fb-card { grid-template-columns:42% 1fr; grid-template-rows:none; column-gap:16px; }
      .fb-head { padding-top:0; } .fb-price { font-size:29px; } .fb-card h3 { font-size:16px; }
      .fb-body, .fb-btn { grid-column:1 / -1; }
      .fb-table small { font-size:11.5px; } .fb-rel { grid-template-columns:1fr; }
    }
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

<section class="hero fb-hero">
  <img src="images/chisan-onga-play-5.webp" alt="イメージ写真（福岡県のチサンカントリークラブ遠賀・編集部撮影）" fetchpriority="high">
  <div class="fb-noren"><h1>ゴルフの福袋<br><span>二〇二七年 新春</span></h1></div>
</section>

<section>
  <div class="fb-wrap fb-intro">
    <p>いま楽天市場で買えるゴルフウェアの福袋{len(ITEMS)}点を、中身・サイズ・届く時期で比べました。福岡のゴルフ5とつるやゴルフで買える店頭の福袋もまとめています。<small>{CHECKED}に価格と在庫を確認</small></p>
    <nav class="fb-jump" aria-label="ページ内の移動">
      <a href="#men">メンズ<span>{len(men)}点</span></a>
      <a href="#women">レディース<span>{len(women)}点</span></a>
      <a href="#store">福岡の店頭<span>ゴルフ5・つるや</span></a>
    </nav>
  </div>
</section>

<section>
  <div class="fb-wrap fb-pre">
    <h2 class="fb-h2">福袋を買う前に見ておきたいこと</h2>
    <ul class="fb-list">
      <li><strong>失敗したくないなら「中身がわかる」福袋。</strong>入っている服の種類が商品ページに書かれています。「中身はおまかせ」は、何が届くかを楽しみたい人向きです。</li>
      <li><strong>サイズは商品ページの表で確認。</strong>返品・交換を受けない福袋がほとんどです。同じLでも、ブランドによって寸法が違います。</li>
      <li><strong>初打ちで着るなら、届く時期を見る。</strong>年末は発送を休むショップもあるので、早めの注文が安心です。</li>
    </ul>
  </div>
</section>

<section id="men">
  <div class="fb-wrap">
    <h2 class="fb-h2">メンズの福袋<span>{len(men)}点・中身がわかるものから価格順</span></h2>
    <div class="fb-grid">
{nl.join(card(x) for x in men)}
    </div>
  </div>
</section>

<section id="women">
  <div class="fb-wrap" style="padding-top:0;">
    <h2 class="fb-h2">レディースの福袋<span>{len(women)}点・中身がわかるものから価格順</span></h2>
    <div class="fb-grid fb-two">
{nl.join(card(x) for x in women)}
    </div>
    <a class="fb-more" href="{search_url('ゴルフ 福袋 2027')}" {REL}>楽天市場でほかのゴルフ福袋を探す</a>
  </div>
</section>

<section id="store" class="fb-g5">
  <div class="fb-wrap">
    <h2 class="fb-h2">ゴルフ5の店頭福袋<span>福岡県内8店・1月1日（金）10時から</span></h2>
    <p class="fb-g5l">ウェアの福袋が全部で11種類あり、店によって置いている種類が違います。福袋はお一人様1つまでです。混み具合によっては、整理券の配布や入場制限があります。割引券は使えません。</p>
    <div class="fb-tw"><table class="fb-gt">
      <thead><tr><th>福袋</th><th>価格（税込）</th><th>中身</th><th>売る店</th></tr></thead>
      <tbody>{g5_bags}</tbody>
    </table></div>
    <h3 class="fb-h3">福岡県内の8店（店名を押すと、その店のチラシが開きます）</h3>
    <ul class="fb-gs">{g5_shops}</ul>
    <p class="fb-g5n">出典：<a href="{G5_URL}" target="_blank" rel="noopener">ゴルフ5 2027年福袋</a>（{CHECKED}確認）。種類は予告なく変わることがあり、店によってはないサイズもあります。</p>
  </div>
</section>

<section class="fb-dark">
  <div class="fb-wrap">
    <h2 class="fb-h2">つるやゴルフのボール福袋<span style="color:rgba(255,255,255,.8)">福岡県内6店・1月2日（土）10時から</span></h2>
    <div class="fb-store">
      <div>
        <div class="fb-990">990<span>円</span></div>
        <p><strong>つるやゴルフの初売り　1月2日（土）〜11日（月・祝）、あさ10時から</strong></p>
        <p>有名メーカーの新品ボール10球が入って税込990円（メーカー希望小売価格で3,000〜6,000円相当）。ボールの種類は選べず、お一人様（一家族様）1袋まで。数量限定で、オンラインショップは対象外です。混雑によっては開店を早める場合があります。</p>
        <p class="fb-src">出典：<a href="https://www.tsuruyagolf.co.jp/sale/270102/" target="_blank" rel="noopener">つるやゴルフの初売り2027</a>、<a href="https://www.tsuruyagolf.co.jp/shop/" target="_blank" rel="noopener">店舗情報</a>（{CHECKED}確認）</p>
      </div>
      <div>
        <table class="fb-table">
          <thead><tr><th>福岡県内の6店</th><th>1月2日・3日</th><th>電話</th></tr></thead>
          <tbody>{shop_rows}</tbody>
        </table>
        <p style="margin-top:16px;">6店とも12月30日〜1月1日は休みです。店ごとの福袋の数は公表されていないので、行く前に電話で確認すると確実です。</p>
      </div>
    </div>
  </div>
</section>

<section>
  <div class="fb-wrap fb-pre">
    <h2 class="fb-h2">福袋の服をコースで着るときの注意</h2>
    <ul class="fb-list">
      <li>襟やハイネックのあるトップスを1枚用意しておくと、服装の決まりがあるコースでも合わせやすくなります。決まりはコースごとに違うので、<a href="golf-dresscode.html">ゴルフのドレスコード</a>も見ておくと安心です。</li>
      <li>中綿の上下は、寒い朝の練習やカート移動で活躍します。暑くなったら脱げるように、中に着るものも考えておくと快適です。福岡の月別の気温は<a href="golf-wear.html">ゴルフウェアの選び方</a>にまとめています。</li>
      <li>初打ちの予約がまだなら、<a href="book-fukuoka-yearend.html">年末年始に予約できる福岡のゴルフ場</a>から探せます。</li>
    </ul>
  </div>
</section>

<section>
  <div class="fb-wrap">
    <h2 class="fb-h2">よくある質問</h2>
    {faq_html}
  </div>
</section>

<section class="fb-notes">
  <div class="fb-wrap" style="padding-top:40px;padding-bottom:40px;">
    <h2 class="fb-h2">掲載している情報について</h2>
    <ul class="fb-list">
      <li>価格・中身・在庫・発送は、{CHECKED}に各商品ページで確認したものです。福袋は早くなくなることがあるので、注文前に商品ページで最新の内容を見てください。</li>
      <li>「総額◯円相当」は、ショップが商品ページに書いている金額です。当サイトで計算したものではありません。</li>
      <li>編集部が実際に買って試した福袋ではありません。商品ページの情報を比べて選んでいます。</li>
      <li>楽天市場へのリンクはアフィリエイト広告です。価格はすべて税込です。</li>
    </ul>
  </div>
</section>

<section>
  <div class="fb-wrap fb-rel">
    <a href="book-fukuoka-yearend.html">年末年始に予約できるゴルフ場</a>
    <a href="golf-wear.html">ゴルフウェアの選び方と冬の服装</a>
    <a href="golfwear-brands.html">人気のゴルフウェアブランド</a>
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
