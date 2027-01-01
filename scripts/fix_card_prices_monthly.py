#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
エリア・ハブ等のコースカードの料金欄 (div.course-price) を、今月のじゃらん・楽天GORA の実データに置き換える (fix_card_prices_2026_12.py を毎月使えるようにしたもの)。
- じゃらん: scripts/.cache/jalan_floor.json (checked == --now だけ使う)
- 楽天のみコースの GORA の値は毎月手で直す (gora_floor.json の 18H 最安・コースページと同じ額)
- 予約サイトで予約できないコース (CLAUDE.md §9.4) は金額を出さない。冪等
Usage: python scripts/fix_card_prices_monthly.py --now 2027-01-01 [--apply]
"""
import os, re, sys, json

REPO_ROOT = "C:/Users/Owner/fukuoka-golf-guide"
PREVIEW_ROOT = "C:/Users/Owner/Documents/新しいPJ"
APPLY = "--apply" in sys.argv or "--preview" in sys.argv
NOW = sys.argv[sys.argv.index("--now") + 1]
Y, M, D = map(int, NOW.split("-"))
EN_D = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[M - 1] + f" {D}, {Y}"
ROOTS = [PREVIEW_ROOT] if "--preview" in sys.argv else [REPO_ROOT, PREVIEW_ROOT]
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
CHECKED = NOW

PAGES = ["area-chikugo.html", "area-chikuho.html", "area-fukuokacity.html", "area-itoshima.html", "area-kitakyushu.html",
         "book-fukuoka-golf-foreigner.html", "hub-beginner.html", "hub-budget.html", "hub-business.html", "hub-traveler.html"]
OFFICIAL_ONLY = {"fukuokacc", "wakamatsu", "genkai", "koga", "moji", "classic", "kokura", "raizan", "keya"}
RAKUTEN_ONLY = {"aburayama", "kyushugc", "saitozaki", "akane", "yasukogen", "sunlake"}
# 2026-11-22 追加: 楽天のみコースは楽天GORAの予約カレンダーの値 (scripts/gora_floor.py --days 39・11/23〜12/31・18H 空きありの税込総額)。
# コースページ (fix_rakuten_only_prices_2026_11.py) と同じ数字。九州GC (リクエスト予約のみ)・油山 (10H) は文字のまま
GORA = {"sunlake": (7500, 10000), "saitozaki": (12860, 16200), "akane": (12000, 17000), "yasukogen": (9980, 15900)}  # 2027-01-01 (1/4〜2/28・正月料金を除く)
# 志摩シーサイド: じゃらん・楽天ともオンラインの空きがほぼ無い (11/23〜12/31 でじゃらん0日・楽天2日) → 公式料金表 (2026年10月確認・3〜12月セルフ)
WINTER = M <= 2  # 志摩シーサイドは1〜2月が冬季料金
OFFICIAL_PRICE = {"shimaseaside": (16000, 21000) if WINTER else (19000, 25000)}
OFFICIAL_NOTE = {"ja": "公式料金表・2026年11月確認（3〜12月のセルフ・税込）".replace("3〜12月", "1〜2月" if WINTER else "3〜12月"), "en": "Official rate card, checked Nov 2026 (Mar–Dec self-play, incl. tax)".replace("Mar–Dec", "Jan–Feb" if WINTER else "Mar–Dec"),
                 "ko": "공식 요금표 · 2026년 11월 확인 (3〜12월 셀프·세금 포함)".replace("3〜12월", "1〜2월" if WINTER else "3〜12월")}
GORA_NOTE = {"ja": f"楽天GORA・{Y}年{M}月{D}日時点の18H最安（税込総額・変動あり）",
             "en": f"Rakuten GORA, lowest 18-hole total incl. tax as of {EN_D} (varies)",
             "ko": f"라쿠텐 GORA · {Y}년 {M}월 {D}일 기준 18홀 최저가(세금 포함 총액·변동 있음)"}

NOTE = '<span style="display:block;font-size:11px;font-weight:400;opacity:.75;">{t}</span>'
TXT = {
    "ja": {"wd": "平日", "we": "土日祝", "suf": "〜", "note": f"じゃらん・{Y}年{M}月{D}日時点の18H最安（税込総額・変動あり）",
           "official": "料金は公式サイトで確認", "rakuten": "料金は楽天GORAで確認", "none": "料金は予約サイトで確認"},
    "en": {"wd": "Wkdy", "we": "Wknd", "suf": "", "note": f"Jalan, lowest 18-hole total incl. tax as of {EN_D} (varies)",
           "official": "Rates on the official site", "rakuten": "Rates on Rakuten GORA", "none": "Rates on the booking site"},
    "ko": {"wd": "평일", "we": "주말", "suf": "〜", "note": f"자란 · {Y}년 {M}월 {D}일 기준 18홀 최저가(세금 포함 총액·변동 있음)",
           "official": "요금은 공식 사이트에서 확인", "rakuten": "요금은 라쿠텐 GORA에서 확인", "none": "요금은 예약 사이트에서 확인"},
}
EXTRA = {"ito": {"ja": "・1月はクラブハウスを使えないプラン", "en": "; January plans exclude clubhouse use", "ko": " · 1월은 클럽하우스 이용 불가 플랜"},
         "queenshill": {"ja": "・キャディ付き・プランが出る日は限られます"}}
PRICE_RE = re.compile(r'<div class="course-price">(?:(?!</div>).)*</div>', re.S)
LANG_RE = re.compile(r'<div id="c-(ja|en|ko)" class="content')


def load():
    mapping = {c["file"].replace("course-", ""): c.get("jalan_id")
               for c in json.load(open(os.path.join(REPO_ROOT, "jalan_golf_mapping.json"), encoding="utf-8"))["courses"]}
    floor = json.load(open(os.path.join(REPO_ROOT, "scripts/.cache/jalan_floor.json"), encoding="utf-8"))
    data = {}
    for slug, jid in mapping.items():
        r = floor.get(str(jid).zfill(5)) if jid else None
        if r and slug not in OFFICIAL_ONLY | RAKUTEN_ONLY and r.get("weekday"):
            assert r["checked"] == CHECKED, (slug, r["checked"])
        data[slug] = r
    return data


def render(slug, lang, data):
    t = TXT[lang]
    if slug in OFFICIAL_ONLY or (slug == "queenshill" and lang != "ja"):  # クイーンズヒルの EN/KO は会員同伴の条件があるので公式のまま
        return f'<div class="course-price">{t["official"]}</div>'
    if slug in OFFICIAL_PRICE:
        wd, we = OFFICIAL_PRICE[slug]
        return f'<div class="course-price">{t["wd"]} <strong>¥{wd:,}</strong> / {t["we"]} ¥{we:,}{NOTE.format(t=OFFICIAL_NOTE[lang])}</div>'
    if slug in GORA:
        wd, we = GORA[slug]
        g = f'{t["wd"]} <strong>¥{wd:,}{t["suf"]}</strong>' + (f' / {t["we"]} ¥{we:,}{t["suf"]}' if we else "")
        return f'<div class="course-price">{g}{NOTE.format(t=GORA_NOTE[lang])}</div>'
    if slug in RAKUTEN_ONLY:
        return f'<div class="course-price">{t["rakuten"]}</div>'
    r = data.get(slug)
    if not r or not r.get("weekday"):
        return f'<div class="course-price">{t["none"]}</div>'
    s = f'{t["wd"]} <strong>¥{r["weekday"]["total"]:,}{t["suf"]}</strong>'
    if r.get("weekend"):
        s += f' / {t["we"]} ¥{r["weekend"]["total"]:,}{t["suf"]}'
    return f'<div class="course-price">{s}{NOTE.format(t=t["note"] + EXTRA.get(slug, {}).get(lang, ""))}</div>'


def fix(html, data, log):
    out, last = [], 0
    for m in PRICE_RE.finditer(html):
        before = html[:m.start()]
        langs = LANG_RE.findall(before)
        lang = langs[-1] if langs else "ja"
        card_start = max(before.rfind('class="course-card'), before.rfind("<article"))
        slug = re.findall(r'href="course-([a-z0-9-]+)\.html[#"]', html[card_start:m.start()])
        assert slug, ("slug", m.group(0)[:60])
        new = render(slug[-1], lang, data)
        log.append((slug[-1], lang, re.sub(r"<[^>]+>", "", m.group(0))[:40], re.sub(r"<[^>]+>", " ", new)[:60]))
        out.append(html[last:m.start()] + new)
        last = m.end()
    return "".join(out) + html[last:]


DESC_RE = re.compile(r'(<div class="course-desc">)(.*?)(</div>)', re.S)
CHIP_PRICE_RE = re.compile(r'[ \t]*<span class="course-chip[^"]*">[^<]*[¥￥][^<]*</span>\r?\n?')
YEN = re.compile(r"[¥￥]|[0-9,]+円")


def drop_price_sentences(html, log):
    """紹介文の金額入りの文と、金額入りのチップを外す (料金は料金欄に一本化)。タグが文をまたぐ場合は手作業用に記録だけ"""
    def desc_sub(m):
        body = m.group(2)
        if not YEN.search(body):
            return m.group(0)
        parts = [p for p in re.split(r"(?<=。)|(?<=[.!?;])\s+", body) if p.strip()]
        keep = [p for p in parts if not YEN.search(p)]
        drop = [p for p in parts if YEN.search(p)]
        if any(p.count("<") != p.count(">") or len(re.findall(r"<[a-z]", p)) != len(re.findall(r"</", p)) for p in drop) or not keep:
            log.append(("MANUAL", body[:80])); return m.group(0)
        sep = "" if "。" in body else " "
        new = re.sub(r"[;,、]$", lambda x: "。" if x.group(0) == "、" else ".", sep.join(k.strip() for k in keep).strip())
        log.append(("desc", "／".join(d.strip()[:50] for d in drop)))
        return m.group(1) + new + m.group(3)
    html = DESC_RE.sub(desc_sub, html)
    for c in CHIP_PRICE_RE.findall(html):
        log.append(("chip", re.sub(r"<[^>]+>|\s+", "", c)))
    return CHIP_PRICE_RE.sub("", html)


# 確認済の事実誤り (個別): セントラル福岡GCの所在地は筑紫野市大字山家 (じゃらん・コースページ JSON-LD)。
# 旧文の「朝倉郡・3万坪・原鶴温泉とセット・午後スルー対応」は根拠なし/誤り (11月はじゃらんで午前スルーのみ)
CENTRAL_DESC = {
    "ja": "筑紫野市（筑紫野ICから15km以内）の林間コース。アコーディア・ゴルフ運営。",
    "en": "A forest course in Chikushino City, within 15 km of Chikushino IC. Operated by Accordia Golf.",
    "ko": "지쿠시노시(지쿠시노 IC에서 15km 이내)의 숲 코스. 아코디아 골프 운영.",
}
CENTRAL_FIX = [("Asakura City · Forest · Featured", "Chikushino City · Forest · Featured"),
               ('<span class="course-chip earth">朝倉郡</span>', '<span class="course-chip earth">筑紫野市</span>'),
               ('<span class="course-chip earth">Asakura</span>', '<span class="course-chip earth">Chikushino</span>'),
               ('<span class="course-chip earth">아사쿠라군</span>', '<span class="course-chip earth">지쿠시노시</span>')]


def fix_central(html, log):
    def card_sub(m):
        c = m.group(0)
        if 'href="course-central.html"' not in c or not re.search(r"朝倉|Asakura|아사쿠라|Harazuru|原鶴|하라즈루", c):
            return c
        lang = (LANG_RE.findall(html[:m.start()]) or ["ja"])[-1]
        for a, b in CENTRAL_FIX:
            c = c.replace(a, b)
        c = DESC_RE.sub(lambda d: d.group(1) + CENTRAL_DESC[lang] + d.group(3), c, count=1)
        log.append(("central", lang))
        return c
    return re.sub(r'<article class="course-card[^"]*">.*?</article>', card_sub, html, flags=re.S)


def main():
    data = load()
    for name in PAGES:
        if ONLY and name != ONLY:
            continue
        src = open(os.path.join(REPO_ROOT, name), encoding="utf-8", newline="").read()
        log = []
        new = fix(src, data, log)
        dlog = []
        new = fix_central(new, dlog)
        new = drop_price_sentences(new, dlog)
        for d in dlog:
            if ONLY or d[0] == "MANUAL":
                print("    ", *d)
        if new == src:
            print(f"[already] {name}"); continue
        print(f"[change]  {name}  カード料金 {len(log)}")
        if ONLY or not APPLY:
            for l in log:
                if l[1] == "ja" or ONLY:
                    print("    ", l[0], l[1], "|", l[2], "→", l[3])
        if APPLY:
            for root in ROOTS:
                open(os.path.join(root, name), "w", encoding="utf-8", newline="").write(new)
    print("APPLIED " + ",".join(r[-12:] for r in ROOTS) if APPLY else "DRY-RUN")


if __name__ == "__main__":
    main()
