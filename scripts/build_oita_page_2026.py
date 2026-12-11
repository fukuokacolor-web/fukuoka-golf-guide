#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「福岡から行く大分のゴルフ場」ページ oita-from-fukuoka.html を作る (日本語のみ・2026-11-29)。
  対象: じゃらんの大分県のコース (gc02453〜02477) と楽天GORA (c_id 440001〜440025) で名前・住所が一致し、
        両方に予約カレンダーがあるコースのうち、福岡から近い日田・中津と、旅行先になる別府・湯布院・久住の10コース。
        大分市・臼杵・豊後大野・国東のコースは今回は載せない (閉鎖: 日田国際・日吉原・湯布院CCレークサイド)。
  料金: scripts/.cache/jalan_floor.json・gora_floor.json (jalan_floor.py / gora_floor.py --days 14) の18H最安 (税込総額)。
  コース情報: scripts/.cache/oita/oita_rakuten_guide.json (scripts/build_oita_guide_2026.py・楽天GORAのコースガイド)。
  温泉: 楽天GORA の施設情報とじゃらんのコース情報 (/info/) の両方に「温泉あり」と書かれたコースだけ「温泉」と書く。
  電話番号は載せない。
Usage: python scripts/build_oita_page_2026.py [--apply]
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
R0 = ROOTS[0]
OUT = "oita-from-fukuoka.html"
C = os.path.join(R0, "scripts", ".cache")
JF = json.load(open(os.path.join(C, "jalan_floor.json"), encoding="utf-8"))
GF = json.load(open(os.path.join(C, "gora_floor.json"), encoding="utf-8"))
RG = json.load(open(os.path.join(C, "oita", "oita_rakuten_guide.json"), encoding="utf-8"))
SLUG = {v["rakuten_cid"]: k for k, v in json.load(open(os.path.join(R0, "oita_courses.json"), encoding="utf-8"))["courses"].items()}

ONSEN = "♨ クラブハウスのお風呂は温泉"
COURSES = [  # (名前, エリア, じゃらんID, 楽天c_id, アクセス, ひとこと or None)
    ("天瀬温泉カントリークラブ", "hita", "02477", "440001", "大分自動車道 天瀬高塚ICから10km以内", ONSEN),
    ("ローレル日田カントリークラブ", "hita", "02466", "440025", "大分自動車道 日田ICから5km以内", ONSEN),
    ("中津カントリークラブ", "nakatsu", "02465", "440014", "東九州自動車道 中津ICから5km以内", "お風呂はありますが、温泉ではありません（じゃらんのコース情報）。"),
    ("城島高原ゴルフクラブ", "beppu", "02463", "440011", "東九州自動車道 別府ICから10km以内", ONSEN + "（城島温泉）。楽天GORAに宿泊つきのプランもあります。"),
    ("別府扇山ゴルフ倶楽部", "beppu", "02464", "440019", "大分自動車道 別府ICから5km以内", ONSEN),
    ("湯布高原ゴルフクラブ", "beppu", "02474", "440024", "大分自動車道 湯布院ICから5km以内", ONSEN),
    ("別府の森ゴルフ倶楽部", "beppu", "02462", "440021", "大分自動車道 別府ICから10km以内", "27ホール。じゃらんのコース情報では、お風呂はありません。"),
    ("別府ゴルフ倶楽部", "beppu", "02470", "440020", "大分自動車道 速見ICから5km以内", "36ホール（杵築市山香町）。楽天GORAに宿泊つきのプランもあります。"),
    ("大分サニーヒルゴルフ倶楽部", "beppu", "02472", "440005", "大分自動車道 大分ICから10km以内", "由布市挟間町のコースです。"),
    ("久住高原ゴルフ倶楽部", "kuju", "02476", "440013", "大分自動車道 九重ICから31km以上", ONSEN),
]
AREA = {
    "hita": ("日田・天瀬", "— Hita", "大分自動車道で福岡から東へ。県境をこえてすぐの日田エリアです。日帰りで回りやすい2コース。"),
    "nakatsu": ("中津", "— Nakatsu", "北九州・京築方面からは東九州自動車道で。福岡県との県境に近い中津市のコースです。"),
    "beppu": ("別府・湯布院", "— Beppu &amp; Yufuin", "温泉地に泊まって、ゴルフと組み合わせたい人に。別府・由布・杵築のコースです。"),
    "kuju": ("久住高原", "— Kuju Highlands", "竹田市久住町のコースです。高速のICからは離れているので、時間に余裕をもって。"),
}
JIDS = [c[2] for c in COURSES]
CHECKED = min(JF[j]["checked"] for j in JIDS)
y, m, d = CHECKED.split("-")
CHECKED_JA = f"{int(y)}年{int(m)}月{int(d)}日"
_a, _b = JF[JIDS[0]]["period"].split("/")
PERIOD = "〜".join(f"{int(x[5:7])}/{int(x[8:10])}" for x in (_a, _b))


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
        if JF.get(jid, {}).get(k):
            c.append((JF[jid][k]["total"], "じゃらん"))
        if GF.get(cid, {}).get(k):
            c.append((GF[cid][k]["total"], "楽天"))
        res[k] = min(c) if c else None
    days = max(JF.get(jid, {}).get("days_with_plans", 0), GF.get(cid, {}).get("days_with_plans", 0))
    return res, days


