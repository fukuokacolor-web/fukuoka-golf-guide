#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
エリア・ハブ・外国人向けページの本文・統計・FAQ・meta に残る 11/20 の料金と統計を、12/2 のじゃらん 18H 最安 (税込総額) にそろえる (2026-12-03)。
カードの料金は fix_card_prices_2026_12.py (12/2) で更新済み。ここでは文章側を同じ値・同じ日付に。
  あわせて、12月の料金更新で英語版コースページの注記だけ「as of 20 Nov 2026」のまま残っていたのを「2 Dec 2026」に (金額は12/2の値・JA と一致を確認してから)。

再計算した値 (12/2 取得・12/3〜16・じゃらんで予約できる33コース・scripts/.cache/jalan_floor.json):
  全体の平日最安 皐月竜王 ¥5,400 / 平日 ¥9,000 以下 17/33
  平日・土日祝の両方ある28コースで土日祝との差 中央値 ¥6,910 (¥4,000〜¥13,000)・平日は 23〜59% 安い (中央値 43%)
    (11/20 は32コース。12/3〜16 に土日祝の18Hが無かった 八女上陽・小郡・かほ・瀬板の森・WAKAMIYA を除く)
  エリアの中央値 (ページに載るじゃらん掲載コース): 筑豊 ¥7,990 (5エリアで最低のまま)・筑後 ¥8,500・北九州 ¥8,900・福岡市 ¥9,988・糸島 ¥13,545
  筑後 久留米=浮羽 7,500・セントラル 7,990・八女上陽 8,400 / 筑豊 竜王 5,400・フェザント 6,489・かほ 6,990 / 福岡市 大博多 9,800・久山 9,980・セブンミリオン 9,995・筑紫ヶ丘 15,000
  糸島 二丈 8,490 / 北九州 遠賀 6,990・北九州 7,490・ムーンレイク 8,500 / ハブ(コスパ) 平日 ¥6,489〜¥8,500・差 ¥4,500〜¥9,001 / ハブ(初心者) フェザント 6,489・かほ 6,990・うきは 7,500
