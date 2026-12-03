#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
airport-access-top5.html (福岡空港から近いゴルフ場ベスト5) の手直し (2026-12-03・予約の入り口を上にするテスト1ページ目)。
  1) 冒頭 (楽天GORA の帯の直後・JA) に「5コースの予約先と最安」の表を置く (MARKER airport-quickbook-v1)
     料金・予約リンクは各コースページの JA (2026-12-02 の料金点検で更新済み) から読む。公式のみの2コースは公式リンクと条件を書く
  2) ランキングの事実の食い違いを直す (JA/EN/KO)。正はコースページ・アクセスページ:
     久山 平日¥3,500/土日¥4,000 → ¥9,980/¥14,980・筑紫ヶ丘 平日¥13,900→¥15,000・空港から約30分→約40分・Kasuya→那珂川市・
     太宰府 ¥11,000/¥14,000 → ¥13,000/¥19,350。根拠の無い「午後スルー ¥6,000〜/¥5,000〜」は土日祝の額に置き換え、説明文からも外す
     「空港から近い順」なので、約40分の筑紫ヶ丘を5位に回す
  3) 上の数字の帯: 平日最安 ¥3,500 → 予約サイトの5コース中の最安、サイト掲載数 28 → 50 / ヒーローの根拠のないバッジ (午後スルー対応・当日予約OK) を外す
