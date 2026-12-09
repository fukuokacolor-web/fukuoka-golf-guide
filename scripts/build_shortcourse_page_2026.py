#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「福岡のショートコース・9ホールのゴルフ場」ページ shortcourse-fukuoka.html を作る (日本語のみ・2026-11-29)。
  きっかけ: GSC 28日で hub-beginner に「福岡 ショートコース」系の検索が集まっていた (68+55+48+41+26+25+21+21… 表示・7〜10位)。
  載せる事実は公式サイト・自治体・じゃらん・楽天GORAで確認したものだけ (2026-11-29)。
    ララヒルズ油山: course-aburayama.html (11/14 確認) + 楽天GORA c_id 520392 (gora_floor 11/29)
    大岳ショートコース: otake-golf.com (料金 /fee/・予約なしのフリースタート・1人でも可・住所)
    富士カントリー倶楽部: 田川市の公式サイト (kiji00331) の紹介のみ → ホール数・料金は未確認と明記
    秋月カントリークラブ: akizuki-cc.jp (9ホール×2グリーン・完全セルフ・料金表・天神から約45分) + じゃらん gc02320 (住所・甘木IC) + 楽天 6791
    不知火ゴルフ場: shiranuigolf.com (9ホールでOUT/INのティーとグリーンが別・5,976ヤード・住所) + じゃらん gc02316 (南関IC) + 楽天 6805
    オレンジゴルフ前原: orangegolf.official.ec (パー3の3ホール・周回料金・1ホール閉鎖中・住所)
    アメリカンゴルフ宗像店: americangolf.jp/tenpo/munakata/ (アプローチコース 練習グリーン6ホール・時間料金・住所)
  見送り: 小嶺ゴルフパーク (公式サイトが開けず未確認)・みのしまゴルフクラブ (公式サイトが見つからない)
Usage: python scripts/build_shortcourse_page_2026.py [--apply]
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
R0 = ROOTS[0]
OUT = "shortcourse-fukuoka.html"
C = os.path.join(R0, "scripts", ".cache")
JF = json.load(open(os.path.join(C, "jalan_floor.json"), encoding="utf-8"))
GF = json.load(open(os.path.join(C, "gora_floor.json"), encoding="utf-8"))
CHECKED_JA = "2026年11月29日"


def jalan_url(jid):
    return f"https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc{jid}%2F"


def rakuten_url(cid):
    u = f"https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


def floor(jid, cid):
    res = {}
    for k in ("weekday", "weekend"):
        c = []
        if jid and JF.get(jid, {}).get(k):
            c.append(JF[jid][k]["total"])
        if cid and GF.get(cid, {}).get(k):
            c.append(GF[cid][k]["total"])
        res[k] = min(c) if c else None
    return res


def yen(v):
    return f"¥{v:,}"


def src(url, label):
    return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'


def btns(jid, cid):
    b = ""
    if cid:
        b += f'<a href="{rakuten_url(cid)}" class="sn-btn sn-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORAで予約</a>'
    if jid:
        b += f'<a href="{jalan_url(jid)}" class="sn-btn sn-jal" target="_blank" rel="nofollow sponsored noopener">じゃらんで予約</a>'
    return f'<div class="sn-btns">{b}</div>' if b else ""


def card(name, meta, facts, price, buttons="", detail=""):
    li = "".join(f"<li>{f}</li>" for f in facts)
    return (f'<div class="sn-card"><div class="sn-name">{name}{detail}</div><div class="sn-meta">{meta}</div>'
            f'<ul class="sn-facts">{li}</ul>' + (f'<div class="sn-price">{price}</div>' if price else "") + buttons + "</div>")


ab = floor(None, "520392")
ak = floor("02320", "6791")
sh = floor("02316", "6805")
assert ab["weekend"] and ak["weekday"] and sh["weekday"], (ab, ak, sh)

