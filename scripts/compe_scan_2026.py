#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
福岡のコース (course-*.html のうち佐賀・大分・熊本・quiz を除く50) のコンペ向け情報を集める (読み取り専用・2026-11-29)。
  じゃらん: 直近14日の各日の予約ページ (jalan_floor.py と同じキャッシュ) から、名前に「コンペ」を含むプラン (「コンペなし」「コンペ不可」は除く)
           → プラン名・料金 (税込総額)・日付。コース情報 /info/ の「コンペルーム」。
  楽天GORA: コースガイドの「コンペルーム」(例: 4室（最大80名収容）)。
  結果: scripts/.cache/compe_scan.json
Usage: python scripts/compe_scan_2026.py [--days 14]
"""
import datetime, glob, json, os, re, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))
import jalan_floor as JFm

R0 = "C:/Users/Owner/fukuoka-golf-guide"
C = os.path.join(R0, "scripts", ".cache", "compe")
os.makedirs(C, exist_ok=True)
UA = JFm.UA
DAYS = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 14
NG = re.compile(r"コンペ(?:なし|無し|不可|お断り|NG|利用不可)|コンペ以外")


def get(url, path):
    if not os.path.exists(path) or os.path.getsize(path) < 5000:
        subprocess.run(["curl", "-sL", "-A", UA, "-o", path, url], check=False)
        time.sleep(1.0)
    b = open(path, "rb").read()
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp932", "ignore")


def jalan_info(jid):
    t = get(f"https://golf-jalan.net/gc{jid}/info/", os.path.join(C, f"info{jid}.html"))
    pairs = re.findall(r'<div class="title">\s*(.*?)\s*</div>\s*<div class="data">\s*(.*?)\s*</div>', t, re.S)
    d = {re.sub(r"<[^>]+>|\s", "", k): re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", v)).replace("&nbsp;", " ").strip() for k, v in pairs}
    return {k: d.get(k) for k in ("コンペルーム", "レストラン", "風呂・温泉", "ラウンドスタイル", "住所")}


def rakuten_room(cid):
    t = get(f"https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{cid}", os.path.join(C, f"g{cid}.html"))
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", t, flags=re.S)))
    m = re.search(r"コンペルーム\s+(.{1,40}?)\s+(?:宅配便|レンタル|宿泊|もっと見る)", txt)
    return m.group(1).strip() if m else None


def compe_plans(jid):
    out = []
    start = datetime.date.today() + datetime.timedelta(days=1)
    for k in range(DAYS):
        d = start + datetime.timedelta(days=k)
        t = JFm.fetch(jid, d)
        for r in re.findall(r'<tr data-detail-id="\d+">(.*?)</tr>', t, re.S):
            nm = re.search(r'<a class="planName"[^>]*>\s*(.*?)\s*</a>', r, re.S)
            tot = re.search(r'class="totalPrice">\(総額([\d,]+)円', r)
            ymd = re.search(r"ymd=(\d{8})", r)
            if not (nm and tot and ymd) or ymd.group(1) != f"{d:%Y%m%d}":
                continue
            n = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", nm.group(1))).strip()
            if "コンペ" in n and not NG.search(n):
                out.append(dict(name=n, total=int(tot.group(1).replace(",", "")), ymd=ymd.group(1),
                                weekend=d.weekday() >= 5 or d.isoformat() in JFm.HOLIDAYS))
    return out


courses = []
for f in sorted(glob.glob(os.path.join(R0, "course-*.html"))):
    slug = os.path.basename(f)[7:-5]
    if slug == "quiz" or slug.startswith(("saga-", "oita-", "kumamoto-")):
        continue
    b = open(f, encoding="utf-8", errors="ignore").read()
    name = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", b, re.S).group(1)).strip()
    jid = re.search(r"golf-jalan\.net%2Fgc(\d{5})", b)
    cid = re.search(r"c_id%252F(\d+)", b)
    courses.append((slug, name, jid.group(1) if jid else None, cid.group(1) if cid else None))
print(len(courses), "courses")
res = {}
for slug, name, jid, cid in courses:
    r = dict(name=name, jalan_id=jid, rakuten_cid=cid)
    if jid:
        r["jalan_info"] = jalan_info(jid)
        r["compe_plans"] = compe_plans(jid)
    if cid:
        r["rakuten_room"] = rakuten_room(cid)
    res[slug] = r
    ps = r.get("compe_plans") or []
    print(slug, name[:16], jid, cid, "| J:", (r.get("jalan_info") or {}).get("コンペルーム"), "| R:", r.get("rakuten_room"), "| plans", len(ps),
          (min(p["total"] for p in ps) if ps else ""), flush=True)
    json.dump(dict(checked=datetime.date.today().isoformat(), days=DAYS, courses=res),
              open(os.path.join(R0, "scripts", ".cache", "compe_scan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done")
