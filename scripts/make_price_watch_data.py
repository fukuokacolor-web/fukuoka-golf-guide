#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_price_watch.py 用のデータ3つを作る (毎月・近県に山口を含む)。
  price_watch_YYYY-MM.json       福岡県: scripts/.cache/jalan_floor.json (jalan_floor.py の結果・税込総額)。前回値 = 前月の JSON の wk/we
  price_watch_near_YYYY-MM.json  近県: 公開中の course-{saga,oita,kumamoto,yamaguchi}-* の料金カード。前回値 = 前月の JSON
                                 (山口の 2026-12 分は price_watch_near_yamaguchi_2026-12.json = 12/9 確認の値)
  price_watch_config_YYYY-MM.json 日付など
手順 (月初・オーナーの「料金反映して」のあと): jalan_floor.py (福岡33) → コースページ反映 → 近県の builder 9本 --apply → これ --apply → build_price_watch.py --month YYYY-MM --apply
Usage: python scripts/make_price_watch_data.py --month YYYY-MM [--out-dir DIR] [--apply] / --yamaguchi-baseline (初回だけ)
"""
import datetime, glob, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = "C:/Users/Owner/fukuoka-golf-guide"
APPLY = "--apply" in sys.argv
OUTD = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else REPO
PREF = {"saga": "佐賀", "oita": "大分", "kumamoto": "熊本", "yamaguchi": "山口"}
SKIP = {"trial-minamiaso"}  # 阿蘇は福岡から離れるので近県の一覧に入れない (kumamoto-from-fukuoka と同じ方針)
CARD = re.compile(r'<div class="lbl">(平日|土日祝)の最安[^<]*</div><div class="val">([^<]*)</div><div class="sub">([^<]*)</div>')
CHECKED = re.compile(r"(20\d\d)年(\d+)月(\d+)日確認")
load = lambda f: json.load(open(os.path.join(REPO, f), encoding="utf-8"))
iso = lambda d: d.isoformat()
jd = lambda s: f"{int(s[5:7])}月{int(s[8:])}日"


def near(keys):
    rows = []
    for key in keys:
        courses = load(f"{key}_courses.json")["courses"]
        for f in sorted(glob.glob(os.path.join(REPO, f"course-{key}-*.html"))):
            fn = os.path.basename(f); slug = fn[len(f"course-{key}-"):-5]
            if slug in SKIP:
                continue
            if slug not in courses:
                print("  JSON に無いので飛ばす:", fn); continue
            s, c = open(f, encoding="utf-8").read(), courses[slug]
            d = {}
            for kind, val, sub in CARD.findall(s):
                n, src = re.search(r"¥([\d,]+)", val), re.search(r"(じゃらん|楽天)", sub)
                d[kind] = (int(n.group(1).replace(",", "")) if n else None, src.group(1) if src else None)
            assert "平日" in d, fn
            chk = sorted({"%04d-%02d-%02d" % tuple(map(int, m)) for m in CHECKED.findall(s)})
            par, holes = re.search(r"\d+", str(c.get("par") or 72)), re.search(r"\d+", str(c.get("holes") or 18))
            rows.append(dict(slug=slug, file=fn, name=re.search(r"<title>([^｜<]+)", s).group(1).strip(), pref=PREF[key], city=c.get("city"),
                             holes=int(holes.group()), par=int(par.group()), wk=d["平日"][0], wk_src=d["平日"][1],
                             we=d.get("土日祝", (None, None))[0], we_src=d.get("土日祝", (None, None))[1], page_checked=chk[-1] if chk else None))
    return rows


def dump(name, obj):
    if APPLY:
        open(os.path.join(OUTD, name), "w", encoding="utf-8", newline="\n").write(json.dumps(obj, ensure_ascii=False, indent=1))
    print("wrote" if APPLY else "[dry-run]", name, len(obj))


if "--yamaguchi-baseline" in sys.argv:
    rows = near(["yamaguchi"])
    for r in rows:
        print(r["name"], r["city"], r["holes"], r["par"], r["wk"], r["we"], r["page_checked"])
    dump("price_watch_near_yamaguchi_2026-12.json", rows)
    sys.exit()

MONTH = sys.argv[sys.argv.index("--month") + 1]
y, m = int(MONTH[:4]), int(MONTH[5:])
PREVM = f"{y - (m == 1)}-{12 if m == 1 else m - 1:02d}"
prev, pcfg = load(f"price_watch_{PREVM}.json"), load(f"price_watch_config_{PREVM}.json")
jid = {c["file"].replace("course-", ""): c["jalan_id"] for c in load("jalan_golf_mapping.json")["courses"]}
cache = load("scripts/.cache/jalan_floor.json")
rows, checks = [], set()
for p in prev:
    r = cache.get(str(jid.get(p["slug"])))
    if not r:
        sys.exit(f"jalan_floor.json に {p['slug']} が無い → jalan_floor.py を先に回す")
    wk, we = (r.get("weekday") or {}).get("total"), (r.get("weekend") or {}).get("total")
    checks.add((r["checked"], r["period"]))
    if not wk:
        print("★ 平日の値なし → 表から外す (予約できなくなった可能性・要確認):", p["name"]); continue
    rows.append(dict(p, old_wk=p["wk"], old_we=p["we"], wk=wk, we=we, days=r["days_with_plans"], wk_date=None, we_date=None))
if len(checks) != 1:
    print("★ 取得日がそろっていない:", sorted(checks))
chk, period = sorted(checks)[-1]
if "--out-dir" not in sys.argv:
    assert chk[:7] == MONTH and len(checks) == 1, "今月の jalan_floor の値ではない"
pn = {(r["pref"], r["slug"]): r for r in load(f"price_watch_near_{PREVM}.json")}
pnc = pcfg["near_checked"]
txt = f"{'・'.join(pcfg['near_prefs'])}は{jd(pnc)}"
if "山口" not in pcfg["near_prefs"]:
    base = load("price_watch_near_yamaguchi_2026-12.json")
    pn.update({(r["pref"], r["slug"]): r for r in base})
    txt += f"・山口は{jd(base[0]['page_checked'])}"
nrows = near(list(PREF))
for r in nrows:
    o = pn.get((r["pref"], r["slug"]), {})
    r.update(old_wk=o.get("wk"), old_we=o.get("we"))
nchk = sorted({r["page_checked"] for r in nrows})
if len(nchk) != 1:
    print("★ 近県ページの確認日がそろっていない (builder を全部 --apply したか確認):", nchk)
    assert "--out-dir" in sys.argv
drop = [r["name"] for r in nrows if not r["wk"]]
if drop:
    print("★ 平日の値なし → 表から外す:", drop)
nrows = [r for r in nrows if r["wk"]]
nc = datetime.date.fromisoformat(nchk[-1]); D = datetime.timedelta
cfg = dict(checked=chk, modified=iso(datetime.date.today()), period=period.split("/"), prev_checked=pcfg["checked"], prev_from=pcfg["period"][0],
           near_checked=iso(nc), near_period=[iso(nc + D(1)), iso(nc + D(14))], near_prefs=list(PREF.values()), near_prev_text=txt)
if any(cache[str(jid[p["slug"]])].get("newyear_excluded") for p in prev if str(jid.get(p["slug"])) in cache):
    cfg["newyear_excluded"] = True  # clean_newyear_floor.py を通した値
if MONTH == "2027-01":
    cfg["notes"] = ['伊都ゴルフ倶楽部の1月の最安は、クラブハウス（ロッカー・風呂・レストラン）を使えないプランです。前回とは条件が違います。']
print(cfg)
dump(f"price_watch_{MONTH}.json", rows); dump(f"price_watch_near_{MONTH}.json", nrows); dump(f"price_watch_config_{MONTH}.json", cfg)