OTAKE = src("https://otake-golf.com/fee/", "公式の料金表")
SHORT = [
    card("ララヒルズ油山（旧 油山ゴルフクラブ）", "福岡市城南区東油山｜10ホール・2グリーン",
         ["10ホールと、2周する20ホールで回れます。",
          "平日は予約なしの受付順、土日祝は楽天GORAで予約できます（2026年11月の確認）。",
          "2026年9月から乗用カートを使えるようになりました。"],
         f"土日祝 10ホール <strong>{yen(ab['weekend'])}〜</strong>（楽天GORA・歩き・税込総額）",
         btns(None, "520392"), ' <a href="course-aburayama.html" class="sn-more">コース詳細 →</a>'),
    card("大岳ショートコース", "福岡市東区大岳4-3-1｜9ホール",
         ["予約なしのフリースタートで、1人でも回れます（公式サイト）。",
          "ビジターは平日 9ホール3,300円・18ホール4,730円・回り放題5,280円、土日祝 9ホール4,180円・18ホール5,830円（税込）。",
          "ナイターの9ホールもあります（ビジター 平日2,750円・土日祝3,850円）。",
          "貸しクラブ1,100円・貸しシューズ440円で、手ぶらでも回れます。"],
         f"出典：{OTAKE}（{CHECKED_JA}確認）"),
    card("富士カントリー倶楽部", "田川市大字夏吉194-18｜ゴルフ練習場のショートコース",
         ["田川市の公式サイトで、国道201号線沿いのゴルフ練習場に「ショートコースもございます」と紹介されています。",
          "ホール数・料金は、公式サイトが見つからず確認できていません（要追加調査）。行く前に電話で確かめてください。"],
         f"出典：{src('https://www.joho.tagawa.fukuoka.jp/kiji00331/index.html', '田川市「スポーツ施設」')}"),
]
NINE = [
    card("秋月カントリークラブ", "朝倉市美奈宜の杜4-1-1｜9ホール（各ホールに2つのグリーン）",
         ["9ホールですが、ホールごとにグリーンが2つあり、18ホールとして回れます。完全セルフプレーです。",
          "公式の料金表は、ビジター 平日 18ホール6,900円・9ホール4,100円、土日祝 18ホール8,900円・9ホール5,800円（シーズンで変わります）。",
          "福岡市内（天神）から甘木IC経由で約45分（公式サイト）。大分自動車道 甘木ICから10km以内（じゃらん）。"],
         f"予約サイトの直近の最安：平日 <strong>{yen(ak['weekday'])}〜</strong>　土日祝 <strong>{yen(ak['weekend'])}〜</strong>",
         btns("02320", "6791")),
    card("不知火ゴルフ場", "大牟田市大浦町15-19｜9ホール（OUTとINでティーとグリーンが別）",
         ["9ホールを、OUTとINで別のティーグラウンドとグリーンを使って18ホール回ります。合計5,976ヤード（公式サイト）。",
          "九州自動車道 南関ICから15km以内（じゃらん）。"],
         f"予約サイトの直近の最安：平日 <strong>{yen(sh['weekday'])}〜</strong>　土日祝 <strong>{yen(sh['weekend'])}〜</strong>",
         btns("02316", "6805")),
]
RANGE = [
    card("オレンジゴルフ前原", "糸島市泊917｜練習場のパー3（70〜75ヤード）",
         ["打席のあとに回れるパー3のショートコース。1周3ホール360円・2周610円・3周770円（税込）。",
          "公式サイトによると、今は1ホールを閉じて3ホールで周回しています。"],
         f"出典：{src('https://orangegolf.official.ec/about', '公式サイト')}（{CHECKED_JA}確認）"),
    card("アメリカンゴルフ宗像店", "宗像市武丸2207｜アプローチコース（練習グリーン6ホール）",
         ["練習場のアプローチコースで、練習グリーンが6ホール。料金は時間制で、平日60分500円・土日祝60分800円です。",
          "ショートコースというより、寄せとパットの練習向けです。"],
         f"出典：{src('https://americangolf.jp/tenpo/munakata/', '公式サイト')}（{CHECKED_JA}確認）"),
]

ROWS = [
    ("大岳ショートコース", "福岡市東区", "9H", "不要", "平日9H ¥3,300"),
    ("ララヒルズ油山", "福岡市城南区", "10H", "平日不要・土日祝は楽天GORA", f"土日祝10H {yen(ab['weekend'])}〜"),
    ("秋月カントリークラブ", "朝倉市", "9H×2グリーン", "要（じゃらん・楽天GORA・公式）", f"平日18H {yen(ak['weekday'])}〜"),
    ("不知火ゴルフ場", "大牟田市", "9H（OUT/IN別）", "要（じゃらん・楽天GORA）", f"平日18H {yen(sh['weekday'])}〜"),
    ("富士カントリー倶楽部", "田川市", "未確認", "未確認", "未確認"),
]
table = ('<div class="sn-tablewrap"><table class="sn-table"><thead><tr><th>コース</th><th>場所</th><th>ホール</th><th>予約</th><th>料金の目安</th></tr></thead><tbody>'
         + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>" for a, b, c, d, e in ROWS)
         + "</tbody></table></div>")

