#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
12月の月次料金点検: コースページの料金を、じゃらんの直近14日 (12/3〜12/16) の 18H 最安・税込総額 (2026-12-02 取得) に更新する。
  データ: scripts/.cache/jalan_floor.json の checked == 2026-12-02 のものだけ使う (scripts/jalan_floor.py の出力)
  対象: 料金欄が「2026年11月時点のじゃらんゴルフの18ホール最安（税込総額）」のコースページ (11/20 に総額へ統一したページ)
  更新する所 (JA/EN/KO):
    - 平日・土日祝カードの金額 / 予約カード「最安 ¥X」/ 固定予約ボタン「📅 じゃらん ¥X〜」
    - 予約欄の注記 (fee-note) とカードの注記 (price-note) の日付・土日祝額
    - 料金欄の説明「2026年11月時点」→「2026年12月時点」
    - meta / JSON-LD / 本文の「平日¥X〜」「土日祝¥Y〜」(旧額が平日/土日祝の直後にある所だけ) と「2026年11月時点」
  土日祝の販売が14日間に無いコース: 土日祝カードは「予約サイトで確認」、注記から土日祝の額を外す
  予約できないコース・楽天のみのコースは対象外 (データが無いので自然に飛ぶ)。
冪等 (同じ値・同じ日付なら変更なし)。改行コードはそのまま。GA4 タグ数は不変を assert。
Usage: python scripts/fix_course_prices_2026_12.py [--apply] [--only course-x.html]
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = "C:/Users/Owner/fukuoka-golf-guide"
ROOTS = [REPO, "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
CHECKED = "2026-12-02"

FLOOR = json.load(open(f"{REPO}/scripts/.cache/jalan_floor.json", encoding="utf-8"))
MAP = {c["file"] + ".html": c["jalan_id"] for c in json.load(open(f"{REPO}/jalan_golf_mapping.json", encoding="utf-8"))["courses"] if c.get("jalan_id")}
SKIP = {"course-aburayama.html", "course-akane.html", "course-kyushugc.html", "course-saitozaki.html",
        "course-yasukogen.html", "course-sunlake.html"}  # 楽天のみ (CLAUDE.md §9.4)

DATE_SUBS = [
    ("2026年11月20日時点", "2026年12月2日時点"),
    ("2026年11月時点のじゃらん", "2026年12月時点のじゃらん"),
    ("（2026年11月時点・じゃらん", "（2026年12月時点・じゃらん"),
    ("2026年11月確認・税込総額", "2026年12月確認・税込総額"),
    ("〜（2026年11月時点）", "〜（2026年12月時点）"),
    ("〜（2026年11月時点・税込総額）", "〜（2026年12月時点・税込総額）"),
    ("as of November 2026", "as of December 2026"),
    ("as of 2026-11-20", "as of 2026-12-02"),
    ("2026년 11월 시점 자란골프", "2026년 12월 시점 자란골프"),
    ("2026년 11월 20일 기준", "2026년 12월 2일 기준"),
]
WE_NAMES = ["土日祝", "Sat · Sun · Holidays", "토·일·공휴일"]
WK_NAMES = ["平日", "Monday–Friday", "평일"]
NO_WE = {"土日祝": ("予約サイトで確認", "設定日・料金は予約サイトでご確認ください。"),
         "Sat · Sun · Holidays": ("Check booking site", "Check the booking site for dates and rates."),
         "토·일·공휴일": ("예약 사이트에서 확인", "설정일·요금은 예약 사이트에서 확인해 주세요.")}


def total(rec, key):
    v = rec.get(key)
    return (v or {}).get("total") if v else None


def card_amount(s, name):
    m = re.search(r'<div class="price-card-name">' + re.escape(name) + r'</div>.*?<div class="price-amount"[^>]*>(.*?)</div>', s, re.S)
    if not m:
        return None
    n = re.search(r"([\d,]+)", re.sub("<[^>]+>", "", m.group(1)))
    return int(n.group(1).replace(",", "")) if n and "¥" in m.group(1) else None


def set_card(s, name, amount):
    pat = re.compile(r'(<div class="price-card-name">' + re.escape(name) + r'</div>.*?<div class="price-amount")([^>]*)(>)(.*?)(</div>)', re.S)
    m = pat.search(s)
    if not m:
        return s, 0
    if amount is None:
        amt, note = NO_WE[name]
        body = s[m.end():]
        s2 = s[:m.start()] + m.group(1) + ' style="font-size:19px;"' + m.group(3) + amt + m.group(5)
        # 直後の price-note も差し替え
        body = re.sub(r'(<div class="price-note">).*?(</div>)', lambda x: x.group(1) + note + x.group(2), body, count=1)
        return s2 + body, 1
    new_amt = f'<span class="yen">¥</span>{amount:,}<span class="range">〜</span>'
    return s[:m.start()] + m.group(1) + m.group(2) + m.group(3) + new_amt + m.group(5) + s[m.end():], 1


def near_sub(s, old, new, labels):
    """「平日¥old〜」等、ラベルの直後 (12文字以内) にある旧額だけ置換"""
    if old is None or new is None or old == new:
        return s, 0
    lab = "|".join(re.escape(x) for x in labels)
    # 間に <strong> 等が入ってもよい (14文字まで)。「昼食付」等プラン条件つきの額は別物なので触らない
    pat = re.compile(r"((?:" + lab + r")(?:(?!昼食)[^¥\"\n]){0,14}¥)" + re.escape(f"{old:,}") + r"(?![\d,])")
    return pat.subn(lambda m: m.group(1) + f"{new:,}", s)


def price_range(s, wk, we):
    rep = f'"priceRange": "¥{wk:,}〜¥{we:,}"' if we else f'"priceRange": "¥{wk:,}〜"'
    return re.subn(r'"priceRange": "¥[\d,]+〜(?:¥[\d,]+)?"', rep, s)


for root in ROOTS:
    print(root)
    for f in sorted(os.listdir(root)):
        if not f.startswith("course-") or f in SKIP or (ONLY and f != ONLY):
            continue
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8", newline="").read()
        if "2026年11月時点のじゃらんゴルフの18ホール最安" not in s and "2026年12月時点のじゃらんゴルフの18ホール最安" not in s:
            continue
        rec = FLOOR.get(MAP.get(f, ""), {})
        if rec.get("checked") != CHECKED:
            print(f"  {f}: 12/2 のデータが無い → 飛ばす"); continue
        wk, we = total(rec, "weekday"), total(rec, "weekend")
        if not wk:
            print(f"  {f}: 平日データなし → 飛ばす"); continue
        old_wk, old_we = card_amount(s, "平日"), card_amount(s, "土日祝")
        new, n = s, 0
        for nm in WK_NAMES:
            new, k = set_card(new, nm, wk); n += k
        for nm in WE_NAMES:
            if we is None and card_amount(new, nm) is None and nm == "土日祝" and "予約サイトで確認" in new:
                continue
            new, k = set_card(new, nm, we); n += k
        for pat in (r'(booking-price-tag">(?:最安|From|최저) <span class="big">)¥[\d,]+(</span>)',
                    r"(📅 (?:じゃらん|Jalan|자란) )¥[\d,]+(〜)"):
            new, k = re.subn(pat, rf"\g<1>¥{wk:,}\2", new); n += k
        # fee-note の土日祝額
        if we:
            for pat in (r"(土日祝は)¥[\d,]+(〜)", r"(Weekends from )¥[\d,]+(\.)", r"(주말·공휴일은 )¥[\d,]+(부터)"):
                new, k = re.subn(pat, rf"\g<1>¥{we:,}\2", new); n += k
        else:
            for pat in (r"土日祝は¥[\d,]+〜。", r" Weekends from ¥[\d,]+\.", r" 주말·공휴일은 ¥[\d,]+부터\."):
                new, k = re.subn(pat, "", new); n += k
        # 本文・meta・JSON-LD の旧額 (ラベル直後のみ)
        new, k = near_sub(new, old_wk, wk, ["平日", "weekday", "Weekday", "weekdays", "평일"]); n += k
        new, k = near_sub(new, old_we, we, ["土日祝", "weekend", "Weekend", "weekends", "주말"]); n += k
        # フェザント: 旧「平日昼食付¥6,490〜」は 12/2 の最安プラン (昼食補助付) と条件が違うので額だけの表記に
        if old_wk and old_wk != wk:
            c = new.count(f"平日昼食付¥{old_wk:,}〜")
            if c:
                new = new.replace(f"平日昼食付¥{old_wk:,}〜", f"平日¥{wk:,}〜"); n += c
        if re.search(r'"priceRange": "¥' + re.escape(f"{old_wk:,}") + "〜", new) if old_wk else False:
            new, k = price_range(new, wk, we); n += k
        for a, b in DATE_SUBS:
            c = new.count(a)
            if c:
                new = new.replace(a, b); n += c
        assert new.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7")
        left = [x for x in {old_wk, old_we} - {wk, we, None} if f"¥{x:,}" in new]
        print(f"  {f}: 平日 {old_wk} → {wk} / 土日祝 {old_we} → {we}  ({n} 箇所){' (変更なし)' if new == s else ''}"
              + (f"  ⚠旧額が残る: {left}" if left else "") + ("  ⚠11月の日付が残る" if "2026年11月20日時点" in new else ""))
        if APPLY and new != s:
            open(p, "w", encoding="utf-8", newline="").write(new)
print("APPLIED" if APPLY else "DRY-RUN")
