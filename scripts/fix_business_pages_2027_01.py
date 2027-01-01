#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
接待ゴルフの2ページを、実際の予約可否に合わせて直す (2027-01-01 オーナー依頼)。
  book-fukuoka-business.html: ネット予約できる4コースを先に・小倉/クラシック/芥屋は「紹介・公式予約が必要な名門」へ分離・
    固定ボタンをセンチュリー/太宰府の楽天GORA・じゃらんに・title/FAQ/チェックリスト/JSON-LD/予算を統一
  hub-business.html (日本語のみ): 予約できる2コースの枠に平日料金・確認日・向いている接待・接待ページへのリンクを枠の直下へ移動
料金の出典 (すべて 2027-01-01 確認): じゃらん・楽天GORA の 1/2〜1/15 の18ホール最安 (jalan_floor.py / gora_floor.py)、
  各コース公式の料金表 (kokura-cc.com/price, cm-g.co.jp/the-classic/guide/price, keyagc.co.jp/fee, cm-g.co.jp/nishinihon/guide/price,
  fcgc.biz/price, hisayama.cc/fee.html)
A8リンクは既存ページの文字列をそのまま使う。冪等。改行コードはファイルに合わせる。
Usage: python scripts/fix_business_pages_2027_01.py <DIR>... [--apply]
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
APPLY = "--apply" in sys.argv
DIRS = [a for a in sys.argv[1:] if not a.startswith("--")]
MARKER = "business-rebuild-2027-01"
D = "2027年1月1日"

TITLE = "福岡の接待ゴルフ 7選｜ネット予約できる4コースと名門3コース【2027年】 | 福岡ゴルフ場ガイド"
DESC = ("福岡の接待ゴルフ7コース。じゃらん・楽天GORAで予約できる福岡センチュリー・太宰府・西日本CC・久山CCと、"
        "会員の紹介や公式予約が必要な小倉CC・クラシック・芥屋を分けて紹介。平日料金（2027年1月1日確認）、服装、幹事のチェックリストつき。")
OG_TITLE = "福岡の接待ゴルフ 7選｜ネット予約できる4コースと名門3コース"
OG_DESC = "ネットで予約できる4コースと、紹介・公式予約が必要な名門3コース。平日料金、服装、幹事のチェックリストつき。"
HEADLINE = "福岡の接待ゴルフ 7選 — ネット予約できる4コースと、紹介・公式予約が必要な名門3コース"

FAQ = [
    ("福岡で接待ゴルフにおすすめのコースはどこですか?",
     "じゃらん・楽天GORAで予約するなら、福岡センチュリー（天然温泉と宿泊施設があり、食事や前泊までまとめられる）、太宰府（福岡空港・博多駅から車で約30分）、"
     "西日本カントリークラブ（ゲーリー・プレーヤー設計）、久山カントリー倶楽部（福岡空港から約20分）の4コースです。"
     "小倉カンツリー倶楽部はビジターに会員の紹介が必要で、ザ・クラシックと芥屋は公式サイトや電話で予約します。"),
    ("接待ゴルフの費用の目安を教えてください。",
     "平日のプレー代は1人¥8,980〜¥22,750が目安です（" + D + "確認・税込）。ネット予約できる4コースは、セルフの最安が¥8,980〜¥12,600、キャディ付きが¥15,900〜¥19,230。"
     "小倉・クラシック・芥屋の3コースは¥17,070〜¥22,750です。昼食・飲み物・交通費・手土産は別にかかります。"),
    ("接待で使うコースのドレスコードはどうなっていますか?",
     "小倉カンツリー倶楽部は、来場時とプレー後のクラブハウス内で上着（ジャケットまたはブレザー）を着用します。夏も持参が必要です。ザ・クラシックと西日本は6〜9月を除いて上着を着用、芥屋は5〜10月のみ任意です。"
     "福岡センチュリーは夏場以外のブレザー着用、太宰府はハウス内での上着着用をお願いしています。久山は任意です。プレー中はどのコースも襟付きシャツと帽子を用意しておくと安心です。"),
    ("接待ゴルフの予約は何日前にすればいいですか?",
     "ネット予約できる4コースは、日程が決まったらじゃらん・楽天GORAで空きを確認してください。ザ・クラシックは3か月前の毎月1日から受け付け、10組以上のコンペは先行予約があります。"
     "芥屋のビジター予約は2か月前の同日（9〜12月のプレーは1か月前の同日）の13時から電話で受け付けます。小倉カンツリー倶楽部は、会員の紹介を受けてから倶楽部へ電話します。"),
]


