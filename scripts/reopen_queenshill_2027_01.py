#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
クイーンズヒルの予約ボタンを復活 (2027-01-01 オーナー承認)。
確認 (2027-01-01): じゃらん 02328 = カレンダーのマス245・1/6〜1/13 の7日にプラン / 楽天GORA 400021 = 空きあり。
  18H最安 (税込総額・キャディ付き・歩き): 平日¥15,500 (1/6〜8 の新春プラン・1/13 は¥16,500)、土日祝¥20,000 (1/11)・¥23,500 (1/9・10)
  公式: 全組キャディ付き・セルフなし・カートは1台¥5,000の事前予約 / キャンセルは7日前17時以降 1組¥6,000
  楽天のお知らせ: 日本国籍をお持ちでない方はメンバー同伴 → EN/KO には予約ボタンを付けず、文面だけ事実に合わせる
対象: course-queenshill / hub-business / airport-access-top5 / book-fukuoka-cheap / area-itoshima / hub-traveler / book-fukuoka-access / book-fukuoka-traveler。冪等 (MARKER)。
Usage: python scripts/reopen_queenshill_2027_01.py <DIR>... [--apply]
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
APPLY = "--apply" in sys.argv
DIRS = [a for a in sys.argv[1:] if not a.startswith("--")]
MARKER = "queenshill-reopen-2027-01"
D = "2027年1月1日"
OFF = "https://queenshill.co.jp/"
U = "https%253A%252F%252Fbooking.gora.golf.rakuten.co.jp%252Fguide%252Fdisp%252Fc_id%252F400021"
R = ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
     "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U%3Fpc%3D" + U + "%26m%3D" + U)
J = "https://px.a8.net/svt/ejp?a8mat=4B1D5J+5JG8FM+36SI+BW8O2&a8ejpredirect=https%3A%2F%2Fgolf-jalan.net%2Fgc02328%2F"
AD = 'target="_blank" rel="nofollow sponsored noopener"'


def rep(s, old, new, n=1):
    assert s.count(old) == n, (s.count(old), old[:90])
    return s.replace(old, new)


