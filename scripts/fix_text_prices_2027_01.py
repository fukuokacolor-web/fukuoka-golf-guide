#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
エリア・ハブ・トップ・空港アクセス・楽天のみ5コース・外国人向け・脇田温泉ページの本文の料金と統計を、2027-01-01 の値にそろえる (fix_area_hub_text_2026_12.py の1月版)。
カード (fix_card_prices_monthly.py)・コースページ (fix_course_prices_monthly.py) を先に更新しておく。正月 (1/1〜1/3・年始プラン) の料金は除いた値 (clean_newyear_floor.py)。
再計算 (じゃらん33コース・クイーンズヒルは含めない): 平日 中央値 ¥8,400・土日祝 ¥13,000・差の中央値 ¥4,600 (¥1,500〜¥8,050)・土日祝は平日の約1.50倍 (1.2〜1.8)
  エリアの平日中央値: 筑豊 ¥7,790 (最低のまま)・北九州 ¥7,800・筑後 ¥8,390 / ハブ(コスパ) 差 ¥1,940〜¥5,180
冪等。改行コードはそのまま。Usage: python scripts/fix_text_prices_2027_01.py [--apply]
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv

GORA_DATE = [
    ("2026年11月22日に確認した18ホールの料金です（税込総額・11月23日〜12月31日に空きのあったプラン）", "2027年1月1日に確認した18ホールの料金です（税込総額・1月4日〜2月28日に予約を受け付けていたプラン）"),
    ("2026年11月22日に確認した税込総額", "2027年1月1日に確認した税込総額"),
    ("checked 22 Nov 2026 (plans with open slots between 23 Nov and 31 Dec)", "checked 1 Jan 2027 (plans open for booking between 4 Jan and 28 Feb)"),
    ("checked 22 Nov 2026", "checked 1 Jan 2027"),
    ("2026년 11월 22일 라쿠텐 GORA 예약 캘린더에서 확인한 18홀 요금입니다 (세금 포함 총액·11월 23일〜12월 31일에 빈자리가 있던 플랜)", "2027년 1월 1일 라쿠텐 GORA 예약 캘린더에서 확인한 18홀 요금입니다 (세금 포함 총액·1월 4일〜2월 28일에 예약을 받던 플랜)"),
    ("2026년 11월 22일 라쿠텐", "2027년 1월 1일 라쿠텐"),
]


def card(name, amt, note):
    """料金カード: (カード名, 金額の中身, 注記) を差し替える"""
    return ("CARD", name, amt, note)


