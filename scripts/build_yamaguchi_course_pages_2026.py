#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山口の個別コースページ course-yamaguchi-{slug}.html を作る (日本語のみ・14クラブ・2026-12-11)。build_kumamoto_course_pages_2026.py を元にしたもの。
  宇部72CC は4コース (各18H) の1クラブなので、コース別の表と予約ボタンを足す。SNS の評判・編集部の写真はまだない。
  データ: yamaguchi_courses.json (build_yamaguchi_course_data_2026.py)・料金は scripts/.cache/jalan_floor.json / gora_floor.json (直近14日の18H最安・税込総額)
  載せる事実は、じゃらん・楽天GORA・公式・競技団体の掲載だけ。各項目に出典を書く。電話番号は載せない。
  ヘッダ (GA4 計測コード・広告表記・CSS) は book-fukuoka-tomorrow.html から流用。
Usage: python scripts/build_yamaguchi_course_pages_2026.py [--apply] [--only slug]
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
R0 = ROOTS[0]
DATA = json.load(open(os.path.join(R0, "yamaguchi_courses.json"), encoding="utf-8"))["courses"]
JF = json.load(open(os.path.join(R0, "scripts", ".cache", "jalan_floor.json"), encoding="utf-8"))
GF = json.load(open(os.path.join(R0, "scripts", ".cache", "gora_floor.json"), encoding="utf-8"))
VOICES = {}  # SNS の評判はまだ調べていない
EMBEDS = {}
HUB = "yamaguchi-from-fukuoka.html"
FK = ("area-kitakyushu.html", "北九州エリア（福岡県）")
AREA = {"shimonoseki": ("下関", HUB, FK), "onoda": ("山陽小野田", HUB, FK), "mine": ("美祢", HUB, FK), "ube": ("宇部・山口市", HUB, FK)}
OWN = {}
OWN_NOTE = {}
OPEN_FIX = {}
PHOTOS = [("kaho-play-1.webp", "福岡県のかほゴルフクラブ"), ("chisan-onga-play-1.webp", "福岡県のチサンカントリークラブ遠賀"),
          ("kaho-play-2.webp", "福岡県のかほゴルフクラブ"), ("chisan-onga-play-2.webp", "福岡県のチサンカントリークラブ遠賀"),
          ("kaho-play-3.webp", "福岡県のかほゴルフクラブ"), ("chisan-onga-play-3.webp", "福岡県のチサンカントリークラブ遠賀")]
WD = "月火水木金土日"


def jalan_url(jid):
    return f"https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc{jid}%2F"


def rakuten_url(cid):
    u = f"https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + u + "%26m%3D" + u)


def pairs(c):
    return [(s["jalan_id"], s["rakuten_cid"]) for s in c["subs"]] if c.get("subs") else [(c["jalan_id"], c["rakuten_cid"])]


def floor(c, prs=None):
    prs = prs or pairs(c)
    res = {}
    for k in ("weekday", "weekend"):
        cand = []
        for jid, cid in prs:
            if jid and JF.get(jid, {}).get(k):
                b = JF[jid][k]
                cand.append((b["total"], "じゃらん", b["ymd"]))
            if GF.get(cid, {}).get(k):
                b = GF[cid][k]
                cand.append((b["total"], "楽天GORA", b["ymd"]))
        res[k] = min(cand) if cand else None
    days = max(max(JF.get(j, {}).get("days_with_plans", 0) if j else 0, GF.get(ci, {}).get("days_with_plans", 0)) for j, ci in prs)
    per = (JF.get(prs[0][0]) or GF.get(prs[0][1]))["period"].split("/")
    checked = (JF.get(prs[0][0]) or GF.get(prs[0][1]))["checked"]
    return res, days, per, checked


def practice(t):
    if not t:
        return None
    if t.strip().startswith("なし"):
        return "なし"
    y = re.search(r"距離：(\d+)ヤード", t) or re.search(r"(\d+)\s*[YＹ]", t.translate(str.maketrans("０１２３４５６７８９", "0123456789")))
    n = re.search(r"打席数：(\d+)", t) or re.search(r"(\d+)\s*打席", t.translate(str.maketrans("０１２３４５６７８９", "0123456789")))
    parts = ([f"{y.group(1)}ヤード"] if y else []) + ([f"{n.group(1)}打席"] if n else [])
    return "・".join(parts) or t.strip()