def course(s):
    i, j = s.index('id="c-ja"'), s.index('id="c-en"')
    ja, rest = s[i:j], s[j:]
    ja, n = re.subn(r'<a href="https://queenshill\.co\.jp/" class="hero-cta-btn".*?</a>', lambda m:
        f'<a href="{R}" class="hero-cta-btn" {AD} style="display:inline-flex;align-items:center;gap:6px;margin-top:14px;padding:11px 22px;background:linear-gradient(135deg,#c81d1d,#8f0000);color:#fff;font-weight:700;font-size:14px;border-radius:999px;text-decoration:none;box-shadow:0 6px 18px rgba(200,29,29,0.45);border:1px solid rgba(255,255,255,0.2);width:fit-content;" onclick="if(window.trackAffiliate)trackAffiliate(\'rakuten\',document.title,\'ja\',\'hero-cta\')">🏌️ 楽天GORAで予約する →</a><!-- {MARKER} -->', ja)
    assert n == 1
    ja = rep(ja, "ℹ️ じゃらん・楽天GORAではオンライン予約の受付が確認できません（2026年10月時点）｜ 予約方法・料金は公式サイト・電話で",
             f"<strong>キャンセル料</strong> 7日前の17時以降 1組¥6,000（{D}確認）｜ 全組キャディ付き ｜ プランが出る日は限られます")
    ja, n = re.subn(r'    <a href="https://queenshill\.co\.jp/" class="ftv-cta-btn".*?</a>', lambda m:
        f'''    <a href="{J}" class="ftv-cta-btn" {AD} onclick="if(window.trackAffiliate)trackAffiliate('jalan',document.title,'ja','ftv-cta')">📅 じゃらんゴルフで予約 →</a>
    <a href="{R}" class="ftv-cta-btn" {AD} style="background:linear-gradient(135deg,#c81d1d,#8f0000);margin-top:8px;" onclick="if(window.trackAffiliate)trackAffiliate('rakuten',document.title,'ja','ftv-cta')">🏌️ 楽天GORAで予約 →</a>
    <div style="margin-top:10px;font-size:12.5px;"><a href="{OFF}" target="_blank" rel="noopener" style="text-decoration:underline;" onclick="if(window.trackAffiliate)trackAffiliate('official',document.title,'ja','ftv-cta')">公式サイトのオンライン予約を見る</a></div>''', ja)
    assert n == 1
    ja = rep(ja, '<div class="stat-num">Official<span class="unit"></span></div><div class="stat-label">How to book</div>',
             '<div class="stat-num">2<span class="unit">sites</span></div><div class="stat-label">Compare bookings</div>')
    ja = rep(ja, "⛳ 糸島・福岡市西部で、楽天GORAから予約できるコース", "⛳ 希望日に空きがないときは、糸島・福岡市西部のほかのコースも")
    ja = rep(ja, "ザ・クイーンズヒルゴルフクラブは、じゃらん・楽天GORAではオンライン予約を受け付けていません（予約は公式サイトか電話で）。ネットで予約したい日は、近くのこちらのコースも候補に。",
             f"ザ・クイーンズヒルゴルフクラブは、じゃらん・楽天GORAにプランが出ない日もあります（{D}に見た2週間では7日）。近くのこちらのコースも候補に。")
    ja = rep(ja, "2026年11月確認）。じゃらん・楽天GORAでは販売されていないため、予約は公式サイトか電話で。",
             f"{D}確認）。じゃらん・楽天GORAには冬の割引プランが出ていて、1月2日〜15日の18ホール最安は平日¥15,500〜・土日祝¥20,000〜でした（税込総額・キャディ付き・歩き、{D}確認）。乗用カートは1台¥5,000で、予約のときに申し込みます。")
    pc = f'''          <a href="{R}" class="btn-book" {AD} style="background:linear-gradient(135deg,#c81d1d,#8f0000);color:#fff;">🏌️ 楽天GORAで予約 →</a>
          <a href="{J}" class="btn-book btn-jalan" {AD}>📅 じゃらんゴルフで予約 →</a>'''
    old = '          <a href="https://queenshill.co.jp/" class="btn-book btn-jalan" target="_blank" rel="noopener" style="background:#1a5c38;">🏛️ 公式サイトで確認 →</a>'
    ja = rep(ja, old, pc, 2)
    ja = rep(ja, "月〜金（祝日除く）。公式料金（税込・キャディフィ4バッグ込、2026年3月〜）。", f"月〜金（祝日除く）。公式料金（税込・キャディフィ4バッグ込、2026年3月〜）。<br><strong>予約サイトの最安は¥15,500〜</strong>（{D}確認）")
    ja = rep(ja, "土・日・祝日。公式料金（税込・キャディフィ4バッグ込、2026年3月〜）。", f"土・日・祝日。公式料金（税込・キャディフィ4バッグ込、2026年3月〜）。<br><strong>予約サイトの最安は¥20,000〜</strong>（{D}確認）")
    a, b = ja.index("予約は、公式サイトから。"), None
    b = ja.index("  </section>", a)
    ja = ja[:a] + f'''予約サイトで、空きと料金を確認。</h2>
      <p class="sec-desc" style="margin:0 auto 0;">じゃらんゴルフ・楽天GORAのどちらでも予約できます（{D}確認）。プランが出る日は限られるので、希望日がなければ公式サイトのオンライン予約か電話でも確認を。</p>
      <p class="fee-note" style="margin:10px auto 0;font-size:12px;opacity:.8;max-width:680px;">※料金は{D}時点・1月2日〜15日の平日18ホール最安（税込総額・キャディ付き・歩き）。土日祝は¥20,000〜。最新は予約サイトでご確認ください。</p>
    </div>
    <div class="booking-grid">
      <a href="{J}" class="booking-card" {AD}>
        <div class="booking-logo">01 ／ JALAN GOLF</div>
        <div class="booking-service-name">じゃらんゴルフ</div>
        <div class="booking-desc">リクルートが運営するゴルフ予約サイト。Pontaポイントが貯まる・使える。</div>
        <div class="booking-price-tag">平日 <span class="big">¥15,500</span>〜</div>
        <div class="booking-arrow">空きを見る <span class="arrow-ico">→</span></div>
      </a>
      <a href="{R}" class="booking-card" {AD}>
        <div class="booking-logo">02 ／ RAKUTEN GORA</div>
        <div class="booking-service-name">楽天GORA</div>
        <div class="booking-desc">楽天ポイントが貯まる・使えるゴルフ予約サイト。</div>
        <div class="booking-price-tag">平日 <span class="big">¥15,500</span>〜</div>
        <div class="booking-arrow">空きを見る <span class="arrow-ico">→</span></div>
      </a>
    </div>
    <p style="text-align:center;margin-top:18px;font-size:13px;"><a href="{OFF}" target="_blank" rel="noopener" style="color:#fff;text-decoration:underline;">公式サイトで予約方法を見る</a></p>
''' + ja[b:]
    # EN / KO: 「予約できない」だけを事実に直す (ボタンは公式のまま)
    for o, w in (
        ("Online booking via Jalan / Rakuten GORA is not available (as of Oct 2026) ｜ Check the official website or call the course",
         "Jalan / Rakuten GORA list some plans (1 Jan 2027), but guests without Japanese nationality must play with a club member ｜ Check with the course"),
        ("Guests who cannot communicate in Japanese must play with a club member.", "Guests who do not hold Japanese nationality must play with a club member."),
        ("(checked 23 Nov 2026)", "(checked 1 Jan 2027)"),
        ("checked Nov 2026). Not sold on Jalan or Rakuten GORA — book on the official website or by phone.",
         "checked 1 Jan 2027). Check booking conditions with the course on the official website or by phone."),
        ("Online booking via Jalan Golf / Rakuten GORA is not currently available for this course (as of Oct 2026). Please check",
         "Jalan Golf / Rakuten GORA list some plans (1 Jan 2027), but guests without Japanese nationality must play with a club member. Please check"),
        ("자란·라쿠텐 GORA에서는 온라인 예약이 확인되지 않습니다 (2026년 10월 기준) ｜ 예약 방법·요금은 공식 사이트·전화로",
         "자란·라쿠텐 GORA에 일부 플랜이 있으나 (2027년 1월 1일 확인), 일본 국적이 아닌 고객은 회원 동반이 필요합니다 ｜ 골프장에 확인하세요"),
        ("일본어 소통이 어려운 고객은 회원 동반이 필요합니다.", "일본 국적이 아닌 고객은 회원 동반이 필요합니다."),
        ("(2026년 11월 23일 확인)", "(2027년 1월 1일 확인)"),
        ("2026년 11월 확인). 자란·라쿠텐 GORA에서는 판매하지 않으므로 공식 사이트나 전화로 예약하세요.", "2027년 1월 1일 확인). 예약 조건은 공식 사이트나 전화로 확인하세요."),
        ("이 코스는 현재 자란골프·라쿠텐 GORA에서 온라인 예약이 확인되지 않습니다 (2026년 10월 기준).",
         "자란골프·라쿠텐 GORA에 일부 플랜이 있으나 (2027년 1월 1일 확인), 일본 국적이 아닌 고객은 회원 동반이 필요합니다."),
    ):
        rest = rep(rest, o, w)
    rest = rep(rest, 'var OFFICIAL="https://queenshill.co.jp/";', f'var OFFICIAL="{OFF}";\n  var JALAN="{J}";\n  var RAKUTEN="{R}";')
    rest = rep(rest, "// <!-- v2-cvr --> 公式のみ (オンライン予約不可・2026年10月確認)", "// <!-- v2-cvr --> JA=じゃらん・楽天 (2027-01-01 確認)・EN/KO=公式 (日本国籍でない方は会員同伴)")
    rest, n = re.subn(r"    ja:'<a href=\"'\+OFFICIAL\+'\".*?</a>',", lambda m:
        """    ja:'<a href="'+JALAN+'" class="sc-btn sc-jalan" rel="nofollow sponsored noopener" target="_blank">📅 じゃらん ¥15,500〜</a>'+
       '<a href="'+RAKUTEN+'" class="sc-btn sc-rakuten" rel="nofollow sponsored noopener" target="_blank">🏌️ 楽天GORA</a>',""", rest)
    assert n == 1
    return s[:i] + ja + rest