Y = lambda a, r="": f'<span class="yen">¥</span>{a}' + (f'<span class="range">{r}</span>' if r else "")
PLAN = {
    "area-chikugo.html": [
        ('stat-num">¥7,500<', 'stat-num">¥7,000<'),
        ("平日18H最安¥7,990〜", "平日18H最安¥7,790〜"), ("Weekday 18 holes from ¥7,990", "Weekday 18 holes from ¥7,790"), ("평일 18홀 최저 ¥7,990〜", "평일 18홀 최저 ¥7,790〜"),
        ("平日18H最安は¥7,500〜", "平日18H最安は¥9,180〜"), ("weekday 18 holes from ¥7,500 on Jalan", "weekday 18 holes from ¥9,180 on Jalan"), ("평일 18홀 최저 ¥7,500부터", "평일 18홀 최저 ¥9,180부터"),
        ("久留米カントリークラブと浮羽カントリークラブ（ともに平日¥7,500〜）・セントラル福岡ゴルフ倶楽部（¥7,990〜）・八女上陽ゴルフ倶楽部（¥8,400〜）が筑後エリアの安い順です。久留米とセントラルは林間、浮羽は丘陵のコースです。",
         "浮羽カントリークラブ（平日¥7,000〜）・セントラル福岡ゴルフ倶楽部（¥7,790〜）・有明カントリークラブと八女上陽ゴルフ倶楽部（ともに¥8,000〜）が筑後エリアの安い順です。浮羽は丘陵、セントラルは林間のコースです。"),
        ("Kurume CC and Ukiha CC (both ¥7,500), Central Fukuoka (¥7,990), then Yame Joyo GC (¥8,400). Kurume and Central are tree-lined; Ukiha is hilly.",
         "Ukiha CC (¥7,000), Central Fukuoka (¥7,790), then Ariake CC and Yame Joyo GC (both ¥8,000). Ukiha is hilly; Central is tree-lined."),
        ("구루메 컨트리 클럽과 우키하 컨트리 클럽(모두 평일 ¥7,500〜)·센트럴 후쿠오카 골프 클럽(¥7,990〜)·야메 죠요 골프 클럽(¥8,400〜) 순으로 저렴합니다. 구루메와 센트럴은 숲속, 우키하는 구릉 코스입니다.",
         "우키하 컨트리 클럽(평일 ¥7,000〜)·센트럴 후쿠오카 골프 클럽(¥7,790〜)·아리아케 컨트리 클럽과 야메 죠요 골프 클럽(모두 ¥8,000〜) 순으로 저렴합니다. 우키하는 구릉, 센트럴은 숲속 코스입니다."),
    ],
    "area-chikuho.html": [
        ("福岡フェザント（¥6,489〜）、かほ（¥6,990〜）が続きます", "福岡フェザント（¥5,989〜）、鷹羽ロイヤル（¥6,220〜）が続きます"),
        ("Fukuoka Pheasant (¥6,489) and Kaho (¥6,990)", "Fukuoka Pheasant (¥5,989) and Takaha Royal (¥6,220)"),
        ("후쿠오카 페즌트(¥6,489〜), 카호(¥6,990〜)이", "후쿠오카 페즌트(¥5,989〜), 다카하 로열(¥6,220〜)이"),
        ("中央値¥7,990", "中央値¥7,790"), ("rate of ¥7,990", "rate of ¥7,790"), ("중앙값은 ¥7,990", "중앙값은 ¥7,790"),
        ("穴場10コース【12月】", "穴場10コース【1月】"),
        ('compare-price-weekday">¥7,990〜', 'compare-price-weekday">¥7,790〜'), ('compare-price-weekend">¥16,991〜', 'compare-price-weekend">¥9,990〜'),
        ('compare-price-weekday">¥9,000〜', 'compare-price-weekday">¥9,500〜'), ('compare-price-weekend">¥22,000〜', 'compare-price-weekend">¥12,500〜'),
        ('compare-price-weekend">¥13,000〜', 'compare-price-weekend">¥10,440〜'),
    ],
    "area-fukuokacity.html": [("¥9,800", "¥8,400"), ("¥9,980", "¥8,980"), ("¥9,995", "¥10,105"), ("¥15,000", "¥13,400"), ("¥14,980", "¥13,980"), ("¥16,000", "¥12,000"), ("¥17,145", "¥15,275")],
    "area-itoshima.html": [("¥8,490", "¥6,990")],
    "area-kitakyushu.html": [
        ("北九州カントリー倶楽部（¥7,490〜）・ムーンレイクゴルフクラブ 鞍手コース（¥8,500〜）が安い順トップ3です", "北九州カントリー倶楽部・ムーンレイクゴルフクラブ 鞍手コース・瀬板の森北九州ゴルフコース（3コースとも¥7,490〜）が安い順です"),
        ("the three cheapest weekday options are Chisan CC Onga (¥6,990), Kitakyushu CC (¥7,490) and Moon Lake Kurate (¥8,500)", "the cheapest weekday options are Chisan CC Onga (¥6,990), then Kitakyushu CC, Moon Lake Kurate and Seita no Mori (all ¥7,490)"),
        ("기타큐슈 CC(¥7,490〜)·문 레이크 GC 쿠라테(¥8,500〜)가 저렴한 순 톱3입니다", "기타큐슈 CC·문 레이크 GC 쿠라테·세이타노모리(모두 ¥7,490〜)가 저렴한 순입니다"),
    ],
    "hub-beginner.html": [("フェザント¥6,489・かほ¥6,990・うきは¥7,500", "フェザント¥5,989・かほ¥6,990・うきは¥7,000"), ("¥6,489", "¥5,989"), ("¥7,500", "¥7,000"), ("¥9,995", "¥10,105"), ("¥17,145", "¥15,275"), ("¥12,990", "¥8,990"), ("¥13,000", "¥10,000"),
                          ("¥16,000", "¥12,000"), ("¥22,000", "¥17,000")],
    "hub-budget.html": [
        ("¥6,489", "¥5,989"), ("福岡28コース", "福岡33コース"), ("28 Fukuoka courses", "33 Fukuoka courses"), ("후쿠오카 28개 코스", "후쿠오카 33개 코스"),
        ("¥6,900", "¥4,600"), ("¥4,000〜¥13,000", "¥1,500〜¥8,050"), ("¥4,000 to ¥13,000", "¥1,500 to ¥8,050"),
        ("年12回で約¥8万", "年12回で約¥5万5千"), ("about ¥80,000 over 12 rounds", "about ¥55,000 over 12 rounds"), ("12회에 약 ¥8만", "12회에 약 ¥5만5천"),
        ("¥4,500〜¥9,001", "¥1,940〜¥5,180"), ("¥4,500–¥9,001", "¥1,940–¥5,180"),
        ("平日¥8,000以下で回れる9コース比較", "平日¥8,000以下で回れる14コース比較"), ("平日¥8,000以下 9コース比較表を見る", "平日¥8,000以下 14コース比較表を見る"),
    ],
    "book-fukuoka-golf-foreigner.html": [],
    "book-fukuoka-solo.html": [("平日¥8,000以下で回れる9コース比較", "平日¥8,000以下で回れる14コース比較")],
    "book-fukuoka-tomorrow.html": [("平日¥8,000以下で回れる9コース比較", "平日¥8,000以下で回れる14コース比較")],
    "guide-index.html": [("格安まとめ（平日¥8,000以下 9コース）", "格安まとめ（平日¥8,000以下 14コース）"), ("平日¥8,000以下だった9コースを安い順に比較", "平日¥8,000以下だった14コースを安い順に比較")],
    "sitemap-guide.html": [("平日¥8,000以下で回れる9コース比較", "平日¥8,000以下で回れる14コース比較"), ("9 Courses ¥8,000 or less on Weekdays", "14 Courses ¥8,000 or less on Weekdays"), ("평일 ¥8,000 이하 9코스 비교", "평일 ¥8,000 이하 14코스 비교")],
    "book-fukuoka-beginner.html": [("格安コース 9 選", "格安コース 14 選")],
    "book-fukuoka-traveler.html": [("格安コース 9 選", "格安コース 14 選")],
    "onsen-wakita-wakamiya.html": [("<strong>平日¥12,000〜</strong>（2026年12月2日時点・税込総額。12/3〜16 の土日祝は18ホールのプランが出ていませんでした）", "<strong>平日¥9,900〜・土日祝¥14,500〜</strong>（2027年1月1日時点・税込総額）")],
    "airport-access-top5.html": [
        ("2026年12月2日に調べた直近2週間の", "2027年1月1日に調べた直近2週間（正月の特別料金を除く）の"),
        ("¥9,980", "¥8,980"), ("¥14,980", "¥13,980"), ("¥13,000", "¥11,500"), ("¥19,350", "¥19,550"), ("¥15,000", "¥13,400"),
    ],
    "index.html": [
        ('"text": "じゃらんの総額で比べると、平日の最安は皐月GC 竜王コース（¥5,400〜）、福岡フェザントCC（¥6,489〜）、かほGC・チサン遠賀CC（各¥6,990〜）の順でした（直近14日の18ホール・2026年12月2日確認）',
         '"text": "じゃらんの総額で比べると、平日の最安は皐月GC 竜王コース（¥5,400〜）、福岡フェザントCC（¥5,989〜）、鷹羽ロイヤルCC（¥6,220〜）の順でした（直近14日の18ホール・2027年1月1日確認）'),
        ("RE", r'(福岡フェザントCC</a>（)¥6,489〜(）、)<a href="course-kaho\.html">かほGC</a>・<a href="course-chisan-onga\.html">チサン遠賀CC</a>（各¥6,990〜）', r'\1¥5,989〜\2<a href="course-takaha.html">鷹羽ロイヤルCC</a>（¥6,220〜）'),
        ("¥6,489", "¥5,989"), ("約1.75倍（28コースの中央値", "約1.5倍（33コースの中央値"), ("コースにより1.3〜2.4倍", "コースにより1.2〜1.8倍"), ("総額・12/2確認", "総額・1/1確認"),
        ("3位と4位は同額。", "4位・5位と二丈CCは同額。"),
        ("平日¥8,000以下で回れる9コース比較", "平日¥8,000以下で回れる14コース比較"), ("平日¥8,000以下で回れる11コース", "平日¥8,000以下で回れる14コース"),
    ],
    "course-sunlake.html": GORA_DATE + [
        card("ビジター平日 セルフ", Y("7,500", "〜8,500"), "通常の平日セルフは¥8,500（食事別）。¥7,500は食事付の直前割で、1/5・1/6に出ていました。"),
        card("ビジター土日祝 セルフ", Y("10,000", "〜16,000"), "食事別のセルフ。通常は¥16,000で、1/9〜1/11は¥10,000・¥12,500のプランもありました。"),
        card("Visitor Weekday (Self)", Y("7,500", "–8,500"), "Regular weekday self-play ¥8,500 (meal not included); a last-minute ¥7,500 plan with lunch was offered on 5–6 Jan."),
        card("Visitor Weekend (Self)", Y("10,000", "–16,000"), "Self-play, meal not included. Regular ¥16,000; ¥10,000 and ¥12,500 plans were offered on 9–11 Jan."),
        card("비지터 평일 셀프", Y("7,500", "〜8,500"), "평일 셀프는 ¥8,500(식사 별도). ¥7,500은 식사 포함 직전 할인으로 1/5·1/6에 있었습니다."),
        card("비지터 토·일·공휴일 셀프", Y("10,000", "〜16,000"), "식사 별도 셀프. 기본 ¥16,000, 1/9〜1/11은 ¥10,000·¥12,500 플랜도 있었습니다."),
    ],
    "course-saitozaki.html": GORA_DATE + [
        card("平日", Y("12,860", "〜"), "カート・昼食付セルフ（季節限定プラン）。"),
        card("土日祝", Y("16,200", "〜16,860"), "¥16,200は午後スルー（1/10・1/11・日没了承）、¥16,860は土曜（1/9）のカート・食事付。土日祝はプランの出る日が限られます。"),
        card("Monday–Friday", Y("12,860", "–"), "Self-play with cart and lunch (seasonal plan)."),
        card("Sat · Sun · Holidays", Y("16,200", "–16,860"), "¥16,200 for afternoon play-through (10–11 Jan, may end at sunset); ¥16,860 on Saturday 9 Jan with cart and meal. Weekend dates are limited."),
        card("평일", Y("12,860", "〜"), "카트·점심 포함 셀프(계절 한정 플랜)."),
        card("토·일·공휴일", Y("16,200", "〜16,860"), "¥16,200은 오후 스루(1/10·1/11·일몰 양해), ¥16,860은 토요일(1/9) 카트·식사 포함. 주말 플랜은 날짜가 한정됩니다."),
    ],
    "course-akane.html": GORA_DATE + [
        card("平日", Y("12,000", "〜"), "セルフ。1〜2月の料金。"), card("土日祝", Y("17,000", "〜"), "セルフ。1〜2月の料金。"),
        card("Monday–Friday", Y("12,000", "–"), "Self-play, January–February rate."), card("Sat · Sun · Holidays", Y("17,000", "–"), "Self-play, January–February rate."),
        card("평일", Y("12,000", "〜"), "셀프. 1〜2월 요금."), card("토·일·공휴일", Y("17,000", "〜"), "셀프. 1〜2월 요금."),
    ],
    "course-yasukogen.html": GORA_DATE + [
        card("平日（ビジター）", Y("9,980", "〜11,370"), "平日セルフデーは¥9,980、通常の平日セルフは¥11,370（1〜2月）。"),
        card("土日祝（ビジター）", Y("15,900", "〜"), "土日祝セルフ・休憩あり（1〜2月）。"),
        card("冬季（1-2月）", Y("9,980", "〜15,900"), "1〜2月は平日¥9,980〜、土日祝¥15,900。3月は平日¥10,950〜、土日祝¥18,760〜が出ていました。"),
        card("Weekdays (Visitor)", Y("9,980", "–11,370"), "¥9,980 on weekday 'self-play days', ¥11,370 for regular weekday self-play (Jan–Feb)."),
        card("Weekends / Holidays (Visitor)", Y("15,900", "–"), "Weekend self-play with lunch break (Jan–Feb)."),
        card("Winter (Jan-Feb)", Y("9,980", "–15,900"), "Jan–Feb: weekdays from ¥9,980, weekends ¥15,900. March plans: weekdays from ¥10,950, weekends from ¥18,760."),
        card("평일 (비지터)", Y("9,980", "〜11,370"), "평일 셀프 데이 ¥9,980, 평일 셀프 ¥11,370 (1〜2월)."),
        card("토·일·공휴일 (비지터)", Y("15,900", "〜"), "토·일·공휴일 셀프·휴식 있음 (1〜2월)."),
        card("동계 (1-2월)", Y("9,980", "〜15,900"), "1〜2월은 평일 ¥9,980〜, 주말 ¥15,900. 3월은 평일 ¥10,950〜, 주말 ¥18,760〜."),
    ],
    "course-kyushugc.html": GORA_DATE,
}
MARKER = "<!-- text-prices-2027-01 -->"
DATES = [("2026年12月2日", "2027年1月1日"), ("12/2時点", "1/1時点"), ("（12/2）", "（1/1）"), ("12/2 기준", "1/1 기준"), ("(12/2)", "(1/1)"), ("·12/2 ", "·1/1 "),
         ("Dec 2, 2026", "Jan 1, 2027"), ("(Dec 2)", "(Jan 1)"), ("2026년 12월 2일", "2027년 1월 1일")]
