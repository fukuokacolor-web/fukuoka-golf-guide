#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「福岡から行く山口のゴルフ場」ページ yamaguchi-from-fukuoka.html を作る (日本語のみ・2026-12-09・オーナー「山口のページも作っていきたい」)。
  対象: 楽天GORA (c_id 350001〜350035) とじゃらん (gc02201〜02238) で名前が一致し、両方で予約できるコースのうち、
        福岡から近い山口県西部 (下関・山陽小野田・美祢・宇部・山口市) の14クラブ。
        見送り: (社)下関ゴルフ倶楽部 (楽天にプランなし)・ブルーラインCC (長門市・美祢ICから31km以上)・周南/岩国/柳井/防府/萩などの県東部・北部。
  料金: jalan_floor.json・gora_floor.json の18H最安 (税込総額・14日・12/9 取得)。ハーフ・0.5R・年齢限定は 12/9 に除外語を追加済み。
  コース情報: scripts/.cache/yamaguchi/yamaguchi_rakuten_guide.json (楽天GORA コースガイド)。電話番号は載せない。
  写真: 山口の写真はないので、北九州のチサン遠賀 (編集部撮影) をイメージ写真として alt で明記。
Usage: python scripts/build_yamaguchi_page_2026.py [--apply]
"""
import json, os, sys, statistics

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
R0 = ROOTS[0]
OUT = "yamaguchi-from-fukuoka.html"
C = os.path.join(R0, "scripts", ".cache")
JF = json.load(open(os.path.join(C, "jalan_floor.json"), encoding="utf-8"))
GF = json.load(open(os.path.join(C, "gora_floor.json"), encoding="utf-8"))
RG = json.load(open(os.path.join(C, "yamaguchi", "yamaguchi_rakuten_guide.json"), encoding="utf-8"))
SLUG = {v["rakuten_cid"]: k for k, v in json.load(open(os.path.join(R0, "yamaguchi_courses.json"), encoding="utf-8"))["courses"].items()}
FUKUOKA_MED = (9000, 16500, "2026年12月2日")  # price-watch.html (じゃらん・福岡県33コースの中央値)

COURSES = [  # (名前, エリア, [(じゃらんID, 楽天c_id)...], アクセス, ひとこと or None)  先頭のペアを予約ボタンに使う
    ("山口レインボーヒルズ 関門菊川ゴルフクラブ", "shimonoseki", [("02234", "350029")], "中国自動車道 小月ICから5km以内", None),
    ("山口レインボーヒルズ 豊田湖ゴルフクラブ", "shimonoseki", [("02235", "350030")], "中国自動車道 小月ICから30km以内", None),
    ("下関ゴールデンゴルフクラブ", "shimonoseki", [("02201", "350010")], "中国自動車道 美祢西ICから5km以内", None),
    ("厚狭ゴルフ倶楽部", "onoda", [("02233", "350001")], "山陽自動車道 埴生ICから5km以内", None),
    ("山陽グリーンゴルフコース", "onoda", [("02232", "350008")], "山陽自動車道 山陽ICから5km以内", None),
    ("山陽国際ゴルフクラブ", "onoda", [("02229", "350009")], "山陽自動車道 埴生ICから5km以内", "36ホール（東・西コース）。アコーディア・ゴルフのコースです。"),
    ("朝陽カントリークラブ", "onoda", [("02231", "350016")], "山陽自動車道 小野田ICから5km以内", None),
    ("プレジデントカントリー倶楽部山陽", "onoda", [("02230", "350023")], "中国自動車道 美祢西ICから10km以内", "27ホールです。"),
    ("セントラルパークゴルフ倶楽部", "mine", [("02220", "350015")], "中国自動車道 美祢西ICから10km以内", None),
    ("レークスワンカントリー倶楽部 美祢コース", "mine", [("02221", "350033")], "中国自動車道 美祢ICから15km以内・小月ICから20km以内", None),
    ("アイランドゴルフガーデン宇部", "ube", [("02202", "350017")], "中国自動車道 小郡ICから10km以内", None),
    ("宇部72カントリークラブ", "ube", [("02205", "350035"), ("02206", "350006"), ("02207", "350007"), ("02227", "350005")],
     "山口宇部道路 阿知須ICから5km以内",
     "江畑池・万年池西・万年池東・阿知須の4コース（72ホール）。料金は4コースのうち一番安いもので、予約ボタンは江畑池コースです。"),
    ("山口レインボーヒルズ 泉水原ゴルフクラブ", "ube", [("02204", "350031")], "中国自動車道 山口ICから15km以内", None),
    ("湯田カントリークラブ", "ube", [("02203", "350032")], "中国自動車道 小郡ICから10km以内", None),
]
AREA = {
    "shimonoseki": ("下関", "— Shimonoseki", "関門海峡をこえてすぐの下関市。中国自動車道の小月IC・美祢西ICが最寄りです。"),
    "onoda": ("山陽小野田", "— San-yo Onoda", "下関の東どなり。山陽自動車道の埴生IC・小野田IC・山陽ICの近くにコースが集まっています。"),
    "mine": ("美祢", "— Mine", "中国自動車道の美祢西IC・美祢ICから。"),
    "ube": ("宇部・山口市", "— Ube &amp; Yamaguchi", "福岡からは一番遠いエリア。山口宇部道路・中国自動車道の小郡IC・山口ICから。"),
}
ORDER = ("shimonoseki", "onoda", "mine", "ube")
ALL_J = [j for c in COURSES for j, _ in c[2]]
CHECKED = min(JF[j]["checked"] for j in ALL_J)
y, m, d = CHECKED.split("-")
CHECKED_JA = f"{int(y)}年{int(m)}月{int(d)}日"
_a, _b = JF[ALL_J[0]]["period"].split("/")
PERIOD = "〜".join(f"{int(x[5:7])}/{int(x[8:10])}" for x in (_a, _b))


def jalan_url(jid):
    return f"https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc{jid}%2F"


def rakuten_url(cid):
    u = f"https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


def floor(pairs):
    res = {}
    for k in ("weekday", "weekend"):
        c = []
        for jid, cid in pairs:
            if JF.get(jid, {}).get(k):
                c.append((JF[jid][k]["total"], "じゃらん"))
            if GF.get(cid, {}).get(k):
                c.append((GF[cid][k]["total"], "楽天"))
        res[k] = min(c) if c else None
    days = max(max(JF.get(j, {}).get("days_with_plans", 0), GF.get(c, {}).get("days_with_plans", 0)) for j, c in pairs)
    return res, days


def yen(v):
    return f"¥{v:,}"


def card(name, pairs, access, note):
    jid, cid = pairs[0]
    g = RG[cid]
    f, days = floor(pairs)
    wk = f"平日 <strong>{yen(f['weekday'][0])}〜</strong>" if f["weekday"] else "平日 <span class='sn-na'>直近の空きなし</span>"
    we = f"土日祝 <strong>{yen(f['weekend'][0])}〜</strong>" if f["weekend"] else "土日祝 <span class='sn-na'>直近の空きなし</span>"
    few = " <span class='sn-few'>空きが少なめ</span>" if 0 < days <= 3 else ""
    btns = (f'<a href="{rakuten_url(cid)}" class="sn-btn sn-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORAで予約</a>'
            f'<a href="{jalan_url(jid)}" class="sn-btn sn-jal" target="_blank" rel="nofollow sponsored noopener">じゃらんで予約</a>')
    holes = "72ホール" if len(pairs) == 4 else g["holes"]
    spec = holes if len(pairs) == 4 or not g["yard"] else f"{holes}・パー{g['par']}・{g['yard']}"
    detail = f' <a href="course-yamaguchi-{SLUG[cid]}.html" style="font-size:12.5px;font-weight:700;color:#1a5fa0;">コース詳細 →</a>' if cid in SLUG else ""
    return (f'<div class="sn-card"><div class="sn-name">{name}{detail}</div>'
            f'<div class="sn-meta">{g["addr"].replace("山口県 ", "山口県")}｜{spec}</div>'
            f'<div class="sn-meta">🚗 {access}</div>'
            + (f'<div class="sn-note">{note}</div>' if note else "")
            + f'<div class="sn-price">{wk}　{we}{few}</div>'
            f'<div class="sn-btns">{btns}</div></div>')


sections = []
for n, a in enumerate(ORDER):
    title, eb, sub = AREA[a]
    cs = [c for c in COURSES if c[1] == a]
    cls = " section-pale" if n % 2 else ""
    sections.append(f'<section class="section{cls}" id="{a}"><div class="sec-eyebrow">{eb}</div>'
                    f'<h2 class="sec-title">{title}の{len(cs)}コース。</h2><p class="sec-desc">{sub}</p>'
                    f'<div class="sn-grid">{"".join(card(nm, pr, acc, note) for nm, ar, pr, acc, note in cs)}</div></section>')

F = [(c[0], floor(c[2])[0]) for c in COURSES]
wks = [f["weekday"][0] for _, f in F if f["weekday"]]
wes = [f["weekend"][0] for _, f in F if f["weekend"]]
low_wk, med_wk, med_we = min(wks), int(statistics.median(wks)), int(statistics.median(wes))
cheap = sorted(((f["weekday"][0], nm) for nm, f in F if f["weekday"]))[:3]
n_le6000 = sum(1 for v in wks if v <= 6000)
cheap_li = "".join(f"<li><strong>{nm}</strong>　平日 {yen(v)}〜</li>" for v, nm in cheap)
jump = "".join(f'<a href="#{a}">{AREA[a][0]}（{sum(1 for c in COURSES if c[1] == a)}）</a>' for a in ORDER)
N = len(COURSES)

desc = (f"福岡から行ける山口県西部のゴルフ場{N}コース。下関・山陽小野田・美祢・宇部・山口市のコースを、じゃらん・楽天GORAの直近14日の最安"
        f"（{CHECKED_JA}確認・税込総額）つきで紹介。平日の最安の中央値は{yen(med_wk)}でした。")
title = f"福岡から行く山口のゴルフ場｜下関・山陽小野田・宇部の{N}コース【料金・予約】"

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
    .sn-cmp { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr)); gap:12px; max-width:820px; }
    .sn-cmp div { background:#fff; border:1px solid var(--line); border-radius:14px; padding:14px 18px; font-size:14px; line-height:1.8; }
    .sn-cmp strong { font-family:var(--num); color:var(--orange-dark); font-size:18px; }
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
  <meta property="og:title" content="福岡から行く山口のゴルフ場（下関・山陽小野田・美祢・宇部）">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/yamaguchi-sea-1.webp">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {{"@type":"ListItem","position":1,"name":"福岡ゴルフ場ガイド","item":"https://fukuoka-golf-guide.com/"}},
    {{"@type":"ListItem","position":2,"name":"旅行者向けガイド","item":"https://fukuoka-golf-guide.com/hub-traveler.html"}},
    {{"@type":"ListItem","position":3,"name":"福岡から行く山口のゴルフ場","item":"https://fukuoka-golf-guide.com/{OUT}"}}]}}
  </script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="/" class="back-link">← Top</a>

<section class="hero">
  <img class="hero-photo" src="images/yamaguchi-sea-1.webp" alt="山口県の海（編集部撮影。ゴルフ場の写真ではありません）" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Yamaguchi Courses from Fukuoka</div>
    <h1 class="hero-title">福岡から行く、<br>山口のゴルフ場。</h1>
    <p class="hero-sub">北九州から関門海峡をこえて、下関・山陽小野田・美祢・宇部へ。山口県西部の{N}コースを、じゃらん・楽天GORAの直近の最安つきでまとめました。</p>
    <div class="hero-badges">
      <a class="hero-badge" href="#cheap">💴 平日 {yen(low_wk)}〜</a>
      <span class="hero-badge">⛳ {N}コース</span>
      <span class="hero-badge">📅 {CHECKED_JA}確認</span>
    </div>
  </div>
</section>

<section class="section" style="padding-top:28px;padding-bottom:8px;">
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;max-width:980px;margin:0 auto;">
    <img src="images/yamaguchi-sea-2.webp" alt="山口県の海（編集部撮影。ゴルフ場の写真ではありません）" loading="lazy" width="1600" height="1200" style="width:100%;height:auto;border-radius:10px;display:block;">
    <img src="images/yamaguchi-sea-3.webp" alt="山口県の海（編集部撮影。ゴルフ場の写真ではありません）" loading="lazy" width="1600" height="1200" style="width:100%;height:auto;border-radius:10px;display:block;">
  </div>
  <p style="font-size:12.5px;color:var(--muted);text-align:center;margin-top:8px;">山口県の海（編集部撮影）。写真はゴルフ場ではありません。</p>
</section>

<section class="section section-warm" id="cheap">
  <div class="sec-eyebrow">— Prices</div>
  <h2 class="sec-title">山口は、福岡より安い？</h2>
  <p class="sec-desc">{N}コースの平日の最安を並べると、真ん中（中央値）は{yen(med_wk)}。{yen(6000)}以下のコースが{n_le6000}つありました。</p>
  <div class="sn-cmp">
    <div>山口県西部 {N}コース（{CHECKED_JA}）<br>平日 <strong>{yen(med_wk)}</strong>　土日祝 <strong>{yen(med_we)}</strong></div>
    <div>福岡県 33コース（{FUKUOKA_MED[2]}）<br>平日 <strong>{yen(FUKUOKA_MED[0])}</strong>　土日祝 <strong>{yen(FUKUOKA_MED[1])}</strong></div>
  </div>
  <p style="font-size:12.5px;color:var(--muted);max-width:820px;margin-top:10px;">どちらも直近2週間の18ホール最安（税込総額）の中央値です。山口はじゃらん・楽天GORAの安い方、福岡はじゃらんだけで見ているので、山口の方が少し安く出やすい比べ方です（福岡の数字は<a href="price-watch.html">料金ウォッチ</a>）。高速代は含みません。</p>
  <h3 style="font-size:16px;margin:22px 0 8px;">平日がとくに安い3コース</h3>
  <ol class="sn-list">{cheap_li}</ol>
</section>

<section class="section">
  <div class="sec-eyebrow">— Choose by Area</div>
  <h2 class="sec-title">エリアで選ぶ。</h2>
  <p class="sec-desc">福岡から近い順に、下関・山陽小野田・美祢・宇部と山口市です。</p>
  <div class="sn-jump">{jump}</div>
</section>

{"".join(sections)}

<section class="section section-warm">
  <div class="sec-eyebrow">— Notes</div>
  <h2 class="sec-title">料金と情報について。</h2>
  <ul class="sn-list">
    <li>料金は{CHECKED_JA}に、じゃらん・楽天GORAの予約カレンダーで確認した直近14日（{PERIOD}）の18ホール最安（税込総額）です。両サイトのうち安い方を載せています。団体向け（〇組〇名以上）・年齢や性別の限定・ハーフ（0.5ラウンド）や薄暮のプランは除いています。「4人限定」「2サム保証」「昼食なし」「現金払い」などの条件があるプランもあるので、予約画面で確認してください。</li>
    <li>住所・ホール数・距離・パー・最寄りICは楽天GORAのコース情報によります。</li>
    <li>下関ゴールデンゴルフクラブは、直近14日の土日祝に両サイトとも予約できるプランがありませんでした。</li>
    <li>下関ゴルフ倶楽部は楽天GORAに予約できるプランがないため、長門市のブルーラインカントリー倶楽部は福岡から遠いため、周南・防府・岩国・柳井・萩など県の東部・北部のコースは福岡から離れるため、載せていません。</li>
  </ul>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Related Pages</div>
  <h2 class="sec-title">関連ページ。</h2>
  <div class="related-grid">
    <a href="area-kitakyushu.html" class="related-card"><span class="related-name">⛳ 北九州エリア（福岡県）</span><span class="related-arrow">→</span></a>
    <a href="price-watch.html" class="related-card"><span class="related-name">💴 福岡のゴルフ場 料金ウォッチ</span><span class="related-arrow">→</span></a>
    <a href="oita-from-fukuoka.html" class="related-card"><span class="related-name">♨ 福岡から行く大分のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="kumamoto-from-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から行く熊本のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="/" class="related-card"><span class="related-name">🏠 福岡の全50コースを比べる</span><span class="related-arrow">→</span></a>
  </div>
</section>

{footer}"""

assert html.count("G-PENH0Z4VT7") == tpl.count("G-PENH0Z4VT7")
for w in ("絶品", "必見", "ランキング", "No.1", "人気", "激安"):
    assert w not in html.replace(footer, "").replace(shared_head, ""), w
for root in ROOTS:
    p = os.path.join(root, OUT)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    print(root, "new" if old is None else ("same" if old == html else "update"))
    if APPLY:
        open(p, "w", encoding="utf-8", newline="\n").write(html)
for nm, f in F:
    print(nm, f)
print("median wk", med_wk, "we", med_we, "low", low_wk, "<=6000", n_le6000, "checked", CHECKED, "period", PERIOD, "APPLIED" if APPLY else "DRY-RUN")