def hub(s):
    i, j = s.index('<a href="course-queenshill.html" class="course-img'), s.index('<a href="course-century.html" class="course-img')
    c = s[i:j]
    c = rep(c, '<div class="course-price">料金は公式サイトで確認</div>',
            f'<div class="course-price">平日 <strong>¥15,500〜</strong> / 土日祝 ¥20,000〜<span style="display:block;font-size:11px;font-weight:400;opacity:.75;">じゃらん・{D}時点の18H最安（税込総額・キャディ付き・プランが出る日は限られます）</span></div><!-- {MARKER} -->')
    c, n = re.subn(r'( *)<a href="https://queenshill\.co\.jp/" class="course-btn btn-detail".*?</a>', lambda m:
        f'{m.group(1)}<a href="{J}" class="course-btn btn-jalan-s" {AD}>📅 じゃらん</a>\n{m.group(1)}<a href="{R}" class="course-btn btn-rakuten-s" {AD}>🏌️ 楽天GORA</a>', c)
    assert n == 1
    c = rep(c, f"{D}の確認では、じゃらん・楽天GORAにも冬のプランが出ていました（キャディ付き・平日¥15,500〜）。希望日に", "希望日に")
    s = s[:i] + c + s[j:]
    return rep(s, "クイーンズヒルも、この日は両サイトに冬のプランが出ていました。", "クイーンズヒルも両サイトで予約できますが、プランが出る日は限られます。")


