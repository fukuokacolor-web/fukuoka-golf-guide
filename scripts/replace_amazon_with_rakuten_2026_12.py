"""Amazon リンクを楽天市場 (A8 楽天アフィリエイト) に置き換える (2026-12-11・オーナー「アマゾンアソシエイトは売れなくて駄目になってるかも」)。

- golf-wear.html: Amazon ボタン9個とその注記を外す (直下に rakuten-wear-v1 の楽天ボタンがある)。末尾の「AmazonでゴルフウェアTOP」→ 楽天市場の「ゴルフウェア」検索
- rental-and-transport.html (JA のみ): タグなし amazon.co.jp 検索リンク2つ → 楽天市場の同じ語の検索。説明文「Amazonで入手可能。」→「楽天市場で探せます。」
  (EN/KO 部分は据え置き・CLAUDE.md の方針)
冪等 (MARKER)・--dry-run・REPO/PREVIEW 両方・改行コードを保つ。
"""
import re, sys, urllib.parse
from pathlib import Path

ROOTS = [Path("C:/Users/Owner/fukuoka-golf-guide"), Path("C:/Users/Owner/Documents/新しいPJ")]
MARKER = "<!-- amazon-to-rakuten-v1 -->"
DRY = "--dry-run" in sys.argv
HGC = "http://hb.afl.rakuten.co.jp/hgc/0eb4cf04.fd65a65c.0eb4cf05.fa3f041c/a26040498058_4B1D5J_4P34KY_2HOM_7O29U"


def rakuten(q):
    s = "https://search.rakuten.co.jp/search/mall/" + urllib.parse.quote(q) + "/"
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect="
            + urllib.parse.quote(HGC + "?pc=" + urllib.parse.quote(s, safe="") + "&m=" + urllib.parse.quote(s, safe=""), safe=""))


def golf_wear(t, nl):
    n0 = len(re.findall(r'amzn\.to', t))
    t, n1 = re.subn(r'<a href="https://amzn\.to/\w+" class="aff-btn"[^>]*>🛒 .+?をAmazonで見る →</a>\s*<p class="aff-note">※ Amazonで在庫・価格を確認できます</p>\s*(?=<!-- rakuten-wear-v1 -->)', "", t)
    t, n2 = re.subn(r'<a href="https://amzn\.to/\w+" class="aff-btn"([^>]*)>🛒 AmazonでゴルフウェアTOPを見る →</a>',
                    lambda m: MARKER + f'<a href="{rakuten("ゴルフウェア")}" class="aff-btn"{m.group(1).replace(chr(34)+"nofollow"+chr(34), chr(34)+"nofollow sponsored noopener"+chr(34))}>🛒 楽天市場でゴルフウェアを見る →</a>', t)
    t = t.replace('<!-- rakuten-wear-v1 --><a', MARKER + '<!-- rakuten-wear-v1 --><a', 1) if n2 == 0 else t
    return t, f"amazon {n0} → removed {n1} + top {n2}, left {len(re.findall(r'amzn[.]to', t))}"


def rental(t, nl):
    pairs = [("ゴルフ+トラベルカバー+ハードケース", "ゴルフ トラベルカバー ハードケース", "ハードトラベルカバー"),
             ("ゴルフ+インナーケース+クラブカバー", "ゴルフ インナーケース クラブカバー", "インナーケース（クラブ保護）")]
    n = 0
    for k, q, label in pairs:
        old = f'<a href="https://www.amazon.co.jp/s?k={k}&i=sports" class="aff-btn" rel="nofollow sponsored" target="_blank">🛒 {label}をAmazonで見る →</a>'
        if old in t:
            t = t.replace(old, f'<a href="{rakuten(q)}" class="aff-btn" rel="nofollow sponsored noopener" target="_blank">🛒 {label}を楽天市場で見る →</a>', 1)
            n += 1
    s = "以下のようなトラベル用品がおすすめ。Amazonで入手可能。</p>"
    if s in t:
        t = t.replace(s, "以下のようなトラベル用品がおすすめ。楽天市場で探せます。</p>" + MARKER, 1)
        n += 1
    return t, f"replaced {n}"


for name, fn in [("golf-wear.html", golf_wear), ("rental-and-transport.html", rental)]:
    for root in ROOTS:
        p = root / name
        raw = p.read_bytes()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        t = raw.decode("utf-8")
        if MARKER in t:
            print("already:", p)
            continue
        new, msg = fn(t, nl)
        assert "\r\r" not in new
        print(("[dry-run] " if DRY else "applied ") + msg + f": {p}")
        if not DRY and new != t:
            p.write_bytes(new.encode("utf-8"))
