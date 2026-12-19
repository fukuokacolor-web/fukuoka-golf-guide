#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
サイトの A8 リンク (じゃらんゴルフ) の予約先 gcXXXXX を全部洗い出し、予約カレンダーと空きがあるかを調べる (読み取り専用・約1分)。
判定: カレンダーのマス <td class="jsDayPanel の数 (REWRITE_PLAYBOOK 学び9・CLAUDE.md §9.4)。0 なら予約不可の可能性。
Usage: python scripts/check_jalan_slots.py
"""
import collections, glob, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
REPO = "C:/Users/Owner/fukuoka-golf-guide"
pages = collections.defaultdict(set)
for f in glob.glob(REPO + "/*.html"):
    for c in re.findall(r"golf-jalan\.net(?:%252F|%2F)gc(\d{5})", open(f, encoding="utf-8").read()):
        pages[c].add(os.path.basename(f))


def look(g):
    try:
        b = urllib.request.urlopen(urllib.request.Request(f"https://golf-jalan.net/gc{g}/", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        s = b.decode("utf-8", "replace")
    except Exception as e:
        return g, "取得失敗 " + repr(e)[:50], -1, 0
    time.sleep(1.0)
    n = re.search(r"<title>([^<|｜]+)", s)
    return g, n.group(1).strip()[:30] if n else "?", len(re.findall(r'<td class="jsDayPanel', s)), len(re.findall(r'<tr data-detail-id="\d+">', s))


with ThreadPoolExecutor(3) as ex:
    res = list(ex.map(look, sorted(pages)))
print(len(res), "コース")
for g, n, cal, plans in res:
    if cal <= 0:
        print("★ カレンダーなし", g, n, cal, len(pages[g]), "ページ:", sorted(pages[g])[:10])
print("今日のプラン0件 (カレンダーはあり):", [(g, n) for g, n, c, p in res if c > 0 and p == 0])
