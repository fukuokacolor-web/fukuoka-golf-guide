"""golf-wear.html の Amazon ボタンの下に「楽天市場で見る」ボタンを足す (2026-12-11)。

背景: 実収益の柱は楽天 (A8 経由の楽天アフィリエイト・広域 Cookie)。golf-wear は GSC 28日 699表示・10.1位だが
商品リンクが Amazon だけだった。リンク先は楽天市場の検索結果 (特定商品の価格・在庫は書かない = 事実を作らない)。
A8 楽天アフィリエイトのリンク形式は golfwear-brands.html と同じ。
冪等 (MARKER)・--dry-run・REPO/PREVIEW 両方・改行コードを保つ。
"""
import re, sys, urllib.parse
from pathlib import Path

ROOTS = [Path("C:/Users/Owner/fukuoka-golf-guide"), Path("C:/Users/Owner/Documents/新しいPJ")]
MARKER = "<!-- rakuten-wear-v1 -->"
DRY = "--dry-run" in sys.argv
HGC = "http://hb.afl.rakuten.co.jp/hgc/0eb4cf04.fd65a65c.0eb4cf05.fa3f041c/a26040498058_4B1D5J_4P34KY_2HOM_7O29U"


def rakuten(q):
    s = "https://search.rakuten.co.jp/search/mall/" + urllib.parse.quote(q) + "/"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect="
            + urllib.parse.quote(HGC + "?pc=" + urllib.parse.quote(s, safe="") + "&m=" + urllib.parse.quote(s, safe=""), safe=""))


BTN = re.compile(r'(<a href="https://amzn\.to/\w+" class="aff-btn"[^>]*>🛒 (.+?)をAmazonで見る →</a>\s*<p class="aff-note">※ Amazonで在庫・価格を確認できます</p>)')
STYLE = "background:linear-gradient(135deg,#c81d1d,#8f0000);margin-top:6px;"


def add(m, nl):
    label = m.group(2).strip()
    q = label + " ゴルフ" if "ゴルフ" not in label else label
    return (m.group(1) + nl + "    " + MARKER
            + f'<a href="{rakuten(q)}" class="aff-btn" rel="nofollow sponsored noopener" target="_blank" style="{STYLE}">🛒 {label}を楽天市場で見る →</a>'
            + nl + '    <p class="aff-note">※ 楽天市場の検索結果が開きます</p>')


for root in ROOTS:
    p = root / "golf-wear.html"
    raw = p.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    t = raw.decode("utf-8")
    if MARKER in t:
        print("already:", p)
        continue
    new, n = BTN.subn(lambda m: add(m, nl), t)
    assert "\r\r" not in new
    print(("[dry-run] " if DRY else "replaced ") + f"{n} buttons: {p}")
    if not DRY and n:
        p.write_bytes(new.encode("utf-8"))