def acc_fmt(a):
    road, rest = a.split("・", 1)
    name, km = rest.rsplit(" ", 1)
    suffix = "IC" if road.endswith("自動車道") else "出入口"
    return f"{road} {name}{suffix}から{km}"

def md(ymd):
    return f"{int(ymd[4:6])}/{int(ymd[6:8])}"


def yen(b):
    return f"¥{b[0]:,}〜" if b else "直近の空きなし"


tpl = open(os.path.join(R0, "book-fukuoka-tomorrow.html"), encoding="utf-8").read()
shared_head = tpl[tpl.index("  <!-- Google Analytics -->"):tpl.index("</style>", tpl.index("  <style>")) + len("</style>")]
body_start = tpl.index("<body>") + len("<body>")
disclosure = tpl[body_start:tpl.index('<a href="/" class="back-link">')]
footer = tpl[tpl.index("<footer>"):]
CSS = """
  <style>
    .sc-ftv { max-width:1100px; margin:0 auto; padding:16px 20px 0; }
    .sc-ftv-box { background:#fff; border:1px solid var(--line); border-radius:14px; padding:14px 16px; }
    .sc-ftv-price { font-size:14px; margin-bottom:10px; }
    .sc-ftv-price strong { font-family:var(--num); color:var(--orange-dark); font-size:17px; }
    .sc-btns { display:flex; gap:8px; flex-wrap:wrap; }
    .sc-btn { flex:1; min-width:140px; text-align:center; color:#fff; font-weight:700; font-size:14px; padding:12px; border-radius:10px; }
    .sc-rak { background:linear-gradient(135deg,#c81d1d,#8f0000); }
    .sc-jal { background:linear-gradient(135deg,var(--orange),var(--orange-dark)); }
    .sc-table { width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); border-radius:14px; overflow:hidden; font-size:14px; }
    .sc-table th { width:28%; text-align:left; background:#f6f3ec; color:var(--forest-dark); padding:10px 12px; border-top:1px solid var(--line); font-weight:700; vertical-align:top; }
    .sc-table td { padding:10px 12px; border-top:1px solid var(--line); vertical-align:top; }
    .sc-src { display:block; font-size:11px; color:var(--muted); margin-top:2px; }
    .sc-voices { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr)); gap:12px; max-width:980px; }
    .sc-vbox { background:#fff; border:1px solid var(--line); border-radius:14px; padding:16px 18px; }
    .sc-vh { font-weight:700; font-size:15px; margin-bottom:6px; color:var(--forest-dark); }
    .sc-vbox ul { list-style:none; margin:0; padding:0; }
    .sc-vbox li { font-size:14px; line-height:1.7; padding:8px 0; border-top:1px solid var(--line); }
    .sc-vc { color:var(--muted); font-size:12px; white-space:nowrap; margin-left:6px; }
    .sc-vfit { font-size:14px; line-height:1.8; max-width:820px; margin-top:14px; }
    .sc-facts { font-size:14px; line-height:1.9; padding-left:20px; max-width:820px; }
    .sc-facts a, .sc-sources a { color:var(--ocean-dark); border-bottom:1px dotted var(--ocean); }
    .sc-price-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr)); gap:12px; margin-bottom:14px; }
    .sc-price-card { background:#fff; border:1px solid var(--line); border-radius:14px; padding:14px 16px; }
    .sc-price-card .lbl { font-size:12px; color:var(--muted); }
    .sc-price-card .val { font-family:var(--num); font-size:22px; font-weight:700; color:var(--orange-dark); }
    .sc-price-card .sub { font-size:12px; color:var(--muted); }
    .sc-near { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr)); gap:10px; }
    .sc-near a { display:block; background:#fff; border:1px solid var(--line); border-radius:12px; padding:12px 14px; font-weight:700; color:var(--forest-dark); }
    .sc-near a span { display:block; font-weight:400; font-size:12px; color:var(--muted); }
    .sc-sources { font-size:13px; line-height:1.9; padding-left:20px; }
    #sc-sticky { position:fixed; left:0; right:0; bottom:0; z-index:120; display:flex; gap:6px; padding:8px 10px calc(8px + env(safe-area-inset-bottom)); background:rgba(255,255,255,0.97); box-shadow:0 -4px 14px rgba(0,0,0,0.12); }
    #sc-sticky a { flex:1; text-align:center; color:#fff; font-weight:700; font-size:13.5px; padding:11px 6px; border-radius:10px; }
    body { padding-bottom:72px; }
  </style>"""


