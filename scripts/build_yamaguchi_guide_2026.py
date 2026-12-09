#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山口のゴルフ場の楽天GORAコースガイド (取得済み scripts/.cache/yamaguchi/g{c_id}.html) から
住所・ホール数・距離・パー・種別・温泉・最寄りIC を抜き出して scripts/.cache/yamaguchi/yamaguchi_rakuten_guide.json に保存する。
読み取り専用 (サイトの HTML は触らない)。2026-12-09
"""
import json, os, re, sys, glob
sys.stdout.reconfigure(encoding="utf-8")
D = "C:/Users/Owner/fukuoka-golf-guide/scripts/.cache/yamaguchi"
res = {}
for f in sorted(glob.glob(os.path.join(D, "g35*.html"))):
    cid = os.path.basename(f)[1:7]
    t = open(f, "rb").read().decode("utf-8", "ignore")
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    name = m.group(1).split("|")[0].strip() if m else ""
    if not name or name.startswith("【楽天GORA】"):
        continue
    kv = {}
    for p in t.split('<div class="info-block"')[1:]:
        s = re.sub(r"\s+", " ", re.sub("<[^>]+>", "|", p[:1500]))
        toks = [x.strip() for x in s.split("|") if x.strip() and not x.strip().startswith("data-v")]
        if len(toks) >= 2 and toks[0] not in kv:
            kv[toks[0]] = toks[1:]
    acc = []
    i = t.find('details-block car')
    if i > 0:
        c = t[i:t.find('</li>', i)]
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c[c.find('details-block-content'):].split('>', 1)[1])).strip()
        acc = [(txt, "")]
    res[cid] = {
        "name": name,
        "addr": " ".join(kv.get("住所", [])[1:3]),
        "holes": (kv.get("ホール数") or [""])[0],
        "yard": (kv.get("距離") or [""])[0],
        "par": (kv.get("パー") or [""])[0],
        "type": (kv.get("種別") or [""])[0],
        "onsen": (kv.get("温泉") or [""])[0],
        "ic": acc[0][0] if acc else "",
    }
json.dump(res, open(os.path.join(D, "yamaguchi_rakuten_guide.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in res.items():
    print(k, v)
