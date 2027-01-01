#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「福岡のゴルフ場の料金相場」price-watch.html を作る (日本語のみ・毎月更新・月に依存しない版)。build_price_watch_2026_12.py を一般化したもの。
  日付・県などは price_watch_config_YYYY-MM.json、料金は price_watch_YYYY-MM.json と price_watch_near_YYYY-MM.json (make_price_watch_data.py で作る)。
  --month 2026-12 で動かすと 2026-12 の公開ページと1文字も違わない (2026-12-19 に確認)。
  原因の推測 (年末需要など) は書かない。数字と事実だけ。予約ボタンは book_links() が各コースページの実リンクを拾う (CLAUDE.md §9.4)。
Usage: python scripts/build_price_watch.py --month YYYY-MM [--apply] (試運転: --data-dir DIR --out FILE)
"""
import datetime, json, os, re, statistics, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MONTH = sys.argv[sys.argv.index("--month") + 1]
DATA = sys.argv[sys.argv.index("--data-dir") + 1] if "--data-dir" in sys.argv else ROOTS[0]  # 試運転用
OUT = "price-watch.html"
CFG = json.load(open(os.path.join(DATA, f"price_watch_config_{MONTH}.json"), encoding="utf-8"))


def jd(iso, year=False):
    d = datetime.date.fromisoformat(iso)
    return (f"{d.year}年" if year else "") + f"{d.month}月{d.day}日"


def jr(a, b, year=False):  # 12月3日〜16日 / 12月28日〜1月10日
    x, y = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    return jd(a, year) + "〜" + (f"{y.day}日" if (x.year, x.month) == (y.year, y.month) else jd(b))


YM = f"{int(MONTH[:4])}年{int(MONTH[5:])}月"
MM = f"{int(MONTH[5:])}月"
CHK, PREV = CFG["checked"], CFG["prev_checked"]
NCHK = CFG["near_checked"]
URL = "https://fukuoka-golf-guide.com/" + OUT
ROWS = json.load(open(os.path.join(DATA, f"price_watch_{MONTH}.json"), encoding="utf-8"))
AREA_FIX = {"century": "筑後・筑紫"}  # 朝倉市 (エリアページに未掲載・CLAUDE.md §13 は筑後)
for r in ROWS:
    r["name"] = re.sub(r"^[^\w（]+", "", r["name"]).replace(" COURSE", "").strip()
    if r["slug"] in AREA_FIX:
        r["area"] = AREA_FIX[r["slug"]]
    if r["slug"] == "pheasant":  # ¥6,490 → ¥6,489 は1円差なので「変わらず」と同じ扱いの表記にする
        r["note"] = "1円差"


# 予約ボタン: 各コースページに実際に載っている じゃらん/楽天GORA の A8 リンクをそのまま使う
# (予約不可・アフィリ除外のコースはページにリンクが無いので、自動でボタンも出ない = CLAUDE.md §9.4 に従う)
_LINKCACHE = {}
def book_links(file):
    if file not in _LINKCACHE:
        html = open(os.path.join(ROOTS[0], file), encoding="utf-8").read()
        jal = re.search(r'href="(https://px\.a8\.net/svt/ejp\?a8mat=4B1D5J\+5JG8FM[^"]+)"', html)
        rak = re.search(r'href="(https://rpx\.a8\.net/svt/ejp\?a8mat=4B1D5J\+4P34KY[^"]+)"', html)
        b = []
        if rak: b.append(f'<a class="pw-btn pw-rak" href="{rak.group(1)}" target="_blank" rel="nofollow sponsored noopener">楽天</a>')
        if jal: b.append(f'<a class="pw-btn pw-jal" href="{jal.group(1)}" target="_blank" rel="nofollow sponsored noopener">じゃらん</a>')
        _LINKCACHE[file] = "".join(b) or '<span class="pw-flat" style="font-size:12px;">公式サイト</span>'
    return _LINKCACHE[file]

N = len(ROWS)
WK = [r["wk"] for r in ROWS]
OWK = [r["old_wk"] for r in ROWS]
WE = [r["we"] for r in ROWS if r["we"]]
OWE = [r["old_we"] for r in ROWS if r["old_we"]]
both_we = [r for r in ROWS if r["we"] and r["old_we"]]
up_wk = sorted([r for r in ROWS if r["wk"] - r["old_wk"] > 1], key=lambda r: r["old_wk"] - r["wk"])
dn_wk = sorted([r for r in ROWS if r["old_wk"] - r["wk"] > 1], key=lambda r: r["wk"] - r["old_wk"])
same_wk = N - len(up_wk) - len(dn_wk)
up_we = sorted([r for r in both_we if r["we"] > r["old_we"]], key=lambda r: r["old_we"] - r["we"])
dn_we = sorted([r for r in both_we if r["we"] < r["old_we"]], key=lambda r: r["we"] - r["old_we"])
no_we = [r for r in ROWS if not r["we"]]
gap = [r["we"] - r["wk"] for r in ROWS if r["we"]]
cheap = sorted(ROWS, key=lambda r: (r["wk"], r["name"]))
under9 = sum(w <= 9000 for w in WK)
STATS = dict(n=N, med_wk=int(statistics.median(WK)), med_owk=int(statistics.median(OWK)),
             med_we=int(statistics.median(WE)), med_owe=int(statistics.median(OWE)), n_we=len(WE),
             up_wk=len(up_wk), dn_wk=len(dn_wk), same_wk=same_wk, n_both_we=len(both_we),
             up_we=len(up_we), dn_we=len(dn_we), same_we=len(both_we) - len(up_we) - len(dn_we),
             under9=under9, med_gap=int(statistics.median(gap)))
print(STATS)

# 近県: じゃらん・楽天GORA の安い方 (各コースページと同じ値)
NEAR = json.load(open(os.path.join(DATA, f"price_watch_near_{MONTH}.json"), encoding="utf-8"))
for r in NEAR:
    r["short"] = r["par"] < 60  # ショートコース (ウェルカムGC) は統計から外す
NEAR_PREFS = CFG["near_prefs"]
PREFS = "・".join(NEAR_PREFS)
HUB = {"佐賀": ("saga-near-fukuoka.html", "福岡から近い佐賀"), "大分": ("oita-from-fukuoka.html", "福岡から行く大分"), "熊本": ("kumamoto-from-fukuoka.html", "福岡から行く熊本"), "山口": ("yamaguchi-from-fukuoka.html", "福岡から行く山口")}
ROMA = {"佐賀": "Saga", "大分": "Oita", "熊本": "Kumamoto", "山口": "Yamaguchi"}
NEAR_STATS = {}
for pf in NEAR_PREFS:
    rs = [r for r in NEAR if r["pref"] == pf and not r["short"]]
    we = [r["we"] for r in rs if r["we"]]
    NEAR_STATS[pf] = dict(n=len(rs), med_wk=int(statistics.median([r["wk"] for r in rs])), med_we=int(statistics.median(we)), n_we=len(we),
                          min=min(rs, key=lambda r: r["wk"]))
NEAR_N = sum(v["n"] for v in NEAR_STATS.values())
print(NEAR_STATS)

Y = lambda v: f"¥{v:,}" if v else "—"


def diff(new, old):
    if not new or not old:
        return '<span class="pw-flat">—</span>'
    d = new - old
    if abs(d) <= 1:
        return '<span class="pw-flat">変わらず</span>'
    cls = "pw-up" if d > 0 else "pw-dn"
    return f'<span class="{cls}">{"+" if d > 0 else "−"}¥{abs(d):,}</span>'


def links(rs):
    return "・".join(f'<a href="{r["file"]}">{r["name"]}</a>' for r in rs) or "なし"


def names(rs, key_new, key_old):
    return "・".join(f'<a href="{r["file"]}">{r["name"]}</a>（{Y(r[key_old])}→{Y(r[key_new])}）' for r in rs) or "なし"


FAQ = [
    ("福岡のゴルフ場の平日料金の相場はいくらですか？",
     f"じゃらんゴルフで予約できる福岡県の{N}コースを{jd(CHK, True)}に調べたところ、平日の18ホール最安（税込総額）の中央値は¥{STATS['med_wk']:,}でした。"
     f"{N}コース中{under9}コースが¥9,000以下です。"),
    (f"{MM}は土日祝の料金が高くなりますか？",
     f"{jd(PREV)}と{jd(CHK)}の調査を比べると、土日祝の最安が上がったのは{STATS['up_we']}コース、下がったのは{STATS['dn_we']}コース、変わらなかったのは{STATS['same_we']}コースでした（両方の日に土日祝の値があった{STATS['n_both_we']}コース）。"
     f"土日祝の最安の中央値は¥{STATS['med_owe']:,}から¥{STATS['med_we']:,}になっています。"),
    ("いちばん安く回れる福岡のゴルフ場はどこですか？",
     f"{jd(CHK, True)}の調査では、平日の最安は{cheap[0]['name']}の¥{cheap[0]['wk']:,}、次が{cheap[1]['name']}の¥{cheap[1]['wk']:,}でした。"
     "最安は日付とプランで変わるので、予約サイトで確かめてください。"),
    (f"{PREFS}のゴルフ場は福岡より安いですか？",
     f"{jd(NCHK, True)}に調べた平日の18ホール最安の中央値は、" + "・".join(f"{pf}¥{NEAR_STATS[pf]['med_wk']:,}（{NEAR_STATS[pf]['n']}コース）" for pf in NEAR_PREFS)
     + f"でした。福岡県の{N}コースは¥{STATS['med_wk']:,}です。ただし近県はじゃらん・楽天GORAの安い方、福岡県はじゃらんの値なので、調べ方が少し違います。"
     "近県は高速代・移動時間もかかるので、合計で比べてください。"),
    ("この料金はどうやって調べていますか？",
     "じゃらんゴルフの各コースの予約ページから、調査日の翌日から2週間に出ている18ホールのプランを集め、平日と土日祝それぞれでいちばん安い税込総額を記録しています。"
     "ハーフ・薄暮・コンペ・年齢や性別を限ったプランは除いています。毎月はじめに同じ方法で調べて、このページを更新します。"),
]


def head(tpl):
    i = tpl.find("  <!-- Google Analytics -->")
    j = tpl.find("</style>", i) + len("</style>")
    common = tpl[i:j]
    WE_MOVE = f"{STATS['up_we']}コースで上昇" if STATS["up_we"] >= STATS["dn_we"] else f"{STATS['dn_we']}コースで下がりました"
    desc = (f"福岡のゴルフ場の料金相場を{N}コースで比較（毎月同じ方法で記録する定点観測）。{jd(CHK, True)}のじゃらん18ホール最安（税込総額）は平日の中央値¥{STATS['med_wk']:,}・"
            f"土日祝¥{STATS['med_we']:,}。{jd(PREV)}と比べて土日祝は{WE_MOVE}。全コースの平日・土日祝の最安と前回比の一覧。{PREFS}の{NEAR_N}コースも。")
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "福岡ゴルフ場ガイド", "item": "https://fukuoka-golf-guide.com/"},
        {"@type": "ListItem", "position": 2, "name": "福岡ゴルフ場の料金を比較", "item": "https://fukuoka-golf-guide.com/fees.html"},
        {"@type": "ListItem", "position": 3, "name": f"料金相場（{YM}）", "item": URL}]}
    art = {"@context": "https://schema.org", "@type": "Article",
           "headline": f"福岡のゴルフ場の料金相場（{YM}）平日・土日祝の最安を{N}コースで比較",
           "description": desc, "datePublished": "2026-12-02", "dateModified": CFG["modified"], "inLanguage": "ja",
           "mainEntityOfPage": URL, "image": "https://fukuoka-golf-guide.com/images/kurume-downhill.webp",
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
  <title>福岡のゴルフ場の料金相場【{YM}】平日・土日祝の最安を{N}コースで比較</title>
  <link rel="canonical" href="{URL}" />
  <link rel="alternate" hreflang="ja" href="{URL}">
  <link rel="alternate" hreflang="x-default" href="{URL}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="{URL}">
  <meta property="og:site_name" content="福岡ゴルフ場ガイド">
  <meta property="og:title" content="福岡のゴルフ場の料金相場（{YM}）平日・土日祝の最安を{N}コースで比較">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/kurume-downhill.webp">
{ld}

{common}

  <style>
    .pw-stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr)); gap:14px; max-width:1000px; }}
    .pw-stat {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:16px 18px; }}
    .pw-stat-label {{ font-size:12.5px; color:var(--muted); }}
    .pw-stat-num {{ font-family:var(--num); font-weight:700; font-size:26px; color:var(--forest-dark); margin:2px 0; }}
    .pw-stat-sub {{ font-size:12.5px; color:var(--charcoal); line-height:1.6; }}
    .pw-tablewrap {{ overflow-x:auto; max-width:1000px; }}
    .pw-table {{ border-collapse:collapse; width:100%; min-width:760px; font-size:13.5px; background:#fff; }}
    .pw-table th, .pw-table td {{ border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:middle; }}
    .pw-table th {{ background:#f3efe6; font-weight:700; white-space:nowrap; }}
    .pw-table td.num {{ font-family:var(--num); white-space:nowrap; text-align:right; }}
    .pw-bt {{ white-space:nowrap; }}
    .pw-btn {{ display:inline-block; color:#fff; font-weight:700; font-size:12px; padding:5px 9px; border-radius:7px; margin:2px 4px 2px 0; }}
    .pw-rak {{ background:linear-gradient(135deg,#c81d1d,#8f0000); }}
    .pw-jal {{ background:linear-gradient(135deg,#E8744C,#D15A34); }}
    .pw-table a {{ color:var(--ocean-dark); font-weight:600; }}
    .pw-up {{ color:#b3261e; font-weight:700; }}
    .pw-dn {{ color:#1a6b3c; font-weight:700; }}
    .pw-flat {{ color:var(--muted); }}
    .pw-list {{ font-size:14px; line-height:1.9; max-width:860px; padding-left:20px; }}
    .pw-list a {{ color:var(--ocean-dark); font-weight:600; }}
    .pw-filter {{ display:flex; gap:8px; flex-wrap:wrap; margin:0 0 12px; }}
    .pw-filter button {{ border:1px solid var(--line); background:#fff; border-radius:999px; padding:6px 12px; font-size:13px; cursor:pointer; }}
    .pw-filter button.on {{ background:var(--forest-dark); color:#fff; border-color:var(--forest-dark); }}
  </style>
</head>
"""


