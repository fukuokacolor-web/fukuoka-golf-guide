#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hub-compe.html (JA) の「賞品の手配」カードの前に「Threadsで聞いた、もらって嬉しかったコンペ景品」欄を足す (2026-12-18・オーナー承認「集計して載せる」)。
データ: compe_prize_votes_2026-12.json (挙げた人数)。ユーザー名・原文は載せない。名門アンケート (add_meimon_votes_2026_12.py) と同じ方針。
冪等 (MARKER)・--dry-run・--refresh・両ディレクトリ・改行コードはファイルに合わせる・GA4 タグ数不変を assert。
"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY, REFRESH = "--dry-run" in sys.argv, "--refresh" in sys.argv
M, END = "<!-- compe-prize-votes-v1 -->", "<!-- /compe-prize-votes-v1 -->"
ANCHOR = '  <div class="cp-card cp-prize" style="max-width:900px;margin-top:16px;"><!-- compe-prize-a8-v1 -->'
d = json.load(open(f"{ROOTS[0]}/compe_prize_votes_2026-12.json", encoding="utf-8"))
votes = sorted([v for v in d["votes"] if v["count"] >= 2], key=lambda v: -v["count"])


def block(nl):
    rows, rank, prev = [], 0, None
    for i, v in enumerate(votes, 1):
        if v["count"] != prev:
            rank, prev = i, v["count"]
        ex = f'<br><span style="font-size:12px;color:var(--muted);">{v["examples"]}</span>' if v["examples"] else ""
        rows.append(f'      <li style="display:flex;align-items:flex-start;gap:12px;padding:10px 2px;border-bottom:1px solid rgba(0,0,0,0.08);">'
                    f'<span style="min-width:2.4em;font-weight:700;color:var(--ocean);">{rank}位</span>'
                    f'<span style="flex:1;font-weight:600;">{v["item"]}{ex}</span><span style="font-weight:700;white-space:nowrap;">{v["count"]}人</span></li>')
    m = d["_meta"]
    return nl.join([
        f"  {M}",
        '  <div class="cp-card" style="max-width:900px;margin-top:16px;">',
        "    <h3>🏆 Threadsで聞いた、もらって嬉しかったコンペ景品</h3>",
        f'    <p>2026年12月16日に運営者のThreadsで「コンペでもらって嬉しかったものは？」と聞き、景品を挙げてくれた{m["repliers_naming_prizes"]}人の回答を数えました（複数挙げた人はそれぞれ1として数えています）。</p>',
        '    <ul style="list-style:none;margin:12px 0 0;padding:0;">',
        *rows,
        f'      <li style="padding:10px 2px;font-size:13px;">ほかに：{"・".join(d["others"])}</li>',
        "    </ul>",
        f'    <p style="font-size:12px;color:var(--muted);margin-top:8px;">※ 少人数への聞き取りで、統計的な調査ではありません（集計 {m["checked"]}）。「家族が喜んだ」「家族へのお土産になった」という声もありました。</p>',
        "  </div>",
        f"  {END}",
    ]) + nl


for root in ROOTS:
    p = f"{root}/hub-compe.html"
    t = t0 = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    if M in t:
        if not REFRESH:
            print(root, "already"); continue
        t = re.sub(re.escape("  " + M) + r".*?" + re.escape(END) + r"\r?\n", "", t, flags=re.S)
    assert t.count(ANCHOR) == 1, t.count(ANCHOR)
    t = t.replace(ANCHOR, block(nl) + ANCHOR)
    assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7") and "\r\r\n" not in t
    print(root, "[dry-run] would insert" if DRY else "inserted", len(votes), "rows")
    if not DRY:
        open(p, "wb").write(t.encode("utf-8"))