def airport(s):
    m = re.search(r'<tr [^\n]*?<a href="course-queenshill\.html"[^\n]*?</tr>', s)
    row = m.group(0)
    k = row.rindex("<td")
    other = re.search(r'<tr [^\n]*?<a href="course-dazaifu\.html"[^\n]*?</tr>', s).group(0)
    cell = other[other.rindex("<td"):]
    assert "c_id%252F400031" in cell or "gc02327" in cell, cell[:200]
    new = cell.replace("c_id%252F400031", "c_id%252F400021").replace("gc02327", "gc02328")
    s = s.replace(row, row[:k] + f"<!-- {MARKER} -->" + new)
    s = rep(s, '平日 <strong>¥21,800</strong> / 土日祝 <strong>¥30,200</strong>（公式・キャディ付）',
            '平日 <strong>¥21,800</strong> / 土日祝 <strong>¥30,200</strong>（公式・キャディ付）<span style="display:block;font-size:11px;">予約サイトには平日¥15,500〜のプランも（%s確認）</span>' % D)
    return jacard(s, "rank-btn")


def jacard(s, cls):
    """日本語のカード (最初の1枚) の公式ボタンを じゃらん・楽天GORA に"""
    pat = r'<a href="https://queenshill\.co\.jp/" class="' + cls + r' btn-detail"[^>]*>🏛️ 公式サイトで予約</a>'
    m = re.search(pat, s)
    assert m and len(re.findall(pat, s)) == 1, cls
    jc = f"{cls} btn-jalan" if cls == "btn-book" else f"{cls} btn-jalan-s"
    new = (f'<a href="{J}" class="{jc}" {AD}>📅 じゃらん</a>\n              '
           f'<a href="{R}" class="{cls}" {AD} style="background:linear-gradient(135deg,#BF0000,#8B0000);color:#fff;">🏌️ 楽天GORA</a><!-- {MARKER} -->')
    s = s[:m.start()] + new + s[m.end():]
    old = "このコースはネット予約サイトで予約できません。ネットで予約したい日は、"
    k = s.find(old, m.start())
    if k >= 0 and k - m.start() < 2500:  # 同じカードの案内枠だけ
        s = s[:k] + "プランが出る日は限られます。希望日に空きがないときは、" + s[k + len(old):]
    return s


