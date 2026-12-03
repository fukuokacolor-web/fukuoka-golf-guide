#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
book-fukuoka-afternoon.html (午後スルー) を 12月の実データで書き直す (2026-12-03)。

11月版 (rewrite_afternoon_2026_11.py) は 2026-11-01 にじゃらんだけで 9コースを見て「午後スルーはレイクサイドだけ」だった。
12月は thru_plans_2026-12.json (scan_thru_plans_2026_12.py) の値を使う:
  じゃらん 12/2 取得 (12/3〜16) + 楽天GORA 12/3 取得 (12/4〜17)・予約できる福岡35コース (公式のみのコースは除く)
  プラン名に「スルー」を含む 18H のうち「午後/PM」とあるもの = 午後スルー → 5コース (皐月竜王・チサン遠賀・レイクサイド・北九州・久山)
  午後以外のスルーだけ = 14コース
カードの金額は両サイトの表示総額 (税込・1人) の最安。サイト別の日数・金額は scratchpad の thru_src.py で確認した値。
あわせて: 出所不明のヒーロー写真 golf-mountain → チサン遠賀の編集部撮影写真 (本ページ掲載コース) に。
リンク文: guide-index / sitemap-guide の「9コース」「11月 じゃらん調べ」を直す。
冪等: 置換後の文字列があれば no-op。
Usage:
  python scripts/rewrite_afternoon_2026_12.py            # dry-run
  python scripts/rewrite_afternoon_2026_12.py --preview  # PREVIEW だけに書く (確認用)
  python scripts/rewrite_afternoon_2026_12.py --apply    # REPO + PREVIEW
