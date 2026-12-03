#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
コースページに残っている「午後スルー」のひな形表記を、予約サイトの実データに合わせて直す (2026-12-03)。
  データ: thru_plans_2026-12.json (scripts/scan_thru_plans_2026_12.py・じゃらん 12/3〜16 + 楽天GORA 12/4〜17 のプラン名に「スルー」)
  12/3 時点で午後スルーがあったのは チサン遠賀・久山・北九州・レイクサイド・皐月竜王 の5コースだけ。
  ひな形の「午後スルー 設定日限定 コスパ最強」カード (16コース) と「プレースタイル」欄の午後スルー (40コース) は根拠なし。
対象 (3言語):
  1. プレースタイルの「午後スルー」カード: 午後スルーあり→実データの説明に / 午前・時間指定なしのスルーのみ→「スループレー」に / なし・公式のみ→カードを外す
  2. 価格カードの3枚目 (金額が「設定日限定」・featured=「BEST VALUE」バッジは外す): 同じく 午後スルー / スループレー / 「日付でプランを探す」(予約ボタンは残す)。「コスパ最強」「가성비 최고」と根拠のないウォン換算を外す
  3. 特徴リストの「午後スルーなどプレースタイルも選べる」(JA)・Flexible play styles (EN)・유연한 플레이 스타일 (KO): 午後スルーありは JA を実態どおりに・ほかは外す
  4. 文中の「午後スルーなど〜。」(午後スルーなしのコースのみ外す)