PRICE = f'平日 <strong>¥15,500〜</strong> / 土日祝 ¥20,000〜<span style="display:block;font-size:11px;font-weight:400;opacity:.75;">じゃらん・{D}時点の18H最安（税込総額・キャディ付き）</span>'


def area(s):
    k = s.index("queenshill.co.jp")
    a = s.rindex('<div class="course-price">料金は公式サイトで確認</div>', 0, k)
    assert k - a < 500
    s = s[:a] + f'<div class="course-price">{PRICE}</div>' + s[a + len('<div class="course-price">料金は公式サイトで確認</div>'):]
    return jacard(s, "course-btn")


def access(s):
    return jacard(s, "btn-book")


def traveler(s):
    a = s.index("queenshill.co.jp", s.index('class="course-cta-row"'))
    k = s.rindex('<span class="meta-chip">¥5,000〜</span>', 0, a)
    s = s[:k] + f'<span class="meta-chip">平日¥15,500〜（キャディ付き・{D}確認）</span>' + s[k + len('<span class="meta-chip">¥5,000〜</span>'):]
    st = '<a href="https://queenshill.co.jp/" class="sticky-btn" target="_blank" rel="noopener" style="background:#1a5c38;color:#fff;">🏛️ →（公式サイト）</a>'
    s = rep(s, st, f'<a href="{R}" class="sticky-btn" {AD}>クイーンズヒル →</a>')
    old = '<a href="https://queenshill.co.jp/" class="btn-detail" target="_blank" rel="noopener" style="background:#1a5c38;color:#fff;">🏛️ 公式サイトで予約</a>'
    return rep(s, old, f'<a href="{R}" class="btn-detail" {AD} style="display:inline-flex;align-items:center;justify-content:center;padding:11px 18px;border-radius:10px;font-size:14px;font-weight:700;background:#BF0000;color:#fff;">🏌️ 楽天GORA</a>\n            <a href="{J}" class="btn-detail" {AD} style="display:inline-flex;align-items:center;justify-content:center;padding:11px 18px;border-radius:10px;font-size:14px;font-weight:700;background:#D15A34;color:#fff;">📅 じゃらん</a><!-- {MARKER} -->')


def cheap(s):
    s = rep(s, "クラシック・クイーンズヒル・雷山・芥屋 など", "クラシック・雷山・芥屋 など", 2)
    return s.replace("</body>", f"<!-- {MARKER} -->\n</body>")


for d in DIRS:
    for f, fn in (("course-queenshill.html", course), ("hub-business.html", hub), ("airport-access-top5.html", airport), ("book-fukuoka-cheap.html", cheap),
                  ("area-itoshima.html", area), ("hub-traveler.html", area), ("book-fukuoka-access.html", access), ("book-fukuoka-traveler.html", traveler)):
        p = os.path.join(d, f)
        raw = open(p, encoding="utf-8", newline="").read()
        if MARKER in raw:
            print(f, "already"); continue
        nl = "\r\n" if "\r\n" in raw else "\n"
        new = fn(raw.replace("\r\n", "\n"))
        assert new.count("G-PENH0Z4VT7") == raw.count("G-PENH0Z4VT7")
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new, re.S):
            json.loads(x)
        new = new.replace("\n", nl)
        assert "\r\r" not in new
        print(f, "updated" if APPLY else "would update", len(raw), "->", len(new))
        if APPLY:
            open(p, "w", encoding="utf-8", newline="").write(new)
