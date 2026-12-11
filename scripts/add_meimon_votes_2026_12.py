"""hub-business.html (JA) に「Threadsで聞いた、福岡の名門。」欄を足す。

データ: meimon_votes_2026-12.json (名前を挙げた人数)。ユーザー名・原文・否定的な声は載せない。
予約ボタンは足さない (上位は公式のみのコース)。
冪等 (MARKER)・--dry-run・REPO/PREVIEW 両方・改行コードはファイルに合わせる。
再実行でデータを更新したいときは --refresh (既存ブロックを差し替え)。
"""
import json, re, sys
from pathlib import Path

ROOTS = [Path("C:/Users/Owner/fukuoka-golf-guide"), Path("C:/Users/Owner/Documents/新しいPJ")]
MARKER = "<!-- meimon-votes-v1 -->"
END = "<!-- /meimon-votes-v1 -->"
ANCHOR = "  <!-- ETIQUETTE BANNER -->"
DRY = "--dry-run" in sys.argv
REFRESH = "--refresh" in sys.argv

data = json.loads((ROOTS[0] / "meimon_votes_2026-12.json").read_text(encoding="utf-8"))
votes = sorted(data["votes"], key=lambda v: -v["count"])
n = data["_meta"]["repliers_naming_courses"]


def build():
    multi, singles = [], []
    rank, prev = 0, None
    for i, v in enumerate(votes, 1):
        if v["count"] != prev:
            rank, prev = i, v["count"]
        if v["count"] == 1:
            singles.append(v)
            continue
        multi.append(
            f'        <li style="display:flex;align-items:center;gap:12px;padding:12px 4px;border-bottom:1px solid rgba(0,0,0,0.08);">'
            f'<span style="min-width:2.2em;font-weight:700;color:var(--gold,#b08d3c);">{rank}位</span>'
            f'<a href="{v["page"]}" style="flex:1;font-weight:600;color:inherit;">{v["course"]}</a>'
            f'<span style="font-weight:700;">{v["count"]}人</span></li>'
        )
    if singles:
        links = "・".join(f'<a href="{v["page"]}" style="color:inherit;">{v["course"]}</a>' for v in singles)
        multi.append(
            f'        <li style="padding:12px 4px;line-height:1.8;">'
            f'<span style="font-weight:700;">ほかに各1人：</span>{links}</li>'
        )
    lines = [
        f"  {MARKER}",
        '  <section class="section">',
        '    <div style="text-align:center;">',
        '      <div class="sec-eyebrow">— Voices on Threads</div>',
        '      <h2 class="sec-title">Threadsで聞いた、福岡の名門。</h2>',
        '      <p class="sec-desc" style="margin-left:auto;margin-right:auto;">2026年12月10日に運営者のThreadsで「福岡の名門ゴルフ場といえば？」と聞き、'
        f'コース名を挙げてくれた{n}人の回答を数えました（複数挙げた人はそれぞれ1として数えています）。回答が多かった順です。</p>',
        "    </div>",
        '    <ul style="list-style:none;max-width:640px;margin:24px auto 0;padding:0;">',
        *multi,
        "    </ul>",
        '    <p style="max-width:640px;margin:16px auto 0;font-size:0.85em;opacity:0.75;">'
        f'※ 少人数への聞き取りで、統計的な調査ではありません（集計 {data["_meta"]["checked"]}）。'
        "上位の多くは会員制で、ネット予約はできません。プレーの条件は各コースの公式サイトでご確認ください。</p>",
        "  </section>",
        f"  {END}",
        "",
    ]
    return lines


def main():
    block_lines = build()
    targets = [r / "hub-business.html" for r in ROOTS]
    if "--preview-test" in sys.argv:  # 見た目確認用: PREVIEW に _test_meimon.html を作るだけ (コミットしない)
        t = ROOTS[1] / "_test_meimon.html"
        t.write_bytes((ROOTS[1] / "hub-business.html").read_bytes())
        targets = [t]
    for p in targets:
        raw = p.read_bytes()
        nl = b"\r\n" if b"\r\n" in raw else b"\n"
        text = raw.decode("utf-8")
        nls = nl.decode()
        block = nls.join(block_lines)
        if MARKER in text:
            if not REFRESH:
                print(f"already: {p}")
                continue
            text = re.sub(re.escape("  " + MARKER) + r".*?" + re.escape(END) + r"\r?\n", "", text, flags=re.S)
        if text.count(ANCHOR) != 1:
            print(f"no_match ({text.count(ANCHOR)}): {p}")
            continue
        new = text.replace(ANCHOR, block + ANCHOR, 1)
        assert "\r\r" not in new
        if DRY:
            print(f"[dry-run] would insert into {p}")
        else:
            p.write_bytes(new.encode("utf-8"))
            print(f"replaced: {p}")


main()