def sub1(s, pat, new, flags=re.S):
    s2, n = re.subn(pat, lambda m: new, s, flags=flags)
    assert n == 1, (pat[:60], n)
    return s2


def links(s, jid, cid):
    """既存ページの A8 リンクをそのまま取り出す"""
    j = {h for h in re.findall(r'href="(https://px\.a8\.net/[^"]+)"', s) if f"gc{jid}%2F" in h}
    r = {h for h in re.findall(r'href="(https://rpx\.a8\.net/[^"]+)"', s) if h.endswith(f"c_id%252F{cid}")}
    assert len(j) == 1 and len(r) == 1, (jid, cid, len(j), len(r))
    return j.pop(), r.pop()


def card(banner, label, name, sub, tags, desc, price, note, small, buttons):
    t = "\n".join(f'            <span class="course-tag{c}">{x}</span>' for c, x in tags)
    return f'''      <div class="course-card">
        <div class="course-card-banner {banner}"></div>
        <div class="course-card-body">
          <div class="course-number">{label}</div>
          <h3 class="course-name">{name}</h3>
          <p class="course-sub">{sub}</p>
          <div class="course-tags">
{t}
          </div>
          <p class="course-description">
            {desc}
          </p>
          <div class="price-block">
            <div>
              <div class="price-main">{price}</div>
              <div class="price-note-small">{note}</div>
              <div class="price-disclaimer">{small}</div>
            </div>
          </div>
          <div class="cta-group">
{buttons}
          </div>
        </div>
      </div>
'''


def net_btn(l):
    a = 'target="_blank" rel="nofollow sponsored noopener"'
    return (f'            <a href="{l[1]}" class="btn-book btn-rakuten" {a}>🏌️ 楽天GORAで予約 →</a>\n'
            f'            <a href="{l[0]}" class="btn-book btn-jalan" {a}>📅 じゃらんゴルフで予約 →</a>')


def off_btn(u, t):
    return f'            <a href="{u}" class="btn-book btn-detail" target="_blank" rel="noopener" style="background:#1a5c38;color:#fff;">🏛️ {t}</a>'