def yen(v):
    return f"¥{v:,}"


def card(name, jid, cid, access, note):
    g = RG[cid]
    f, days = floor(jid, cid)
    wk = f"平日 <strong>{yen(f['weekday'][0])}〜</strong>" if f["weekday"] else "平日 <span class='sn-na'>直近の空きなし</span>"
    we = f"土日祝 <strong>{yen(f['weekend'][0])}〜</strong>" if f["weekend"] else "土日祝 <span class='sn-na'>直近の空きなし</span>"
    few = " <span class='sn-few'>空きが少なめ</span>" if 0 < days <= 3 else ""
    btns = (f'<a href="{rakuten_url(cid)}" class="sn-btn sn-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORAで予約</a>'
            f'<a href="{jalan_url(jid)}" class="sn-btn sn-jal" target="_blank" rel="nofollow sponsored noopener">じゃらんで予約</a>')
    spec = f"{g['holes']}・パー{g['par']}・{g['yard']}"
    detail = f' <a href="course-oita-{SLUG[cid]}.html" style="font-size:12.5px;font-weight:700;color:#1a5fa0;">コース詳細 →</a>' if cid in SLUG else ""
    return (f'<div class="sn-card"><div class="sn-name">{name}{detail}</div>'
            f'<div class="sn-meta">{g["addr"].replace("大分県 ", "大分県")}｜{spec}</div>'
            f'<div class="sn-meta">🚗 {access}</div>'
            + (f'<div class="sn-note">{note}</div>' if note else "")
            + f'<div class="sn-price">{wk}　{we}{few}</div>'
            f'<div class="sn-btns">{btns}</div></div>')


sections = []
for n, a in enumerate(("hita", "nakatsu", "beppu", "kuju")):
    title, eb, sub = AREA[a]
    cs = [c for c in COURSES if c[1] == a]
    cls = " section-pale" if n % 2 else ""
    sections.append(f'<section class="section{cls}" id="{a}"><div class="sec-eyebrow">{eb}</div>'
                    f'<h2 class="sec-title">{title}の{len(cs)}コース。</h2><p class="sec-desc">{sub}</p>'
                    f'<div class="sn-grid">{"".join(card(nm, j, c, acc, note) for nm, ar, j, c, acc, note in cs)}</div></section>')

lows = [floor(j, c)[0]["weekday"][0] for nm, a, j, c, acc, note in COURSES if floor(j, c)[0]["weekday"]]
low_wk = min(lows)
n_onsen = sum(1 for c in COURSES if c[5] and c[5].startswith(ONSEN))
desc = (f"福岡から行ける大分県のゴルフ場10コース。日帰りで回りやすい日田・中津と、温泉旅行と組み合わせやすい別府・湯布院・久住高原に分けて紹介。"
        f"じゃらん・楽天GORAの直近14日の最安（{CHECKED_JA}確認・税込総額）つき。")
title = "福岡から行く大分のゴルフ場｜日田・中津の日帰りと別府・湯布院の温泉ゴルフ10コース【料金・予約】"

