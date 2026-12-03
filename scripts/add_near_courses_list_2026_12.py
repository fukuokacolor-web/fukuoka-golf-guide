#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
トップページ (index.html の JA) の「福岡のゴルフ場 全50コース一覧」の直後に、
「福岡から行ける 佐賀・大分・熊本のゴルフ場 29コース一覧」を足す (2026-12-03・オーナー指示)。
  コース名と市町村は各県のデータ (saga_courses.json / oita_courses.json / kumamoto_courses.json・予約サイトと公式で確認済み) と
  各コースページの <title> から。県の見出しは近県のまとめページ (saga-near-fukuoka / oita-from-fukuoka / kumamoto-from-fukuoka) へ。
冪等 (MARKER)・JA のみ・改行コードはファイルに合わせる・両ディレクトリ。
Usage: python scripts/add_near_courses_list_2026_12.py [--apply]
"""
import glob, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "near-courses-list-v1"
PREFS = [("saga", "佐賀", "saga-near-fukuoka.html", "saga_courses.json"),
         ("oita", "大分", "oita-from-fukuoka.html", "oita_courses.json"),
         ("kumamoto", "熊本", "kumamoto-from-fukuoka.html", "kumamoto_courses.json")]
R0 = ROOTS[0]


def courses(key, cj):
    data = json.load(open(os.path.join(R0, cj), encoding="utf-8"))["courses"]
    out = []
    for slug, c in data.items():
        f = f"course-{key}-{slug}.html"
        p = os.path.join(R0, f)
        assert os.path.exists(p), f
        name = re.search(r"<title>([^｜<]+)", open(p, encoding="utf-8").read()).group(1).strip()
        name = re.sub(r"（旧[^）]*）", "", name)  # 見出しを短く (旧名はコースページにある)
        city = c.get("city") or ""
        out.append((f, name, city))
    return out


def block():
    total = 0
    cols = []
    for key, pref, hub, cj in PREFS:
        cs = courses(key, cj)
        total += len(cs)
        col = ['          <div>',
               f'            <h4 style="font-size:14px;margin:0 0 8px;padding-bottom:6px;border-bottom:2px solid var(--fairway);"><a href="{hub}" style="color:var(--forest);text-decoration:none;">{pref}（{len(cs)}）→</a></h4>',
               '            <ul style="list-style:none;margin:0;padding:0;font-size:13.5px;line-height:1.5;">']
        for f, name, city in cs:
            col.append(f'              <li style="padding:5px 0;border-bottom:1px dashed var(--line);"><a href="{f}" style="color:var(--ink);text-decoration:none;">{name}</a> <span style="color:var(--ink-soft);font-size:11.5px;">{city}</span></li>')
        col += ['            </ul>', '          </div>']
        cols += col
    out = [f'<!-- {MARKER} -->',
           '      <div id="near-courses-ja" style="margin-top:24px;background:#fff;border:1px solid var(--line);border-radius:var(--radius-md);padding:24px 20px;">',
           f'        <h3 style="font-family:var(--serif);font-size:20px;color:var(--forest-deep);margin:0 0 6px;">福岡から行ける 佐賀・大分・熊本のゴルフ場 {total}コース</h3>',
           '        <p style="font-size:13px;color:var(--ink-soft);margin:0 0 18px;line-height:1.7;">福岡から車で行ける近県のゴルフ場です。県名から、福岡からの行き方と料金をまとめたページへ。コース名から各コースのページへ進めます。</p>',
           '        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px 28px;">']
    out += cols
    out += ['        </div>',
            '        <p style="font-size:12.5px;margin:16px 0 0;"><a href="price-watch.html#near" style="color:var(--orange-deep);">佐賀・大分・熊本の料金相場を県ごとに比べる →</a></p>',
            '      </div>']
    return "\n".join(out) + "\n", total


ANCHOR = '料金比較表）→</a></p>'
for root in ROOTS:
    p = f"{root}/index.html"
    t = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    if MARKER in t:
        print(root[-6:], "already"); continue
    i = t.find("<!-- all-courses-list-v1 -->")
    a = t.find(ANCHOR, i) if i > 0 else -1
    end = nl + "      </div>" + nl
    if a < 0 or t.find(end, a) != a + len(ANCHOR):
        print(root[-6:], "no_match"); continue
    k = a + len(ANCHOR) + len(end)
    b, total = block()
    new = t[:k] + b.replace("\n", nl) + t[k:]
    assert new.count("G-PENH0Z4VT7") == t.count("G-PENH0Z4VT7")
    print(root[-6:], f"insert {total} courses", "nl=CRLF" if nl == "\r\n" else "nl=LF")
    if APPLY:
        open(p, "wb").write(new.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