title = "福岡のショートコースと9ホール（ハーフ）のゴルフ場｜料金・予約なしで回れるか【油山・大岳・秋月ほか】"
desc = ("福岡県のショートコース（ララヒルズ油山・大岳ショートコースなど）と、9ホールで18ホール回れる秋月CC・不知火ゴルフ場をまとめました。"
        f"料金・予約が要るか・1人で回れるかを、公式サイトと予約サイトで確認（{CHECKED_JA}）。")

tpl = open(os.path.join(R0, "book-fukuoka-tomorrow.html"), encoding="utf-8").read()
shared_head = tpl[tpl.index("  <!-- Google Analytics -->"):tpl.index("</style>", tpl.index("  <style>")) + len("</style>")]
body_start = tpl.index("<body>") + len("<body>")
disclosure = tpl[body_start:tpl.index('<a href="/" class="back-link">')]
footer = tpl[tpl.index("<footer>"):]
CSS = """
  <style>
    .sn-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr)); gap:14px; }
    .sn-card { background:#fff; border:1px solid var(--line); border-radius:16px; padding:18px 20px; }
    .sn-name { font-family:var(--serif); font-weight:700; font-size:17px; color:var(--forest-dark); margin-bottom:6px; }
    .sn-more { font-size:12.5px; font-weight:700; color:#1a5fa0; }
    .sn-meta { font-size:12.5px; color:var(--muted); line-height:1.7; }
    .sn-facts { font-size:13.5px; line-height:1.8; padding-left:18px; margin:8px 0; color:var(--charcoal); }
    .sn-price { font-size:13.5px; margin:10px 0; }
    .sn-price strong { font-family:var(--num); color:var(--orange-dark); font-size:16px; }
    .sn-btns { display:flex; gap:8px; flex-wrap:wrap; }
    .sn-btn { flex:1; min-width:130px; text-align:center; color:#fff; font-weight:700; font-size:13px; padding:10px 12px; border-radius:10px; }
    .sn-rak { background:linear-gradient(135deg,#c81d1d,#8f0000); }
    .sn-jal { background:linear-gradient(135deg,var(--orange),var(--orange-dark)); }
    .sn-list { font-size:14px; line-height:1.9; max-width:820px; padding-left:20px; }
    .sn-tablewrap { overflow-x:auto; max-width:980px; }
    .sn-table { border-collapse:collapse; width:100%; min-width:560px; font-size:13.5px; background:#fff; }
    .sn-table th, .sn-table td { border:1px solid var(--line); padding:8px 10px; text-align:left; }
    .sn-table th { background:#f3efe6; font-weight:700; }
  </style>"""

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
  <link rel="canonical" href="https://fukuoka-golf-guide.com/{OUT}" />
  <link rel="alternate" hreflang="ja" href="https://fukuoka-golf-guide.com/{OUT}">
  <link rel="alternate" hreflang="x-default" href="https://fukuoka-golf-guide.com/{OUT}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="https://fukuoka-golf-guide.com/{OUT}">
  <meta property="og:site_name" content="福岡ゴルフ場ガイド">
  <meta property="og:title" content="福岡のショートコースと9ホール（ハーフ）のゴルフ場">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/kaho-play-2.webp">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {{"@type":"ListItem","position":1,"name":"福岡ゴルフ場ガイド","item":"https://fukuoka-golf-guide.com/"}},
    {{"@type":"ListItem","position":2,"name":"初心者向け","item":"https://fukuoka-golf-guide.com/hub-beginner.html"}},
    {{"@type":"ListItem","position":3,"name":"福岡のショートコース","item":"https://fukuoka-golf-guide.com/{OUT}"}}]}}
  </script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="/" class="back-link">← Top</a>

