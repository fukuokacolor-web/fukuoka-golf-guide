#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ゴルフ場以外の写真 (桜並木・森・糸島の海・鳥居・市街・草原など) をサイトから外し、編集部 (オーナー) が撮ったゴルフ場の写真に替える
(2026-12-03・オーナー指示「できれば、ゴルフ場以外の写真を使わないで」)。
  使う写真はオーナー撮影の6コースだけ (チサン遠賀・かほ・久留米・ミッション・小郡・センチュリー)。
  北九州・西戸崎・福岡国際・志摩シーサイドの写真は提供者がそのコースのページ用に許可したものなので使わない。
  そのコース自身のページ (course-{slug}.html) とそのコースへのカード (href="course-{slug}.html") では、そのコースの写真を使う。
  ほかは「イメージ写真（{撮影場所}・編集部撮影…）」と alt / aria-label に書く (熊本・大分のコースページと同じ書き方)。
  料理の写真 (travel.html の bikkuri / ganso) はお店の紹介そのものなので対象外。
冪等 (2回目は変更なし)・改行コードはそのまま・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/replace_stock_photos_2026_12.py [--apply] [--only file.html]
"""
import glob, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None

MAP = {  # ゴルフ場以外の写真 → 代わりのゴルフ場の写真
    "itoshimatorii": "chisan-onga-play-1", "spring-forest": "kaho-play-1", "fukuoka-overview": "chisan-onga-play-3",
    "sakura-road": "kurume-fairway", "sakura-river": "ogori-play-1", "fukuoka-bay": "mission-play-1",
    "itoshima-sea": "kurume-downhill", "itoshima-bay": "chisan-onga-play-5", "keya-waves": "kaho-play-4",
    "saitozaki-bridge": "chisan-onga-play-4", "island-view": "kaho-play-2", "aso-grassland": "IMG_6684-EDIT",
    "keya-rocks": "chisan-onga-play-2", "sakura-blue": "kurume-shorthole",
}
OWN = {"chisan-onga": "chisan-onga-play-1", "kaho": "kaho-play-1", "kurume": "kurume-fairway",
       "mission": "mission-play-1", "ogori": "ogori-play-1", "century": "IMG_6684-EDIT"}
PLACE = {  # 写真 → (JA, EN, KO) の撮影場所
    "chisan": ("チサンカントリークラブ遠賀", "Chisan Country Club Onga", "치산 컨트리클럽 온가"),
    "kaho": ("かほゴルフクラブ", "Kaho Golf Club", "가호 골프클럽"),
    "kurume": ("久留米カントリークラブ", "Kurume Country Club", "구루메 컨트리클럽"),
    "mission": ("ミッションバレーゴルフクラブ", "Mission Valley Golf Club", "미션밸리 골프클럽"),
    "ogori": ("小郡カントリークラブ", "Ogori Country Club", "오고리 컨트리클럽"),
    "IMG_6684": ("福岡センチュリーゴルフ倶楽部", "Fukuoka Century Golf Club", "후쿠오카 센추리 골프클럽"),
}
STOCK_RX = re.compile(r"images/(%s)\.webp" % "|".join(MAP))
TAG_RX = re.compile(r"<(?:img|div|a|meta|span|section|figure)\b[^>]*images/(?:%s)\.webp[^>]*>" % "|".join(MAP))


def place(img):
    for k, v in PLACE.items():
        if img.startswith(k):
            return v
    raise KeyError(img)


def lang_of(s):
    if re.search(r"[\uac00-\ud7a3]", s):
        return 2
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", s):
        return 0
    return 1


def new_label(old, img, own):
    L = lang_of(old) if old else 0
    p = place(img)[L]
    if own:
        return [f"{p}のコース（編集部撮影の実写真）", f"{p} (photo by our editor)", f"{p} 코스 (편집부 촬영 실사진)"][L]
    m = re.search(r"イメージ写真（(?:[^（）]*・編集部撮影。)?(.+?)の写真ではありません）", old or "")
    if m and L == 0:
        return f"イメージ写真（{p}・編集部撮影。{m.group(1)}の写真ではありません）"
    return [f"イメージ写真（{p}で編集部が撮影）", f"Image photo (taken by our editor at {p})", f"이미지 사진 ({p}에서 편집부 촬영)"][L]


def fix(fname, t):
    page_own = None
    m = re.match(r"course-(.+)\.html$", fname)
    if m and m.group(1) in OWN:
        page_own = OWN[m.group(1)]
    st = {"tag": 0, "label": 0, "other": 0}

    def tag(mt):
        s = mt.group(0)
        h = re.search(r'href="course-([a-z0-9-]+)\.html"', s)
        own = page_own or (OWN.get(h.group(1)) if h else None)
        stock = STOCK_RX.search(s).group(1)
        img = own or MAP[stock]
        s = STOCK_RX.sub(f"images/{img}.webp", s)
        st["tag"] += 1
        for attr in ("alt", "aria-label"):
            am = re.search(r'\b%s="([^"]*)"' % attr, s)
            if am:
                s = s[:am.start(1)] + new_label(am.group(1), img, bool(own)) + s[am.end(1):]
                st["label"] += 1
        return s

    t = TAG_RX.sub(tag, t)

    def other(mo):  # <style> 内の url() と JSON-LD など
        st["other"] += 1
        return f"images/{page_own or MAP[mo.group(1)]}.webp"
    t = STOCK_RX.sub(other, t)
    return t, st


for root in ROOTS:
    tot = 0
    for p in sorted(glob.glob(os.path.join(root, "*.html"))):
        f = os.path.basename(p)
        if ONLY and f != ONLY:
            continue
        t0 = open(p, "rb").read().decode("utf-8")
        if not STOCK_RX.search(t0):
            continue
        new, st = fix(f, t0)
        assert new.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
        assert "\r\r" not in new and not STOCK_RX.search(new)
        tot += 1
        if ONLY or "-v" in sys.argv:
            print(root[-6:], f, st)
        if APPLY:
            open(p, "wb").write(new.encode("utf-8"))
    print(root[-6:], "files", tot)
print("APPLIED" if APPLY else "DRY-RUN")