公式のみコースのページにある c_id は「近くのコース」枠のものなので、データなし扱い。
冪等 (2回目は変更なし)・改行コードはそのまま・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/fix_thru_template_2026_12.py [--apply] [--only slug]
"""
import json, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
D = json.load(open(ROOTS[0] + "/thru_plans_2026-12.json", encoding="utf-8"))
OFFICIAL = {"fukuokacc", "wakamatsu", "genkai", "koga", "moji", "classic", "kokura", "queenshill", "raizan", "keya"}


def kind(slug):
    d = D[slug]
    if slug in OFFICIAL:
        return "none", d
    if d["pm"]["wk"][0] or d["pm"]["we"][0]:
        return "pm", d
    if d["other"]["wk"][0] or d["other"]["we"][0]:
        return "other", d
    return "none", d


def parts(x):
    o = []
    for w, lab in (("wk", "平日"), ("we", "土日祝")):
        n, mn, _ = x[w]
        if n:
            o.append(f"{lab}{n}日" + (f"（総額¥{mn:,}〜）" if mn else ""))
    return "・".join(o)


def texts(k, d):
    if k == "pm":
        ja = f"午後スタート・休憩なしで18ホール。12/3に予約サイト（じゃらん・楽天GORA）の14日分を見たところ、{parts(d['pm'])}に設定がありました。設定日と空きは予約サイトで確認を。"
        return dict(label="AFTERNOON THROUGH", amount=None,
                    ja=("午後スルー", ja),
                    en=("Afternoon Through", "Afternoon start, 18 holes without a break. Offered on some dates only (booking sites checked Dec 3, 2026)."),
                    ko=("오후 스루", "오후 출발, 휴식 없이 18홀. 일부 날짜에만 있는 플랜입니다 (2026년 12월 3일 예약 사이트 확인)."))
    if k == "other":
        ja = f"休憩なしで18ホール続けて回るプラン。12/3に予約サイト（じゃらん・楽天GORA）の14日分を見たところ、{parts(d['other'])}に設定がありました。プラン名に「午後」とあるスルーは見つかりませんでした。"
        return dict(label="THROUGH PLAY", amount=None,
                    ja=("スループレー", ja),
                    en=("Through Play", "18 holes without a break, offered on some dates (booking sites checked Dec 3, 2026). No afternoon-start through plan was listed."),
                    ko=("스루 플레이", "휴식 없이 18홀. 일부 날짜에만 있는 플랜입니다 (2026년 12월 3일 확인). 오후 출발 스루는 없었습니다."))
    return dict(label="PLANS BY DATE", amount=("予約サイトで確認", "See booking site", "예약 사이트 확인"),
                ja=("日付でプランを探す", "12/3に予約サイト（じゃらん・楽天GORA）の14日分を見たところ、スループレー（休憩なし）のプランは見つかりませんでした。プランと料金は日付で変わるので、予約サイトのカレンダーで確認を。"),
                en=("Plans by date", "No through-play plan was listed in the 14 days checked (Dec 3, 2026). Plans and prices vary by date, so check the booking site's calendar."),
                ko=("날짜별 플랜", "2026년 12월 3일 확인 시 14일간 스루 플레이 플랜은 없었습니다. 플랜과 요금은 날짜마다 다르니 예약 사이트 캘린더에서 확인하세요."))


PLAY = re.compile(r'(\s*<div class="play-card">\s*<div class="play-card-icon">[^<]*</div>\s*<div class="play-card-title">)(午後スルー|Afternoon Through|오후 스루)(</div>\s*<div class="play-card-desc">)(.*?)(</div>\s*</div>)', re.S)
PRICE = re.compile(r'(<div class="price-card)(?: featured)?(">\s*<div class="price-card-head">\s*<div class="price-card-label">)([^<]*)(</div>\s*<div class="price-card-name">)([^<]*)(</div>\s*</div>\s*<div class="price-card-body">\s*<div class="price-amount"[^>]*>)(設定日限定|Limited dates|지정일 한정|予約サイトで確認|See booking site|예약 사이트 확인|Check booking site|예약 사이트에서 확인)(</div>\s*<div class="price-note">)(.*?)(</div>)', re.S)
PRICE_LABELS = {"AFTERNOON THROUGH", "THROUGH PLAY", "PLANS BY DATE", "WEEKDAY LOWEST"}  # 土日祝の「予約サイトで確認」カード等は対象外
PRICE_NAMES = {"午後スルー（平日）", "Afternoon Through (Weekday)", "오후 스루 (평일)"}  # 周防灘 PLAN 03 (11月・12月とも午後スルーなし)
LI = {"ja": re.compile(r'\s*<li><span class="check-icon">✓</span><div><strong>午後スルーなどプレースタイルも選べる</strong>[^<]*</div></li>'),
      "en": re.compile(r'\s*<li><span class="check-icon">✓</span><div><strong>Flexible play styles</strong>[^<]*</div></li>'),
      "ko": re.compile(r'\s*<li><span class="check-icon">✓</span><div><strong>유연한 플레이 스타일</strong>[^<]*</div></li>')}
LI_PM_JA = '<li><span class="check-icon">✓</span><div><strong>午後スルーのプランがある日も</strong>午後スタート・休憩なしで18ホール回れるプランが、予約サイトに出る日があります（2026年12月確認）。</div></li>'
BADGE = re.compile(r'\s*<span class="hero-badge">🌤️ (?:午後スルーあり|Afternoon through|오후 스루 있음)</span>')
SENT = re.compile(r"午後スルーなど[^。<\"]*。")


def fix(slug, t):
    k, d = kind(slug)
    tx = texts(k, d)
    st = {"play": 0, "price": 0, "li": 0, "sent": 0}
    ia, ie, ik = t.find('<div id="c-ja"'), t.find('<div id="c-en"'), t.find('<div id="c-ko"')
    assert 0 < ia < ie < ik, slug
    secs = {"head": (0, ia), "ja": (ia, ie), "en": (ie, ik), "ko": (ik, len(t))}
    out = []
    for lang, (a, b) in secs.items():
        s = t[a:b]
        if lang != "head":
            L = lang

            def play(m):
                st["play"] += 1
                if k == "none":
                    return ""
                title, desc = tx[L]
                return m.group(1) + title + m.group(3) + desc + m.group(5)
            s = PLAY.sub(play, s)

            def price(m):
                if m.group(3) not in PRICE_LABELS and m.group(5) not in PRICE_NAMES:
                    return m.group(0)
                st["price"] += 1
                name, note = tx[L]
                amt = tx["amount"][("ja", "en", "ko").index(L)] if tx["amount"] else {"ja": "設定日限定", "en": "Limited dates", "ko": "지정일 한정"}[L]
                return m.group(1) + m.group(2) + tx["label"] + m.group(4) + name + m.group(6) + amt + m.group(8) + note + m.group(10)  # featured (CSS で「BEST VALUE」) は外す: 最安の根拠がない
            s = PRICE.sub(price, s)
            if k == "pm":
                if L == "ja":
                    s, n = re.subn(r'<li><span class="check-icon">✓</span><div><strong>午後スルーなどプレースタイルも選べる</strong>[^<]*</div></li>', LI_PM_JA, s)
                    st["li"] += n
            else:
                s, n = LI[L].subn("", s)
                st["li"] += n
        if k != "pm":
            s, n = SENT.subn("", s)
            st["sent"] += n
            s, n = BADGE.subn("", s)  # ヒーローの「午後スルーあり」(センチュリー)
            st["sent"] += n
        out.append(s)
    return "".join(out), k, st


for root in ROOTS:
    tot = {}
    for slug in D:
        if ONLY and slug != ONLY:
            continue
        p = f"{root}/course-{slug}.html"
        t0 = open(p, "rb").read().decode("utf-8")
        new, k, st = fix(slug, t0)
        assert new.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
        assert "\r\r" not in new
        left = len(re.findall(r"午後スルーなどプレースタイル|コスパ最強プラン|가성비 최고|best price\.|Best value plan", new))
        print(root[-6:], f"{slug:15} {k:5}", st, "残" + str(left) if left else "", "(変更なし)" if new == t0 else "")
        tot[k] = tot.get(k, 0) + 1
        if APPLY and new != t0:
            open(p, "wb").write(new.encode("utf-8"))
    print(root[-6:], tot)
print("APPLIED" if APPLY else "DRY-RUN")
