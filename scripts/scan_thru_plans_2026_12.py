#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
コースページの「午後スルー」表記 (ひな形由来) を実データで確かめるための読み取り専用スキャン (2026-12-03)。
  じゃらん: jalan_floor.py が 12/2 に保存した日付別ページ (scripts/.cache/jalan_{id}_{YYYYMMDD}.html・12/3〜12/16)
  楽天GORA: gora_floor.py が保存したカレンダー (scripts/.cache/gora_{cid}_{YYYYMM}_{取得日}.html・空き○●☆のある日だけ)
  プラン名に「スルー」を含む 18H プラン (jalan_floor/gora_floor と同じ除外語) を数え、午後 (午後/PM) とそれ以外 (午前・朝・時間指定なし) に分ける。
  コンペ・人数条件つき (3組以上 等) は除外語で落ちる。
出力: thru_plans_2026-12.json (slug → {jid, cid, pm:{wk,we}, other:{wk,we}}・各 = [日数, 最安総額, プラン名例])
Usage: python scripts/scan_thru_plans_2026_12.py [GORA取得日YYYYMMDD]
"""
import re, sys, glob, os, json, datetime

sys.stdout.reconfigure(encoding="utf-8")
R = "C:/Users/Owner/fukuoka-golf-guide"
sys.path.insert(0, R + "/scripts")
import jalan_floor as jf
import gora_floor as gf

C = R + "/scripts/.cache"
JSTART = datetime.date(2026, 12, 3)  # 12/2 取得分の期間
GDAY = sys.argv[1] if len(sys.argv) > 1 else "20261203"
GSTART, GEND = datetime.date(2026, 12, 4), datetime.date(2026, 12, 17)
PM = re.compile(r"午後|PM|ＰＭ")
SKIP_PREF = ("saga", "oita", "kumamoto")


def add(d, kind, we, total, name, day):
    o = d[kind]["we" if we else "wk"]
    o.setdefault("days", set()).add(day)
    if total and (not o.get("min") or total < o["min"]):
        o["min"], o["name"] = total, name[:40]


out = {}
for f in sorted(glob.glob(R + "/course-*.html")):
    slug = os.path.basename(f)[7:-5]
    if slug.split("-")[0] in SKIP_PREF:
        continue
    t = open(f, encoding="utf-8").read()
    if 'play-card-title">午後スルー' not in t and "AFTERNOON THROUGH" not in t:
        continue
    jid = re.search(r"golf-jalan\.net%2Fgc(\d+)", t)
    cid = re.search(r"c_id%252F(\d+)", t)
    d = dict(jid=jid.group(1) if jid else None, cid=cid.group(1) if cid else None,
             pm={"wk": {}, "we": {}}, other={"wk": {}, "we": {}}, jalan_days=0, gora=False)
    if d["jid"]:
        for k in range(14):
            day = JSTART + datetime.timedelta(days=k)
            p = f"{C}/jalan_{d['jid']}_{day:%Y%m%d}.html"
            if not os.path.exists(p):
                continue
            d["jalan_days"] += 1
            h = jf.decode(open(p, "rb").read())
            for r in re.findall(r'<tr data-detail-id="\d+">(.*?)</tr>', h, re.S):
                nm = re.search(r'<a class="planName"[^>]*>\s*(.*?)\s*</a>', r, re.S)
                ymd = re.search(r"ymd=(\d{8})", r)
                tot = re.search(r'class="totalPrice">\(総額([\d,]+)円', r)
                if not nm or not ymd or ymd.group(1) != f"{day:%Y%m%d}":
                    continue
                n = re.sub(r"\s+", " ", nm.group(1))
                if "スルー" not in n or jf.EXCL_NAME.search(n) or re.search(r'<svg class="green">\s*<title>9ホール', r):
                    continue
                we = day.weekday() >= 5 or day.isoformat() in jf.HOLIDAYS
                add(d, "pm" if PM.search(n) else "other", we, int(tot.group(1).replace(",", "")) if tot else None, n, day.isoformat())
    if d["cid"]:
        for p in glob.glob(f"{C}/gora_{d['cid']}_2026*_{GDAY}.html"):
            d["gora"] = True
            _, pl = gf.parse(open(p, "rb").read().decode("euc_jp", errors="replace"))
            for v in pl.values():
                if "スルー" not in v["name"] or v["half"]:
                    continue
                for ds in v["days"]:
                    day = datetime.date.fromisoformat(ds)
                    if GSTART <= day <= GEND:
                        we = day.weekday() >= 5 or ds in gf.HOLIDAYS
                        add(d, "pm" if PM.search(v["name"]) else "other", we, v["total"], v["name"], ds)
    for k in ("pm", "other"):
        for w in ("wk", "we"):
            o = d[k][w]
            d[k][w] = [len(o["days"]), o.get("min"), o.get("name")] if o else [0, None, None]
    out[slug] = d
    print(f"{slug:15} j={d['jid']} c={d['cid']} jd={d['jalan_days']} g={int(d['gora'])} | 午後 平日{d['pm']['wk'][0]} 土日{d['pm']['we'][0]} | 他 平日{d['other']['wk'][0]} 土日{d['other']['we'][0]}",
          "|", d["pm"]["wk"][2] or d["pm"]["we"][2] or d["other"]["wk"][2] or d["other"]["we"][2] or "")
json.dump(out, open(R + "/thru_plans_2026-12.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "courses")
