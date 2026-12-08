#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「脇田温泉 × WAKAMIYA」ページ onsen-wakita-wakamiya.html を作る (日本語のみ・2026-12-01)。
  きっかけ: 温泉ページ (book-fukuoka-onsen.html) のクリックが多く、オーナーが温泉地別のページを提案。
            脇田温泉は WAKAMIYA から車で約6分で、温泉ページで紹介したコースから最も近い温泉地。
  載せる事実 (2026-12-01 確認):
    宿 5軒: 楽天トラベル 脇田温泉 OK01120 の掲載 (宿名・評価・件数・最安料金) と各宿ページ (住所・お風呂の説明)
      宮若虎の湯 183533 / 楠水閣 14607 / ルートイングランティア福岡宮若 75193 / HOTEL Tsmart 196360 / 古民家煉り 183098
    脇田温泉の説明・楠水閣の施設・GROCERIA・ドリームホープ若宮: 福岡県の公式観光サイト クロスロードふくおか
      https://www.crossroadfukuoka.jp/feature/wakita_onsen (同ページの情報は 2026年1月時点)
    WAKAMIYA: 公式サイト (高低差30m未満・池・ドッグレッグ・若宮ICより15分・福岡ICより35分・住所・電話)
              じゃらん料金は course-wakamiya.html と同じ (2026年11月20日時点) / 楽天GORA評価は 12/1 確認
    車の所要時間: Googleマップの経路検索 (WAKAMIYA 宮若市乙野1121 → 各宿の住所・2026-12-01)
  見送り: 楽天の「日帰り・デイユース」表示は全宿に出るメニュー項目のため、日帰り入浴は県公式で確認できた楠水閣だけ書く
          Tsmart の泉質は楽天ページで空欄 → 書かない
Usage: python scripts/build_wakita_wakamiya_page_2026_12.py [--apply]
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
OUT = "onsen-wakita-wakamiya.html"
URL = "https://fukuoka-golf-guide.com/" + OUT
CHECKED = "2026年12月1日"
PREF = "https://www.crossroadfukuoka.jp/feature/wakita_onsen"


def rakuten(target):
    enc = target.replace(":", "%253A").replace("/", "%252F")
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U"
            f"%3Fpc%3D{enc}%26m%3D{enc}")


def hotel(hid):
    return rakuten(f"https://travel.rakuten.co.jp/HOTEL/{hid}/{hid}.html")


ONSEN_LIST = rakuten("https://travel.rakuten.co.jp/onsen/fukuoka/OK01120.html")
GORA = rakuten("https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/400051")
JALAN = "https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc02341%2F"

# (宿名, 楽天ID, 住所, 車, 評価, 件数, 最安(税込), [説明], 出典メモ)
INNS = [
    ("古民家煉り", 183098, "宮若市乙野667-3", "約2分", "4.43", "19", "32,350",
     ["古民家の離れが全6棟。どの棟も大人2名専用です。",
      "全室に、源泉掛け流しの脇田温泉の浴室が付いています。"],
     "楽天トラベルの宿紹介"),
    ("宮若虎の湯", 183533, "宮若市乙野644-2", "約3分", "4.36", "541", "18,850",
     ["全44室すべてに、専用の源泉掛け流しの温泉が付いています。",
      "レストランや温泉施設と一体になった複合宿泊施設「宮若温泉郷」の宿です。"],
     "楽天トラベルの宿紹介"),
    ("HOTEL Tsmart", 196360, "宮若市湯原1401-4", "約5分", "4.17", "91", "4,730",
     ["2025年4月7日に開業した、トライアルが運営するビジネスホテル。",
      "大浴場が温泉で、家族風呂もあります。5軒の中でいちばん安く泊まれます。"],
     "楽天トラベルの宿紹介"),
    ("脇田温泉 楠水閣", 14607, "宮若市脇田507", "約6分", "4.31", "468", "10,500",
     ["犬鳴川のそばの宿。大浴場は内湯2・露天2、貸切風呂が7つあり、敷地内の温泉施設「湯乃禅の里」とあわせて湯めぐりができます。",
      "泉質はアルカリ性単純温泉。チェックイン15:00・チェックアウト10:00。日帰り入浴もできます。"],
     "福岡県の公式観光サイト（2026年1月時点の情報）"),
    ("ルートイングランティア福岡宮若 －脇田温泉－", 75193, "宮若市脇田778-1", "約6分", "4.16", "405", "8,800",
     ["地下1,000mの源泉のお湯を使った、かけ流しの天然温泉。",
      "露天風呂・サウナ・つぼ風呂・洞窟風呂・岩盤浴など、男女あわせて8種類のお風呂があります。泉質はアルカリ単純泉。"],
     "楽天トラベルの宿紹介"),
]