def page(slug, c, idx):
    sites = "じゃらん・楽天GORA" if c["jalan_id"] else "楽天GORA"
    f, days, per, checked = floor(c)
    area_name, hub, fk = AREA[c["area"]]
    photo, photo_alt = PHOTOS[idx % len(PHOTOS)]
    own = OWN.get(slug)
    hero_alt = f"イメージ写真（{photo_alt}・編集部撮影。{c['name']}の写真ではありません）"
    play_html = ""
    if own:
        photo = own[1][0]
        hero_alt = f"{c['name']}（編集部撮影）"
        figs = "".join(f'<figure style="margin:0;"><img src="images/{fn}" alt="{c["name"]}：{cap}（編集部撮影）" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:12px;display:block;"><figcaption style="font-size:12px;color:var(--muted);margin-top:4px;">{cap}</figcaption></figure>' for fn, cap in own)
        play_html = ('<section class="section section-sand" id="report"><div class="sec-eyebrow">— Play Report</div>'
                     '<h2 class="sec-title">編集部が実際にプレーしました。</h2>'
                     '<p class="sec-desc"><span style="display:inline-block;background:var(--forest-dark);color:#fff;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;margin-right:6px;">🏌️ 一次体験・編集部が実際にプレー</span>'
                     f'{c["name"]}を編集部が回ったときに撮った写真です（{len(own)}枚・すべて編集部撮影）。</p>'
                     + (lambda n: (f'<div style="background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:0 0 18px;max-width:820px;">'
                                   f'<div style="font-weight:700;color:var(--forest-dark);margin-bottom:6px;">体験メモ（{n[0]}にプレー）</div><ul style="margin:0;padding-left:20px;font-size:14px;line-height:1.9;">'
                                   + "".join(f'<li><strong>{h}</strong>：{t}</li>' for h, t in n[1])
                                   + '</ul><p style="font-size:12px;color:var(--muted);margin:8px 0 0;">編集部が回った日の個人の感想です。季節やコースの状態によって変わります。</p></div>') if n else "")(OWN_NOTE.get(slug))
                     + f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:14px;">{figs}</div></section>')
    nine = c["holes"] == "9"
    cy, cm, cd_ = checked.split("-")
    checked_ja = f"{int(cy)}年{int(cm)}月{int(cd_)}日"
    period = "〜".join(f"{int(x[5:7])}/{int(x[8:10])}" for x in per)
    btns = f'<a href="{rakuten_url(c["rakuten_cid"])}" class="sc-btn sc-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORAで予約</a>'
    if c["jalan_id"]:
        btns += f'<a href="{jalan_url(c["jalan_id"])}" class="sc-btn sc-jal" target="_blank" rel="nofollow sponsored noopener">じゃらんで予約</a>'
    sticky = btns.replace('class="sc-btn sc-rak"', 'style="background:linear-gradient(135deg,#c81d1d,#8f0000);"').replace(
        'class="sc-btn sc-jal"', 'style="background:linear-gradient(135deg,#E8744C,#D15A34);"')
    vfacts = {v["item"]: v for v in c["verified"]}

    rows = []
    def row(k, v, src):
        if v:
            rows.append(f'<tr><th>{k}</th><td>{v}<span class="sc-src">{src}</span></td></tr>')
    row("所在地", c["addr"], "楽天GORA")
    spec = ("72ホール（18ホールのコースが4つ）" if c.get("subs") else f"{c['holes']}ホール・パー{c['par']}" + (f"・{c['yard']}ヤード" if c["yard"] else ""))
    row("コース", spec, "楽天GORA")
    if not c.get("subs"):  # 宇部72 のタイプ・グリーンは江畑池コースの値なのでクラブとしては出さない
      row("タイプ", "・".join(x for x in [c["kind"], c["slope"]] if x and x != "その他"), "楽天GORA")
      row("グリーン", "・".join(x for x in [c["greens"], c["green"]] if x), "楽天GORA")
    if "設計" in vfacts:
        row("設計", vfacts["設計"]["value"], vfacts["設計"]["source"])
    elif c["design"]:
        row("設計", c["design"].replace("中村享治", "中村亨治"), "楽天GORA")
    if slug in OPEN_FIX:
        row("開場", *OPEN_FIX[slug])
    elif "開場" in vfacts:
        row("開場", vfacts["開場"]["value"], vfacts["開場"]["source"])
    elif c["open"]:
        row("開場", c["open"], "じゃらん")
    if c["rating"]:
        row("コースレート", f"{c['rating']['rate']}（{c['rating']['tee']}ティー・{c['rating']['yard']}ヤード）", "楽天GORA")
    row("ラウンド", (c["round_style"] or "").replace("プレ－", "プレー"), "じゃらん")
    row("練習場", practice(c["practice"]), "じゃらん")
    bath = re.sub(r"\s*/\s*", "・", c.get("bath") or "")
    if c.get("onsen"):
        row("お風呂", "温泉" + (f"（{bath}）" if bath and bath not in ("あり・温泉あり",) else ""), "楽天GORA・じゃらん（両方に温泉ありと掲載）")
    elif bath:
        row("お風呂", bath.replace("お風呂有り 温泉ではございません", "あり（温泉ではない）"), "じゃらん")
    acc = [x for x in c["access"] if "以上" not in x] or c["access"]  # 近いICがあるときは「31km以上」の遠いICを出さない
    row("アクセス", "／".join(acc_fmt(a) for a in acc), "楽天GORA（最寄りのIC・出入口からの距離）")

    facts_html = ""
    if c.get("subs"):
        sr = "".join(f'<tr><th>{s["name"]}</th><td>{s["holes"]}ホール・パー{s["par"]}・{s["yard"]}ヤード<span class="sc-src">楽天GORA</span>'
                     f'<div style="margin:6px 0;">平日 <strong>{yen(floor(c, [(s["jalan_id"], s["rakuten_cid"])])[0]["weekday"])}</strong>　土日祝 <strong>{yen(floor(c, [(s["jalan_id"], s["rakuten_cid"])])[0]["weekend"])}</strong></div>'
                     f'<div class="sc-btns"><a href="{rakuten_url(s["rakuten_cid"])}" class="sc-btn sc-rak" target="_blank" rel="nofollow sponsored noopener">楽天GORA</a>'
                     f'<a href="{jalan_url(s["jalan_id"])}" class="sc-btn sc-jal" target="_blank" rel="nofollow sponsored noopener">じゃらん</a></div></td></tr>' for s in c["subs"])
        facts_html = ('<section class="section section-pale"><div class="sec-eyebrow">— 4 Courses</div><h2 class="sec-title">4つのコースと料金。</h2>'
                      '<p class="sec-desc">予約サイトでは、4つのコースが別々に載っています。料金は直近14日の18ホール最安（税込総額・じゃらんと楽天GORAの安い方）です。</p>'
                      f'<table class="sc-table"><tbody>{sr}</tbody></table></section>')
    if c["verified"]:
        facts_html = ('<section class="section section-pale"><div class="sec-eyebrow">— History</div><h2 class="sec-title">公式などで確認できた経歴。</h2>'
                      '<ul class="sc-facts">' + "".join(f'<li><strong>{v["item"]}</strong>：{v["value"]}（<a href="{v["url"]}" target="_blank" rel="noopener">{v["source"]}</a>）</li>' for v in c["verified"])
                      + '</ul></section>')

    voices_html = ""
    v = VOICES.get(slug)
    emb = EMBEDS.get(slug, [])
    if v or emb:
        li = lambda rows: "".join(f'<li>{r["text"]}<span class="sc-vc">{r["count"]}件</span></li>' for r in rows)
        parts = ['<section class="section section-pale"><div class="sec-eyebrow">— Voices on SNS</div>',
                 f'<h2 class="sec-title">{"SNSでの評判。" if v else "SNSに投稿されたコースの風景。"}</h2>']
        if v:
            parts += [f'<p class="sec-desc">SNSの公開投稿のうち、{c["name"]}について書かれた{v["total"]}件（{v["src"]}・{v["period"]}）を編集部が読み、'
                      '同じ趣旨の感想をまとめました。数字は同じ趣旨の投稿の数です。投稿の文章やユーザー名は載せていません。</p>',
                      '<div class="sc-voices">',
                      f'<div class="sc-vbox"><div class="sc-vh">よかったという声</div><ul>{li(v["good"])}</ul></div>',
                      f'<div class="sc-vbox"><div class="sc-vh">気をつけたいという声</div><ul>{li(v["care"])}</ul></div>',
                      '</div>',
                      f'<p class="sc-vfit"><strong>編集部のまとめ：</strong>{v["fit"]}</p>',
                      f'<p class="sec-desc" style="font-size:12px;">個人の感想で、回った日の天候やコースの状態によって変わります。{v["checked"]}に確認した投稿です。</p>']
        else:
            parts += [f'<p class="sec-desc">{c["name"]}で撮られた、SNSの公開投稿から風景の写真を選びました。</p>']
        if emb:
            def card(p):
                if "instagram.com" in p["url"]:
                    at = f'class="instagram-media" data-instgrm-permalink="{p["url"]}" data-instgrm-version="14"'
                else:
                    at = f'class="text-post-media" data-text-post-permalink="{p["url"]}" data-text-post-version="0"'
                return (f'<div style="min-height:420px;min-width:0;"><p style="font-size:12px;color:var(--muted);margin:0 0 8px;">{p["note"]}</p>'
                        f'<blockquote {at} style="margin:0;max-width:100%;"><a href="{p["url"]}" target="_blank" rel="noopener">{p["label"]}</a></blockquote></div>')
            srcs = [u for u, k in (("https://www.instagram.com/embed.js", "instagram.com"), ("https://www.threads.com/embed.js", "threads.")) if any(k in p["url"] for p in emb)]
            names = "・".join(n for n, k in (("Instagram", "instagram.com"), ("Threads", "threads.")) if any(k in p["url"] for p in emb))
            parts += [f'<div class="voices-embeds" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:16px;margin-top:20px;">{"".join(card(p) for p in emb)}</div>',
                      f'<p style="margin-top:12px;font-size:12px;line-height:1.7;color:var(--muted);">投稿は{names}の公式埋め込みで紹介しています。表示されない場合は、元の投稿が削除されたか非公開になった可能性があります。掲載の取り下げは<a href="https://www.threads.com/@fukuoka_golf_guide1" target="_blank" rel="noopener">運営者のThreads</a>へご連絡ください（<a href="privacy.html">プライバシーポリシー</a>）。</p>',
                      "<script>(function(){var e=document.querySelector('.voices-embeds');if(!e)return;function l(){[" + ",".join(f"'{u}'" for u in srcs) + "].forEach(function(u){var s=document.createElement('script');s.src=u;s.async=true;document.body.appendChild(s);});}"
                      "if(!('IntersectionObserver' in window)){l();return;}var o=new IntersectionObserver(function(x){if(x[0].isIntersecting){o.disconnect();l();}},{rootMargin:'400px'});o.observe(e);})();</script>"]
        parts.append('</section>')
        voices_html = "".join(parts)

    pc = []
    for k, lbl in (("weekday", "平日"), ("weekend", "土日祝")):
        b = f[k]
        sub = f"{md(b[2])}（{WD[__import__('datetime').date(int(b[2][:4]), int(b[2][4:6]), int(b[2][6:])).weekday()]}）・{b[1]}" if b else "この期間はネット予約の空きなし"
        pc.append(f'<div class="sc-price-card"><div class="lbl">{lbl}の最安（18ホール・税込総額）</div><div class="val">{yen(b)}</div><div class="sub">{sub}</div></div>')
    if nine:
        pc.append('<div class="sc-price-card"><div class="lbl">ご注意</div><div class="sub" style="font-size:13px;color:var(--charcoal);">9ホールのコースです。料金は、9ホールを2周するプランや回り放題のプランを含めた最安です。</div></div>')

    near = [x for x in DATA if x != slug and DATA[x]["area"] == c["area"]]
    near_html = "".join(f'<a href="course-yamaguchi-{x}.html">{DATA[x]["name"]}<span>{DATA[x]["city"]}・{DATA[x]["holes"]}ホール</span></a>' for x in near)
    near_html += f'<a href="{hub}">福岡から行く山口のゴルフ場<span>山口のコースをまとめて見る</span></a>'
    if fk:
        near_html += f'<a href="{fk[0]}">{fk[1]}<span>福岡県のコースも比べる</span></a>'

    few = "（空きが少なめです）" if 0 < days <= 3 else ""
    lead = (f"{c['city']}にある{'18ホールのコースが4つある、72ホールのクラブ' if c.get('subs') else c['holes'] + 'ホールのコース'}です。{sites}で直近14日に空きがあったのは{days}日{few}。"
            if days else f"{c['city']}にある{c['holes']}ホールのコースです。")
    title = f"{c['name']}｜料金・予約・アクセス（山口県{c['city']}）"
    if own:
        title = f"{c['name']}｜実プレーレビュー・写真・料金・アクセス（山口県{c['city']}）" if slug in OWN_NOTE else f"{c['name']}｜編集部の実プレー写真・料金・アクセス（山口県{c['city']}）"
        lead = lead + "編集部が実際にプレーしたときの写真も載せています。"
    desc = (f"{c['name']}（山口県{c['city']}）の料金と予約。{sites}の直近14日の18ホール最安"
            f"（平日{yen(f['weekday'])}・土日祝{yen(f['weekend'])}、{checked_ja}確認）、コース情報、アクセスを出典つきでまとめました。")
    url = f"https://fukuoka-golf-guide.com/course-yamaguchi-{slug}.html"
    ld = {"@context": "https://schema.org", "@type": "GolfCourse", "name": c["name"], "url": url,
          "address": {"@type": "PostalAddress", "streetAddress": c["addr"].replace("山口県", "").replace(c["city"], "", 1) if c["addr"] else None,
                      "addressLocality": c["city"], "addressRegion": "山口県", "addressCountry": "JP"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "福岡ゴルフ場ガイド", "item": "https://fukuoka-golf-guide.com/"},
        {"@type": "ListItem", "position": 2, "name": "福岡から行く山口のゴルフ場", "item": f"https://fukuoka-golf-guide.com/{hub}"},
        {"@type": "ListItem", "position": 3, "name": c["name"], "item": url}]}
    src_list = ([f'<li>じゃらんゴルフ コース情報：<a href="{c["sources"]["jalan"]}" target="_blank" rel="noopener">{c["sources"]["jalan"]}</a></li>'] if c["sources"]["jalan"] else []) + [
                f'<li>楽天GORA コースガイド：<a href="https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{c["rakuten_cid"]}" target="_blank" rel="noopener">booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{c["rakuten_cid"]}</a></li>']
    for s in c.get("subs", [])[1:]:
        src_list += [f'<li>{s["name"]}：<a href="https://golf-jalan.net/gc{s["jalan_id"]}/info/" target="_blank" rel="noopener">golf-jalan.net/gc{s["jalan_id"]}/info/</a>・<a href="https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{s["rakuten_cid"]}" target="_blank" rel="noopener">楽天GORA c_id {s["rakuten_cid"]}</a></li>']
    src_list += [f'<li>{v["source"]}：<a href="{v["url"]}" target="_blank" rel="noopener">{v["url"]}</a></li>' for v in c["verified"]]
    src_list = list(dict.fromkeys(src_list))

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
  <title>{title}</title>
  <link rel="canonical" href="{url}" />
  <link rel="alternate" hreflang="ja" href="{url}">
  <link rel="alternate" hreflang="x-default" href="{url}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="福岡ゴルフ場ガイド">
  <meta property="og:title" content="{c['name']}｜料金・予約・アクセス">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://fukuoka-golf-guide.com/images/{photo}">
  <script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
  </script>
  <script type="application/ld+json">
{json.dumps(bc, ensure_ascii=False, indent=1)}
  </script>