def book(s, L):
    G, N, P = " tag-gold", " tag-navy", ""
    wk = '<span class="unit">〜（平日・セルフ）</span>'
    small = "1月2日〜15日の18ホール最安（税込総額）。日付やプランで変わります。最新は予約サイトでご確認ください"
    net = "\n".join([
        card("banner-gold", "ネット予約できる", "福岡センチュリーゴルフ倶楽部", "朝倉市 ／ 18H Par72 ／ 7,359yd ／ 1990年開場 ／ 福岡空港・博多駅から車で約40分",
             [(G, "天然温泉・宿泊施設あり"), (N, "コンペルーム4室"), (P, "ブレザー着用（夏以外）")],
             "食事や前泊までまとめたい接待に。天然温泉と宿泊施設「水雲亭」が併設され、コンペルームは4室（最大32名・要予約）あります。7,359ヤードと長く難しめなので、ゴルフ好きのゲスト向きです。",
             "¥10,000" + wk, f"土日祝 ¥16,000〜 ／ 平日は楽天GORA・じゃらんとも同額・{D}確認", small + "。キャディ付きは電話予約で平日¥19,230（1〜2月・公式料金表）", net_btn(L["century"])),
        card("banner-ruby", "ネット予約できる", "太宰府ゴルフ倶楽部", "太宰府市 ／ 18H Par72 ／ 6,876yd ／ 1966年開場 ／ 福岡空港・博多駅から車で約30分",
             [(G, "空港・博多から約30分"), (N, "キャディ付きプランあり"), (P, "ハウス内は上着着用")],
             "出張で来るゲストの接待に。空港からも博多駅からも車で約30分です。キャディ付きプランもネットで予約できます。グリーンは高麗芝で、慣れないゲストには先に伝えておくと親切です。",
             "¥11,500" + wk, f"土日祝 ¥19,550〜（正月限定プランを除く） ／ 楽天GORA・じゃらんとも同額・{D}確認", small + "。平日の最安は昼食付きの曜日限定プラン、キャディ付きは平日¥16,850〜", net_btn(L["dazaifu"])),
        card("banner-slate", "ネット予約できる", "西日本カントリークラブ", "直方市 ／ 18H Par72 ／ 6,826yd ／ 1975年開場 ／ 八幡ICから車で約11分",
             [(G, "ゲーリー・プレーヤー設計"), (N, "コンペルーム最大80名"), (P, "上着着用（6〜9月を除く）")],
             "北九州・直方方面の接待に。ゲーリー・プレーヤーの設計で、ゴルフ好きのゲストと話題にしやすいコースです。コンペルームは2室・最大80名なので、組数の多い接待コンペにも使えます。",
             "¥12,600" + wk, f"土日祝 ¥18,600〜 ／ 楽天GORA・じゃらんとも同額・{D}確認", small + "。キャディ付きの公式料金は平日¥15,900", net_btn(L["nishinihon"])),
        card("banner-bronze", "ネット予約できる", "久山カントリー倶楽部", "糟屋郡久山町 ／ 18H Par70 ／ 6,075yd ／ 1964年開場 ／ 福岡空港から車で約20分",
             [(G, "空港から約20分"), (N, "キャディ付きプランあり"), (P, "上着は任意")],
             "移動を短くしたい接待や、気を張りすぎない接待に。6,075ヤードと短めで、来場時の上着は任意です。コンペルームは1室あります。",
             "¥8,980" + wk, f"土日祝 ¥13,980〜 ／ 楽天GORA・じゃらんとも同額・{D}確認", small + "。平日の最安は3人以上のプラン、キャディ付きは平日¥17,980", net_btn(L["hisayama"])),
    ])
    nonet = f"じゃらん・楽天GORAでは予約できません（{D}確認）"
    mem = "\n".join([
        card("banner-gold", "会員の紹介が必要", "小倉カンツリー倶楽部", "北九州市小倉南区 ／ 18H Par72 ／ 6,872yd ／ 1961年開場",
             [(G, "上田治設計"), (N, "株主会員制"), (P, "上着着用（夏も持参）")],
             "上田治が設計した、北九州の株主会員制クラブです。ビジターは会員の紹介を受けてから、倶楽部へ電話で予約します。取引先や知人に会員がいるときの選択肢です。",
             "¥18,800<span class=\"unit\">（平日・キャディ付き）</span>", f"土日祝 ¥23,800 ／ カート・ロッカー代込み、3〜4人の公式ビジター料金・{D}確認", nonet,
             off_btn("https://kokura-cc.com/reserve/", "公式サイト（会員の紹介が必要）")),
        card("banner-ruby", "公式サイトで予約", "ザ・クラシックゴルフ倶楽部", "宮若市 ／ 27H Par108 ／ 1990年開場 ／ 若宮ICから車で約10分",
             [(G, "2028年 日本女子オープン予定"), (N, "27ホール"), (P, "上着着用（6〜9月を除く）")],
             "2020年の日本女子オープンの舞台で、2028年にも開催が予定されています。ビジターは公式サイト（ユーザー登録が必要）か電話で予約します。日曜は会員の同伴が必要で、土曜・祝日の条件は予約のときに確認してください。",
             "¥17,070<span class=\"unit\">（平日・セルフ）</span>", f"キャディ（メイト）付き 平日¥21,050 ／ 公式ビジター料金・月曜は季節変動・{D}確認", nonet,
             off_btn("https://cm-g.co.jp/the-classic/", "公式サイトで予約")),
        card("banner-navy", "電話で予約", "芥屋ゴルフ倶楽部", "糸島市 ／ 18H Par72 ／ 福岡空港から車で約60分",
             [(G, "赤星四郎設計"), (N, "糸島の名門"), (P, "上着着用（5〜10月は任意）")],
             "男子ツアー「KBCオーガスタ」の会場として知られる、糸島のコースです。ビジターは電話で予約します。高麗グリーンが難しいという声が多いので、腕に覚えのあるゲスト向きです。",
             "¥21,500<span class=\"unit\">（平日）</span>", f"土日祝 ¥30,500 ／ 1月4日〜2月末の公式ビジター料金・乗用カート¥1,250は別・{D}確認", nonet,
             off_btn("https://www.keyagc.co.jp/", "公式サイト（予約は電話）")),
    ])
    lst = f'''  <!-- Course list --><!-- {MARKER} -->
  <div class="section">
    <h2 class="sec-title">ネットで予約できる4コース</h2>
    <p class="sec-subtitle">会員の紹介がなくても、楽天GORA・じゃらんゴルフから予約できます（{D}に両サイトで空きを確認）。料金は1人分の税込総額です。</p>

    <div class="course-grid">

{net}
    </div>
  </div>

  <div class="section" style="padding-top:0;">
    <h2 class="sec-title">紹介・公式予約が必要な名門</h2>
    <p class="sec-subtitle">次の3コースは、じゃらん・楽天GORAでは予約できません。会員の紹介を受けるか、公式サイト・電話で予約します。条件が変わることもあるので、日程を決める前に確認してください。</p>

    <div class="course-grid">

{mem}
    </div>
  </div>

'''
    guide = f'''  <!-- Planning Guide -->
  <div class="section-pale">
    <div class="section">
      <h2 class="sec-title">幹事が確認しておくこと</h2>
      <p class="sec-subtitle">服装、予約の手順、1人あたりの予算をまとめました。</p>

      <div class="guide-grid">

        <div class="guide-card">
          <div class="guide-icon">👔</div>
          <div class="guide-title">服装は予約が取れたらすぐ伝える</div>
          <div class="guide-body">
            久山以外の6コースは、来場時やハウス内の上着（ジャケット・ブレザー）着用を求めています。夏の扱いはコースで違い、小倉は夏も持参、クラシックと西日本は6〜9月、芥屋は5〜10月が対象外か任意です。デニム、Tシャツ、サンダルでの来場は避けてもらいましょう。
          </div>
        </div>

        <div class="guide-card">
          <div class="guide-icon">📋</div>
          <div class="guide-title">幹事チェックリスト</div>
          <ul class="checklist">
            <li>候補日・人数・予算を決める</li>
            <li>センチュリー・太宰府・西日本・久山は、楽天GORA・じゃらんで空きを確認して予約</li>
            <li>小倉は会員に紹介を頼んでから電話、クラシックは公式サイトか電話、芥屋は電話で予約</li>
            <li>キャディ付きかセルフかを決める</li>
            <li>キャンセル料がいつから・いくらかかるかを確認</li>
            <li>参加者全員に服装と集合時間を伝える</li>
            <li>昼食、コンペルーム、送迎が必要か確認</li>
          </ul>
        </div>

        <div class="guide-card">
          <div class="guide-icon">💴</div>
          <div class="guide-title">予算の目安（平日・1人のプレー代）</div>
          <div class="guide-body">
            <table class="budget-table" style="margin-top:8px;">
              <tr><th>コース</th><th>プレー代</th></tr>
              <tr><td>ネット予約の4コース（セルフ最安）</td><td>¥8,980〜¥12,600</td></tr>
              <tr><td>ネット予約の4コース（キャディ付き）</td><td>¥15,900〜¥19,230</td></tr>
              <tr><td>小倉・クラシック・芥屋</td><td>¥17,070〜¥22,750</td></tr>
              <tr><td style="font-weight:700;">全体</td><td style="font-weight:700;">¥8,980〜¥22,750</td></tr>
            </table>
            <p style="font-size:12px;margin-top:10px;">{D}確認・税込。芥屋は乗用カート代を足した金額です。昼食・飲み物・交通費・手土産は別にかかります。</p>
          </div>
        </div>

      </div>
    </div>
  </div>

'''
    faq = "\n".join(f'''        <div class="faq-item">
          <div class="faq-q">{q}</div>
          <p class="faq-a">{a}</p>
        </div>
''' for q, a in FAQ)
    rel = 'target="_blank" rel="nofollow sponsored noopener"'

    def grp(name, l):
        return (f'    <div class="sticky-course"><span class="sticky-name">{name}</span>\n'
                f'      <a href="{l[1]}" class="sticky-btn" {rel} style="background:#BF0000;" aria-label="{name}を楽天GORAで予約">楽天GORA</a>\n'
                f'      <a href="{l[0]}" class="sticky-btn primary" {rel} aria-label="{name}をじゃらんで予約">じゃらん</a></div>\n')
    sticky = ('  <!-- Sticky CTA -->\n  <div class="sticky-cta">\n    <span class="sticky-label">ネットで予約できる</span>\n'
              + grp("福岡センチュリー", L["century"]) + grp("太宰府", L["dazaifu"]) + "  </div>\n\n")

    s = sub1(s, r"<title>.*?</title>", f"<title>{TITLE}</title>")
    s = sub1(s, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">')
    s = sub1(s, r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{OG_TITLE}">')
    s = sub1(s, r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{OG_DESC}">')
    s = sub1(s, r'"headline": "[^"]*"', f'"headline": "{HEADLINE}"')
    s = sub1(s, r'"description": "[^"]*"', f'"description": "{DESC}"')
    s = sub1(s, r'"dateModified": "[^"]*"', '"dateModified": "2027-01-01"')
    s = sub1(s, r'"position": 2, "name": "[^"]*"', '"position": 2, "name": "接待ゴルフ 7選"')
    faqld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False, indent=2)
    s = sub1(s, r'(?<=<!-- Structured Data: FAQPage -->\n)  <script type="application/ld\+json">.*?</script>',
             '  <script type="application/ld+json">\n' + faqld + "\n  </script>")
    s = sub1(s, r"  <!-- Sticky CTA -->\n.*?(?=  <!-- Hero -->)", sticky)
    s = sub1(s, r'(?<=<h1 class="hero-title">).*?(?=</h1>)', "福岡の接待ゴルフ 7選<br>予約のしかたで選ぶ")
    s = sub1(s, r'(?<=<p class="hero-sub">).*?(?=</p>)', "ネットで予約できる4コースと、会員の紹介や公式予約が必要な名門3コースを分けて紹介します。平日料金、服装、幹事のチェックリストつき。")
    s = sub1(s, r'(?<=<div class="hero-badges">\n).*?(?=      </div>)', '        <span class="hero-badge">ネット予約できる 4コース</span>\n        <span class="hero-badge">紹介・公式予約 3コース</span>\n        <span class="hero-badge">料金は2027年1月1日確認</span>\n')
    s = sub1(s, r"  <!-- Course list -->\n.*?(?=  <!-- Planning Guide -->)", lst)
    s = sub1(s, r"  <!-- Planning Guide -->\n.*?(?=  <!-- FAQ -->)", guide)
    s = sub1(s, r'(?<=<div class="faq-list">\n\n).*?(?=\n      </div>\n    </div>\n  </div>\n\n  <!-- CTA Banner -->)', faq)
    css = ("    .sticky-course { display: flex; align-items: center; gap: 8px; }\n"
           "    .sticky-name { font-size: 13px; font-weight: 700; white-space: nowrap; }\n")
    s = s.replace("    /* Sections */\n", css + "\n    /* Sections */\n", 1)
    s = s.replace("      .sticky-label { display: none; }\n", "      .sticky-label { display: none; }\n"
                  "      .sticky-cta { flex-wrap: nowrap; }\n"
                  "      .sticky-course { flex: 1; flex-wrap: wrap; gap: 5px; justify-content: center; }\n"
                  "      .sticky-name { width: 100%; text-align: center; font-size: 12px; line-height: 1.3; }\n"
                  "      .sticky-btn { flex: 1; justify-content: center; padding: 9px 2px; font-size: 12px; white-space: nowrap; }\n", 1)
    return s


HUB = {
    "century": ("¥10,000", "食事や前泊までまとめたい接待、ゴルフ好きのゲスト。天然温泉・宿泊施設・コンペルームあり。空港・博多から車で約40分"),
    "dazaifu": ("¥11,500", "出張で来るゲストの接待、移動を短くしたい日。キャディ付きプランあり（平日¥16,850〜）。空港・博多から車で約30分"),
}


def hub(s):
    i, j = s.index('id="c-ja"'), s.index('id="c-en"')
    ja = s[i:j]
    # クイーンズヒルは 2027-01-01 の確認でじゃらん・楽天GORA の両方にプランあり (ボタンは CLAUDE.md §9.4 によりオーナー判断まで付けない)
    for old, new in (
        ("この10コースのうち、ネットで予約できるのは2コース", "じゃらん・楽天GORAで予約しやすい2コース"),
        ("福岡センチュリーと太宰府は、じゃらん・楽天GORAで予約できます（2026年11月23日確認）。ほかの8コースは、公式サイト・電話での予約か、会員の紹介・同伴が必要です。",
         f"福岡センチュリーと太宰府は、じゃらん・楽天GORAで予約できます（{D}確認）。クイーンズヒルも、この日は両サイトに冬のプランが出ていました。ほかの7コースは、公式サイト・電話での予約か、会員の紹介・同伴が必要です。"),
    ):
        assert ja.count(old) == 1, old
        ja = ja.replace(old, new)
    q = ja.index('<a href="course-queenshill.html" class="course-img')
    old = "このコースはネット予約サイトで予約できません。ネットで予約したい日は、"
    k = ja.index(old, q)
    assert k < ja.index('<a href="course-century.html" class="course-img')
    ja = ja[:k] + f"{D}の確認では、じゃらん・楽天GORAにも冬のプランが出ていました（キャディ付き・平日¥15,500〜）。希望日に空きがないときは、" + ja[k + len(old):]
    for t in ("楽天GORAで予約</a>", "じゃらんで予約</a>"):
        old = 'style="flex:1;justify-content:center;">' + t
        assert ja.count(old) == 2
        ja = ja.replace(old, 'style="flex:1;justify-content:center;padding-left:6px;padding-right:6px;white-space:nowrap;">' + t)
    for k, (p, fit) in HUB.items():
        add = (f'\n          <div style="font-size:13px;color:#333;line-height:1.7;margin-bottom:10px;"><strong style="font-size:17px;">平日 {p}〜</strong>'
               f'<span style="display:block;font-size:11.5px;color:#666;">セルフ18Hの最安・税込総額（1/2〜1/15の予約分・{D}確認）</span>'
               f'<span style="display:block;margin-top:6px;"><strong>向いている接待：</strong>{fit}</span></div>')
        pat = rf'(<a href="course-{k}\.html" style="font-weight:400;font-size:12px;color:#1a5fa0;">詳細</a></div>)'
        ja, n = re.subn(pat, lambda m: m.group(1) + add, ja)
        assert n == 1, k
    # 接待ページへのリンクを末尾から枠の直下へ (計測 nav_section:'phase4_cta' はそのまま)
    m = re.search(r"<!-- phase4-internal-links-v1 -->\n<!-- Internal Link CTA[^\n]*\n<div .*?\n</div>\n", s, re.S)
    assert m
    onclick = re.search(r'onclick="[^"]*"', m.group(0)).group(0)
    block = f'''    <!-- phase4-internal-links-v1 --><!-- {MARKER} -->
    <div style="max-width:880px;margin:0 auto 28px;background:linear-gradient(135deg,#1a2640,#2c3e5a);border-radius:14px;padding:20px;text-align:center;color:#fff;">
      <p style="font-family:'Noto Serif JP',Georgia,serif;font-size:17px;font-weight:700;margin-bottom:8px;">接待ゴルフ 7選</p>
      <p style="font-size:13px;opacity:.9;line-height:1.8;margin-bottom:14px;">西日本CC・久山CCを加えたネット予約できる4コースと、小倉・クラシック・芥屋。料金、服装、幹事のチェックリストをまとめています。</p>
      <a href="book-fukuoka-business.html"
         style="display:inline-flex;align-items:center;gap:7px;background:#E8744C;color:#fff;padding:12px 24px;border-radius:999px;font-size:14px;font-weight:700;text-decoration:none;"
         {onclick}
      >接待ゴルフ 7選を見る →</a>
    </div>
'''
    a = "    <!-- /hub-business-bookable-v1 -->\n"
    assert ja.count(a) == 1
    ja = ja.replace(a, a + block)
    # 下のカードも同じ料金に (同じページの中で食い違わないように)
    for old, new in (("平日 <strong>¥12,000〜</strong> / 土日祝 ¥24,180〜", "平日 <strong>¥10,000〜</strong> / 土日祝 ¥16,000〜"),
                     ("平日 <strong>¥13,000〜</strong> / 土日祝 ¥19,350〜", "平日 <strong>¥11,500〜</strong> / 土日祝 ¥19,550〜"),
                     ("福岡空港から約55分。", "福岡空港から約40分。")):
        assert ja.count(old) == 1, old
        ja = ja.replace(old, new)
    old = "じゃらん・2026年12月2日時点の18H最安（税込総額・変動あり）"
    assert ja.count(old) == 2
    ja = ja.replace(old, f"じゃらん・{D}時点の18H最安（税込総額・正月限定プランを除く・変動あり）")
    return s[:i] + ja + s[j:].replace(m.group(0), "", 1)


def rd(p):
    raw = open(p, encoding="utf-8", newline="").read()
    return raw, ("\r\n" if "\r\n" in raw else "\n")


for d in DIRS:
    raws = {f: rd(os.path.join(d, f)) for f in ("book-fukuoka-business.html", "hub-business.html")}
    t = {f: r.replace("\r\n", "\n") for f, (r, _) in raws.items()}
    hb, bk = t["hub-business.html"], t["book-fukuoka-business.html"]
    L = {"century": links(hb, "02319", "400042"), "dazaifu": links(hb, "02327", "400031"),
         "nishinihon": links(bk, "02317", "400036"), "hisayama": links(bk, "02334", "400038")}
    for f, fn in (("book-fukuoka-business.html", lambda s: book(s, L)), ("hub-business.html", hub)):
        raw, nl = raws[f]
        if MARKER in raw:
            print(d, f, "already"); continue
        new = fn(t[f])
        assert new.count("G-PENH0Z4VT7") == raw.count("G-PENH0Z4VT7") == 2
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new, re.S):
            json.loads(x)
        new = new.replace("\n", nl)
        assert "\r\r" not in new
        print(d, f, "updated" if APPLY else "would update", len(raw), "->", len(new))
        if APPLY:
            open(os.path.join(d, f), "w", encoding="utf-8", newline="").write(new)