<section class="hero">
  <img class="hero-photo" src="images/kaho-play-2.webp" alt="イメージ写真（福岡県のかほゴルフクラブ・編集部撮影。ショートコースの写真ではありません）" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Short Courses in Fukuoka</div>
    <h1 class="hero-title">福岡のショートコースと、<br>9ホールのゴルフ場。</h1>
    <p class="hero-sub">コースデビューの前の練習や、半日で気軽に回りたい日に。福岡市内のショートコースから、9ホール（ハーフ）を2周して18ホール回れるゴルフ場まで、料金と予約が要るかを公式サイト・予約サイトで確かめてまとめました。</p>
    <div class="hero-badges">
      <span class="hero-badge">⛳ ショート3・9ホール2</span>
      <span class="hero-badge">🚶 予約なし・1人OKのコースも</span>
      <span class="hero-badge">📅 {CHECKED_JA}確認</span>
    </div>
  </div>
</section>

<section class="section">
  <div class="sec-eyebrow">— At a Glance</div>
  <h2 class="sec-title">ひと目でくらべる。</h2>
  <p class="sec-desc">料金は1人あたりの税込です。予約サイトの料金は直近14日の最安（両サイトの安い方）で、日によって変わります。</p>
  {table}
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Short Courses</div>
  <h2 class="sec-title">ショートコース。</h2>
  <p class="sec-desc">短いホールが中心で、クラブを数本持って気軽に回れるコースです。</p>
  <div class="sn-grid">{"".join(SHORT)}</div>
</section>

<section class="section section-warm">
  <div class="sec-eyebrow">— 9-Hole Courses</div>
  <h2 class="sec-title">9ホールで18ホール回れるゴルフ場。</h2>
  <p class="sec-desc">ショートコースより距離があり、本コースに近い感覚で回れます。料金は18ホールのゴルフ場より抑えめです。</p>
  <div class="sn-grid">{"".join(NINE)}</div>
</section>

<section class="section">
  <div class="sec-eyebrow">— Practice Ranges</div>
  <h2 class="sec-title">練習場で、短いホールを回る。</h2>
  <p class="sec-desc">打ちっぱなしのついでに、パー3や寄せの練習ができる練習場です。</p>
  <div class="sn-grid">{"".join(RANGE)}</div>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Notes</div>
  <h2 class="sec-title">料金と情報について。</h2>
  <ul class="sn-list">
    <li>コースの情報と料金は、{CHECKED_JA}に各コースの公式サイト・田川市の公式サイト・じゃらん・楽天GORAで確認したものです。</li>
    <li>予約サイトの料金は、じゃらん・楽天GORAの予約カレンダーで見た直近14日の最安（税込総額）です。プランの条件（人数・昼食・カート）は予約画面で確認してください。</li>
    <li>北九州市の小嶺ゴルフパーク・福岡市のみのしまゴルフクラブにもショートコースがあると紹介されていますが、公式サイトで確認できなかったため載せていません。</li>
    <li>佐賀県鳥栖市には、9ホール・パー27のショートコース「ウェルカムゴルフクラブ」があります（<a href="saga-near-fukuoka.html">福岡から近い佐賀のゴルフ場</a>）。</li>
  </ul>
</section>

<section class="section">
  <div class="sec-eyebrow">— Related Pages</div>
  <h2 class="sec-title">関連ページ。</h2>
  <div class="related-grid">
    <a href="hub-beginner.html" class="related-card"><span class="related-name">🔰 初心者向けの福岡のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="course-aburayama.html" class="related-card"><span class="related-name">🌿 ララヒルズ油山のコース詳細</span><span class="related-arrow">→</span></a>
    <a href="saga-near-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から近い佐賀のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="/" class="related-card"><span class="related-name">🏠 福岡の全50コースを比べる</span><span class="related-arrow">→</span></a>
  </div>
</section>

{footer}"""

assert html.count("G-PENH0Z4VT7") == tpl.count("G-PENH0Z4VT7")
for w in ("絶品", "必見", "ランキング", "No.1", "人気"):
    assert w not in html.split("<footer>")[0].split("</style>")[-1], w
for root in ROOTS:
    p = os.path.join(root, OUT)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    print(root, "new" if old is None else ("same" if old == html else "update"))
    if APPLY:
        open(p, "w", encoding="utf-8", newline="\n").write(html)
print("aburayama", ab, "akizuki", ak, "shiranui", sh, "APPLIED" if APPLY else "DRY-RUN")
