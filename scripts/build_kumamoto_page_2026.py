#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「福岡から行く熊本のゴルフ場」ページ kumamoto-from-fukuoka.html を作る (日本語のみ・2026-11-29)。
  対象: 楽天GORA (c_id 430001〜430042) とじゃらん (gc02410〜02452) で名前・住所が一致し、予約できるコースのうち、
        福岡から近い九州自動車道の南関・菊水・植木IC周辺 (荒尾・南関・玉名・和水・山鹿) の8コース。
        KAOゴルフ倶楽部はじゃらんに掲載なし → 楽天のみ。植木CCは楽天に直近の空きなし・じゃらん掲載なしで見送り。
  料金: jalan_floor.json・gora_floor.json の18H最安 (税込総額)。コース情報: scripts/.cache/kumamoto/kumamoto_rakuten_guide.json。
  温泉: 楽天とじゃらんの両方に温泉ありのコースだけ。電話番号は載せない。
Usage: python scripts/build_kumamoto_page_2026.py [--apply]
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
R0 = ROOTS[0]
OUT = "kumamoto-from-fukuoka.html"
C = os.path.join(R0, "scripts", ".cache")
JF = json.load(open(os.path.join(C, "jalan_floor.json"), encoding="utf-8"))
GF = json.load(open(os.path.join(C, "gora_floor.json"), encoding="utf-8"))
RG = json.load(open(os.path.join(C, "kumamoto", "kumamoto_rakuten_guide.json"), encoding="utf-8"))
SLUG = {v["rakuten_cid"]: k for k, v in json.load(open(os.path.join(R0, "kumamoto_courses.json"), encoding="utf-8"))["courses"].items()}

ONSEN = "♨ クラブハウスのお風呂は温泉"
COURSES = [  # (名前, エリア, じゃらんID or None, 楽天c_id, アクセス, ひとこと or None)
    ("九州ゴルフ倶楽部 小岱山コース", "arao", "02412", "430015", "九州自動車道 南関ICから20km以内", None),
    ("グリーンランドリゾートゴルフコース", "arao", "02411", "430037", "九州自動車道 南関ICから15km以内", ONSEN + "。36ホールです。"),
    ("フォレスト南関ゴルフクラブ", "arao", "02427", "430034", "九州自動車道 南関ICから15km以内", "旧 中九州カントリークラブです。"),
    ("司菊水ゴルフクラブ", "tamana", "02426", "430012", "九州自動車道 菊水ICから5km以内", "楽天GORAはリクエスト予約だけでした（2026年11月29日）。空きの確認はじゃらんが早いです。"),
    ("司ロイヤルゴルフクラブ", "tamana", "02414", "430016", "九州自動車道 菊水ICから10km以内", None),
    ("玉名カントリークラブ", "tamana", "02415", "430030", "九州自動車道 菊水ICから10km以内", None),
    ("KAOゴルフ倶楽部", "yamaga", None, "430010", "九州自動車道 植木IC・菊水ICから10km以内", "じゃらんには載っていないので、ネット予約は楽天GORAです。"),
    ("鹿北ゴルフ倶楽部", "yamaga", "02428", "430011", "九州自動車道 植木IC・八女ICから30km以内", ONSEN),
]
AREA = {
    "arao": ("荒尾・南関", "— Arao &amp; Nankan", "九州自動車道の南関ICが最寄り。大牟田市のすぐ南、福岡県との県境のエリアです。"),
    "tamana": ("玉名・和水", "— Tamana &amp; Nagomi", "九州自動車道の菊水ICが最寄りのエリアです。"),
    "yamaga": ("山鹿", "— Yamaga", "山鹿市のコース。植木IC・菊水ICから。鹿北は八女ICからも行けます。"),
}
JIDS = [c[2] for c in COURSES if c[2]]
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
        if jid and JF.get(jid, {}).get(k):
            c.append((JF[jid][k]["total"], "じゃらん"))
        if GF.get(cid, {}).get(k):
            c.append((GF[cid][k]["total"], "楽天"))
        res[k] = min(c) if c else None
    days = max(JF.get(jid, {}).get("days_with_plans", 0) if jid else 0, GF.get(cid, {}).get("days_with_plans", 0))
    return res, days