冪等。改行コードはそのまま。Usage: python scripts/fix_area_hub_text_2026_12.py [--apply]
"""
import glob, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv

PLAN = {
    "area-chikugo.html": [
        ("¥9,180〜・11/20時点", "¥7,500〜・11/20時点"), ("from ¥9,180 on Jalan", "from ¥7,500 on Jalan"), ("¥9,180부터·11/20", "¥7,500부터·11/20"),
        ("浮羽カントリークラブ（平日¥7,500〜）・セントラル福岡ゴルフ倶楽部（¥7,990〜）・皐月ゴルフ倶楽部 天拝コースと八女上陽ゴルフ倶楽部（ともに¥8,400〜）が筑後エリアの安い順です。浮羽は丘陵、セントラルは林間のコースです。",
         "久留米カントリークラブと浮羽カントリークラブ（ともに平日¥7,500〜）・セントラル福岡ゴルフ倶楽部（¥7,990〜）・八女上陽ゴルフ倶楽部（¥8,400〜）が筑後エリアの安い順です。久留米とセントラルは林間、浮羽は丘陵のコースです。"),
        ("the cheapest weekday options in Chikugo are Ukiha CC (¥7,500), Central Fukuoka (¥7,990), then Satsuki Tenpai Course and Yame Joyo GC (both ¥8,400). Ukiha is hilly; Central is tree-lined.",
         "the cheapest weekday options in Chikugo are Kurume CC and Ukiha CC (both ¥7,500), Central Fukuoka (¥7,990), then Yame Joyo GC (¥8,400). Kurume and Central are tree-lined; Ukiha is hilly."),
        ("우키하 컨트리 클럽(평일 ¥7,500〜)·센트럴 후쿠오카 골프 클럽(¥7,990〜)·사쓰키 골프 클럽 덴파이 코스와 야메 죠요 골프 클럽(모두 ¥8,400〜) 순으로 저렴합니다. 우키하는 구릉, 센트럴은 숲속 코스입니다.",
         "구루메 컨트리 클럽과 우키하 컨트리 클럽(모두 평일 ¥7,500〜)·센트럴 후쿠오카 골프 클럽(¥7,990〜)·야메 죠요 골프 클럽(¥8,400〜) 순으로 저렴합니다. 구루메와 센트럴은 숲속, 우키하는 구릉 코스입니다."),
    ],
    "area-chikuho.html": [
        ("¥5,300", "¥5,400"), ("5,300円", "5,400円"), ("の穴場10コース【11月】", "の穴場10コース【12月】"),
        ("福岡フェザント（¥6,490〜）", "福岡フェザント（¥6,489〜）"), ("Fukuoka Pheasant (¥6,490)", "Fukuoka Pheasant (¥6,489)"), ("후쿠오카 페즌트(¥6,490〜)", "후쿠오카 페즌트(¥6,489〜)"),
        ('compare-price-weekday">¥10,500〜', 'compare-price-weekday">¥9,000〜'),
        ('compare-price-weekend">¥12,000〜', 'compare-price-weekend">¥13,000〜'), ('compare-price-weekend">¥13,990〜', 'compare-price-weekend">¥16,991〜'),
    ],
    "area-fukuokacity.html": [("¥9,400", "¥9,800"), ("¥9,480", "¥9,980"), ("¥10,985", "¥9,995")],
    "area-itoshima.html": [("¥7,490", "¥8,490")],
    "area-kitakyushu.html": [
        ("チサンカントリークラブ遠賀（平日¥6,990〜）・ムーンレイクゴルフクラブ 鞍手コース（¥7,490〜）・北九州カントリー倶楽部（¥7,490〜）",
         "チサンカントリークラブ遠賀（平日¥6,990〜）・北九州カントリー倶楽部（¥7,490〜）・ムーンレイクゴルフクラブ 鞍手コース（¥8,500〜）"),
        ("Chisan CC Onga (¥6,990), Moon Lake Kurate (¥7,490) and Kitakyushu CC (¥7,490)", "Chisan CC Onga (¥6,990), Kitakyushu CC (¥7,490) and Moon Lake Kurate (¥8,500)"),
        ("치산 CC 온가(평일 ¥6,990〜)·문 레이크 GC 쿠라테(¥7,490〜)·기타큐슈 CC(¥7,490〜)", "치산 CC 온가(평일 ¥6,990〜)·기타큐슈 CC(¥7,490〜)·문 레이크 GC 쿠라테(¥8,500〜)"),
    ],
    "hub-beginner.html": [("¥6,490", "¥6,489")],
    "hub-budget.html": [
        ("¥6,490", "¥6,489"),
        ("福岡32コース", "福岡28コース"), ("32 Fukuoka courses", "28 Fukuoka courses"), ("후쿠오카 32개 코스", "후쿠오카 28개 코스"),
        ("¥6,000", "¥6,900"),
        ("¥2,100〜¥11,500", "¥4,000〜¥13,000"), ("¥2,100 to ¥11,500", "¥4,000 to ¥13,000"),
        ("年12回で約¥7万", "年12回で約¥8万"), ("about ¥70,000 over 12 rounds", "about ¥80,000 over 12 rounds"), ("12회에 약 ¥7만", "12회에 약 ¥8만"),
        ("¥3,500〜¥8,500", "¥4,500〜¥9,001"), ("¥3,500–¥8,500", "¥4,500–¥9,001"),
    ],
    "book-fukuoka-golf-foreigner.html": [("¥5,300", "¥5,400")],
    "onsen-wakita-wakamiya.html": [
        ("<strong>平日¥12,000〜・土日祝¥16,500〜</strong>（2026年11月20日時点・税込総額）",
         "<strong>平日¥12,000〜</strong>（2026年12月2日時点・税込総額。12/3〜16 の土日祝は18ホールのプランが出ていませんでした）"),
    ],
}
DATES = [("2026年11月20日時点", "2026年12月2日時点"), ("11/20時点", "12/2時点"), ("（11/20）", "（12/2）"), ("11/20 기준", "12/2 기준"),
         ("(11/20)", "(12/2)"), ("·11/20 ", "·12/2 "), ("Nov 20, 2026", "Dec 2, 2026"), ("(Nov 20)", "(Dec 2)"), ("2026년 11월 20일", "2026년 12월 2일")]
LEFT = re.compile(r"11/20(?!\d)|11月20日|Nov 20\b|11월 20일")
EN_NOTE = ("Lowest 18-hole total on Jalan Golf (as of 20 Nov 2026, incl. tax)", "Lowest 18-hole total on Jalan Golf (as of 2 Dec 2026, incl. tax)")


def amounts(sec):
    return re.findall(r'<div class="price-amount"><span class="yen">¥</span>([\d,]+)', sec)[:2]


for root in ROOTS:
    for f, rules in PLAN.items():
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8", newline="").read()
        new, miss = s, []
        for a, b in rules:
            if a in new:
                new = new.replace(a, b)
            elif b not in new:
                miss.append(a[:30])
        for a, b in DATES:
            new = new.replace(a, b)
        left = [re.sub(r"\s+", " ", new[max(0, m.start() - 30):m.end() + 10]) for m in LEFT.finditer(new)]
        assert new.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7")
        print(f"{root[-6:]} {f}: {'変更あり' if new != s else '変更なし'} 未一致 {miss} 残り {left}")
        if APPLY and new != s:
            open(p, "w", encoding="utf-8", newline="").write(new)
    n = 0
    for p in sorted(glob.glob(os.path.join(root, "course-*.html"))):
        s = open(p, encoding="utf-8", newline="").read()
        if EN_NOTE[0] not in s:
            continue
        i, e, k = s.find('<div id="c-ja"'), s.find('<div id="c-en"'), s.find('<div id="c-ko"')
        ja, en = s[i:e], s[e:k]
        ok = "2026年12月2日時点" in ja and amounts(ja) == amounts(en)
        print(f"{root[-6:]} {os.path.basename(p)}: EN注記 {'→2 Dec' if ok else '※金額か日付がJAと不一致・据え置き'} JA{amounts(ja)} EN{amounts(en)}")
        if ok:
            new = s.replace(EN_NOTE[0], EN_NOTE[1])
            n += 1
            if APPLY:
                open(p, "w", encoding="utf-8", newline="").write(new)
    print(root[-6:], "EN注記", n)
print("APPLIED" if APPLY else "DRY-RUN")
