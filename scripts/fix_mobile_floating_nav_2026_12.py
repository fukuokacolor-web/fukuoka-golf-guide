#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""スマホ (幅900px以下) で「← Top」と JA/EN/KO が画面に固定され本文に重なる問題 (2026-12-08 オーナー指摘) の修正。
PR表記の共通 CSS (@media (max-width:900px){...}) に body>.back-link,body>.lang-switcher{position:absolute;} を足し、
スマホではページ上部にだけ置く (スクロールで一緒に流れる)。PC は今まで通り固定。
対象: 全 HTML (両ディレクトリ) + 同じ CSS を書き出すスクリプト。冪等・改行コードはそのまま。
Usage: python scripts/fix_mobile_floating_nav_2026_12.py [--apply] [--only FILE]
"""
import glob, os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
OLD = "@media (max-width:900px){.ad-disclosure{font-size:11px;padding:7px 12px;}.ad-disclosure .ad-d-long{display:none;}}"
NEW = "@media (max-width:900px){.ad-disclosure{font-size:11px;padding:7px 12px;}.ad-disclosure .ad-d-long{display:none;}body>.back-link,body>.lang-switcher{position:absolute;}}"
SCRIPTS = ["add_ad_disclosure.py", "add_rakuten_ichiba_2026_11.py", "add_rakuten_travel_2026_11.py",
           "build_price_watch_2026_12.py", "build_wakita_wakamiya_page_2026_12.py"]

st = {"replaced": 0, "already": 0, "no_match": 0}
for root in ROOTS:
    files = [os.path.join(root, ONLY)] if ONLY else sorted(glob.glob(os.path.join(root, "*.html")))
    if not ONLY:
        files += [os.path.join(root, "scripts", s) for s in SCRIPTS if os.path.exists(os.path.join(root, "scripts", s))]
    for p in files:
        s = open(p, encoding="utf-8", newline="").read()
        k = s.count(OLD)
        if k == 0:
            st["already" if NEW in s else "no_match"] += 1
            continue
        t = s.replace(OLD, NEW)
        assert t.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7") and "\r\r" not in t
        st["replaced"] += 1
        if APPLY:
            open(p, "w", encoding="utf-8", newline="").write(t)
print(st, "APPLIED" if APPLY else "DRY-RUN")