tpl = open(os.path.join(R0, "book-fukuoka-tomorrow.html"), encoding="utf-8").read()
shared_head = tpl[tpl.index("  <!-- Google Analytics -->"):tpl.index("</style>", tpl.index("  <style>")) + len("</style>")]
body_start = tpl.index("<body>") + len("<body>")
disclosure = tpl[body_start:tpl.index('<a href="/" class="back-link">')]
footer = tpl[tpl.index("<footer>"):]
CSS = """
  <style>
    .sn-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr)); gap:14px; }
    .sn-card { background:#fff; border:1px solid var(--line); border-radius:16px; padding:18px 20px; }
    .sn-name { font-family:var(--serif); font-weight:700; font-size:17px; color:var(--forest-dark); margin-bottom:6px; }
    .sn-meta { font-size:12.5px; color:var(--muted); line-height:1.7; }
    .sn-note { font-size:13px; color:var(--charcoal); margin-top:6px; line-height:1.7; }
    .sn-price { font-size:14px; margin:10px 0; }
    .sn-price strong { font-family:var(--num); color:var(--orange-dark); font-size:16px; }
    .sn-na { color:var(--muted); font-size:12.5px; }
    .sn-few { display:inline-block; font-size:11px; background:#fff3d6; color:#8a5a00; border-radius:6px; padding:2px 6px; margin-left:4px; }
    .sn-btns { display:flex; gap:8px; flex-wrap:wrap; }
    .sn-btn { flex:1; min-width:130px; text-align:center; color:#fff; font-weight:700; font-size:13px; padding:10px 12px; border-radius:10px; }
    .sn-rak { background:linear-gradient(135deg,#c81d1d,#8f0000); }
    .sn-jal { background:linear-gradient(135deg,var(--orange),var(--orange-dark)); }
    .sn-list { font-size:14px; line-height:1.9; max-width:820px; padding-left:20px; }
    .sn-jump { display:flex; gap:8px; flex-wrap:wrap; margin-top:4px; }
    .sn-jump a { background:#fff; border:1px solid var(--line); border-radius:999px; padding:8px 14px; font-size:13.5px; font-weight:700; color:var(--forest-dark); }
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
  <meta property="og:title" content="福岡から行く大分のゴルフ場（日田・中津／別府・湯布院・久住）">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/chisan-onga-play-1.webp">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {{"@type":"ListItem","position":1,"name":"福岡ゴルフ場ガイド","item":"https://fukuoka-golf-guide.com/"}},
    {{"@type":"ListItem","position":2,"name":"旅行者向けガイド","item":"https://fukuoka-golf-guide.com/hub-traveler.html"}},
    {{"@type":"ListItem","position":3,"name":"福岡から行く大分のゴルフ場","item":"https://fukuoka-golf-guide.com/{OUT}"}}]}}
  </script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="/" class="back-link">← Top</a>

<section class="hero">
  <img class="hero-photo" src="images/chisan-onga-play-1.webp" alt="イメージ写真（福岡県のチサンカントリークラブ遠賀・編集部撮影）" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Oita Courses from Fukuoka</div>
    <h1 class="hero-title">福岡から行く、<br>大分のゴルフ場。</h1>
    <p class="hero-sub">日帰りで回りやすい日田・中津と、温泉旅行と組み合わせやすい別府・湯布院・久住高原。10コースを、じゃらん・楽天GORAの直近の最安つきでまとめました。</p>
    <div class="hero-badges">
      <span class="hero-badge">⛳ 10コース</span>
      <span class="hero-badge">♨ 温泉のあるコース {n_onsen}</span>
      <span class="hero-badge">💴 平日 {yen(low_wk)}〜</span>
      <span class="hero-badge">📅 {CHECKED_JA}確認</span>
    </div>
  </div>
</section>

<section class="section section-warm">
  <div class="sec-eyebrow">— Choose by Trip</div>
  <h2 class="sec-title">日帰りか、泊まりで行くか。</h2>
  <p class="sec-desc">日帰りなら、福岡から近い日田（大分自動車道）か中津（東九州自動車道）。前の日に別府や湯布院に泊まるなら、温泉地の近くのコースが回りやすいです。</p>
  <div class="sn-jump">
    <a href="#hita">日帰り：日田・天瀬（2）</a>
    <a href="#nakatsu">日帰り：中津（1）</a>
    <a href="#beppu">泊まり：別府・湯布院（6）</a>
    <a href="#kuju">泊まり：久住高原（1）</a>
  </div>
</section>

{"".join(sections)}

<section class="section section-warm">
  <div class="sec-eyebrow">— Notes</div>
  <h2 class="sec-title">料金と情報について。</h2>
  <ul class="sn-list">
    <li>料金は{CHECKED_JA}に、じゃらん・楽天GORAの予約カレンダーで確認した直近14日（{PERIOD}）の18ホール最安（税込総額）です。両サイトのうち安い方を載せています。団体向け（〇組〇名以上）・年齢や性別の限定・ハーフや薄暮のプランは除いています。プランの条件（人数・昼食・時間帯）は予約画面で確認してください。</li>
    <li>住所・ホール数・距離・パー・最寄りICは楽天GORAのコース情報によります。</li>
    <li>「温泉」と書いたのは、楽天GORAの施設情報とじゃらんのコース情報の両方に温泉ありと書かれているコースです。</li>
    <li>大分市・臼杵・豊後大野・国東のコースは、福岡からは少し離れるため今回は載せていません。</li>
  </ul>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Related Pages</div>
  <h2 class="sec-title">関連ページ。</h2>
  <div class="related-grid">
    <a href="saga-near-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から近い佐賀のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="kumamoto-from-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から行く熊本のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="yamaguchi-from-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から行く山口のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="area-chikuho.html" class="related-card"><span class="related-name">⛳ 筑豊・朝倉エリア（福岡県）</span><span class="related-arrow">→</span></a>
    <a href="hub-traveler.html" class="related-card"><span class="related-name">✈️ 旅行者向けガイド</span><span class="related-arrow">→</span></a>
    <a href="/" class="related-card"><span class="related-name">🏠 福岡の全50コースを比べる</span><span class="related-arrow">→</span></a>
  </div>
</section>

{footer}"""

assert html.count("G-PENH0Z4VT7") == tpl.count("G-PENH0Z4VT7")
for w in ("絶品", "必見", "ランキング", "No.1", "人気"):
    assert w not in html.replace(tpl[tpl.index("<footer>"):], "").replace(shared_head, ""), w
for root in ROOTS:
    p = os.path.join(root, OUT)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    print(root, "new" if old is None else ("same" if old == html else "update"))
    if APPLY:
        open(p, "w", encoding="utf-8", newline="\n").write(html)
for nm, a, j, c, acc, note in COURSES:
    print(nm, RG[c]["holes"], floor(j, c))
print("checked", CHECKED, "period", PERIOD, "onsen", n_onsen, "APPLIED" if APPLY else "DRY-RUN")
