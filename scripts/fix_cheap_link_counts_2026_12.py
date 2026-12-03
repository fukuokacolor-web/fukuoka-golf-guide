#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
格安ガイド (book-fukuoka-cheap.html) の掲載数が 12/2 の料金で 11→9 コースになったので、ほかのページのリンク文の「11コース」を直す (2026-12-03)。
  index.html は 12/7 までトップの効果測定中なので触らない (12/7 のタイトル変更と一緒に直す)。
冪等・改行コードはそのまま・両ディレクトリ。Usage: python scripts/fix_cheap_link_counts_2026_12.py [--apply]
"""
import os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
N_OLD, N_NEW = "11", "9"
PLAN = {
    "book-fukuoka-solo.html": [("平日¥8,000以下で回れる11コース比較", "平日¥8,000以下で回れる9コース比較")],
    "book-fukuoka-tomorrow.html": [("平日¥8,000以下で回れる11コース比較", "平日¥8,000以下で回れる9コース比較")],
    "guide-index.html": [("格安まとめ（平日¥8,000以下 11コース）", "格安まとめ（平日¥8,000以下 9コース）"),
                         ("平日¥8,000以下だった11コースを安い順に比較", "平日¥8,000以下だった9コースを安い順に比較")],
    "hub-budget.html": [("平日¥8,000以下で回れる11コース比較", "平日¥8,000以下で回れる9コース比較"),
                        ("平日¥8,000以下 11コース比較表を見る", "平日¥8,000以下 9コース比較表を見る")],
    "sitemap-guide.html": [("平日¥8,000以下で回れる11コース比較", "平日¥8,000以下で回れる9コース比較"),
                           ("11 Courses ¥8,000 or less on Weekdays", "9 Courses ¥8,000 or less on Weekdays"),
                           ("평일 ¥8,000 이하 11코스 비교", "평일 ¥8,000 이하 9코스 비교")],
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
        print(root[-6:], f, st)
        if APPLY and new != s:
            open(p, "w", encoding="utf-8", newline="").write(new)
print("APPLIED" if APPLY else "DRY-RUN")