FAQ = [
    ("脇田温泉はどんな温泉ですか？",
     "福岡県宮若市、犬鳴峠のふもとにある温泉地で、奈良時代に開湯したと伝わります。泉質はアルカリ性単純泉で、無色透明で適度なぬめりがあります（福岡県の公式観光サイト「クロスロードふくおか」）。"),
    ("WAKAMIYA からいちばん近い脇田温泉の宿は？",
     "Googleマップの経路検索（2026年12月1日）では、古民家煉りが車で約2分、宮若虎の湯が約3分、HOTEL Tsmart が約5分、楠水閣とルートイングランティア福岡宮若が約6分です。"),
    ("ゴルフのあと、泊まらずに温泉だけ入れますか？",
     "楠水閣は日帰り入浴ができます（福岡県の公式観光サイト・2026年1月時点の情報）。料金と受付時間は、行く前に宿に確認してください。"),
    ("安く泊まるならどの宿ですか？",
     "楽天トラベルの最安料金（2026年12月1日時点・税込）では、HOTEL Tsmart の4,730円〜がいちばん安く、ルートイングランティア福岡宮若が8,800円〜、楠水閣が10,500円〜です。料金は日付とプランで変わります。"),
    ("WAKAMIYA はどんなコースですか？",
     "宮若市の18ホールのゴルフ場で、コース内の高低差は30m未満のフラットなコースです。池が巧みに配置され、初心者から上級者まで楽しめると公式サイトで紹介されています。九州自動車道の若宮ICから15分、福岡ICから35分です（公式サイト）。"),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def head(template):
    i = template.find("  <!-- Google Analytics -->")
    j = template.find("</style>", i) + len("</style>")
    common = template[i:j]
    desc = ("宮若市の脇田温泉と、車で2〜6分のゴルフ場 トライアルゴルフ＆リゾート WAKAMIYA。温泉宿5軒（古民家煉り・宮若虎の湯・HOTEL Tsmart・楠水閣・ルートイン）の"
            "お風呂・料金・コースからの距離と、ゴルフ＋温泉1泊2日の過ごし方をまとめました（2026年12月1日確認）。")
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "福岡ゴルフ場ガイド", "item": "https://fukuoka-golf-guide.com/"},
        {"@type": "ListItem", "position": 2, "name": "福岡ゴルフ 1泊2日・温泉プラン", "item": "https://fukuoka-golf-guide.com/book-fukuoka-onsen.html"},
        {"@type": "ListItem", "position": 3, "name": "脇田温泉 × WAKAMIYA", "item": URL}]}
    art = {"@context": "https://schema.org", "@type": "Article",
           "headline": "脇田温泉とWAKAMIYAでゴルフ＋温泉 1泊2日",
           "description": desc, "datePublished": "2026-12-01", "dateModified": "2026-12-01", "inLanguage": "ja",
           "mainEntityOfPage": URL, "image": "https://fukuoka-golf-guide.com/images/kaho-play-1.webp",
           "author": {"@type": "Organization", "name": "福岡ゴルフ場ガイド編集部", "url": "https://fukuoka-golf-guide.com/"},
           "publisher": {"@type": "Organization", "name": "福岡ゴルフ場ガイド", "url": "https://fukuoka-golf-guide.com/"}}
    ld = "\n".join(f'  <script type="application/ld+json">\n  {json.dumps(x, ensure_ascii=False)}\n  </script>' for x in (bc, art, faq_ld))
    return f"""<!DOCTYPE html>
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
  <title>脇田温泉の宿5軒とWAKAMIYAでゴルフ＋温泉1泊2日｜コースから車で2〜6分【宮若市・2026年版】</title>
  <link rel="canonical" href="{URL}" />
  <link rel="alternate" hreflang="ja" href="{URL}">
  <link rel="alternate" hreflang="x-default" href="{URL}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="{URL}">
  <meta property="og:site_name" content="福岡ゴルフ場ガイド">
  <meta property="og:title" content="脇田温泉 × WAKAMIYA ｜ゴルフ＋温泉 1泊2日">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/kaho-play-1.webp">
{ld}

{common}

  <style>
    .wk-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr)); gap:16px; }}
    .wk-card {{ background:#fff; border:1px solid var(--line); border-radius:16px; padding:20px 20px 18px; display:flex; flex-direction:column; }}
    .wk-name {{ font-family:var(--serif); font-weight:700; font-size:18px; color:var(--forest-dark); margin-bottom:4px; }}
    .wk-meta {{ font-size:12.5px; color:var(--muted); line-height:1.7; }}
    .wk-drive {{ display:inline-block; background:var(--ocean-pale); color:var(--ocean-dark); font-weight:700; font-size:12.5px; border-radius:999px; padding:3px 10px; margin:8px 0 2px; }}
    .wk-facts {{ font-size:14px; line-height:1.8; padding-left:18px; margin:8px 0 10px; color:var(--charcoal); flex:1; }}
    .wk-price {{ font-size:13.5px; margin:0 0 12px; }}
    .wk-price strong {{ font-family:var(--num); color:var(--orange-dark); font-size:17px; }}
    .wk-src {{ font-size:11.5px; color:var(--muted); margin:0 0 10px; }}
    .wk-btn {{ display:block; text-align:center; color:#fff; font-weight:700; font-size:14px; padding:11px 12px; border-radius:10px; background:linear-gradient(135deg,#c81d1d,#8f0000); }}
    .wk-btns {{ display:flex; gap:10px; flex-wrap:wrap; margin-top:18px; max-width:620px; }}
    .wk-btns a {{ flex:1; min-width:180px; text-align:center; color:#fff; font-weight:700; font-size:14px; padding:12px 14px; border-radius:10px; }}
    .wk-jal {{ background:linear-gradient(135deg,var(--orange),var(--orange-dark)); }}
    .wk-rak {{ background:linear-gradient(135deg,#c81d1d,#8f0000); }}
    .wk-tablewrap {{ overflow-x:auto; max-width:1000px; }}
    .wk-table {{ border-collapse:collapse; width:100%; min-width:640px; font-size:13.5px; background:#fff; }}
    .wk-table th, .wk-table td {{ border:1px solid var(--line); padding:9px 10px; text-align:left; vertical-align:top; }}
    .wk-table th {{ background:#f3efe6; font-weight:700; white-space:nowrap; }}
    .wk-table td.num {{ font-family:var(--num); white-space:nowrap; }}
    .wk-list {{ font-size:14px; line-height:1.9; max-width:820px; padding-left:20px; }}
  </style>
</head>
"""


