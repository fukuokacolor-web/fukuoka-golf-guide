#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fees.html の料金比較表 (JS の COURSES)・料金の目安欄 (中央値)・FAQ・確認日を、12/2 のじゃらん (jalan_floor.json) で更新する (2026-12-03)。
  表のデータの作り方は rebuild_fees_table_2026_10.py の courses() をそのまま使う (名前・所在地は各コースページ・予約できないコースは金額なし)。
  10月版は2回目以降 COURSES しか更新しない作りだったので、目安欄の中央値・FAQ・確認日 (10/24) が古いまま残っていた → ここでまとめて更新。
来月は CHECKED を書き換えて実行 (前回の日付は OLD に)。冪等・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/rebuild_fees_table_2026_12.py [--apply]
"""
import importlib.util, json, os, re, statistics, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
CHECKED = {"ja": "2026年12月2日確認", "en": "checked Dec 2, 2026", "ko": "2026년 12월 2일 확인", "js": "2026-12-02 確認"}
OLD = {"ja": "2026年10月24日確認", "en": "checked Oct 24, 2026", "ko": "2026년 10월 24일 확인", "js": "2026-10-24 確認"}

spec = importlib.util.spec_from_file_location("fees10", os.path.join(ROOTS[0], "scripts/rebuild_fees_table_2026_10.py"))
fees10 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fees10)
fees10.AREA["嘉穂郡桂川町"] = ("Keisen", "게이센정")  # 麻生飯塚の所在地 (11月に飯塚市から訂正)
fees10.AREA["北九州市八幡東区"] = ("Kitakyushu (Yahatahigashi)", "기타큐슈시 야하타히가시구")  # 九州GC八幡 (11月に訂正)


class _Glob:  # 表は福岡の50コースだけ (佐賀・大分・熊本のコースページは別の表)
    @staticmethod
    def glob(pat):
        import glob as g
        return [f for f in g.glob(pat) if not re.match(r"course-(saga|oita|kumamoto)-", os.path.basename(f))]


fees10.glob = _Glob

data = fees10.courses()
ok = [c for c in data if c["st"] == "ok"]
wk = [c["wd_lo"] for c in ok]
we = [c["we_lo"] for c in ok if c["we_lo"]]
q = lambda a: statistics.quantiles(a, n=4)
r100 = lambda v: int(round(v / 100.0) * 100)
yen = lambda v: f"¥{r100(v):,}"
wkm, wkq, wem, weq = statistics.median(wk), q(wk), statistics.median(we), q(we)
NOTE = {"ja": (f"中央値 {yen(wkm)}／半数が{yen(wkq[0])}〜{yen(wkq[2])}", f"中央値 {yen(wem)}／半数が{yen(weq[0])}〜{yen(weq[2])}"),
        "en": (f"Median {yen(wkm)} / half of courses {yen(wkq[0])}–{yen(wkq[2])}", f"Median {yen(wem)} / half of courses {yen(weq[0])}–{yen(weq[2])}"),
        "ko": (f"중앙값 {yen(wkm)} / 절반이 {yen(wkq[0])}〜{yen(wkq[2])}", f"중앙값 {yen(wem)} / 절반이 {yen(weq[0])}〜{yen(weq[2])}")}
FAQ = (f'"text": "じゃらんの総額で比べると、平日の最安の中央値は{yen(wkm)}（半数のコースが{yen(wkq[0])}〜{yen(wkq[2])}）、'
       f'土日祝は{yen(wem)}（{yen(weq[0])}〜{yen(weq[2])}）でした（{len(ok)}コース・{CHECKED["ja"]}）。')
print(f"courses={len(data)} ok={len(ok)} 土日祝あり={len(we)} | 平日 中央値 {yen(wkm)} 半数 {yen(wkq[0])}-{yen(wkq[2])} | 土日祝 中央値 {yen(wem)} 半数 {yen(weq[0])}-{yen(weq[2])}")

for root in ROOTS:
    p = os.path.join(root, "fees.html")
    src = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in src else "\n"
    s = src.replace("\r\n", "\n")
    st = {}
    s, st["courses"] = re.subn(r"  var COURSES = \[.*?\];\n", lambda m: "  var COURSES = " + json.dumps(data, ensure_ascii=False) + ";\n", s, count=1, flags=re.S)
    for k in ("ja", "en", "ko", "js"):
        st[k] = s.count(OLD[k])
        s = s.replace(OLD[k], CHECKED[k])
    langs = iter(("ja", "en", "ko"))

    def box(m):
        L = next(langs)
        return (m.group(1) + yen(wkm) + m.group(2) + NOTE[L][0] + m.group(3) + yen(wem) + m.group(4) + NOTE[L][1] + m.group(5))
    s, st["box"] = re.subn(r'(<div class="price-box weekday">.*?<div class="price">)[^<]*(</div>\s*<div class="note">)[^<]*(</div>.*?<div class="price-box weekend">.*?<div class="price">)[^<]*(</div>\s*<div class="note">)[^<]*(</div>)', box, s, flags=re.S)
    s, st["faq"] = re.subn(r'"text": "じゃらんの総額で比べると、平日の最安の中央値は.*?でした（\d+コース・[^）]*）。', lambda m: FAQ, s)
    s, st["count"] = re.subn(r"じゃらんで予約できる\d+コースの", f"じゃらんで予約できる{len(ok)}コースの", s)
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        json.loads(b)
    out = s.replace("\n", nl)
    assert out.count("G-PENH0Z4VT7") == src.count("G-PENH0Z4VT7")
    left = re.findall(r".{20}(?:10月24日|Oct 24|10월 24일|10-24).{10}", out)
    print(root[-6:], st, "変更なし" if out == src else "変更あり", "残り", left)
    if APPLY and out != src:
        open(p, "w", encoding="utf-8", newline="").write(out)
print("APPLIED" if APPLY else "DRY-RUN")