def yen(v):
    return f"¥{v:,}"


def card(name, jid, cid, access, note):
    g = RG[cid]
    f, days = floor(jid, cid)
    wk = f"平日 <strong>{yen(f['weekday'][0])}〜</strong>" if f["weekday"] else "平日 <span class='sn-na'>直近の空きなし</span>"
    we = f"土日祝 <strong>{yen(f['weekend'][0])}〜</strong>" if f["weekend"] else "土日祝 <span class='sn-na'>直近の空きなし</span>"
    few = " <span class='sn-few'>空きが少なめ</span>" if 0 < days <= 3 else ""
    btns = f'<a href="{rakuten_url(cid)}" class="sn-btn sn-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORAで予約</a>'
    if jid:
        btns += f'<a href="{jalan_url(jid)}" class="sn-btn sn-jal" target="_blank" rel="nofollow sponsored noopener">じゃらんで予約</a>'
    spec = f"{g['holes']}・パー{g['par']}・{g['yard']}"
    detail = f' <a href="course-kumamoto-{SLUG[cid]}.html" style="font-size:12.5px;font-weight:700;color:#1a5fa0;">コース詳細 →</a>' if cid in SLUG else ""
    return (f'<div class="sn-card"><div class="sn-name">{name}{detail}</div>'
            f'<div class="sn-meta">{g["addr"].replace("熊本県 ", "熊本県")}｜{spec}</div>'
            f'<div class="sn-meta">🚗 {access}</div>'
            + (f'<div class="sn-note">{note}</div>' if note else "")
            + f'<div class="sn-price">{wk}　{we}{few}</div>'
            f'<div class="sn-btns">{btns}</div></div>')


sections = []
for n, a in enumerate(("arao", "tamana", "yamaga")):
    title, eb, sub = AREA[a]
    cs = [c for c in COURSES if c[1] == a]
    cls = " section-pale" if n % 2 else ""
    sections.append(f'<section class="section{cls}" id="{a}"><div class="sec-eyebrow">{eb}</div>'
                    f'<h2 class="sec-title">{title}の{len(cs)}コース。</h2><p class="sec-desc">{sub}</p>'
                    f'<div class="sn-grid">{"".join(card(nm, j, c, acc, note) for nm, ar, j, c, acc, note in cs)}</div></section>')

lows = [floor(j, c)[0]["weekday"][0] for nm, a, j, c, acc, note in COURSES if floor(j, c)[0]["weekday"]]
low_wk = min(lows)
n_onsen = sum(1 for c in COURSES if c[5] and c[5].startswith(ONSEN))
desc = (f"福岡から行ける熊本県北部のゴルフ場8コース。九州自動車道の南関IC・菊水IC・植木ICに近い荒尾・南関・玉名・和水・山鹿のコースを、"
        f"じゃらん・楽天GORAの直近14日の最安（{CHECKED_JA}確認・税込総額）つきで紹介。")
title = "福岡から行く熊本のゴルフ場｜荒尾・南関・玉名・山鹿の8コース【料金・予約】"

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
  <meta property="og:title" content="福岡から行く熊本のゴルフ場（荒尾・南関・玉名・山鹿）">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/trial-minamiaso-play-6.webp">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {{"@type":"ListItem","position":1,"name":"福岡ゴルフ場ガイド","item":"https://fukuoka-golf-guide.com/"}},
    {{"@type":"ListItem","position":2,"name":"旅行者向けガイド","item":"https://fukuoka-golf-guide.com/hub-traveler.html"}},
    {{"@type":"ListItem","position":3,"name":"福岡から行く熊本のゴルフ場","item":"https://fukuoka-golf-guide.com/{OUT}"}}]}}
  </script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="/" class="back-link">← Top</a>

