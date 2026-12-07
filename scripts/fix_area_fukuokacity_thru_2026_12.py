#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""area-fukuokacity.html の午後スルー文 (11月前半のじゃらん) を thru_plans_2026-12.json (じゃらん 12/3〜16・楽天GORA 12/4〜17) に。
12月: 久山 土日祝のみ2日 / 大博多・セブンミリオン・筑紫ヶ丘・西戸崎は午後スルーなし。
冪等・改行コード維持・両ディレクトリ。Usage: python scripts/fix_area_fukuokacity_thru_2026_12.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
P = "（じゃらん12/3〜16・楽天GORA12/4〜17）"
R = [
    ("ただし2026年11月前半のじゃらんでは、午後スルーは久山の土日祝（2日）だけで、大博多・セブンミリオン・筑紫ヶ丘にはありませんでした",
     f"ただし2026年12月前半{P}では、午後スルーは久山の土日祝（2日）だけで、大博多・セブンミリオン・筑紫ヶ丘・西戸崎にはありませんでした"),
    ("2026年11月前半のじゃらんでは久山の土日祝（2日）だけで、大博多・セブンミリオン・筑紫ヶ丘にはありませんでした。西戸崎・油山は楽天GORA、古賀は公式サイトで確認してください。",
     f"2026年12月前半{P}では久山の土日祝（2日）だけで、大博多・セブンミリオン・筑紫ヶ丘・西戸崎にはありませんでした。油山は楽天GORA、古賀は公式サイトで確認してください。"),
]
for root in ROOTS:
    p = root + "/area-fukuokacity.html"
    s = open(p, encoding="utf-8", newline="").read(); t = s; st = []
    for a, b in R:
        if t.count(a) == 1: t = t.replace(a, b); st.append("replaced")
        elif t.count(a) == 0 and b in t: st.append("already")
        else: raise SystemExit(f"NO_MATCH: {a[:40]}")
    assert "\r\r" not in t and t.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7")
    print(root[-6:], st)
    if APPLY and t != s: open(p, "w", encoding="utf-8", newline="").write(t)
print("APPLIED" if APPLY else "DRY-RUN")
