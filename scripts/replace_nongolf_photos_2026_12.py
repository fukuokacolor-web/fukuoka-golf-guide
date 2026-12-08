#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ゴルフ場以外の写真・出所不明の写真を、オーナー撮影のゴルフ場写真に替える (2026-12-08 オーナー指示)。
- IMG_1200 (桜並木・ゴルフ場ではない): トップ (index/en/ko) の「季節別おすすめ」カード → trial-minamiaso-play-6 (紅葉の南阿蘇・編集部撮影)
- golf-mountain (出所不明): 14ページ → オーナー撮影の写真。<img> の alt は「イメージ写真（撮影場所・編集部撮影。○○の写真ではありません）」
冪等・改行コード維持・両ディレクトリ。Usage: python scripts/replace_nongolf_photos_2026_12.py [--apply]
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
PLACE = {"ogori-play-1": "小郡カントリークラブ", "kurume-fairway": "久留米カントリークラブ", "kurume-downhill": "久留米カントリークラブ",
         "mission-play-1": "ミッションバレーゴルフクラブ", "chisan-onga-play-2": "チサンカントリークラブ遠賀",
         "chisan-onga-play-4": "チサンカントリークラブ遠賀", "kaho-play-3": "かほゴルフクラブ", "kaho-play-4": "かほゴルフクラブ"}
GM = {  # ファイル → golf-mountain の代わり
    "course-aburayama.html": "ogori-play-1", "course-chikushigaoka.html": "kurume-fairway", "course-daihakata.html": "mission-play-1",
    "course-nishinihon.html": "chisan-onga-play-2", "course-pheasant.html": "kaho-play-3", "access-pheasant.html": "kaho-play-3",
    "course-satsuki-ryuoh.html": "kurume-downhill", "airport-access-top5.html": "chisan-onga-play-4", "area-chikuho.html": "kaho-play-4",
    "area-fukuokacity.html": "ogori-play-1", "hub-beginner.html": "mission-play-1", "hub-budget.html": "chisan-onga-play-2",
    "hub-business.html": "kurume-fairway", "hub-traveler.html": "kaho-play-4",
}
SAKURA = ["index.html", "en.html", "ko.html"]

tot = {"changed": 0, "already": 0}
for root in ROOTS:
    for f in sorted(set(GM) | set(SAKURA)):
        p = f"{root}/{f}"
        s = open(p, encoding="utf-8", newline="").read(); t = s
        if f in SAKURA:
            t = t.replace("images/IMG_1200.webp", "images/trial-minamiaso-play-6.webp")
        if f in GM:
            new = GM[f]
            # alt「イメージ写真（X の写真ではありません）」に撮影場所を足す (golf-mountain の <img> だけ)
            def fix_img(m):
                tag = m.group(0).replace("images/golf-mountain.webp", f"images/{new}.webp")
                return re.sub(r'alt="イメージ写真（([^"）]*?)の写真ではありません）"',
                              lambda a: f'alt="イメージ写真（{PLACE[new]}・編集部撮影。{a.group(1)}の写真ではありません）"', tag)
            t = re.sub(r'<img[^>]*images/golf-mountain\.webp[^>]*>', fix_img, t)
            t = t.replace("images/golf-mountain.webp", f"images/{new}.webp")  # 背景・og:image
        assert "golf-mountain" not in t and "IMG_1200" not in t, f
        assert t.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7") and "\r\r" not in t
        if t != s:
            tot["changed"] += 1
            if APPLY:
                open(p, "w", encoding="utf-8", newline="").write(t)
        else:
            tot["already"] += 1
print(tot, "APPLIED" if APPLY else "DRY-RUN")