LEFT = re.compile(r"12/2(?!\d)|12月2日|Dec 2\b|12월 2일|11月22日|22 Nov|11월 22일")


def ranking(s):
    """トップの「コスパランキング Top 5」を新しい順に"""
    a = s.index("コスパランキング Top 5"); b = s.index("</ol>", a)
    top = [("satsuki-ryuoh", "皐月GC 竜王コース", 5400, "飯塚市"), ("pheasant", "福岡フェザントCC", 5989, "田川郡"), ("takaha", "鷹羽ロイヤルCC", 6220, "田川郡"),
           ("kaho", "かほGC", 6990, "飯塚市"), ("chisan-onga", "チサン遠賀CC", 6990, "遠賀郡")]
    items = "".join(f'''
            <li class="ranking-item">
              <span class="rank-num">{i}</span>
              <div class="rank-content">
                <div class="rank-name"><a href="course-{k}.html">{n}</a><span class="rank-badge">¥{v:,}〜</span></div>
                <div class="rank-meta">{c}・平日18ホール最安（じゃらん総額）</div>
              </div>
            </li>''' for i, (k, n, v, c) in enumerate(top, 1))
    o = s.index('<ol class="ranking-list">', a) + len('<ol class="ranking-list">')
    return s[:o] + items + "\n          " + s[b:]


