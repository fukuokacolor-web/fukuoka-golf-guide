#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1月の点検用: じゃらんのキャッシュ (jalan_floor.py が当日取得した HTML) から、正月の特別料金を除いた18H最安を計算し直し、
scripts/.cache/jalan_floor.json・gora_floor.json の同じ日付の項目を上書きする (元は *.raw-<日付>.json に残す)。
通信はしない (楽天は取得した当日だけ動く)。
除くもの: 1/1〜1/3 の日付、名前に「年末年始・年始・正月・新年・あけおめ」を含むプラン (お年玉・初打ち等の割引は残す)
Usage: python scripts/clean_newyear_floor.py --checked 2027-01-01 [--apply]
"""
import datetime, json, re, shutil, sys
sys.stdout.reconfigure(encoding="utf-8")
import jalan_floor as J

CK = sys.argv[sys.argv.index("--checked") + 1]
APPLY = "--apply" in sys.argv
NY = r"|年末年始|年始|正月|新年|あけおめ"
# 「※練習場利用不可」と書かれた普通のプランまで「練習」で外れていた (伊都のセルフデー) ので、練習場は除外語にしない
J.EXCL_NAME = re.compile(J.EXCL_NAME.pattern.replace("|練習", "|練習(?!場)") + NY)
SKIP = {f"{CK[:4]}-01-0{d}" for d in (1, 2, 3)}
fp = J.CACHE / "jalan_floor.json"
res = json.loads(fp.read_text(encoding="utf-8"))
start = datetime.date.fromisoformat(CK) + datetime.timedelta(days=1)
n = 0
for jid, r in sorted(res.items()):
    if r["checked"] != CK:
        continue
    wk = we = None
    seen = miss = 0
    for k in range(14):
        d = start + datetime.timedelta(days=k)
        p = J.CACHE / f"jalan_{jid}_{d:%Y%m%d}.html"
        if not p.exists():
            miss += 1; continue
        if d.isoformat() in SKIP:
            continue
        b = J.parse(J.decode(p.read_bytes()))["best"]
        if not b or b["ymd"] != f"{d:%Y%m%d}":
            continue
        seen += 1
        b["dow"] = J.WD[d.weekday()]
        if d.weekday() >= 5 or d.isoformat() in J.HOLIDAYS:
            we = b if we is None or b["price"] < we["price"] else we
        else:
            wk = b if wk is None or b["price"] < wk["price"] else wk
    t = lambda b: b and b["total"]
    if (t(wk), t(we)) != (t(r["weekday"]), t(r["weekend"])):
        n += 1
        print(jid, (r["title"] or "")[:14], "平日", t(r["weekday"]), "→", t(wk), "| 土日祝", t(r["weekend"]), "→", t(we), f"| {wk and wk['name'][:24]}", f"欠{miss}" if miss else "")
    res[jid] = dict(r, weekday=wk, weekend=we, days_normal=seen, newyear_excluded=True)
print("変わった件数", n)
if APPLY:
    raw = J.CACHE / f"jalan_floor.raw-{CK}.json"
    if not raw.exists():
        shutil.copy(fp, raw)
    fp.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("APPLIED")

# ---- 楽天GORA
import gora_floor as G
G.EXCL_NAME = re.compile(G.EXCL_NAME.pattern.replace("|練習", "|練習(?!場)") + NY)
_parse = G.parse


def parse2(t):
    title, plans = _parse(t)
    for v in plans.values():
        v["days"] = [d for d in v["days"] if d not in SKIP]
    return title, plans


G.parse = parse2
gp = G.CACHE / "gora_floor.json"
g = json.loads(gp.read_text(encoding="utf-8"))
if datetime.date.today().isoformat() == CK:
    for cid, r in sorted(g.items()):
        if r["checked"] != CK:
            continue
        a, b = r["period"].split("/")
        n14 = (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days + 1
        y = G.scan(cid, n14)
        t = lambda x: x and x["total"]
        if (t(y["weekday"]), t(y["weekend"])) != (t(r["weekday"]), t(r["weekend"])):
            print("楽天", cid, (r["title"] or "")[:14], "平日", t(r["weekday"]), "→", t(y["weekday"]), "| 土日祝", t(r["weekend"]), "→", t(y["weekend"]))
        g[cid] = dict(y, days_with_plans=r["days_with_plans"], newyear_excluded=True)
    if APPLY:
        raw = G.CACHE / f"gora_floor.raw-{CK}.json"
        if not raw.exists():
            shutil.copy(gp, raw)
        gp.write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
        print("楽天 APPLIED")
