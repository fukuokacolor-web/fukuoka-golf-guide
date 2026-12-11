#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
福岡のゴルフコンペ (幹事向け) ページ hub-compe.html を作り直す (日本語のみ・2026-11-29・オーナー依頼)。
  旧ページ (2026-08-08) の誤り: フェザントを糸島・セントラルを筑豊と表記、「じゃらんは幹事に人数分ポイント」(じゃらん公式で確認できず) → 削除。
  データ: scripts/.cache/compe_scan.json (scripts/compe_scan_2026.py・2026-11-29)
    じゃらん: 直近14日の予約ページで名前に「コンペ」を含むプラン (オープンコンペ・○○CUP は一般参加の大会なので除く)、コース情報の「コンペルーム」
    楽天GORA: コースガイドの「コンペルーム」
  対象: 予約サイトで予約できる福岡のコース (公式のみ10コースは除く・CLAUDE.md §9.4)
  費用の情報: 楽天GORA コンペ予約ページ (gora.golf.rakuten.co.jp/doc/compe/・2026-11-29 確認) のクーポン・キャンペーン
Usage: python scripts/build_compe_page_2026.py [--apply]
"""
import json, os, re, sys, html as H
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
R0 = ROOTS[0]
OUT = "hub-compe.html"
SCAN = json.load(open(os.path.join(R0, "scripts", ".cache", "compe_scan.json"), encoding="utf-8"))
CHECKED_JA = "2026年11月29日"
OFFICIAL = {"fukuokacc", "wakamatsu", "genkai", "koga", "moji", "classic", "kokura", "queenshill", "raizan", "keya"}
OPEN = re.compile(r"オープン|CUP|カップ|参加賞")


def jalan_url(jid):
    return f"https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc{jid}%2F"


def rakuten_url(cid):
    u = f"https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


def city(slug):
    b = open(os.path.join(R0, f"course-{slug}.html"), encoding="utf-8", errors="ignore").read()
    m = re.search(r'"addressLocality"\s*:\s*"([^"]+)"', b)
    c = m.group(1) if m else ""
    return {"century": "朝倉市"}.get(slug, c)


PERKS = [(r"指定昼食|昼食付", "昼食付"), (r"昼食補助|食事補助|昼食券", "昼食補助"), (r"ドリンク|1D", "ドリンク付"),
         (r"料理", "パーティー料理付"), (r"ボール", "ボール付"), (r"ツアーティ", "ティー付"), (r"お土産", "お土産付"),
         (r"3B割増無|３B割増無", "3人組の割増なし"), (r"特典付", "特典付（内容は備考で確認）")]


def perks(names):
    s = " ".join(names).replace("大抽選会ボール付", "")  # じゃらんの大抽選会キャンペーンの表示で、プランの特典ではない
    out = []
    for pat, lab in PERKS:
        if re.search(pat, s) and lab not in out:
            out.append(lab)
    if "昼食付" in out and "昼食補助" in out:
        pass
    return out


def groups(names):
    g = []
    for n in names:
        m = re.search(r"([2-9２-９])組([0-9０-９]+)名", n)
        if m:
            g.append((int(m.group(1).translate(str.maketrans("２３４５６７８９", "23456789"))), int(m.group(2).translate(str.maketrans("０１２３４５６７８９", "0123456789")))))
    return min(g) if g else None


def room_text(r):
    j = (r.get("jalan_info") or {}).get("コンペルーム")
    k = r.get("rakuten_room")
    parts = []
    if k:
        parts.append(f"{H.escape(k)}<span class='cp-src'>楽天GORA</span>")
    if j and j not in ("なし", "-"):
        parts.append(f"{H.escape(j.replace(chr(92), '¥'))}<span class='cp-src'>じゃらん</span>")
    elif j == "なし" and not k:
        parts.append("なし<span class='cp-src'>じゃらん</span>")
    return "<br>".join(parts) if parts else "記載なし"


rows_plan, rows_room = [], []
for slug, r in SCAN["courses"].items():
    if slug in OFFICIAL:
        continue
    ps = [p for p in (r.get("compe_plans") or []) if not OPEN.search(p["name"])]
    name = r["name"].replace("旧：油山ゴルフクラブ", "")
    c = city(slug)
    btns = ""
    if r.get("rakuten_cid"):
        btns += f'<a href="{rakuten_url(r["rakuten_cid"])}" class="cp-btn cp-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORA</a>'
    if r.get("jalan_id"):
        btns += f'<a href="{jalan_url(r["jalan_id"])}" class="cp-btn cp-jal" target="_blank" rel="nofollow sponsored noopener">じゃらん</a>'
    if ps:
        wk = [p["total"] for p in ps if not p["weekend"]]
        we = [p["total"] for p in ps if p["weekend"]]
        g = groups([p["name"] for p in ps])
        rows_plan.append(dict(slug=slug, name=name, city=c, wk=min(wk) if wk else None, we=min(we) if we else None,
                              g=g, perks=perks([p["name"] for p in ps]), room=room_text(r), btns=btns))
    else:
        rt = room_text(r)
        if rt not in ("記載なし", "なし<span class='cp-src'>じゃらん</span>") and "ご使用はできません" not in rt:
            rows_room.append(dict(slug=slug, name=name, city=c, room=rt, btns=btns))
rows_plan.sort(key=lambda x: (x["wk"] or 99999, x["we"] or 99999))
rows_room.sort(key=lambda x: x["name"])
yen = lambda v: f"¥{v:,}" if v else "—"

plan_html = "".join(
    f'<tr><td><a href="course-{x["slug"]}.html">{x["name"]}</a><small>{x["city"]}</small></td>'
    f'<td>{x["g"][0]}組{x["g"][1]}名〜</td>' if x["g"] else
    f'<tr><td><a href="course-{x["slug"]}.html">{x["name"]}</a><small>{x["city"]}</small></td><td>—</td>'
    for x in [])  # placeholder (組み立ては下で)
plan_rows = []
for x in rows_plan:
    g = f'{x["g"][0]}組{x["g"][1]}名〜' if x["g"] else "プランの備考で確認"
    tags = "".join(f'<span class="cp-tag">{p}</span>' for p in x["perks"]) or "—"
    plan_rows.append(f'<tr><td class="cp-name"><a href="course-{x["slug"]}.html">{x["name"]}</a><small>{x["city"]}</small></td>'
                     f'<td>{g}</td><td class="cp-num">{yen(x["wk"])}</td><td class="cp-num">{yen(x["we"])}</td>'
                     f'<td>{tags}</td><td class="cp-room">{x["room"]}</td><td class="cp-bt">{x["btns"]}</td></tr>')
room_rows = [f'<tr><td class="cp-name"><a href="course-{x["slug"]}.html">{x["name"]}</a><small>{x["city"]}</small></td><td class="cp-room">{x["room"]}</td><td class="cp-bt">{x["btns"]}</td></tr>'
             for x in rows_room]

TASKS = [
    ("2〜3か月前", ["日程の候補を2〜3つ出し、参加者に予定を聞く", "1人あたりの予算（プレー代＋懇親会・賞品代）を決める", "組数を見込む（4人で1組。3人組だと割増がつくプランもあるので、人数は4の倍数にできると安心）"]),
    ("2か月前", ["ゴルフ場とプランを選んで予約する（下の表。組数条件・昼食・コンペルームを確認）", "コンペルームや表彰式の会場を使うなら、予約時にゴルフ場へ伝える", "楽天GORAのコンペ早期予約（3組9名以上・2か月以上先）を使うなら、この時期に予約"]),
    ("1か月前", ["参加者を確定し、案内（日時・集合時刻・場所・服装・会費・競技方法）を送る", "競技方法を決める（新ペリア方式なら、ハンディがない人どうしでも順位がつけやすい）", "賞品の予算と内容を決める（優勝・準優勝・ドラコン・ニアピン・ブービーなど）"]),
    ("2週間前", ["組み合わせ表を作る（初対面どうし・同じ腕前の人を混ぜるなど）", "賞品を手配する", "キャンセルの規定を確認しておく（日付によってキャンセル料がかかる）"]),
    ("1週間前〜前日", ["組み合わせ表をゴルフ場へ送る（必要なコースのみ）", "天気を確認し、雨天時の連絡方法を決める", "集計表・筆記用具・賞品・ドラコン/ニアピンの旗を用意"]),
    ("当日", ["早めに着いて受付・コンペルームを確認", "スタート前に競技方法と注意事項を案内", "スコアを集計し、表彰・集合写真"]),
    ("後日", ["会費の精算と、参加者へのお礼・結果の連絡", "次回のために、日程・人数・費用を記録しておく"]),
]
task_html = "".join(f'<div class="cp-step"><div class="cp-when">{w}</div><ul>{"".join(f"<li>{t}</li>" for t in ts)}</ul></div>' for w, ts in TASKS)

FAQ = [
    ("コンペプランは何人から予約できますか?", "コースとプランによって違います。2026年11月29日に見たじゃらんのコンペプランでは「2組6名以上」「3組9名以上」「3組10名以上」が多く見られました。予約するプランの条件で確認してください。"),
    ("コンペルームは無料で使えますか?", "コースによって違います。じゃらんのコース情報には「最低利用料金」が書かれているコース（久山・伊都・二丈・フェザントなど）があり、楽天GORAには「1ドリンクの注文から」使えると書かれているコース（チサン遠賀・かほ・レイクサイドなど）があります。料金の条件は予約時にゴルフ場へ確認してください。"),
    ("幹事の費用を抑える方法はありますか?", "楽天GORAのコンペ予約では、2026年11月29日時点で、組数に応じた割引クーポン（2組6名以上で1,300円・5組18名以上で5,000円、いずれも先着）や、2か月以上先の予約でポイントがつくキャンペーンがあります。プランに昼食やドリンクがついているものを選ぶと、当日の集金がシンプルになります。"),
    ("表彰式はどこでしますか?", "コンペルームがあるコースはそこで、ないコースはレストランで行うのが一般的です。表のコンペルーム欄で、楽天GORA・じゃらんに書かれた部屋数や人数を確認できます。"),
]
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)
faq_html = "".join(f'<div class="cp-faq"><div class="q">Q. {q}</div><div class="a">{a}</div></div>' for q, a in FAQ)

RAK_DOC = '<a href="https://gora.golf.rakuten.co.jp/doc/compe/" target="_blank" rel="noopener">楽天GORAのコンペ予約ページ</a>'
title = "福岡のゴルフコンペ｜幹事のやることリストと、コンペプラン・コンペルームのあるコース【2026年版】"
desc = (f"福岡でゴルフコンペの幹事をする人へ。2か月前から当日までのやることリスト、コンペプランのある{len(rows_plan)}コースの料金と特典、"
        f"コンペルームの広さ・利用料金、費用を抑えるクーポンをまとめました（{CHECKED_JA}確認）。")

tpl = open(os.path.join(R0, "book-fukuoka-tomorrow.html"), encoding="utf-8").read()
shared_head = tpl[tpl.index("  <!-- Google Analytics -->"):tpl.index("</style>", tpl.index("  <style>")) + len("</style>")]
body_start = tpl.index("<body>") + len("<body>")
disclosure = tpl[body_start:tpl.index('<a href="/" class="back-link">')]
footer = tpl[tpl.index("<footer>"):]
CSS = """
  <style>
    .cp-tablewrap { overflow-x:auto; -webkit-overflow-scrolling:touch; }
    .cp-table { border-collapse:collapse; width:100%; min-width:900px; font-size:13px; background:#fff; }
    .cp-table th, .cp-table td { border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:top; }
    .cp-table th { background:#f3efe6; font-weight:700; white-space:nowrap; }
    .cp-name a { font-weight:700; color:var(--forest-dark); }
    .cp-name small { display:block; color:var(--muted); font-size:11.5px; }
    .cp-num { font-family:var(--num); white-space:nowrap; font-weight:700; color:var(--orange-dark); }
    .cp-room { font-size:12px; line-height:1.6; }
    .cp-src { display:inline-block; font-size:10.5px; color:var(--muted); background:#f3efe6; border-radius:4px; padding:0 4px; margin-left:4px; }
    .cp-tag { display:inline-block; font-size:11.5px; background:#eef5ef; color:var(--forest-dark); border-radius:6px; padding:1px 6px; margin:0 4px 4px 0; }
    .cp-bt { white-space:nowrap; }
    .cp-btn { display:inline-block; color:#fff; font-weight:700; font-size:12px; padding:6px 10px; border-radius:8px; margin:0 4px 4px 0; }
    .cp-rak { background:linear-gradient(135deg,#c81d1d,#8f0000); }
    .cp-jal { background:linear-gradient(135deg,var(--orange),var(--orange-dark)); }
    .cp-steps { display:grid; gap:12px; max-width:900px; }
    .cp-step { background:#fff; border:1px solid var(--line); border-radius:14px; padding:14px 18px; display:grid; grid-template-columns:130px 1fr; gap:12px; }
    .cp-when { font-family:var(--serif); font-weight:700; color:var(--forest-dark); font-size:15px; }
    .cp-step ul { margin:0; padding-left:18px; font-size:14px; line-height:1.8; }
    .cp-step li { list-style:"☐ "; }
    @media (max-width:600px){ .cp-step { grid-template-columns:1fr; gap:4px; } }
    .cp-save { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr)); gap:12px; }
    .cp-card { background:#fff; border:1px solid var(--line); border-radius:14px; padding:16px 18px; font-size:14px; line-height:1.8; }
    .cp-card h3 { font-family:var(--serif); font-size:16px; color:var(--forest-dark); margin:0 0 6px; }
    .cp-faq { background:#fff; border:1px solid var(--line); border-radius:12px; padding:16px 20px; margin-bottom:12px; max-width:880px; }
    .cp-faq .q { font-family:var(--serif); font-weight:700; color:var(--forest); margin-bottom:6px; }
    .cp-faq .a { font-size:14px; line-height:1.85; color:#4b5563; }
    .cp-list { font-size:13.5px; line-height:1.9; max-width:880px; padding-left:20px; }
    @media print { .hero, .site-header, footer, .back-link, .ss-wrap, .cp-bt, .cp-prize { display:none !important; } }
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
  <title>{title} | 福岡ゴルフ場ガイド</title>
  <link rel="canonical" href="https://fukuoka-golf-guide.com/{OUT}" />
  <link rel="alternate" hreflang="ja" href="https://fukuoka-golf-guide.com/{OUT}">
  <link rel="alternate" hreflang="x-default" href="https://fukuoka-golf-guide.com/{OUT}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="https://fukuoka-golf-guide.com/{OUT}">
  <meta property="og:site_name" content="福岡ゴルフ場ガイド">
  <meta property="og:title" content="福岡のゴルフコンペ｜幹事のやることリストとコンペ向きのコース">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/chisan-onga-play-2.webp">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {{"@type":"ListItem","position":1,"name":"福岡ゴルフ場ガイド","item":"https://fukuoka-golf-guide.com/"}},
    {{"@type":"ListItem","position":2,"name":"福岡のゴルフコンペ","item":"https://fukuoka-golf-guide.com/{OUT}"}}]}}
  </script>
  <script type="application/ld+json">{faq_ld}</script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="/" class="back-link">← Top</a>

<section class="hero">
  <img class="hero-photo" src="images/chisan-onga-play-2.webp" alt="イメージ写真（福岡県のチサンカントリークラブ遠賀・編集部撮影）" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Golf Competitions in Fukuoka</div>
    <h1 class="hero-title">福岡のゴルフコンペ、<br>幹事のための一枚。</h1>
    <p class="hero-sub">2か月前から当日までのやることリストと、コンペプランやコンペルームのある福岡のコース。費用を抑えるクーポンまで、予約サイトの掲載で確かめてまとめました。</p>
    <div class="hero-badges">
      <span class="hero-badge">☐ やることリスト</span>
      <span class="hero-badge">⛳ コンペプラン {len(rows_plan)}コース</span>
      <span class="hero-badge">📅 {CHECKED_JA}確認</span>
    </div>
  </div>
</section>

<section class="section">
  <div class="sec-eyebrow">— Organizer's Checklist</div>
  <h2 class="sec-title">幹事のやることリスト。</h2>
  <p class="sec-desc">印刷して、終わったものにチェックを入れながら使えます（印刷するときは、ページ上部の写真や予約ボタンは省かれます）。</p>
  <div class="cp-steps">{task_html}</div>
  <div class="cp-card cp-prize" style="max-width:900px;margin-top:16px;"><!-- compe-prize-a8-v1 -->
    <h3>🎁 賞品の手配</h3>
    <p>賞品をネットでまとめて頼むなら、ゴルフコンペ・二次会向けの景品の専門店もあります。目録とパネルをつけて届けてくれる景品があり、当日に重い賞品を運ばなくて済みます。</p>
    <p style="margin-top:8px;"><a href="https://px.a8.net/svt/ejp?a8mat=4BIO5N+7BR1RM+20XU+HV7V6" target="_blank" rel="nofollow sponsored noopener" style="color:var(--ocean);border-bottom:1px solid var(--ocean);font-weight:700;">景品いちば（ゴルフコンペの景品）を見る →</a><img border="0" width="1" height="1" src="https://www17.a8.net/0.gif?a8mat=4BIO5N+7BR1RM+20XU+HV7V6" alt="" style="display:inline;"></p>
    <p style="font-size:12px;color:var(--muted);margin-top:6px;">広告リンクです。届くまでの日数・送料は購入ページで確認してください。</p>
  </div>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Save on Costs</div>
  <h2 class="sec-title">費用を抑えるには。</h2>
  <div class="cp-save">
    <div class="cp-card"><h3>楽天GORAのコンペ用クーポン</h3>2026年11月29日時点で、2組6名以上で1,300円引き、5組18名以上で5,000円引きのクーポンが配られています（いずれも先着・1人予約やリクエスト予約は対象外）。予約は2027年1月31日まで、プレーは4月30日まで。詳しくは{RAK_DOC}で。</div>
    <div class="cp-card"><h3>早めに予約してポイント</h3>楽天GORAでは、3組9名以上・2か月以上先の予約で、エントリーするとプレー人数×最大300ポイントがつくキャンペーンがあります。10組37名以上なら、コンペデスク経由で8,000円分のクーポンがあります（2026年11月29日・{RAK_DOC}）。</div>
    <div class="cp-card"><h3>コンペルームの料金を確かめる</h3>じゃらんのコース情報に「最低利用料金」が書かれているコース（久山 1,100円・伊都 1,080円・二丈 1,000円（税別）・フェザント 540円）や、楽天GORAに「1ドリンクの注文から」使えると書かれているコース（チサン遠賀・かほ・レイクサイド）があります。何人分・1部屋あたりかなどの条件は、予約時にゴルフ場へ確認してください。</div>
    <div class="cp-card"><h3>昼食・ドリンク付きのプランを選ぶ</h3>昼食やドリンクがプランに含まれていると、当日の精算が1回で済み、会費も決めやすくなります。表の「プランの特典」で、昼食付・ドリンク付・パーティー料理付のプランがあるコースを探せます。</div>
  </div>
</section>

<section class="section">
  <div class="sec-eyebrow">— Courses with Competition Plans</div>
  <h2 class="sec-title">コンペプランのある{len(rows_plan)}コース。</h2>
  <p class="sec-desc">{CHECKED_JA}に、じゃらんの予約ページで直近14日（11/30〜12/13）に出ていたコンペプランの最安（1人・税込総額）です。一般参加の「オープンコンペ」は除いています。特典はプラン名に書かれた内容で、プランによって違います。表は横にスクロールできます。</p>
  <div class="cp-tablewrap"><table class="cp-table">
    <thead><tr><th>コース</th><th>組数の条件</th><th>平日の最安</th><th>土日祝の最安</th><th>プランの特典</th><th>コンペルーム</th><th>予約</th></tr></thead>
    <tbody>{"".join(plan_rows)}</tbody></table></div>
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Other Courses with Competition Rooms</div>
  <h2 class="sec-title">ほかに、コンペルームのあるコース。</h2>
  <p class="sec-desc">直近14日にじゃらんのコンペプランは見つからなかったものの、楽天GORA・じゃらんのコース情報にコンペルームの記載があるコースです。通常のプランで予約して、コンペルームの利用をゴルフ場に相談できます。</p>
  <div class="cp-tablewrap"><table class="cp-table" style="min-width:620px;">
    <thead><tr><th>コース</th><th>コンペルーム</th><th>予約</th></tr></thead>
    <tbody>{"".join(room_rows)}</tbody></table></div>
</section>

<section class="section">
  <div class="sec-eyebrow">— FAQ</div>
  <h2 class="sec-title">よくある質問。</h2>
  {faq_html}
</section>

<section class="section section-pale">
  <div class="sec-eyebrow">— Notes</div>
  <h2 class="sec-title">情報について。</h2>
  <ul class="cp-list">
    <li>コンペプランと料金は、{CHECKED_JA}にじゃらんの予約ページで確認したものです。プランは月ごとに入れ替わるので、予約時に最新の内容と組数の条件を確認してください。</li>
    <li>コンペルームの欄は、楽天GORAとじゃらんのコース情報の記載をそのまま載せています。両サイトで書き方が違うコースがあります。</li>
    <li>会員の同伴・紹介が必要なコース（福岡CC・古賀・玄海・芥屋・小倉・門司・若松・クラシック・クイーンズヒル・雷山）は、予約サイトでコンペを予約できないため載せていません。</li>
  </ul>
</section>

<section class="section">
  <div class="sec-eyebrow">— Related Pages</div>
  <h2 class="sec-title">関連ページ。</h2>
  <div class="related-grid">
    <a href="golf-manner.html" class="related-card"><span class="related-name">⛳ 参加者に共有したいゴルフのマナー</span><span class="related-arrow">→</span></a>
    <a href="golf-dresscode.html" class="related-card"><span class="related-name">👔 ゴルフのドレスコード</span><span class="related-arrow">→</span></a>
    <a href="gourmet-fukuoka-golf.html" class="related-card"><span class="related-name">🍽 福岡のゴルフ場ランチ</span><span class="related-arrow">→</span></a>
    <a href="hub-business.html" class="related-card"><span class="related-name">🏛 福岡の名門・接待ゴルフ場</span><span class="related-arrow">→</span></a>
  </div>
</section>

{footer}"""

assert html.count("G-PENH0Z4VT7") == tpl.count("G-PENH0Z4VT7")
body = html.split("</style>")[-1].split("<footer>")[0]
for w in ("絶品", "必見", "ランキング", "No.1", "人気"):
    assert w not in body, w
for root in ROOTS:
    p = os.path.join(root, OUT)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    print(root[-6:], "new" if old is None else ("same" if old == html else "update"))
    if APPLY:
        open(p, "w", encoding="utf-8", newline="\n").write(html)
for x in rows_plan:
    print(x["name"][:16], x["city"], x["g"], x["wk"], x["we"], x["perks"])
print("room-only", [x["name"][:10] for x in rows_room])
print("APPLIED" if APPLY else "DRY-RUN")
