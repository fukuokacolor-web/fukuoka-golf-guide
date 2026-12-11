#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山口の個別コースページ用のデータ yamaguchi_courses.json を作る (2026-11-29)。読み取り専用で、HTML は作らない。
  入力 (scripts/.cache/oita/ に保存した取得済みページ):
    じゃらん コース情報 golf-jalan.net/gc{id}/info/ (info{id}.html) → 開場年月日・ラウンドスタイル・練習場・風呂・温泉
    楽天GORA コースガイド booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{id} (g{id}.html) → 住所・ホール数・距離・パー・種別・グリーン・高低差・面積・設計者・コースレート・アクセス・温泉
  温泉は楽天とじゃらんの両方に「温泉あり」のときだけ onsen=True。電話番号は持たない。
Usage: python scripts/build_yamaguchi_course_data_2026.py
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
R0 = "C:/Users/Owner/fukuoka-golf-guide"
C = os.path.join(R0, "scripts", ".cache", "yamaguchi")

COURSES = [  # slug, 名前, 市町, エリア, じゃらん gc, 楽天 c_id
    ("kanmon-kikugawa", "山口レインボーヒルズ 関門菊川ゴルフクラブ", "下関市", "shimonoseki", "02234", "350029"),
    ("toyotako", "山口レインボーヒルズ 豊田湖ゴルフクラブ", "下関市", "shimonoseki", "02235", "350030"),
    ("shimonoseki-golden", "下関ゴールデンゴルフクラブ", "下関市", "shimonoseki", "02201", "350010"),
    ("asa", "厚狭ゴルフ倶楽部", "山陽小野田市", "onoda", "02233", "350001"),
    ("sanyo-green", "山陽グリーンゴルフコース", "山陽小野田市", "onoda", "02232", "350008"),
    ("sanyo-kokusai", "山陽国際ゴルフクラブ", "山陽小野田市", "onoda", "02229", "350009"),
    ("choyo", "朝陽カントリークラブ", "山陽小野田市", "onoda", "02231", "350016"),
    ("president-sanyo", "プレジデントカントリー倶楽部山陽", "山陽小野田市", "onoda", "02230", "350023"),
    ("centralpark", "セントラルパークゴルフ倶楽部", "美祢市", "mine", "02220", "350015"),
    ("lakeswan-mine", "レークスワンカントリー倶楽部 美祢コース", "美祢市", "mine", "02221", "350033"),
    ("island-ube", "アイランドゴルフガーデン宇部", "宇部市", "ube", "02202", "350017"),
    ("ube72", "宇部72カントリークラブ", "山口市", "ube", "02205", "350035"),
    ("sensuibara", "山口レインボーヒルズ 泉水原ゴルフクラブ", "山口市", "ube", "02204", "350031"),
    ("yuda", "湯田カントリークラブ", "山口市", "ube", "02203", "350032"),
]
UBE72_SUBS = [("江畑池コース", "02205", "350035"), ("万年池西コース", "02206", "350006"), ("万年池東コース", "02207", "350007"), ("阿知須コース", "02227", "350005")]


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
    acc = re.findall(r"((?:中国|山陽)自動車道・\S+ \d+km以(?:内|上)|(?:山口宇部(?:有料)?道路|小郡萩道路|広島岩国道路)・\S+ \d+km以(?:内|上))", txt)
    rating = re.search(r"コースレーティング ヤード (\S+) (\S+) ([\d.]+) ([\d,]+)", txt)
    return dict(addr=g(r"住所\s*〒\d{3}-\d{4}\s*山口県\s*(\S+)"), holes=g(r"ホール数\s*(\d+)ホール"), yard=g(r"距離\s*([\d,]+)Y"),
                par=g(r"パー\s*(\d+)"), kind=g(r"種別\s*(\S+)"), onsen=g(r"温泉\s*(\S+)"), greens=g(r"グリーン数\s*(\S+)"), green=g(r"グリーン数\s*\S+\s*グリーン\s*(\S+)"),
                slope=g(r"コース高低差\s*(\S+)"), area=g(r"面積\s*([\d,]+)万m"), design=(re.findall(r"コース\s+[^ ]+\s+設計者\s*(.+?)\s*(?:ドラコン推奨|ニアピン推奨|もっと見る|コースレート)", txt) or [None])[-1],
                access=sorted(set(acc)), rating=(dict(tee=rating.group(2), rate=rating.group(3), yard=rating.group(4)) if rating else None))


out = {}
for slug, name, city, area, jid, cid in COURSES:
    rk = rakuten(cid)
    jinfo = jalan(jid) if jid else {}
    bath = jinfo.get("風呂・温泉") or ""
    onsen = bool(rk["onsen"] and rk["onsen"] not in ("なし", "-") and ("温泉あり" in bath or "温泉。" in bath or "天然" in bath))
    out[slug] = dict(name=name, city=city, area=area, jalan_id=jid, rakuten_cid=cid, addr=f"山口県{rk['addr']}" if rk["addr"] else None,
                     holes=rk["holes"], par=rk["par"], yard=rk["yard"], kind=rk["kind"], greens=rk["greens"], green=rk["green"],
                     slope=rk["slope"], area_m2=rk["area"], design=rk["design"], rating=rk["rating"], access=rk["access"],
                     open=jinfo.get("開場年月日") or None, round_style=jinfo.get("ラウンドスタイル") or None, practice=jinfo.get("練習場") or None,
                     bath=bath or None, onsen=onsen, verified=[],
                     sources=dict(jalan=(f"https://golf-jalan.net/gc{jid}/info/" if jid else None),
                                  rakuten=f"https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/{cid}"),
                     checked="2026-12-11")
    if slug == "ube72":  # 4コース (各18H) の1クラブ。コース別のデータを subs に持つ
        out[slug]["holes"] = "72"; out[slug]["par"] = None; out[slug]["yard"] = None; out[slug]["rating"] = None
        out[slug]["design"] = None; out[slug]["open"] = None  # じゃらん/楽天の値は江畑池コースのもので、クラブ全体のものではない
        out[slug]["subs"] = [dict(name=n, jalan_id=j, rakuten_cid=c, **{k: rakuten(c)[k] for k in ("holes", "par", "yard", "kind", "green", "rating")}) for n, j, c in UBE72_SUBS]
    if out[slug]["open"] in ("なし", "-"):
        out[slug]["open"] = None
    if slug == "sanyo-kokusai":  # じゃらんの文をそのまま出さず、書いてある事実だけ
        out[slug]["bath"] = "大浴場あり（温泉ではない）・お風呂から関門海峡が見える"
    o = out[slug]
    print(slug, o["addr"], o["holes"], o["par"], o["yard"], o["kind"], o["green"], o["design"], o["open"], o["access"], o["rating"], o["onsen"], o["bath"], o["practice"], o["round_style"])
json.dump({"_meta": {"created": "2026-12-11", "note": "山口の個別コースページ用。じゃらん・楽天GORAのコース情報から作成。course_data.json とは別管理。"},
           "courses": out}, open(os.path.join(R0, "yamaguchi_courses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote yamaguchi_courses.json", len(out))
