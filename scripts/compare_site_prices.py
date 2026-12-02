#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
読み取り専用: コースページに出している じゃらん料金 (平日・土日祝カード = 税込総額) と、
scripts/.cache/jalan_floor.json の最新取得値 (weekday.total / weekend.total) を並べて差分を出す。
月初の料金点検タスク用 (2026-12-02〜。旧 build_price_audit.py / fix_booking_price_tags.py はプラン料金基準で使わない)。
Usage: python scripts/compare_site_prices.py [YYYY-MM-DD]   # 日付を渡すとその日に取得したデータだけ比べる
"""
import json, re, os, sys
sys.stdout.reconfigure(encoding="utf-8")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAY = sys.argv[1] if len(sys.argv) > 1 else None
F = json.load(open(f"{REPO}/scripts/.cache/jalan_floor.json", encoding="utf-8"))
M = json.load(open(f"{REPO}/jalan_golf_mapping.json", encoding="utf-8"))["courses"]

def card(s, name):
    m = re.search(r'<div class="price-card-name">' + re.escape(name) + r'</div>.*?<div class="price-amount"[^>]*>(.*?)</div>', s, re.S)
    if not m: return None
    t = re.sub("<[^>]+>", "", m.group(1)); n = re.search(r"¥([\d,]+)", t)
    return int(n.group(1).replace(",", "")) if n else t.strip()

rows = []
for c in M:
    f = f"{REPO}/{c['file']}.html"; r = F.get(c.get("jalan_id") or "", {})
    if not os.path.exists(f) or not r or (DAY and r.get("checked") != DAY): continue
    s = open(f, encoding="utf-8").read()
    if "じゃらんゴルフの18ホール最安" not in s: continue
    wk = (r.get("weekday") or {}).get("total"); we = (r.get("weekend") or {}).get("total")
    ow, oe = card(s, "平日"), card(s, "土日祝")
    oe = oe if isinstance(oe, int) else None  # 「予約サイトで確認」= 販売なし
    d = (wk - ow) if isinstance(ow, int) and wk else None
    rows.append((abs(d or 0), c["file"], ow, wk, oe, we, r.get("days_with_plans"), r.get("checked")))
for _, f, ow, wk, oe, we, days, chk in sorted(rows, reverse=True):
    flag = "" if (ow == wk and oe == we) else "  ← 変更"
    print(f"{f:24} 平日 {ow} → {wk} / 土日祝 {oe} → {we}  日数={days} ({chk}){flag}")
print(f"{len(rows)} コース / 変更 {sum(1 for r in rows if not (r[2]==r[3] and r[4]==r[5]))}")
