#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hub-business の福岡CC カード末尾「近くの予約できるコース」枠 (MARKER hub-business-exit-v1) の案内先を
西戸崎シーサイド → NEWユーアイ に差し替える (2026-12-13・オーナー承認「NEWユーアイで適用」)。
  理由: 12/13 の gora_floor (14日) で西戸崎は空き3日・土日祝なし。NEWユーアイは14日すべて空き。
  案内先は「NEWユーアイ・久山CC」(古賀と同じ組み合わせ)。expand_official_alt_2026_12.py / hub_business_exit_2026_11.py の ALT も同じに変更済み。
冪等 (差し替え後は西戸崎が枠内に無いので already)・--dry-run・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/swap_fukuokacc_alt_2026_12.py [--dry-run]
"""
import re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
FILE = "hub-business.html"
BLOCK = re.compile(r"<!-- hub-business-exit-v1 -->.*?</div></div>", re.S)

for root in ROOTS:
    p = f"{root}/{FILE}"
    raw = open(p, "rb").read()
    t = raw.decode("utf-8")
    hits = [m for m in BLOCK.finditer(t) if "course-saitozaki.html" in m.group(0) and "course-hisayama.html" in m.group(0)]
    if not hits:
        print(root, "already (西戸崎の枠なし)")
        continue
    assert len(hits) == 1, len(hits)
    m = hits[0]
    s = m.group(0)
    n = s.replace("course-saitozaki.html", "course-newui.html").replace("西戸崎シーサイド", "NEWユーアイ") \
         .replace("c_id%252F400020", "c_id%252F400052")
    assert "400020" not in n and "西戸崎" not in n
    t2 = t[:m.start()] + n + t[m.end():]
    assert t2.count("G-PENH0Z4VT7") == t.count("G-PENH0Z4VT7")
    out = t2.encode("utf-8")
    assert out.count(b"\r\r\n") == raw.count(b"\r\r\n")
    print(root, "replaced" if not DRY else "[dry-run] would replace", "| link/button/c_id ->", s.count("course-saitozaki.html"), s.count("西戸崎シーサイド"), s.count("c_id%252F400020"))
    if not DRY:
        open(p, "wb").write(out)