{shared_head}
{CSS}
</head>
<body>{disclosure}<a href="{hub}" class="back-link">← 山口のコース一覧</a>

<section class="hero">
  <img class="hero-photo" src="images/{photo}" alt="{hero_alt}" fetchpriority="high">
  <div class="hero-img"></div>
  <div class="hero-inner">
    <div class="hero-eyebrow">— Yamaguchi · {area_name}</div>
    <h1 class="hero-title">{c['name']}</h1>
    <p class="hero-sub">{lead}料金・コース情報・アクセスを、{sites}の掲載にもとづいてまとめました。</p>
  </div>
</section>

<div class="sc-ftv"><div class="sc-ftv-box">
  <div class="sc-ftv-price">平日 <strong>{yen(f['weekday'])}</strong>　土日祝 <strong>{yen(f['weekend'])}</strong><span style="font-size:12px;color:var(--muted);">（直近14日の18ホール最安・{checked_ja}確認）</span></div>
  <div class="sc-btns">{btns}</div>
</div></div>

<section class="section">
  <div class="sec-eyebrow">— Course Data</div>
  <h2 class="sec-title">コースの基本情報。</h2>
  <p class="sec-desc">各項目の下に、どこに書かれていた情報かを書いています。</p>
  <table class="sc-table"><tbody>{"".join(rows)}</tbody></table>
