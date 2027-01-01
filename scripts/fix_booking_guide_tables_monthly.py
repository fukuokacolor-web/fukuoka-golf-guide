#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""book-fukuoka-solo / book-fukuoka-tomorrow の表 (平日最安・予約できた日) と確認日を、今月のじゃらん (jalan_floor.json) にそろえる。冪等。
Usage: python scripts/fix_booking_guide_tables_monthly.py --prev 2026-10-24 --now 2027-01-01 [--apply]"""
import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
REPO = "C:/Users/Owner/fukuoka-golf-guide"
ROOTS = [REPO, "C:/Users/Owner/Documents/新しいPJ"]
PREV, NOW = (sys.argv[sys.argv.index(k) + 1] for k in ("--prev", "--now"))
md = lambda s: f"{int(s[5:7])}/{int(s[8:])}"
fl = json.load(open(f"{REPO}/scripts/.cache/jalan_floor.json", encoding="utf-8"))
jm = {c["file"]: c["jalan_id"] for c in json.load(open(f"{REPO}/jalan_golf_mapping.json", encoding="utf-8"))["courses"]}
for root in ROOTS:
    for f in ("book-fukuoka-solo.html", "book-fukuoka-tomorrow.html"):
        p = os.path.join(root, f); s = open(p, encoding="utf-8", newline="").read(); log = []

        def row(m):
            t = m.group(0); slug = re.search(r'href="(course-[a-z-]+)\.html"', t).group(1)
            old = re.search(r'class="cmp-rate">¥([\d,]+)〜', t)
            if not old:
                return t
            r = fl[jm[slug]]; assert r["checked"] == NOW, slug
            n = f'{r["weekday"]["total"]:,}'
            log.append(f'{slug[7:]} {old.group(1)}→{n}')
            t = t.replace(f"¥{old.group(1)}〜", f"¥{n}〜", 1)
            return re.sub(r'(<td class="cmp-meta">)\d+日(</td>)', rf'\g<1>{r["days_with_plans"]}日\2', t, count=1)
        new = re.sub(r'<tr><td class="cmp-rank">.*?</tr>', row, s, flags=re.S)
        new = re.sub(re.escape(md(PREV)) + r"(?!\d)", md(NOW), new)
        assert new.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7")
        print(f, "変更" if new != s else "済", log)
        if "--apply" in sys.argv and new != s:
            open(p, "w", encoding="utf-8", newline="").write(new)