<section class="hero">
  <img class="hero-photo" src="images/trial-minamiaso-play-6.webp" alt="イメージ写真（熊本県のトライアルゴルフ＆リゾート 南阿蘇コース・編集部撮影）" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Kumamoto Courses from Fukuoka</div>
    <h1 class="hero-title">福岡から行く、<br>熊本のゴルフ場。</h1>
    <p class="hero-sub">九州自動車道で福岡から南へ。県境をこえてすぐの荒尾・南関から、玉名・山鹿まで。日帰りで回りやすい熊本県北部の8コースを、じゃらん・楽天GORAの直近の最安つきでまとめました。</p>
    <div class="hero-badges">
      <span class="hero-badge">⛳ 8コース</span>
      <span class="hero-badge">♨ 温泉のあるコース {n_onsen}</span>
      <span class="hero-badge">💴 平日 {yen(low_wk)}〜</span>
      <span class="hero-badge">📅 {CHECKED_JA}確認</span>
    </div>
  </div>
</section>

<section class="section section-warm">
  <div class="sec-eyebrow">— Choose by Area</div>
  <h2 class="sec-title">最寄りのICで選ぶ。</h2>
  <p class="sec-desc">福岡からは九州自動車道で南へ。県境に近い順に、南関IC・菊水IC・植木ICです。</p>
  <div class="sn-jump">
    <a href="#arao">荒尾・南関（3）</a>
    <a href="#tamana">玉名・和水（3）</a>
    <a href="#yamaga">山鹿（2）</a>
  </div>
</section>

{"".join(sections)}

<section class="section section-pale" id="aso">
  <div class="sec-eyebrow">— Aso</div>
  <h2 class="sec-title">番外編：阿蘇は編集部が回った1コース。</h2>
  <p class="sec-desc">阿蘇は福岡から離れるため一覧には入れていませんが、編集部が実際にプレーした南阿蘇村のコースを、写真つきで別ページにまとめました。</p>
  <div class="sn-grid"><div class="sn-card"><div class="sn-name">トライアルゴルフ＆リゾート 南阿蘇コース <a href="course-kumamoto-trial-minamiaso.html" style="font-size:12.5px;font-weight:700;color:#1a5fa0;">コース詳細 →</a></div>
  <a href="course-kumamoto-trial-minamiaso.html"><img src="images/trial-minamiaso-play-2.webp" alt="トライアルゴルフ＆リゾート 南阿蘇コース（編集部撮影）" loading="lazy" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;margin-top:8px;display:block;"></a>
  <p style="font-size:13px;color:var(--muted);margin:6px 0 0;">阿蘇郡南阿蘇村・18ホール（旧 南阿蘇カントリークラブ）。編集部撮影の写真15枚。</p></div></div>
</section>

<section class="section section-warm">
  <div class="sec-eyebrow">— Notes</div>
  <h2 class="sec-title">料金と情報について。</h2>
  <ul class="sn-list">
    <li>料金は{CHECKED_JA}に、じゃらん・楽天GORAの予約カレンダーで確認した直近14日（{PERIOD}）の18ホール最安（税込総額）です。両サイトのうち安い方を載せています。団体向け（〇組〇名以上）・年齢や性別の限定・ハーフや薄暮のプランは除いています。プランの条件（人数・昼食・時間帯）は予約画面で確認してください。</li>
    <li>住所・ホール数・距離・パー・最寄りICは楽天GORAのコース情報によります。</li>
    <li>「温泉」と書いたのは、楽天GORAの施設情報とじゃらんのコース情報の両方に温泉ありと書かれているコースです。</li>
    <li>熊本市・菊池・阿蘇・天草など、福岡から離れるコースは一覧に入れていません（阿蘇は、編集部が回った南阿蘇コースだけ番外編で紹介しています）。植木カントリークラブは、楽天GORAに直近の空きがなく、じゃらんにも掲載がないため載せていません。</li>
    <li>KAOゴルフ倶楽部はじゃらんに掲載がないため、料金は楽天GORAだけで見ています。</li>
  </ul>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Related Pages</div>
  <h2 class="sec-title">関連ページ。</h2>
  <div class="related-grid">
    <a href="saga-near-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から近い佐賀のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="oita-from-fukuoka.html" class="related-card"><span class="related-name">♨ 福岡から行く大分のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="yamaguchi-from-fukuoka.html" class="related-card"><span class="related-name">⛳ 福岡から行く山口のゴルフ場</span><span class="related-arrow">→</span></a>
    <a href="area-chikugo.html" class="related-card"><span class="related-name">⛳ 筑後・大牟田エリア（福岡県）</span><span class="related-arrow">→</span></a>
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