冪等 (MARKER と置換後の文字列で判定)・改行コードはそのまま・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/fix_airport_access_2026_12.py [--apply]
"""
import re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
F = "airport-access-top5.html"
MARKER = "airport-quickbook-v1"
R0 = ROOTS[0]


def course_ja(slug):
    s = open(f"{R0}/course-{slug}.html", encoding="utf-8").read()
    return s[:s.find('id="c-en"')] if 'id="c-en"' in s else s


def card(ja, name):
    m = re.search(r'<div class="price-card-name">' + re.escape(name) + r'</div>.*?<div class="price-amount"[^>]*>(.*?)</div>', ja, re.S)
    n = re.search(r"([\d,]+)", re.sub("<[^>]+>", "", m.group(1))) if m else None
    return int(n.group(1).replace(",", "")) if n else None


def first_link(ja, kind):
    pat = r'href="(https://px\.a8\.net/svt/ejp\?[^"]*golf-jalan[^"]*)"' if kind == "J" else r'href="(https://rpx\.a8\.net/svt/ejp\?[^"]*rakuten[^"]*)"'
    m = re.search(pat, ja)
    return m.group(1) if m else None


# 予約できる3コース (じゃらん・楽天とも可)
BOOK = {}
for slug in ["hisayama", "dazaifu", "chikushigaoka"]:
    ja = course_ja(slug)
    BOOK[slug] = dict(wk=card(ja, "平日"), we=card(ja, "土日祝"), J=first_link(ja, "J"), R=first_link(ja, "R"))
    assert BOOK[slug]["wk"] and BOOK[slug]["we"] and BOOK[slug]["J"] and BOOK[slug]["R"], (slug, BOOK[slug])
    assert "2026年12月時点" in ja, slug
print(BOOK and {k: (v["wk"], v["we"]) for k, v in BOOK.items()})
QH = course_ja("queenshill")
assert card(QH, "平日") == 21800 and card(QH, "土日祝") == 30200
MIN_WK = min(v["wk"] for v in BOOK.values())

Y = lambda v: f"¥{v:,}"
BTN = 'display:inline-block;padding:5px 10px;border-radius:999px;font-size:12px;font-weight:700;text-decoration:none;color:#fff;margin:2px 4px 2px 0;'
TRACK = "onclick=\"if(window.trackAffiliate)trackAffiliate('{svc}',document.title,'ja','airport-quickbook')\""


def btns(b):
    return (f'<a href="{b["J"]}" target="_blank" rel="nofollow sponsored noopener" style="{BTN}background:#e8620c;" {TRACK.format(svc="jalan")}>じゃらん</a>'
            f'<a href="{b["R"]}" target="_blank" rel="nofollow sponsored noopener" style="{BTN}background:#bf0000;" {TRACK.format(svc="rakuten")}>楽天GORA</a>')


ROWS = [  # 空港から近い順 (時間は各コースのアクセスページ・本ページの記載)
    ("福岡カンツリー倶楽部 和白", "course-fukuokacc.html", "約20分", "会員の同伴・紹介が必要", "—",
     '<a href="https://fukuokacc.com/" target="_blank" rel="noopener" style="color:#8a6010;font-weight:700;font-size:12.5px;">公式サイト</a><br><span style="font-size:11.5px;color:#777;">ネット予約なし</span>'),
    ("久山CC", "course-hisayama.html", "約25分", Y(BOOK["hisayama"]["wk"]) + "〜", Y(BOOK["hisayama"]["we"]) + "〜", btns(BOOK["hisayama"])),
    ("太宰府GC", "course-dazaifu.html", "約30分", Y(BOOK["dazaifu"]["wk"]) + "〜", Y(BOOK["dazaifu"]["we"]) + "〜", btns(BOOK["dazaifu"])),
    ("クイーンズヒルGC", "course-queenshill.html", "約30分", "¥21,800<br><span style=\"font-size:11px;color:#777;\">公式・キャディ付</span>", "¥30,200",
     '<a href="https://queenshill.co.jp/" target="_blank" rel="noopener" style="color:#8a6010;font-weight:700;font-size:12.5px;">公式サイト</a><br><span style="font-size:11.5px;color:#777;">じゃらん・楽天は予約不可</span>'),
    ("筑紫ヶ丘GC", "course-chikushigaoka.html", "約40分", Y(BOOK["chikushigaoka"]["wk"]) + "〜", Y(BOOK["chikushigaoka"]["we"]) + "〜", btns(BOOK["chikushigaoka"])),
]


def quickbook():
    o = [f'  <!-- {MARKER} -->',
         '  <div style="max-width:1100px;margin:0 auto;padding:16px 20px 0;">',
         '    <div style="background:#fff;border:1px solid #e3ddcf;border-radius:14px;padding:16px 16px 12px;">',
         '      <div style="font-weight:800;font-size:16px;color:#1a5c38;margin-bottom:4px;">5コースの予約先と最安（空港から近い順）</div>',
         '      <div style="font-size:12px;color:#666;line-height:1.6;margin-bottom:10px;">料金は2026年12月2日に調べた直近2週間のじゃらん18ホール最安（税込総額）。クイーンズヒルは公式料金、福岡カンツリーはメンバー同伴が前提です。</div>',
         '      <div style="overflow-x:auto;"><table style="border-collapse:collapse;width:100%;min-width:560px;font-size:13.5px;">',
         '        <thead><tr style="background:#f3efe6;"><th style="text-align:left;padding:7px 8px;">コース</th><th style="text-align:left;padding:7px 8px;">空港から</th><th style="text-align:right;padding:7px 8px;">平日</th><th style="text-align:right;padding:7px 8px;">土日祝</th><th style="text-align:left;padding:7px 8px;">予約</th></tr></thead><tbody>']
    for name, href, mins, wk, we, act in ROWS:
        o.append(f'          <tr style="border-top:1px solid #eee;"><td style="padding:8px;"><a href="{href}" style="color:#1a5c38;font-weight:700;">{name}</a></td><td style="padding:8px;white-space:nowrap;">{mins}</td>'
                 f'<td style="padding:8px;text-align:right;white-space:nowrap;">{wk}</td><td style="padding:8px;text-align:right;white-space:nowrap;">{we}</td><td style="padding:8px;">{act}</td></tr>')
    o += ['        </tbody></table></div>',
          '      <div style="font-size:11.5px;color:#777;margin-top:6px;">空港からの時間は車での目安です。予約の前に、日付・人数・プランの条件を予約サイトで確かめてください。</div>',
          '    </div>', '  </div>', f'  <!-- /{MARKER} -->', '']
    return "\n".join(o)


# (旧, 新) の置換。各言語のランキングカード
SUBS = [
    # JA
    ('<div class="rank-price">平日 <strong>¥3,500〜</strong> / 土日祝 <strong>¥4,000〜</strong></div>',
     f'<div class="rank-price">平日 <strong>{Y(BOOK["hisayama"]["wk"])}〜</strong> / 土日祝 <strong>{Y(BOOK["hisayama"]["we"])}〜</strong></div>'),
    ('三郡山系のふもとに広がる丘陵コース。平日¥3,500〜という破格の料金設定で、コスパ最強のアクセス良好コース。',
     '三郡山系のふもとに広がる丘陵コース。空港から近く、着いたその日や帰りの前にも回りやすい立地です。'),
    ('<div class="rank-price">平日 <strong>¥13,900〜</strong> / 午後スルー <strong>¥6,000〜</strong></div>',
     f'<div class="rank-price">平日 <strong>{Y(BOOK["chikushigaoka"]["wk"])}〜</strong> / 土日祝 <strong>{Y(BOOK["chikushigaoka"]["we"])}〜</strong></div>'),
    ('27ホールの大型コース。午後スルーが¥6,000台〜とリーズナブルで、出張の合間の午後プレーに最適。戦略的なレイアウトが魅力。',
     '那珂川市の27ホールの大型コース。戦略的なレイアウトが魅力です。'),
    ('<div class="rank-price">平日 <strong>¥11,000〜</strong> / 土日祝 <strong>¥14,000〜</strong></div>',
     f'<div class="rank-price">平日 <strong>{Y(BOOK["dazaifu"]["wk"])}〜</strong> / 土日祝 <strong>{Y(BOOK["dazaifu"]["we"])}〜</strong></div>'),
    ('<div class="rank-price">平日 <strong>¥21,800〜</strong> / 午後スルー <strong>¥5,000〜</strong></div>',
     '<div class="rank-price">平日 <strong>¥21,800</strong> / 土日祝 <strong>¥30,200</strong>（公式・キャディ付）</div>'),
    # EN
    ('Weekday <strong>¥3,500+</strong> / Weekend <strong>¥4,000+</strong>', f'Weekday <strong>{Y(BOOK["hisayama"]["wk"])}+</strong> / Weekend <strong>{Y(BOOK["hisayama"]["we"])}+</strong>'),
    ('Weekday <strong>¥13,900+</strong> / Afternoon <strong>¥6,000+</strong>', f'Weekday <strong>{Y(BOOK["chikushigaoka"]["wk"])}+</strong> / Weekend <strong>{Y(BOOK["chikushigaoka"]["we"])}+</strong>'),
    ('Weekday <strong>¥11,000+</strong> / Weekend <strong>¥14,000+</strong>', f'Weekday <strong>{Y(BOOK["dazaifu"]["wk"])}+</strong> / Weekend <strong>{Y(BOOK["dazaifu"]["we"])}+</strong>'),
    ('Weekday <strong>¥21,800+</strong> / Afternoon <strong>¥5,000+</strong>', 'Weekday <strong>¥21,800</strong> / Weekend <strong>¥30,200</strong> (official rate, caddie included)'),
    ('A scenic hillside course at the base of the Sangun mountains. Exceptional value at ¥3,500+ weekdays — the best price-to-access ratio on this list.',
     'A hillside course at the base of the Sangun mountains, close enough to the airport to play on arrival day or before your flight home.'),
    ('A 27-hole layout ideal for afternoon play. Afternoon-through rates start at ¥6,000 — perfect for fitting in a round between meetings.',
     'A 27-hole course in Nakagawa City with a strategic layout.'),
    # KO
    ('평일 <strong>¥3,500〜</strong> / 주말 <strong>¥4,000〜</strong>', f'평일 <strong>{Y(BOOK["hisayama"]["wk"])}〜</strong> / 주말 <strong>{Y(BOOK["hisayama"]["we"])}〜</strong>'),
    ('평일 <strong>¥13,900〜</strong> / 오후 <strong>¥6,000〜</strong>', f'평일 <strong>{Y(BOOK["chikushigaoka"]["wk"])}〜</strong> / 주말 <strong>{Y(BOOK["chikushigaoka"]["we"])}〜</strong>'),
    ('평일 <strong>¥11,000〜</strong> / 주말 <strong>¥14,000〜</strong>', f'평일 <strong>{Y(BOOK["dazaifu"]["wk"])}〜</strong> / 주말 <strong>{Y(BOOK["dazaifu"]["we"])}〜</strong>'),
    ('평일 <strong>¥21,800〜</strong> / 오후 <strong>¥5,000〜</strong>', '평일 <strong>¥21,800</strong> / 주말 <strong>¥30,200</strong> (공식·캐디 포함)'),
    ('산군산 기슭에 펼쳐지는 구릉 코스. 평일 ¥3,500~의 파격적인 가격으로 가성비 최강.', '산군산 기슭에 펼쳐지는 구릉 코스. 공항에서 가까워 도착 당일이나 귀국 전에도 들르기 좋습니다.'),
    ('27홀의 대형 코스. 오후 스루가 ¥6,000~로 저렴해 출장 중 오후 플레이에 최적.', '나카가와시의 27홀 대형 코스. 전략적인 레이아웃이 매력입니다.'),
    # 筑紫ヶ丘の時間・場所・チップ (3言語)
    ('<span class="rank-chip hl">✈️ 空港から約30分</span>\n              <span class="rank-chip">⛳ 27ホール</span>\n              <span class="rank-chip">🌤️ 午後スルー充実</span>',
     '<span class="rank-chip hl">✈️ 空港から約40分</span>\n              <span class="rank-chip">⛳ 27ホール</span>\n              <span class="rank-chip">📍 那珂川市</span>'),
    ('Kasuya, Fukuoka', 'Nakagawa, Fukuoka'),
    # 上の数字の帯・ヒーロー
    ('<div class="stat-num">¥3,500<span class="unit">〜</span></div><div class="stat-label">平日最安</div>',
     f'<div class="stat-num">{Y(MIN_WK)}<span class="unit">〜</span></div><div class="stat-label">平日最安（予約サイト）</div>'),
    ('<div class="stat-num">28<span class="unit">コース</span></div><div class="stat-label">サイト掲載数</div>',
     '<div class="stat-num">50<span class="unit">コース</span></div><div class="stat-label">サイト掲載数（福岡県）</div>'),
    ('<div class="stat-num">¥3,500<span class="unit">+</span></div>', f'<div class="stat-num">{Y(MIN_WK)}<span class="unit">+</span></div>'),
    ('<div class="stat-num">28<span class="unit">total</span></div>', '<div class="stat-num">50<span class="unit">total</span></div>'),
    ('<div class="stat-num">¥3,500<span class="unit">〜</span></div><div class="stat-label">평일 최저가</div>', f'<div class="stat-num">{Y(MIN_WK)}<span class="unit">〜</span></div><div class="stat-label">평일 최저가</div>'),
    ('<div class="stat-num">28<span class="unit">코스</span></div>', '<div class="stat-num">50<span class="unit">코스</span></div>'),
    ('<span class="hero-badge">✈️ 空港から20〜30分</span>', '<span class="hero-badge">✈️ 空港から20〜40分</span>'),
    ('<span class="hero-badge">✈️ 20–30 min from airport</span>', '<span class="hero-badge">✈️ 20–40 min from airport</span>'),
    ('<span class="hero-badge">✈️ 공항에서 20〜30분</span>', '<span class="hero-badge">✈️ 공항에서 20〜40분</span>'),
]
# 全部置き換える (meta・ヒーロー・JSON-LD)。筑紫ヶ丘が約40分なので「30分圏内」→「40分圏内」
ALL_SUBS = [
    ("福岡空港から30分圏内", "福岡空港から40分圏内"), ("空港30分圏内の好立地コース", "空港40分圏内の好立地コース"),
    ("within 30 minutes of Fukuoka Airport", "within 40 minutes of Fukuoka Airport"),
    ("후쿠오카공항에서 차로 30분 이내 골프장", "후쿠오카공항에서 차로 40분 이내 골프장"), ("공항에서 차로 30분 이내, 도착", "공항에서 차로 20~40분, 도착"),
    # JSON-LD ItemList の順番 (空港から近い順)
    ('''"position": 3, "name": "筑紫ヶ丘ゴルフクラブ", "url": "https://fukuoka-golf-guide.com/course-chikushigaoka.html" },
      { "@type": "ListItem", "position": 4, "name": "太宰府ゴルフ倶楽部", "url": "https://fukuoka-golf-guide.com/course-dazaifu.html" },
      { "@type": "ListItem", "position": 5, "name": "クイーンズヒルゴルフクラブ", "url": "https://fukuoka-golf-guide.com/course-queenshill.html" }''',
     '''"position": 3, "name": "太宰府ゴルフ倶楽部", "url": "https://fukuoka-golf-guide.com/course-dazaifu.html" },
      { "@type": "ListItem", "position": 4, "name": "クイーンズヒルゴルフクラブ", "url": "https://fukuoka-golf-guide.com/course-queenshill.html" },
      { "@type": "ListItem", "position": 5, "name": "筑紫ヶ丘ゴルフクラブ", "url": "https://fukuoka-golf-guide.com/course-chikushigaoka.html" }'''),
]
DROP = [r'\s*<span class="hero-badge">🌤️ 午後スルー対応</span>', r'\s*<span class="hero-badge">📅 当日予約OK</span>',
        r'\s*<span class="hero-badge">🌤️ Afternoon rates</span>', r'\s*<span class="hero-badge">📅 Same-day booking</span>',
        r'\s*<span class="hero-badge">🌤️ 오후 스루 가능</span>', r'\s*<span class="hero-badge">📅 당일 예약 OK</span>']
CHIP_EN = [('✈️ ~30 min from airport', '✈️ ~40 min from airport'), ('🌤️ Afternoon rates', '📍 Nakagawa City')]
CHIP_KO = [('✈️ 공항에서 약 30분', '✈️ 공항에서 약 40분'), ('🌤️ 오후 스루', '📍 나카가와시')]


def reorder(t, lang_start, lang_end):
    """ランキングの筑紫ヶ丘 (3位) を5位へ。番号バッジを振り直す。EN/KO のチップもここで直す"""
    seg = t[lang_start:lang_end]
    arts = list(re.finditer(r'(\s*<!-- #\d -->\s*)?<article class="rank-card.*?</article>', seg, re.S))
    if len(arts) != 5:
        return t, "rank:no_match"
    blocks = [a.group(0) for a in arts]
    ci = [i for i, b in enumerate(blocks) if "course-chikushigaoka.html" in b]
    if not ci:
        return t, "rank:no_chikushigaoka"
    if ci[0] == 4:
        return t, "rank:already"
    b = blocks.pop(ci[0])
    blocks.append(b)
    out = []
    for n, b in enumerate(blocks, 1):
        b = re.sub(r"<!-- #\d -->", f"<!-- #{n} -->", b)
        b = re.sub(r'(<div class="rank-num-badge">)\d(</div>)', rf"\g<1>{n}\2", b)
        if "course-chikushigaoka.html" in b:
            for a, c in CHIP_EN + CHIP_KO:
                b = b.replace(a, c)
        out.append(b)
    new_seg = seg[:arts[0].start()] + "".join(out) + seg[arts[-1].end():]
    return t[:lang_start] + new_seg + t[lang_end:], "rank:moved"


for root in ROOTS:
    p = f"{root}/{F}"
    t0 = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t0 else "\n"
    t = t0.replace("\r\n", "\n")
    st = []
    for a, b in SUBS:
        if a in t:
            t = t.replace(a, b); st.append("sub")
        elif b in t:
            st.append("sub:already")
        else:
            st.append("sub:NO_MATCH " + a[:40])
    for a, c in ALL_SUBS:
        k = t.count(a)
        if k:
            t = t.replace(a, c); st += ["all"] * k
    for d in DROP:
        t, k = re.subn(d, "", t); st += ["drop"] * k
    for key_s, key_e in [('<div id="c-ja"', '<div id="c-en"'), ('<div id="c-en"', '<div id="c-ko"'), ('<div id="c-ko"', '</body>')]:
        i, j = t.find(key_s), t.find(key_e)
        t, r = reorder(t, i, j); st.append(r)
    if MARKER not in t:
        anchor = "  <!-- /hub-rakuten-cta-v1 -->\n"
        i = t.find(anchor, t.find('<div id="c-ja"'))
        if 0 < i < t.find('<div id="c-en"'):
            t = t[:i + len(anchor)] + quickbook() + t[i + len(anchor):]; st.append("quickbook")
        else:
            st.append("quickbook:NO_MATCH")
    else:
        st.append("quickbook:already")
    new = t.replace("\n", nl)
    assert new.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
    from collections import Counter
    print(root[-6:], dict(Counter(st)), "(変更なし)" if new == t0 else "")
    if APPLY and new != t0:
        open(p, "wb").write(new.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
