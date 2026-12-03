#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
料金相場ページ (price-watch.html) の「近県」欄のデータ price_watch_near_2026-12.json を作る (読み取り専用で集計 → JSON を1つ書く)。
  今回: 公開中の course-saga-* / course-oita-* / course-kumamoto-* (2026-12-03 に jalan_floor / gora_floor で更新済・1d34e62)
  前回: 同じページの 1d34e62 直前の版 (佐賀 11/28・大分/熊本 11/29 確認) を git show で読む
  料金はページの料金カード (直近14日の18ホール最安・税込総額・じゃらん/楽天GORA の安い方) をそのまま使う
  パー60未満のショートコース (ウェルカムGC・9H パー27) は "par" で判別し、ページ側で統計から外す (山水CC は 9H パー72 = 2周で18H なので通常扱い)
Usage: python scripts/make_price_watch_near_2026_12.py [--apply]
"""
import glob, json, os, re, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = "C:/Users/Owner/fukuoka-golf-guide"
APPLY = "--apply" in sys.argv
OLD_REV = "1d34e62~1"
OUT = os.path.join(REPO, "price_watch_near_2026-12.json")
PREF = {"saga": ("佐賀", "saga_courses.json", "2026-11-28"), "oita": ("大分", "oita_courses.json", "2026-11-29"),
        "kumamoto": ("熊本", "kumamoto_courses.json", "2026-11-29")}
CARD = re.compile(r'<div class="lbl">(平日|土日祝)の最安[^<]*</div><div class="val">([^<]*)</div><div class="sub">([^<]*)</div>')


def parse(s):
    d = {}
    for kind, val, sub in CARD.findall(s):
        n = re.search(r"¥([\d,]+)", val)
        src = re.search(r"(じゃらん|楽天)", sub)
        d[kind] = (int(n.group(1).replace(",", "")) if n else None, src.group(1) if src else None)
    return d


rows = []
for key, (pref, cj, old_checked) in PREF.items():
    courses = json.load(open(os.path.join(REPO, cj), encoding="utf-8"))["courses"]
    for f in sorted(glob.glob(os.path.join(REPO, f"course-{key}-*.html"))):
        fn = os.path.basename(f)
        slug = fn[len(f"course-{key}-"):-5]
        s = open(f, encoding="utf-8").read()
        old = subprocess.run(["git", "-C", REPO, "show", f"{OLD_REV}:{fn}"], capture_output=True).stdout.decode("utf-8")
        assert "2026年12月3日確認" in s, fn
        new_d, old_d = parse(s), parse(old)
        assert "平日" in new_d and "平日" in old_d, fn
        c = courses[slug]
        name = re.search(r"<title>([^｜<]+)", s).group(1).strip()
        rows.append(dict(slug=slug, file=fn, name=name, pref=pref, city=c.get("city"), holes=int(c.get("holes") or 18), par=int(c.get("par") or 72),
                         wk=new_d["平日"][0], wk_src=new_d["平日"][1], we=new_d.get("土日祝", (None, None))[0], we_src=new_d.get("土日祝", (None, None))[1],
                         old_wk=old_d["平日"][0], old_we=old_d.get("土日祝", (None, None))[0], old_checked=old_checked))
for r in rows:
    print(f'{r["pref"]} {r["name"][:16]:16} 平日 {r["old_wk"]}→{r["wk"]}({r["wk_src"]})  土日祝 {r["old_we"]}→{r["we"]}({r["we_src"]})  {r["holes"]}H par{r["par"]}')
print(len(rows), "コース")
if APPLY:
    json.dump(rows, open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("wrote", OUT)
else:
    print("DRY-RUN")
