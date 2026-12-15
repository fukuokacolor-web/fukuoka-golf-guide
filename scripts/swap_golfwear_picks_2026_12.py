#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
golf-wear「運営者が選んだ、冬のおすすめ6点」の商品リンクを差し替える (期限つきの宣伝文句が商品名に入ったものを、同じ型番の別の店へ)。
  2026-12-15: アディダス コードカオス25 ボア (アルペン「12/15 限定★…」→ F-NET GOLF) / オークリー FOA409530 (有賀園「30％OFF 特価」→ Victoria Golf)。
新しいコードは A8 の楽天商品リンク作成で作り、<DIR>/<key>.html に保存しておく (key は golfwear_picks_2026_12.json と同じ)。コードは改変しない。
冪等 (差し替え済みなら already)・--dry-run・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/swap_golfwear_picks_2026_12.py <DIR> [--dry-run]
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
DIR = [a for a in sys.argv[1:] if not a.startswith("--")][0]
LABELS = {"5_oakley_hoodie": "フード付きの防寒アウター（オークリー）"}  # 店の商品名に合わせて見出しも直すもの


def norm(s):
    return s.replace("\r\n", "\n").strip()


for root in ROOTS:
    jp, hp = f"{root}/golfwear_picks_2026_12.json", f"{root}/golf-wear.html"
    data = json.load(open(jp, encoding="utf-8"))
    t = t0 = open(hp, "rb").read().decode("utf-8")
    crlf = "\r\n" in t
    for it in data["items"]:
        f = f"{DIR}/{it['key']}.html"
        if not os.path.exists(f):
            continue
        new = norm(open(f, encoding="utf-8-sig").read())
        old = norm(it["code"])
        if new == old:
            print(root, it["key"], "already")
            continue
        assert "a8mat=4B1D5J" in new and "128x128" in new and "限定" not in new and "OFF" not in new
        label = LABELS.get(it["key"], it["label"])
        o = f">{it['label']}</div>" + old
        n = f">{label}</div>" + new
        if crlf:
            n = n.replace("\n", "\r\n")
        cand = [x for x in (it["code"], old, old.replace("\n", "\r\n")) if f">{it['label']}</div>" + x in t]
        assert cand, it["key"]
        o = f">{it['label']}</div>" + cand[0]
        assert t.count(o) == 1, (it["key"], t.count(o))
        t = t.replace(o, n)
        it["code"], it["label"] = new, label
        print(root, it["key"], "[dry-run] would swap" if DRY else "swapped")
    assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7") and "\r\r\n" not in t
    if not DRY and t != t0:
        open(hp, "wb").write(t.encode("utf-8"))
        open(jp, "w", encoding="utf-8", newline="\n").write(json.dumps(data, ensure_ascii=False, indent=1))
