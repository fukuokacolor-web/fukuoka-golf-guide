#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
出どころ不明の golf-mountain.webp を、コースページ以外の総合ページで編集部撮影のゴルフ場写真に替える (2026-12-04)。
  - travel / recommend / golf-wear のヒーロー → チサン遠賀・かほの編集部撮影写真 (alt に撮影場所)
  - hub-business のセンチュリーのカード → センチュリー本人の写真 (IMG_6684-EDIT・オーナー撮影)
  他コースのカード・コースページは「そのコースではない写真」なので据え置き (別コースの写真にすると余計に紛らわしい)。
冪等・改行コードはそのまま・両ディレクトリ。Usage: python scripts/replace_golf_mountain_generic_2026_12.py [--apply]
"""
import os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
GM = "images/golf-mountain.webp"
PLAN = {
    "travel.html": [("url('images/golf-mountain.webp') center 45%/cover", "url('images/chisan-onga-play-1.webp') center 45%/cover")],
    "recommend.html": [('<img src="images/golf-mountain.webp" alt="福岡のおすすめゴルフ場"',
                        '<img src="images/kaho-play-1.webp" alt="イメージ写真（かほゴルフクラブ・編集部撮影）"')],
    "golf-wear.html": [('src="images/golf-mountain.webp" alt="初心者でも失敗しないゴルフウェア選び"',
                        'src="images/chisan-onga-play-5.webp" alt="イメージ写真（チサンカントリークラブ遠賀・編集部撮影）"'),
                       ('content="https://fukuoka-golf-guide.com/images/golf-mountain.webp"',
                        'content="https://fukuoka-golf-guide.com/images/chisan-onga-play-5.webp"')],
    "hub-business.html": [('<a href="course-century.html" class="course-img bg" style="background-image:linear-gradient(135deg,rgba(201,162,39,.45),rgba(22,56,41,.6)),url(\'images/golf-mountain.webp\');">',
                           '<a href="course-century.html" class="course-img bg" style="background-image:linear-gradient(135deg,rgba(201,162,39,.45),rgba(22,56,41,.6)),url(\'images/IMG_6684-EDIT.webp\');">')],
}
for root in ROOTS:
    for f, rules in PLAN.items():
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8", newline="").read()
        new, st = s, []
        for a, b in rules:
            st.append(f"{new.count(a)}→" if a in new else ("already" if b in new else "NO_MATCH"))
            new = new.replace(a, b)
        assert new.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7")
        assert "\r\r" not in new
        print(root[-6:], f, st, "golf-mountain残", new.count(GM))
        if APPLY and new != s:
            open(p, "w", encoding="utf-8", newline="").write(new)
print("APPLIED" if APPLY else "DRY-RUN")
