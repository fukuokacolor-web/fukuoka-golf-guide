#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大分の個別コースページ用のデータ oita_courses.json を作る (2026-11-29)。読み取り専用で、HTML は作らない。
  入力 (scripts/.cache/oita/ に保存した取得済みページ):
    じゃらん コース情報 golf-jalan.net/gc{id}/info/ (info{id}.html) → 開場年月日・ラウンドスタイル・練習場・風呂・温泉
    楽天GORA コースガイド booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{id} (g{id}.html) → 住所・ホール数・距離・パー・種別・グリーン・高低差・面積・設計者・コースレート・アクセス・温泉
  温泉は楽天とじゃらんの両方に「温泉あり」のときだけ onsen=True。電話番号は持たない。
Usage: python scripts/build_oita_course_data_2026.py
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
R0 = "C:/Users/Owner/fukuoka-golf-guide"
C = os.path.join(R0, "scripts", ".cache", "oita")

COURSES = [  # slug, 名前, 市町, エリア, じゃらん gc, 楽天 c_id
    ("amagase", "天瀬温泉カントリークラブ", "日田市", "hita", "02477", "440001"),
    ("laurel-hita", "ローレル日田カントリークラブ", "日田市", "hita", "02466", "440025"),
    ("nakatsu", "中津カントリークラブ", "中津市", "nakatsu", "02465", "440014"),
    ("jyoujima", "城島高原ゴルフクラブ", "別府市", "beppu", "02463", "440011"),
    ("ougiyama", "別府扇山ゴルフ倶楽部", "別府市", "beppu", "02464", "440019"),
    ("yufukogen", "湯布高原ゴルフクラブ", "由布市", "beppu", "02474", "440024"),
    ("beppunomori", "別府の森ゴルフ倶楽部", "別府市", "beppu", "02462", "440021"),
    ("beppu", "別府ゴルフ倶楽部", "杵築市", "beppu", "02470", "440020"),
    ("sunnyhill", "大分サニーヒルゴルフ倶楽部", "由布市", "beppu", "02472", "440005"),
    ("kuju", "久住高原ゴルフ倶楽部", "竹田市", "kuju", "02476", "440013"),
]


def jalan(gid):
    t = open(os.path.join(C, f"info{gid}.html"), "rb").read()
    try:
        t = t.decode("utf-8")
    except UnicodeDecodeError:
        t = t.decode("cp932", "ignore")
    pairs = re.findall(r'<div class="title">\s*(.*?)\s*</div>\s*<div class="data">\s*(.*?)\s*</div>', t, re.S)
    clean = lambda v: re.sub(r"\s+", " ", re.sub(r"<br\s*/?>", " / ", re.sub(r"<(?!br)[^>]+>", "", v))).strip()
    return {re.sub(r"<[^>]+>|\s", "", k): clean(v) for k, v in pairs}


def rakuten(cid):
    t = open(os.path.join(C, f"g{cid}.html"), "rb").read().decode("utf-8", "replace")
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", t, flags=re.S)))
    g = lambda p: (re.search(p, txt).group(1).strip() if re.search(p, txt) else None)
    acc = re.findall(r"((?:大分|東九州|九州)自動車道・\S+ \d+km以(?:内|上)|宇佐別府道路・\S+ \d+km以(?:内|上))", txt)
    rating = re.search(r"コースレーティング ヤード (\S+) (\S+) ([\d.]+) ([\d,]+)", txt)
    return dict(addr=g(r"住所\s*〒\d{3}-\d{4}\s*大分県\s*(\S+)"), holes=g(r"ホール数\s*(\d+)ホール"), yard=g(r"距離\s*([\d,]+)Y"),
                par=g(r"パー\s*(\d+)"), kind=g(r"種別\s*(\S+)"), onsen=g(r"温泉\s*(\S+)"), greens=g(r"グリーン数\s*(\S+)"), green=g(r"グリーン数\s*\S+\s*グリーン\s*(\S+)"),
                slope=g(r"コース高低差\s*(\S+)"), area=g(r"面積\s*([\d,]+)万m"), design=(re.findall(r"コース\s+[^ ]+\s+設計者\s*(.+?)\s*(?:ドラコン推奨|ニアピン推奨|もっと見る|コースレート)", txt) or [None])[-1],
                access=sorted(set(acc)), rating=(dict(tee=rating.group(2), rate=rating.group(3), yard=rating.group(4)) if rating else None))


out = {}
for slug, name, city, area, jid, cid in COURSES:
    rk = rakuten(cid)
    jinfo = jalan(jid)
    bath = jinfo.get("風呂・温泉") or ""
    onsen = bool(rk["onsen"] and rk["onsen"] not in ("なし", "-") and ("温泉あり" in bath or "温泉。" in bath or "天然" in bath))
    out[slug] = dict(name=name, city=city, area=area, jalan_id=jid, rakuten_cid=cid, addr=f"大分県{rk['addr']}" if rk["addr"] else None,
                     holes=rk["holes"], par=rk["par"], yard=rk["yard"], kind=rk["kind"], greens=rk["greens"], green=rk["green"],
                     slope=rk["slope"], area_m2=rk["area"], design=rk["design"], rating=rk["rating"], access=rk["access"],
                     open=jinfo.get("開場年月日") or None, round_style=jinfo.get("ラウンドスタイル") or None, practice=jinfo.get("練習場") or None,
                     bath=bath or None, onsen=onsen, verified=[],
                     sources=dict(jalan=f"https://golf-jalan.net/gc{jid}/info/",
                                  rakuten=f"https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{cid}"),
                     checked="2026-11-29")
    o = out[slug]
    print(slug, o["addr"], o["holes"], o["par"], o["yard"], o["kind"], o["green"], o["design"], o["open"], o["access"], o["rating"], o["onsen"], o["bath"], o["practice"], o["round_style"])
json.dump({"_meta": {"created": "2026-11-29", "note": "大分の個別コースページ用。じゃらん・楽天GORAのコース情報から作成。course_data.json とは別管理。"},
           "courses": out}, open(os.path.join(R0, "oita_courses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote oita_courses.json", len(out))