def body():
    s = STATS
    o = ['<body>',
         '<style>.ad-disclosure{background:#f4f1ea;color:#555;font-size:11.5px;line-height:1.6;padding:8px 16px;text-align:center;border-bottom:1px solid #e3ddcf;font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP",sans-serif;}.ad-disclosure strong{color:#333;}.ad-disclosure a{color:#555;text-decoration:underline;}body>.back-link,body>.lang-switcher{top:46px;}@media (max-width:900px){.ad-disclosure{font-size:11px;padding:7px 12px;}.ad-disclosure .ad-d-long{display:none;}body>.back-link,body>.lang-switcher{position:absolute;}}</style>',
         '<div class="ad-disclosure" role="note"><strong>【PR】</strong>本ページはアフィリエイト広告を含みます。<span class="ad-d-long">掲載している予約サイト等のリンクから予約・購入されると、当サイトに報酬が支払われる場合があります。</span><a href="editorial-policy.html">詳しく</a></div>',
         '', '<a href="/" class="back-link">← Top</a>', '',
         '<section class="hero">',
         '  <img class="hero-photo" src="images/kurume-downhill.webp" alt="久留米カントリークラブのティーグラウンドからの眺め（編集部撮影の実写真）" fetchpriority="high">',
         '  <div class="hero-img"></div>',
         '  <div class="hero-inner">',
         '    <div class="hero-eyebrow">— Fukuoka Golf Price Watch</div>',
         '    <h1 class="hero-title">福岡のゴルフ場、<br>料金の相場。</h1>',
         f'    <p class="hero-sub">じゃらんゴルフで予約できる福岡県の{s["n"]}コースの料金を、毎月はじめに同じ方法で記録しています。今回は<strong>{jd(CHK, True)}</strong>の調査。前回（{jd(PREV)}）からの変化も並べました。<a href="#near" style="color:#fff;text-decoration:underline;">{PREFS}の{len(NEAR)}コース</a>も載せています。</p>',
         '    <div class="hero-badges">',
         f'      <span class="hero-badge">⛳ {s["n"]}コース</span>',
         '      <span class="hero-badge">💴 18ホール最安・税込総額</span>',
         f'      <span class="hero-badge">📅 {jd(CHK, True)}調査</span>',
         '    </div>', '  </div>', '</section>', '']
    # 要点
    o += ['<section class="section">',
          '  <div class="sec-eyebrow">— Summary</div>',
          f'  <h2 class="sec-title">{MM}の要点。</h2>',
          '  <div class="pw-stats">',
          f'    <div class="pw-stat"><div class="pw-stat-label">平日の最安（中央値）</div><div class="pw-stat-num">¥{s["med_wk"]:,}</div><div class="pw-stat-sub">前回 ¥{s["med_owk"]:,}。{s["n"]}コース中 {s["same_wk"]} が同じ額、{s["up_wk"]} が上がり、{s["dn_wk"]} が下がりました。</div></div>',
          f'    <div class="pw-stat"><div class="pw-stat-label">土日祝の最安（中央値）</div><div class="pw-stat-num">¥{s["med_we"]:,}</div><div class="pw-stat-sub">前回 ¥{s["med_owe"]:,}。比べられる{s["n_both_we"]}コースのうち {s["up_we"]} が上がり、{s["dn_we"]} が下がりました。</div></div>',
          f'    <div class="pw-stat"><div class="pw-stat-label">平日 ¥9,000 以下で回れる</div><div class="pw-stat-num">{s["under9"]}<span style="font-size:15px;"> / {s["n"]}コース</span></div><div class="pw-stat-sub">最安は{cheap[0]["name"]}の ¥{cheap[0]["wk"]:,}。</div></div>',
          f'    <div class="pw-stat"><div class="pw-stat-label">土日祝と平日の差（中央値）</div><div class="pw-stat-num">¥{s["med_gap"]:,}</div><div class="pw-stat-sub">土日祝の値がある{s["n_we"]}コースで計算。平日に回せるとこれだけ安くなります。</div></div>',
          '  </div>',
          '  <ul class="pw-list" style="margin-top:18px;">',
          f'    <li><strong>平日が下がったコース</strong>：{names(dn_wk, "wk", "old_wk")}</li>',
          f'    <li><strong>平日が上がったコース</strong>：{names(up_wk, "wk", "old_wk")}</li>',
          f'    <li><strong>土日祝が大きく上がったコース</strong>（¥3,000以上）：{names([r for r in up_we if r["we"] - r["old_we"] >= 3000], "we", "old_we")}</li>',
          *([f'    <li><strong>土日祝が大きく下がったコース</strong>（¥3,000以上）：{names([r for r in dn_we if r["old_we"] - r["we"] >= 3000], "we", "old_we")}</li>'] if [r for r in dn_we if r["old_we"] - r["we"] >= 3000] and MONTH != "2026-12" else []),
          *([f'    <li><strong>{jr(*CFG["period"])}に土日祝の18ホールプランがじゃらんに出ていなかったコース</strong>：{links([r for r in no_we if r["old_we"]])}（前回はあり）</li>'] if [r for r in no_we if r["old_we"]] else []),
          *[f'    <li>{x}</li>' for x in CFG.get("notes", [])],
          '  </ul>',
          '  <p style="font-size:12.5px;color:var(--muted);max-width:860px;">※ ここでの「最安」は、その2週間にじゃらんに出ていた18ホールのプランのいちばん安いものです。料金表そのものが変わったときだけでなく、安いプランが売り切れたり、新しいプランが出たりしても動きます。</p>',
          '</section>', '']
    # 全コース表
    o += ['<section class="section section-pale">',
          '  <div class="sec-eyebrow">— All Courses</div>',
          f'  <h2 class="sec-title">{s["n"]}コースの一覧（平日が安い順）。</h2>',
          f'  <p class="sec-desc">コース名から各コースのページへ。右の「楽天」「じゃらん」から、そのコースの予約ページに進めます。「前回比」は{jd(PREV)}の調査との差です。</p>',
          '  <div class="pw-filter" role="group" aria-label="エリアで絞り込む" data-target="pw-fukuoka"><button class="on" data-area="">すべて</button>'
          + "".join(f'<button data-area="{a}">{a}</button>' for a in ["福岡市・近郊", "糸島", "北九州・宗像", "筑後・筑紫", "筑豊"]) + '</div>',
          '  <div class="pw-tablewrap"><table class="pw-table" id="pw-fukuoka"><thead><tr><th>コース</th><th>エリア</th><th>平日の最安</th><th>前回比</th><th>土日祝の最安</th><th>前回比</th><th>予約</th></tr></thead><tbody>']
    for r in cheap:
        we_cell = Y(r["we"]) if r["we"] else '<span class="pw-flat">出ていない</span>'
        o.append(f'    <tr data-area="{r["area"]}"><td><a href="{r["file"]}">{r["name"]}</a></td><td>{r["area"]}</td><td class="num">{Y(r["wk"])}</td><td class="num">{diff(r["wk"], r["old_wk"])}</td><td class="num">{we_cell}</td><td class="num">{diff(r["we"], r["old_we"])}</td><td class="pw-bt">{book_links(r["file"])}</td></tr>')
    o += ['  </tbody></table></div>',
          f'  <p style="font-size:12.5px;color:var(--muted);margin-top:10px;max-width:860px;">「出ていない」= {jr(*CFG["period"])}に、じゃらんで土日祝の18ホールプランが見つからなかったコース。楽天GORAや公式サイトでは予約できることがあります。楽天GORAだけ・公式サイトだけで予約できるコースはこの表に入っていません（<a href="fees.html">料金比較のページ</a>を見てください）。</p>',
          '</section>', '']
    # 近県
    o += ['<section class="section" id="near">',
          '  <div class="sec-eyebrow">— ' + " · ".join(ROMA[p] for p in NEAR_PREFS) + '</div>',
          f'  <h2 class="sec-title">{PREFS}の料金相場。</h2>',
          f'  <p class="sec-desc">福岡から車で行ける近県の{len(NEAR)}コースです。{jd(NCHK, True)}に、じゃらん・楽天GORAの予約カレンダーで{jr(*CFG["near_period"])}の18ホール最安（税込総額）を調べ、<strong>両サイトの安い方</strong>を載せています（各コースのページと同じ値）。</p>',
          '  <div class="pw-stats">']
    for pf in NEAR_PREFS:
        v = NEAR_STATS[pf]
        o.append(f'    <div class="pw-stat"><div class="pw-stat-label">{pf}（{v["n"]}コース）平日の最安・中央値</div><div class="pw-stat-num">¥{v["med_wk"]:,}</div><div class="pw-stat-sub">土日祝の中央値 ¥{v["med_we"]:,}（{v["n_we"]}コース）。平日の最安は{v["min"]["name"]}の ¥{v["min"]["wk"]:,}。</div></div>')
    o += ['  </div>',
          f'  <p style="font-size:12.5px;color:var(--muted);max-width:860px;margin-top:10px;">※ 福岡県の{N}コース（平日の中央値 ¥{s["med_wk"]:,}）はじゃらんだけの値なので、調べ方が少し違います。近県は高速代と移動時間もかかります。'
          + "".join(f'ショートコースの<a href="{r["file"]}">{r["name"]}</a>（9ホール・パー{r["par"]}）は中央値に入れていません。' for r in NEAR if r["short"]) + '</p>',
          '  <div class="pw-filter" role="group" aria-label="県で絞り込む" data-target="pw-near"><button class="on" data-area="">すべて</button>'
          + "".join(f'<button data-area="{a}">{a}</button>' for a in NEAR_PREFS) + '</div>',
          '  <div class="pw-tablewrap"><table class="pw-table" id="pw-near"><thead><tr><th>コース</th><th>県・市町</th><th>平日の最安</th><th>前回比</th><th>土日祝の最安</th><th>前回比</th><th>予約</th></tr></thead><tbody>']
    for r in sorted(NEAR, key=lambda r: (r["wk"], r["name"])):
        we_cell = Y(r["we"]) if r["we"] else '<span class="pw-flat">空きなし</span>'
        nm = r["name"] + ('<br><span class="pw-flat" style="font-size:12px;">ショートコース</span>' if r["short"] else
                          '<br><span class="pw-flat" style="font-size:12px;">9ホールを2周</span>' if r["holes"] == 9 else "")
        o.append(f'    <tr data-area="{r["pref"]}"><td><a href="{r["file"]}">{nm}</a></td><td>{r["pref"]}・{r["city"]}</td><td class="num">{Y(r["wk"])}</td><td class="num">{diff(r["wk"], r["old_wk"])}</td><td class="num">{we_cell}</td><td class="num">{diff(r["we"], r["old_we"])}</td><td class="pw-bt">{book_links(r["file"])}</td></tr>')
    o += ['  </tbody></table></div>',
          f'  <p style="font-size:12.5px;color:var(--muted);margin-top:10px;max-width:860px;">「前回比」は、{CFG["near_prev_text"]}に同じ方法で調べた値との差です。「空きなし」= {jr(*CFG["near_period"])}に、両サイトとも土日祝の18ホールの空きが見つからなかったコース。'
          '近県のまとめ: ' + "・".join(f'<a href="{HUB[p][0]}">{HUB[p][1]}</a>' for p in NEAR_PREFS) + '</p>',
          '</section>', '']
    # 調べ方
    o += ['<section class="section">',
          '  <div class="sec-eyebrow">— Method</div>',
          '  <h2 class="sec-title">調べ方。</h2>',
          '  <ul class="pw-list">',
          f'    <li>じゃらんゴルフの各コースの予約ページを、調査日の翌日から14日分（今回は{jr(*CFG["period"], True)}）読み、18ホールのプランの<strong>税込総額</strong>を集めました。</li>',
          '    <li>平日と土日祝それぞれで、いちばん安い額を「最安」としています。ハーフ・薄暮・ナイター・コンペ・年齢や性別を限ったプランは除いています。</li>',
          *(['    <li>1月1日〜3日と、正月の特別料金のプランは除いています。</li>'] if CFG.get("newyear_excluded") else []),
          f'    <li>前回は{jd(PREV, True)}に、同じ方法で調べた値です（{jd(CFG["prev_from"])}からの2週間）。</li>',
          f'    <li>{PREFS}は、じゃらんと楽天GORAの両方を同じ条件で調べ、安い方を載せています（{jd(NCHK, True)}に、{jr(*CFG["near_period"])}分）。</li>',
          '    <li>毎月はじめに調べ直して、このページを更新します。予約するときの料金は、日付・人数・プランで変わるので、予約サイトで確かめてください。</li>',
          '  </ul>',
          '</section>', '']
    # FAQ
    o += ['<section class="section section-pale">', '  <div class="sec-eyebrow">— FAQ</div>', '  <h2 class="sec-title">よくある質問。</h2>', '  <div class="faq-list">']
    for q, a in FAQ:
        o.append(f'    <div class="faq-item"><p class="faq-q">{q}</p><p class="faq-a">{a}</p></div>')
    o += ['  </div>', '</section>', '']
    o += ['<section class="section section-warm">',
          '  <div class="sec-eyebrow">— Related Pages</div>',
          '  <h2 class="sec-title">関連ページ。</h2>',
          '  <div class="related-grid">',
          '    <a href="fees.html" class="related-card"><span class="related-name">💴 福岡の全コースの料金比較</span><span class="related-arrow">→</span></a>',
          '    <a href="book-fukuoka-cheap.html" class="related-card"><span class="related-name">💰 平日¥8,000以下で回れるコース</span><span class="related-arrow">→</span></a>',
          '    <a href="hub-budget.html" class="related-card"><span class="related-name">🎯 コスパ重視のゴルフ場</span><span class="related-arrow">→</span></a>',
          '    <a href="saga-near-fukuoka.html" class="related-card"><span class="related-name">🚗 福岡から近い佐賀のゴルフ場</span><span class="related-arrow">→</span></a>',
          '    <a href="oita-from-fukuoka.html" class="related-card"><span class="related-name">♨️ 福岡から行く大分のゴルフ場</span><span class="related-arrow">→</span></a>',
          *(['    <a href="yamaguchi-from-fukuoka.html" class="related-card"><span class="related-name">🌉 福岡から行く山口のゴルフ場</span><span class="related-arrow">→</span></a>'] if "山口" in NEAR_PREFS else []),
          '    <a href="/" class="related-card"><span class="related-name">🏠 福岡の全50コースを比べる</span><span class="related-arrow">→</span></a>',
          '  </div>', '</section>', '',
          '<footer>', '  ⛳ 福岡ゴルフ場ガイド ｜ Fukuoka Golf Guide<br>', '  <small><a href="/">トップへ戻る</a></small>',
          '  <!-- privacy-link-v1 --><div style="margin-top:6px;"><small><a href="privacy.html">プライバシーポリシー</a></small></div>',
          '</footer>', '',
          '<button id="btt" onclick="window.scrollTo({top:0,behavior:\'smooth\'})" aria-label="トップに戻る">▲</button>', '',
          '<script>',
          '  (function(){',
          "    var btn = document.getElementById('btt');",
          "    window.addEventListener('scroll', function(){ btn.classList.toggle('show', window.scrollY > 400); }, {passive:true});",
          "    document.querySelectorAll('.pw-filter').forEach(function(g){",
          "      var bs = g.querySelectorAll('button'), t = document.getElementById(g.getAttribute('data-target'));",
          "      bs.forEach(function(b){ b.addEventListener('click', function(){",
          "        bs.forEach(function(x){ x.classList.toggle('on', x === b); });",
          "        var a = b.getAttribute('data-area');",
          "        t.querySelectorAll('tbody tr').forEach(function(tr){ tr.style.display = (!a || tr.getAttribute('data-area') === a) ? '' : 'none'; });",
          "      }); });",
          "    });",
          '  })();',
          '</script>', '',
          '<!-- site-search-v1 --><script src="site-search.js" defer></script>',
          '</body>', '</html>']
    return "\n".join(o) + "\n"


tpl = open(os.path.join(ROOTS[0], "shortcourse-fukuoka.html"), "rb").read().decode("utf-8").replace("\r\n", "\n")
html = head(tpl) + body()
assert "G-PENH0Z4VT7" in html
if "--out" in sys.argv:  # 試運転: 指定したファイルにだけ書く
    open(sys.argv[sys.argv.index("--out") + 1], "wb").write(html.encode("utf-8"))
    sys.exit("wrote test file")
for root in ROOTS:
    p = os.path.join(root, OUT)
    st = "same" if os.path.exists(p) and open(p, "rb").read().decode("utf-8").replace("\r\n", "\n") == html else ("update" if os.path.exists(p) else "create")
    print(root[-6:], OUT, st, len(html), "chars")
    if APPLY and st != "same":
        open(p, "wb").write(html.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
