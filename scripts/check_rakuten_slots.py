#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
サイトの HTML に載っている楽天GORA の予約先 (c_id) を全部洗い出し、予約できる枠が出ているかを調べる (読み取り専用・約1〜2分)。
今月と来月のカレンダーを見て、両方とも「現在公開中の枠が無いか、売り切れ」のコースを、ボタンのあるページと一緒に出す。
Usage: python scripts/check_rakuten_slots.py
"""
import collections, datetime, glob, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
REPO = "C:/Users/Owner/fukuoka-golf-guide"
pages = collections.defaultdict(set)
for f in glob.glob(REPO + "/*.html"):
    for c in re.findall(r"c_id(?:%252F|%2F|/)(\d+)", open(f, encoding="utf-8").read()):
        pages[c].add(os.path.basename(f))
t = datetime.date.today()
months = [(t.year, t.month), (t.year + t.month // 12, t.month % 12 + 1)]


def look(cid):
    out = []
    name = "?"
    for y, m in months:
        u = f"https://search.gora.golf.rakuten.co.jp/cal/disp/c_id/{cid}/select_year/{y}/select_month/{m}/no_cache/1"
        try:
            s = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("euc_jp", "replace")
        except Exception as e:
            out.append("取得失敗 " + repr(e)[:40]); continue
        n = re.search(r"<title>(.*?)(?:の予約カレンダー|</title>)", s, re.S)
        name = n.group(1).strip() if n else name
        x = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", s, flags=re.S)
        out.append("枠なし" if "現在公開中の枠が無いか、売り切れ" in x else f"表示あり({len(s) // 1000}KB)")
        time.sleep(0.8)
        if out[-1].startswith("表示"):
            break
    return cid, name, out


with ThreadPoolExecutor(3) as ex:
    res = list(ex.map(look, sorted(pages)))
bad = [r for r in res if not any(s.startswith("表示") for s in r[2])]
print(len(res), "コース / 今月は枠なし・来月あり:", [(r[0], r[1]) for r in res if r not in bad and len(r[2]) > 1])
for cid, name, st in bad:
    print("★", cid, name, st, len(pages[cid]), "ページ:", sorted(pages[cid])[:12])
small = sorted(((int(re.search(r"\((\d+)KB", s).group(1)), r[0], r[1]) for r in res for s in r[2] if s.startswith("表示")))[:8]
print("表示ありで小さい順 (枠が少ない可能性):", small)