for root in ROOTS:
    for f, rules in PLAN.items():
        p = os.path.join(root, f)
        raw = open(p, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        new, miss = raw.replace("\r\n", "\n"), []
        src = new
        done = MARKER in src
        if not done:
            for r in rules:
                if r[0] == "RE":
                    new, k = re.subn(r[1], r[2], new)
                    if not k: miss.append(r[1][:40])
                elif r[0] == "CARD":
                    pat = re.compile(r'(<div class="price-card-name">' + re.escape(r[1]) + r'</div>(?:(?!price-card-name).)*?<div class="price-amount")[^>]*>.*?</div>(\s*<div class="price-note">).*?(</div>)', re.S)
                    new, k = pat.subn(lambda m: m.group(1) + ">" + r[2] + "</div>" + m.group(2) + r[3] + m.group(3), new, count=1)
                    if not k: miss.append("CARD " + r[1])
                elif r[0] in new:
                    new = new.replace(r[0], r[1])
                else:
                    miss.append(r[0][:34])
            for a, b in DATES:
                new = new.replace(a, b)
            if f == "index.html":
                new = ranking(new)
            new = new.replace("</body>", MARKER + "\n</body>")
        left = [re.sub(r"\s+", " ", new[max(0, m.start() - 30):m.end() + 12]) for m in LEFT.finditer(new)]
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new, re.S):
            json.loads(x)
        out = new.replace("\n", nl)
        assert out.count("G-PENH0Z4VT7") == raw.count("G-PENH0Z4VT7") and "\r\r" not in out
        if root == ROOTS[0]:
            print(f, "済" if done else ("変更" if out != raw else "変更なし"), "未一致" if miss else "", miss, "残り" if left else "", left)
        if APPLY and out != raw:
            open(p, "w", encoding="utf-8", newline="").write(out)
print("APPLIED" if APPLY else "DRY-RUN")