def body():
    o = []
    o.append('<body>')
    o.append('<style>.ad-disclosure{background:#f4f1ea;color:#555;font-size:11.5px;line-height:1.6;padding:8px 16px;text-align:center;border-bottom:1px solid #e3ddcf;font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP",sans-serif;}.ad-disclosure strong{color:#333;}.ad-disclosure a{color:#555;text-decoration:underline;}body>.back-link,body>.lang-switcher{top:46px;}@media (max-width:900px){.ad-disclosure{font-size:11px;padding:7px 12px;}.ad-disclosure .ad-d-long{display:none;}body>.back-link,body>.lang-switcher{position:absolute;}}</style>')
    o.append('<div class="ad-disclosure" role="note"><strong>【PR】</strong>本ページはアフィリエイト広告を含みます。<span class="ad-d-long">掲載している予約サイト等のリンクから予約・購入されると、当サイトに報酬が支払われる場合があります。</span><a href="editorial-policy.html">詳しく</a></div>')
    o.append('')
    o.append('<a href="/" class="back-link">← Top</a>')
    o.append('')
    o.append('<section class="hero">')
    o.append('  <img class="hero-photo" src="images/kaho-play-1.webp" alt="イメージ写真（かほゴルフクラブ・編集部撮影。脇田温泉・WAKAMIYA の写真ではありません）" fetchpriority="high">')
    o.append('  <div class="hero-img"></div>')
    o.append('  <div class="hero-inner">')
    o.append('    <div class="hero-eyebrow">— Wakita Onsen × WAKAMIYA</div>')
    o.append('    <h1 class="hero-title">WAKAMIYA でゴルフ、<br>脇田温泉で一泊。</h1>')
    o.append('    <p class="hero-sub">宮若市のトライアルゴルフ＆リゾート WAKAMIYA から、脇田温泉の宿までは車で2〜6分。プレーのあとすぐ温泉に入れる組み合わせです。宿5軒のお風呂と料金を、楽天トラベルと福岡県の公式観光サイトで確かめてまとめました。</p>')
    o.append('    <div class="hero-badges">')
    o.append('      <span class="hero-badge">🚗 コースから宿まで車で2〜6分</span>')
    o.append('      <span class="hero-badge">♨️ アルカリ性単純泉</span>')
    o.append(f'      <span class="hero-badge">📅 {CHECKED}確認</span>')
    o.append('    </div>')
    o.append('  </div>')
    o.append('</section>')
    o.append('')
    # 一覧表
    o.append('<section class="section">')
    o.append('  <div class="sec-eyebrow">— At a Glance</div>')
    o.append('  <h2 class="sec-title">脇田温泉の宿 5軒を、ひと目で。</h2>')
    o.append(f'  <p class="sec-desc">楽天トラベルの「脇田温泉」に載っている宿は5軒です（{CHECKED}時点）。車の時間は WAKAMIYA（宮若市乙野1121）から各宿の住所までの Googleマップの経路検索で、料金は楽天トラベルに出ている最安の目安（税込）です。日付・人数・プランで変わります。</p>')
    o.append('  <div class="wk-tablewrap"><table class="wk-table"><thead><tr><th>宿</th><th>WAKAMIYAから</th><th>お風呂</th><th>楽天の評価</th><th>最安の目安</th></tr></thead><tbody>')
    baths = {"古民家煉り": "全室に源泉掛け流しの浴室", "宮若虎の湯": "全44室に源泉掛け流しの温泉",
             "HOTEL Tsmart": "温泉の大浴場・家族風呂", "脇田温泉 楠水閣": "大浴場・露天・貸切7・湯乃禅の里",
             "ルートイングランティア福岡宮若 －脇田温泉－": "かけ流しの天然温泉・8種類のお風呂"}
    for n, hid, addr, drive, rate, cnt, price, facts, srcmemo in INNS:
        o.append(f'    <tr><td><a href="#inn-{hid}" style="color:var(--ocean-dark);font-weight:700;">{esc(n)}</a></td><td class="num">車で{drive}</td><td>{baths[n]}</td><td class="num">{rate}（{cnt}件）</td><td class="num">¥{price}〜</td></tr>')
    o.append('  </tbody></table></div>')
    o.append(f'  <div class="wk-btns"><a href="{ONSEN_LIST}" class="wk-rak" target="_blank" rel="nofollow sponsored noopener">🏨 楽天トラベルで脇田温泉の宿を比べる →</a></div>')
    o.append('</section>')
    o.append('')
    # 脇田温泉とは
    o.append('<section class="section section-pale">')
    o.append('  <div class="sec-eyebrow">— About Wakita Onsen</div>')
    o.append('  <h2 class="sec-title">脇田温泉って、どんな温泉？</h2>')
    o.append('  <div class="prose">')
    o.append('    <p>脇田温泉は、宮若市の<strong>犬鳴峠のふもと</strong>にある温泉地です。<strong>奈良時代に開湯したと伝わる</strong>古い温泉で、福岡市内から車で約40分。春の桜、夏のホタル、秋の紅葉、冬の雪景色と、季節ごとの景色が楽しめます。</p>')
    o.append('    <p>泉質は<strong>アルカリ性単純泉</strong>。無色透明で、適度なぬめりがあり、「美肌の湯」とも呼ばれています。</p>')
    o.append(f'    <p style="font-size:13px;color:var(--muted);">出典：福岡県の公式観光サイト <a href="{PREF}" target="_blank" rel="noopener">クロスロードふくおか「脇田温泉」</a>（同ページの情報は2026年1月時点）</p>')
    o.append('  </div>')
    o.append('</section>')
    o.append('')
    # 宿カード
    o.append('<section class="section">')
    o.append('  <div class="sec-eyebrow">— Where to Stay</div>')
    o.append('  <h2 class="sec-title">コースから近い順に、5軒。</h2>')
    o.append('  <p class="sec-desc">住所とお風呂の説明は、楽天トラベルの各宿のページ（楠水閣は福岡県の公式観光サイト）から。評価と料金は楽天トラベルの表示です。</p>')
    o.append('  <div class="wk-grid">')
    for n, hid, addr, drive, rate, cnt, price, facts, srcmemo in INNS:
        o.append(f'    <div class="wk-card" id="inn-{hid}">')
        o.append(f'      <div class="wk-name">♨️ {esc(n)}</div>')
        o.append(f'      <div class="wk-meta">{addr} ／ 楽天トラベルの評価 {rate}（{cnt}件）</div>')
        o.append(f'      <div><span class="wk-drive">⛳ WAKAMIYA から車で{drive}</span></div>')
        o.append('      <ul class="wk-facts">' + "".join(f"<li>{esc(f)}</li>" for f in facts) + '</ul>')
        o.append(f'      <p class="wk-price">楽天トラベルの最安 <strong>¥{price}〜</strong>（税込・{CHECKED}時点）</p>')
        o.append(f'      <p class="wk-src">お風呂の説明の出典：{srcmemo}</p>')
        o.append(f'      <a href="{hotel(hid)}" class="wk-btn" target="_blank" rel="nofollow sponsored noopener">🏨 楽天トラベルで{esc(n.split(" －")[0])}の空室を見る →</a>')
        o.append('    </div>')
    o.append('  </div>')
    o.append('</section>')
    o.append('')
    # WAKAMIYA
    o.append('<section class="section section-warm">')
    o.append('  <div class="sec-eyebrow">— The Course</div>')
    o.append('  <h2 class="sec-title">トライアルゴルフ＆リゾート WAKAMIYA。</h2>')
    o.append('  <div class="prose">')
    o.append('    <p>宮若市乙野の18ホールのゴルフ場です。公式サイトによると、コース内の<strong>高低差は30m未満のフラットなコース</strong>で、池が巧みに配置され、ドッグレッグのホールでは戦略性が試されます。初心者から上級者まで楽しめるコースと紹介されています。</p>')
    o.append('    <p>車では、九州自動車道の<strong>福岡ICから35分</strong>、北九州方面からは<strong>若宮ICから15分</strong>（公式サイト）。じゃらんゴルフ・楽天GORA のどちらでも予約でき、楽天GORAの評価は4.2（2,860件・2026年12月1日時点）です。</p>')
    o.append('    <p>料金の目安は、じゃらんゴルフの18ホール最安で<strong>平日¥12,000〜・土日祝¥16,500〜</strong>（2026年11月20日時点・税込総額）。日付とプランで変わるので、予約サイトで確かめてください。</p>')
    o.append('    <p><a href="course-wakamiya.html">WAKAMIYA のコース詳細・料金のページ</a> ／ <a href="access-wakamiya.html">アクセスのページ</a></p>')
    o.append('  </div>')
    o.append(f'  <div class="wk-btns"><a href="{JALAN}" class="wk-jal" target="_blank" rel="nofollow sponsored noopener">📅 じゃらんゴルフで予約 →</a><a href="{GORA}" class="wk-rak" target="_blank" rel="nofollow sponsored noopener">🏌️ 楽天GORAで予約 →</a></div>')
    o.append('</section>')
    o.append('')
    # 過ごし方
    o.append('<section class="section">')
    o.append('  <div class="sec-eyebrow">— 1 Night, 2 Days</div>')
    o.append('  <h2 class="sec-title">ゴルフ＋温泉の、1泊2日。</h2>')
    o.append('  <div class="step-list">')
    o.append('    <div class="step-item"><div class="step-title">1日目：WAKAMIYA で18ホール</div><div class="step-body"><p>福岡市内からは九州自動車道の福岡ICから約35分。プレーのあとは、宿まで車で2〜6分。移動に時間をとられず、すぐ温泉に入れます。</p></div></div>')
    o.append('    <div class="step-item"><div class="step-title">1日目の夜：脇田温泉に泊まる</div><div class="step-body"><p>部屋の温泉でゆっくりしたいなら、全室に温泉が付く<strong>古民家煉り・宮若虎の湯</strong>。いろいろなお風呂をめぐりたいなら、湯めぐりができる<strong>楠水閣</strong>や8種類のお風呂がある<strong>ルートイン</strong>。安く泊まるなら<strong>HOTEL Tsmart</strong>です。</p></div></div>')
    o.append('    <div class="step-item"><div class="step-title">2日目：地元の店に寄って帰る</div><div class="step-body"><p>脇田には、宮若産の食材を使うフードコートとパンの店「GROCERIA 脇田店」（9:00〜LO20:00・休みなし）や、野菜と特産品の直売所「ドリームホープ若宮」（9:00〜17:00・休みなし）があります（福岡県の公式観光サイト・2026年1月時点）。もう1ラウンドするなら、同じ宮若市には <a href="course-classic.html" style="color:var(--ocean);font-weight:600;">ザ・クラシックGC</a> もあります。</p></div></div>')
    o.append('  </div>')
    o.append('  <p style="font-size:12.5px;color:var(--muted);margin-top:16px;">※ 宿のチェックイン時刻は宿によって違います（楠水閣は15:00）。お店の営業時間は変わることがあるので、行く前に確かめてください。</p>')
    o.append('</section>')
    o.append('')
    # FAQ
    o.append('<section class="section section-pale">')
    o.append('  <div class="sec-eyebrow">— FAQ</div>')
    o.append('  <h2 class="sec-title">よくある質問。</h2>')
    o.append('  <div class="faq-list">')
    for q, a in FAQ:
        o.append(f'    <div class="faq-item"><p class="faq-q">{q}</p><p class="faq-a">{a}</p></div>')
    o.append('  </div>')
    o.append('</section>')
    o.append('')
    # Notes
    o.append('<section class="section">')
    o.append('  <div class="sec-eyebrow">— Notes</div>')
    o.append('  <h2 class="sec-title">情報について。</h2>')
    o.append('  <ul class="wk-list">')
    o.append(f'    <li>宿の一覧・評価・最安料金は、{CHECKED}に楽天トラベルの「脇田温泉」のページと各宿のページで確認したものです。料金は最安の目安で、日付・人数・プランで変わります。</li>')
    o.append(f'    <li>車の所要時間は、{CHECKED}に Googleマップの経路検索で WAKAMIYA の住所（宮若市乙野1121）から各宿の住所までを調べたものです。道路状況で変わります。</li>')
    o.append('    <li>脇田温泉の説明・楠水閣の施設・周辺のお店は、福岡県の公式観光サイト「クロスロードふくおか」（2026年1月時点の情報）によります。</li>')
    o.append('    <li>WAKAMIYA のコースの説明とアクセスは公式サイト、料金はじゃらんゴルフ（2026年11月20日時点）、評価は楽天GORA（2026年12月1日時点）です。</li>')
    o.append('  </ul>')
    o.append('</section>')
    o.append('')
    o.append('<section class="section section-warm">')
    o.append('  <div class="sec-eyebrow">— Related Pages</div>')
    o.append('  <h2 class="sec-title">関連ページ。</h2>')
    o.append('  <div class="related-grid">')
    o.append('    <a href="book-fukuoka-onsen.html" class="related-card"><span class="related-name">♨️ 福岡ゴルフ 1泊2日・温泉プラン 5選</span><span class="related-arrow">→</span></a>')
    o.append('    <a href="course-wakamiya.html" class="related-card"><span class="related-name">⛳ WAKAMIYA のコース詳細</span><span class="related-arrow">→</span></a>')
    o.append('    <a href="area-kitakyushu.html" class="related-card"><span class="related-name">🗺 北九州・宗像エリアのゴルフ場</span><span class="related-arrow">→</span></a>')
    o.append('    <a href="/" class="related-card"><span class="related-name">🏠 福岡の全50コースを比べる</span><span class="related-arrow">→</span></a>')
    o.append('  </div>')
    o.append('</section>')
    o.append('')
    o.append('<footer>')
    o.append('  ⛳ 福岡ゴルフ場ガイド ｜ Fukuoka Golf Guide<br>')
    o.append('  <small><a href="/">トップへ戻る</a></small>')
    o.append('  <!-- privacy-link-v1 --><div style="margin-top:6px;"><small><a href="privacy.html">プライバシーポリシー</a></small></div>')
    o.append('</footer>')
    o.append('')
    o.append('<button id="btt" onclick="window.scrollTo({top:0,behavior:\'smooth\'})" aria-label="トップに戻る">▲</button>')
    o.append('')
    o.append('<script>')
    o.append('  (function(){')
    o.append("    var btn = document.getElementById('btt');")
    o.append("    window.addEventListener('scroll', function(){ btn.classList.toggle('show', window.scrollY > 400); }, {passive:true});")
    o.append('  })();')
    o.append('</script>')
    o.append('')
    o.append('<!-- site-search-v1 --><script src="site-search.js" defer></script>')
    o.append('</body>')
    o.append('</html>')
    return "\n".join(o) + "\n"


tpl = open(os.path.join(ROOTS[0], "shortcourse-fukuoka.html"), "rb").read().decode("utf-8").replace("\r\n", "\n")
html = head(tpl) + body()
assert "G-PENH0Z4VT7" in html
for root in ROOTS:
    p = os.path.join(root, OUT)
    st = "same" if os.path.exists(p) and open(p, "rb").read().decode("utf-8").replace("\r\n", "\n") == html else ("update" if os.path.exists(p) else "create")
    print(root[-6:], OUT, st, len(html), "chars", html.count("rpx.a8.net"), "rakuten links", html.count("px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM"), "jalan")
    if APPLY and st != "same":
        open(p, "wb").write(html.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