</section>

{facts_html}{play_html}

<section class="section">
  <div class="sec-eyebrow">— Green Fee</div>
  <h2 class="sec-title">料金（直近14日の最安）。</h2>
  <p class="sec-desc">{checked_ja}に、{sites}の予約カレンダーで確認した{period}の18ホール最安（税込総額）です。{"両サイトのうち安い方を載せています。" if c["jalan_id"] else ""}プランの条件（人数・昼食・時間帯）は予約画面で確認してください。</p>
  <div class="sc-price-grid">{"".join(pc)}</div>
  <div class="sc-btns">{btns}</div>
</section>

{voices_html}

<section class="section section-pale">
  <div class="sec-eyebrow">— Nearby</div>
  <h2 class="sec-title">近くのコースも見る。</h2>
  <div class="sc-near">{near_html}</div>
</section>

<section class="section">
  <div class="sec-eyebrow">— Sources</div>
  <h2 class="sec-title">出典。</h2>
  <ul class="sc-sources">{"".join(src_list)}</ul>
  <p class="sec-desc" style="margin-top:10px;">情報は{checked_ja}時点です。料金や営業日は変わることがあるので、予約前に予約サイトかコースで確認してください。電話番号は、予約サイトによって表記が異なる場合があるため載せていません。</p>
</section>

<div id="sc-sticky">{sticky}</div>

{footer}"""


res = []
for i, (slug, c) in enumerate(DATA.items()):
    if ONLY and slug != ONLY:
        continue
    html = page(slug, c, i)
    assert html.count("G-PENH0Z4VT7") == tpl.count("G-PENH0Z4VT7")
    for root in ROOTS:
        p = os.path.join(root, f"course-yamaguchi-{slug}.html")
        old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        st = "new" if old is None else ("same" if old == html else "update")
        if APPLY and st != "same":
            open(p, "w", encoding="utf-8", newline="\n").write(html)
    res.append((slug, st))
print(res, "APPLIED" if APPLY else "DRY-RUN")
