#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
golf-wear.html の書き手の設定を事実に直す (2026-12-14・オーナー回答「ゴルフ歴15年・スコア100ちょい」)。
旧: 「10年目のベテラン」「10年目のプロ」「10年ゴルフを続けてきた」 → 新: ゴルフ歴15年・スコア100前後の運営者 (プロではない)。
冪等 (旧文字列が無ければ already)・--dry-run・両ディレクトリ・改行を含まない置換のみ・GA4 タグ数不変を assert。
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
REPL = [
    ("ゴルフウェアを10年目のベテランが解説。", "ゴルフウェアを、ゴルフ歴15年・スコア100前後の運営者が解説。"),
    ("10年目が教える最初に揃えるべき3点セット", "ゴルフ歴15年の運営者が教える最初に揃えるべき3点セット"),
    ("10年ゴルフを続けてきた私の結論", "15年ゴルフを続けてきた私（スコアはいまも100ちょっと）の結論"),
    ("10年やってわかったことですが", "15年やってわかったことですが"),
    ("10年目のプロが教える「安く済ませる裏ワザ」", "ゴルフ歴15年の運営者の「安く済ませる裏ワザ」"),
]
for root in ROOTS:
    p = f"{root}/golf-wear.html"
    raw = open(p, "rb").read(); t = raw.decode("utf-8"); t0 = t
    res = []
    for old, new in REPL:
        n = t.count(old)
        if n == 0:
            res.append("already" if new in t else "no_match"); continue
        assert n == 1, (old, n)
        t = t.replace(old, new); res.append("replaced")
    assert "10年" not in t, "10年 remains"
    assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
    print(root, res, "[dry-run]" if DRY else "")
    if not DRY and t != t0:
        open(p, "wb").write(t.encode("utf-8"))