"""
import os, re, sys, json

sys.stdout.reconfigure(encoding="utf-8")
REPO_ROOT = "C:/Users/Owner/fukuoka-golf-guide"
PREVIEW_ROOT = "C:/Users/Owner/Documents/新しいPJ"
APPLY = "--apply" in sys.argv or "--preview" in sys.argv
ROOTS = [PREVIEW_ROOT] if "--preview" in sys.argv else [REPO_ROOT, PREVIEW_ROOT]
F = "book-fukuoka-afternoon.html"
A8_JALAN = "https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc{gc}%2F"
A8_RAKUTEN = ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2F"
              "0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3Dhttps%253A%252F%252Fbooking.gora.golf.rakuten.co.jp"
              "%252Fguide%252Fdisp%252Fc_id%252F{cid}%26m%3Dhttps%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F{cid}")

# (slug, 名前, meta, jalan gc, 楽天 c_id, tag, [(ラベル, main, disc), ...])
COURSES = [
    ("satsuki-ryuoh", "皐月ゴルフ倶楽部 竜王コース", "飯塚市 ／ 筑豊エリア", "02318", "400005", "午後スルーあり", [
        ("午後スルー（平日）", "¥7,000", "じゃらん4日・楽天GORA5日（どちらも¥7,000〜）。プラン名に「前精算・日没了承」"),
        ("午後スルー（土日祝）", "なし", "期間中の土日祝は設定なし"),
        ("午前スルー（平日）", "¥5,400", "4名必須のプラン（じゃらん7日・楽天GORAは¥5,600〜で9日）"),
    ]),
    ("chisan-onga", "チサンカントリークラブ遠賀", "遠賀郡遠賀町 ／ 北九州エリア", "02337", "400035", "午後スルーあり", [
        ("午後スルー（平日）", "¥8,200", "じゃらん8日・楽天GORA7日（どちらも¥8,200〜）。食事なしのプラン"),
        ("午後スルー（土日祝）", "¥16,300", "じゃらん2日・楽天GORA1日（どちらも¥16,300〜）"),
    ]),
    ("lakeside", "福岡レイクサイドカントリークラブ", "飯塚市 ／ 筑豊エリア", "02346", "400044", "午後スルーあり", [
        ("午後スルー（平日）", "¥9,400", "楽天GORA ¥9,400〜（10日）・じゃらん ¥9,900〜（10日）。2B保証・ロッカーと浴室は利用不可"),
        ("午後スルー（土日祝）", "¥13,000", "楽天GORA4日・じゃらん2日（どちらも¥13,000〜）"),
        ("午前スルー（平日）", "¥8,500", "4サム優待のプラン（じゃらん8日・楽天GORA7日）"),
    ]),
    ("kitakyushu", "北九州カントリー倶楽部", "飯塚市 ／ 筑豊エリア", "02348", "400010", "午後スルーあり", [
        ("午後スルー（平日）", "¥9,500", "じゃらん9日・楽天GORA9日（どちらも¥9,500〜）。完全セルフ"),
        ("午後スルー（土日祝）", "なし", "土日祝は「午後」の表記がないスルー（楽天GORA ¥12,990〜・4サム優待／じゃらん ¥16,000〜・10〜11時台）"),
    ]),
    ("hisayama", "久山カントリー倶楽部", "糟屋郡久山町 ／ 福岡市エリア", "02334", "400038", "土日祝のみ", [
        ("午後スルー（平日）", "なし", "期間中の平日は設定なし"),
        ("午後スルー（土日祝）", "¥13,980", "楽天GORA ¥13,980〜（1日・3B以上）・じゃらん ¥14,980〜（2日・4B限定）"),
    ]),
    ("kaho", "かほゴルフクラブ", "飯塚市 ／ 筑豊エリア", "02347", "400017", "午前スルー", [
        ("午後スルー", "なし", "期間中は設定なし"),
        ("午前スルー（平日）", "¥7,490", "3B割増なし・昼食補助付（じゃらん7日・楽天GORA6日）"),
    ]),
    ("central", "セントラル福岡ゴルフ倶楽部", "筑紫野市 ／ 筑後エリア", "02322", "400028", "午前スルー", [
        ("午後スルー", "なし", "期間中は設定なし"),
        ("午前スルー（平日）", "¥7,990", "昼食補助付（じゃらん7日・楽天GORA8日）"),
    ]),
]


def price_row(label, main, disc):
    word = not main.startswith("¥")
    style = ' style="font-size:18px;"' if word else ""
    unit = "" if word else "〜"
    return (f'          <div class="price-row">\n'
            f'            <span class="price-label">{label}</span>\n'
            f'            <span class="price-main"{style}>{main}<span class="unit">{unit}</span></span>\n'
            f'            <span class="price-disc">{disc}</span>\n'
            f'          </div>\n')


def cards():
    out = []
    for i, (slug, name, meta, gc, cid, tag, rows) in enumerate(COURSES, 1):
        out.append(
            f'      <!-- {i} {slug} -->\n'
            f'      <div class="course-card">\n'
            f'        <div class="course-card-body">\n'
            f'          <div class="course-head">\n'
            f'            <span class="course-rank-badge">{i}</span>\n'
            f'            <span class="course-name">{name}</span>\n'
            f'            <span class="course-cheapest-tag">{tag}</span>\n'
            f'          </div>\n'
            f'          <div class="course-meta">{meta}</div>\n'
            + "".join(price_row(*r) for r in rows) +
            f'          <div class="cta-group">\n'
            f'            <a href="{A8_JALAN.format(gc=gc)}" class="btn-book btn-jalan" target="_blank" rel="nofollow sponsored noopener">📅 じゃらんで空き・プランを見る →</a>\n'
            f'            <a href="{A8_RAKUTEN.format(cid=cid)}" class="btn-book btn-rakuten" target="_blank" rel="nofollow sponsored noopener">🏌️ 楽天GORAで予約 →</a>\n'
            f'          </div>\n'
            f'          <p style="margin:10px 0 0;font-size:12px;"><a href="course-{slug}.html" style="color:inherit;">コース詳細 →</a></p>\n'
            f'        </div>\n'
            f'      </div>\n')
    return "\n".join(out)


PERIOD = "じゃらんゴルフ（12/3〜16）と楽天GORA（12/4〜17）"
DESC = ("福岡で「午後スルー」が予約できるコースを、2026年12月2〜3日に" + PERIOD + "のプランで確認。"
        "予約サイトで予約できる35コースのうち、午後スルーがあったのは5コースでした（平日は皐月GC竜王¥7,000〜・チサン遠賀¥8,200〜・福岡レイクサイド¥9,400〜・北九州CC¥9,500〜、土日祝のみ久山CC）。")
FAQ2 = ("2026年12月2〜3日に、" + PERIOD + "のプランを確認したところ、平日の午後スルーの最安は皐月ゴルフ倶楽部 竜王コース（¥7,000〜・総額）で、"
        "チサンカントリークラブ遠賀（¥8,200〜）、福岡レイクサイドカントリークラブ（¥9,400〜）、北九州カントリー倶楽部（¥9,500〜）が続きました。"
        "土日祝は久山カントリー倶楽部（¥13,980〜）・福岡レイクサイド（¥13,000〜）・チサン遠賀（¥16,300〜）にありました。"
        "午後スルーの設定日はコースが決めるため、最新の空き状況はじゃらんゴルフ・楽天GORAでご確認ください。")
OLD_FAQ2_HEAD = "2026年11月1日に、本ページの9コースについてじゃらんゴルフの11月2日〜15日（14日間）のプランを確認したところ"
HERO_IMG = ('<img class="hero-photo" src="images/golf-mountain.webp" alt="福岡の午後スルー対応ゴルフ場の風景" fetchpriority="high">',
            '<img class="hero-photo" src="images/chisan-onga-play-5.webp" alt="チサンカントリークラブ遠賀（編集部撮影）" fetchpriority="high">')

REPL = [  # (pattern, replacement) — 各1回
    (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">'),
    (r"<title>[^<]*</title>", "<title>福岡の午後スルー｜12月は5コースで設定あり【じゃらん・楽天GORA調べ】 | 福岡ゴルフ場ガイド</title>"),
    (r'"headline": "[^"]*"', '"headline": "福岡の午後スルー — 12月は5コースで設定あり（2026年12月 じゃらん・楽天GORA調べ）"'),
    (r'("@type": "Article",\s*"headline": "[^"]*",\s*"description": )"[^"]*"', r'\1"' + DESC + '"'),
    (r'"dateModified": "[^"]*"', '"dateModified": "2026-12-03"'),
    (r'(<meta property="og:title" content=")[^"]*"', r'\1福岡の午後スルー｜12月は5コースで設定あり"'),
    (r'(<meta property="og:description" content=")[^"]*"', r'\1' + DESC + '"'),
    (r'("name": "福岡で午後スルーが一番安いゴルフ場はどこですか\?",\s*"acceptedAnswer": \{\s*"@type": "Answer",\s*"text": )"[^"]*"',
     r'\1"' + FAQ2 + '"'),
    (r'(<div class="faq-q">福岡で午後スルーが一番安いゴルフ場はどこですか\?</div>\s*<p class="faq-a">)[^<]*', r'\g<1>' + FAQ2),
    (r'<span class="sticky-label">[^<]*</span>\s*<a href="[^"]*" class="sticky-btn primary"',
     '<span class="sticky-label">🌇 12月の平日午後スルー最安 皐月GC竜王 ¥7,000〜</span>\n'
     f'    <a href="{A8_JALAN.format(gc="02318")}" class="sticky-btn primary"'),
    (r'(class="sticky-btn primary"[^>]*>[^<]*</a>\s*<a href=")[^"]*(" class="sticky-btn rakuten")', r'\1' + A8_RAKUTEN.format(cid="400005") + r'\2'),
    (r'<p class="hero-sub">.*?</p>',
     '<p class="hero-sub">午後スタート・休憩なしで18ホールを一気に回る「午後スルー」。<br>'
     '<strong>2026年12月2〜3日に、' + PERIOD + 'のプランを確認</strong>しました。'
     '予約サイトで予約できる福岡35コースのうち、午後スルーがあったのは5コースです。日没が早い季節は設定が少ないため、各予約サイトで最新の設定をご確認ください。</p>'),
    (r'<span class="hero-badge">🔎 9コースを調査</span>', '<span class="hero-badge">🔎 35コースを調査</span>'),
    (r'<span class="hero-badge">🌇 11月の午後スルー 1コース</span>', '<span class="hero-badge">🌇 12月の午後スルー 5コース</span>'),
    (r'<span class="hero-badge">📅 2026/11/1 じゃらん調べ</span>', '<span class="hero-badge">📅 2026/12 じゃらん・楽天GORA調べ</span>'),
    (r'<b>💴 料金</b><span>[^<]*</span>', '<b>💴 料金</b><span>午前のスルーより高い日も（レイクサイドの12月平日は午後¥9,400〜・午前¥8,500〜）</span>'),
    (r'<div class="sec-eyebrow">— Checked 2026-11-01</div>', '<div class="sec-eyebrow">— Checked 2026-12-03</div>'),
    (r'<h2 class="sec-title">9コースの「スルー」設定状況（11月）。</h2>', '<h2 class="sec-title">12月に午後スルーがあった5コース＋午前スルー2コース。</h2>'),
    (r'<p class="sec-subtitle">2026年11月1日に.*?</p>',
     '<p class="sec-subtitle">2026年12月2日（じゃらんゴルフ・12/3〜16）と12月3日（楽天GORA・12/4〜17）に、じゃらんか楽天GORAで予約できる福岡35コースのプランを確認し、'
     'プラン名に「スルー」を含む18ホールのプランを数えました。プラン名に「午後」「PM」とあるものを午後スルーとしています。'
     '<strong>午後スルーがあったのは5コース</strong>、午前などほかの時間帯のスルーだけのコースが14、スルーのプランがないコースが16でした。'
     '金額は予約サイト表示の総額（税込・1人）の最安、日数はそれぞれの期間の14日のうちプランがあった日数です。'
     '下の2コース（6・7）は午後スルーはありませんが、平日の午前スルーが¥8,000以下でした。並びは平日の午後スルーが安い順（久山は土日祝のみ）です。</p>'),
    (r'掲載料金は2026年11月1日時点の確認値', '掲載料金は2026年12月2〜3日時点の確認値'),
]
LINKS = {  # 他ページのリンク文
    "guide-index.html": [
        ('<span class="guide-badge">11月調べ</span></div>\n          <div class="guide-name">午後スルーの設定状況（9コース）</div>',
         '<span class="guide-badge">12月調べ</span></div>\n          <div class="guide-name">午後スルーの設定状況（12月は5コース）</div>'),
        ('<div class="guide-desc">午後スタート・休憩なしで18ホール。11月にじゃらんで午後スルーを確認できたのは1コース。実データで掲載。</div>',
         '<div class="guide-desc">午後スタート・休憩なしで18ホール。12月にじゃらん・楽天GORAで午後スルーを確認できたのは5コース。実データで掲載。</div>'),
    ],
    "sitemap-guide.html": [
        ('🌇 午後スルーの設定状況（9コース）<span>2026年11月 じゃらん調べ・半日18H・レイクサイド/セントラルほか</span>',
         '🌇 午後スルーの設定状況（12月は5コース）<span>2026年12月 じゃらん・楽天GORA調べ・半日18H・皐月竜王/チサン遠賀/レイクサイドほか</span>'),
        ('🌇 Afternoon Through-Play: 9 courses checked (JA)<span>Jalan data, Nov 2026 · 18H in half a day</span>',
         '🌇 Afternoon Through-Play: 5 courses in Dec (JA)<span>Jalan &amp; Rakuten GORA data, Dec 2026 · 18H in half a day</span>'),
        ('🌇 오후 스루 설정 현황 9코스 (일본어판)<span>2026년 11월 자란 조사·반나절 18홀</span>',
         '🌇 오후 스루 설정 현황 12월 5코스 (일본어판)<span>2026년 12월 자란·라쿠텐 GORA 조사·반나절 18홀</span>'),
    ],
}


def rewrite_page(src):
    s = src.replace("\r\n", "\n")
    assert s.count(HERO_IMG[0]) == 1, "hero img"
    s = s.replace(HERO_IMG[0], HERO_IMG[1])
    for pat, rep in REPL:
        s, k = re.subn(pat, rep, s, count=1, flags=re.S)
        assert k == 1, ("no match", pat[:60])
    m = re.search(r'(    <div class="course-grid">\n\n)(.*?)(\n\n    </div>\n  </div>\n\n  <!-- Tips -->)', s, re.S)
    assert m, "course-grid"
    s = s[:m.start(2)] + cards() + s[m.end(2):]
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        json.loads(b)
    c = cards()
    assert c.count("<div") == c.count("</div>"), "div 不一致"
    assert s.count("<div") == s.count("</div>") + (src.count("<div") - src.count("</div>")), "ページ全体の div 数が変わった"
    left = re.findall(r".{20}(?:11月|11/|2026-11|9コース|8,969).{10}", s)
    print("  残り (11月の表記):", left)
    return s


def main():
    results = {}
    src = open(os.path.join(REPO_ROOT, F), encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in src else "\n"
    if "12月は5コースで設定あり" in src:
        results[F] = "already"
    else:
        out = rewrite_page(src).replace("\n", nl)
        assert out.count("G-PENH0Z4VT7") == src.count("G-PENH0Z4VT7")
        assert "\r\r" not in out
        results[F] = out
    for name, pairs in LINKS.items():
        t = open(os.path.join(REPO_ROOT, name), encoding="utf-8", newline="").read()
        n2 = "\r\n" if "\r\n" in t else "\n"
        u = t.replace("\r\n", "\n")
        hit = 0
        for a, b in pairs:
            if b in u:
                continue
            assert u.count(a) == 1, (name, a[:40])
            u = u.replace(a, b); hit += 1
        results[name] = u.replace("\n", n2) if hit else "already"
    for name, out in results.items():
        if out == "already":
            print(f"  [already] {name}"); continue
        print(f"  [change]  {name}")
        if APPLY:
            for root in ROOTS:
                open(os.path.join(root, name), "w", encoding="utf-8", newline="").write(out)
    print("APPLIED" if APPLY else "DRY-RUN")


if __name__ == "__main__":
    main()
