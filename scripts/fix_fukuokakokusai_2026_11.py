#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
福岡国際カントリークラブ (course-fukuokakokusai.html) の日本語部分を、公式・じゃらん・楽天GORAで確認できた内容に直す (2026-11-29)。
  検索語は「予約」「アクセス」「料金」「公式」「ドレスコード」(GSC 28日) → タイトル・説明文に入れる。
  確認元:
    公式 PGM (booking.pacificgolf.co.jp/guide/155.html・ゴルフ場情報): 開場1969/9/1・練習場220Y12打席1カゴ23球430円 (11/7再開)・
      GPSナビ付乗用カート・キャディ付とセルフの選択制・キャディは事前予約制・レンタルクラブ4,400円/シューズ1,100円・
      フェアウェイ乗入れ ビジター1,100円・「福岡市・北九州市より30分圏内」・女子プロトーナメント開催実績
    じゃらん gc02326/info: 若宮ICから5km以内・ドレスコード (クラブハウス内は襟付きシャツ、ジーンズ・サンダル・スリッパ不可、ラウンド中は帽子)・
      メタルスパイク不可・ヤクルトレディーストーナメントを20年開催
    楽天GORA c_id 400040: 若宮5km以内・Tシャツ・短パン等の軽装での来場は遠慮・2016年4月導入のGPSナビ付きカート・
      ヤクルトレディース (七又コース) 20年
  消すもの: 出典のない「空港から45-60分」「若宮ICから3-5km」「1日で27〜36ホールも可能」「セルフプレー主体・昼食別」・定型文のプレースタイル
  EN/KO は触らない (新規・改修は JA のみの方針)。
冪等 (置換済みなら already)。改行コードはそのまま。両ディレクトリ。
Usage: python scripts/fix_fukuokakokusai_2026_11.py [--apply]
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
F = "course-fukuokakokusai.html"
TITLE = "福岡国際カントリークラブの料金・予約・アクセス・ドレスコード｜36ホール・宗像市 | 福岡ゴルフ場ガイド"
DESC = ("福岡国際カントリークラブ（宗像市・1969年開場）は福岡県内唯一の36ホール。PGM運営でビジターもじゃらん・楽天GORA・公式サイトから予約でき、"
        "平日¥9,500〜・土日祝¥15,400〜（2026年11月20日時点・じゃらん・税込総額）。九州道・若宮ICから5km以内。ドレスコード・練習場・レンタルもまとめました。")

SRC_J = '<a href="https://golf-jalan.net/gc02326/info/" target="_blank" rel="noopener">じゃらん</a>'
SRC_R = '<a href="https://booking.gora.golf.rakuten.co.jp/guide/disp/c_id/400040" target="_blank" rel="noopener">楽天GORA</a>'
SRC_O = '<a href="https://booking.pacificgolf.co.jp/guide/155.html" target="_blank" rel="noopener">公式</a>'

FACILITY = f'''    <div class="sec-eyebrow">— Facilities &amp; Dress Code</div>
    <h2 class="sec-title">設備・レンタル・ドレスコード</h2>
    <div class="play-grid">
      <div class="play-card">
        <div class="play-card-icon">🚗</div>
        <div class="play-card-title">ラウンドの形</div>
        <div class="play-card-desc">GPSナビ付きの乗用カートで、キャディ付きとセルフを選べます。キャディは事前予約制で、人数に限りがあります。フェアウェイへのカート乗り入れはビジター1人1,100円（天候・コース状態で使えない日あり）。（{SRC_O}）</div>
      </div>
      <div class="play-card">
        <div class="play-card-icon">🏌️</div>
        <div class="play-card-title">練習場・レンタル</div>
        <div class="play-card-desc">練習場は220ヤード・12打席、1カゴ23球430円。2026年8月から閉じていましたが、11月7日に再開しました。レンタルクラブ1セット4,400円・シューズ1足1,100円で、数に限りがあるので事前に問い合わせを。（{SRC_O}）</div>
      </div>
    </div>
    <div style="margin-top:18px;padding:14px 20px;background:#fff;border-radius:10px;border:1px solid var(--line);font-size:13px;color:var(--muted);line-height:1.8;">
      <strong style="color:var(--forest);">👔 ドレスコード:</strong> クラブハウス内は襟付きシャツ。ジーンズ・サンダル・スリッパは不可、ラウンド中は帽子着用。メタルスパイクは不可（{SRC_J}）。Tシャツ・短パンなどの軽装での来場は遠慮するよう案内されています（{SRC_R}）。
    </div>'''

OLD_PLAY_START = '    <div class="sec-eyebrow">— Play Styles</div>\n    <h2 class="sec-title">プレースタイル</h2>'
OLD_PLAY_END = '通常レベル。Tシャツ・短パン不可。襟付きシャツ着用推奨。\n    </div>'

REPL = [  # (old, new) — 日本語ブロックと head だけに出てくる文字列
    ("<title>福岡国際カントリークラブ｜料金・アクセス | 福岡ゴルフ場ガイド</title>", f"<title>{TITLE}</title>"),
    ('<meta property="og:title" content="福岡国際カントリークラブ｜料金・アクセス | 福岡ゴルフ場ガイド">', f'<meta property="og:title" content="{TITLE}">'),
    ('<meta name="description" content="福岡国際カントリークラブ（宗像市）— 1969年開場、福岡県内唯一の36ホール（七又18H+中山18H）。PGM運営でビジターも予約可能。平日¥9,500〜・土日祝¥15,400〜（2026年11月時点・じゃらん・税込総額）。">',
     f'<meta name="description" content="{DESC}">'),
    ("PGM運営、ビジター予約可。福岡空港から約45-60分。女子プロトーナメント開催実績。", "PGM運営、ビジター予約可。九州道・若宮ICから5km以内。女子プロトーナメント開催実績。"),
    ('<span class="hero-badge">✈️ 空港から45-60分</span>', '<span class="hero-badge">🛣️ 若宮ICから5km以内</span>'),
    ('<div class="stat-item"><div class="stat-num">45-60<span class="unit">min</span></div><div class="stat-label">From Airport</div></div>',
     '<div class="stat-item"><div class="stat-num">5<span class="unit">km</span></div><div class="stat-label">From Wakamiya IC</div></div>'),
    ("女子プロトーナメントの開催実績もある本格派です。</p>",
     f"女子プロトーナメントの開催実績もある本格派で、ヤクルトレディーストーナメントを20年にわたって開催しました（{SRC_J}・{SRC_R}）。</p>"),
    ("<strong>九州道・若宮ICから約3-5km</strong>福岡空港からも45-60分でアクセス良好。",
     "<strong>九州道・若宮ICから5km以内</strong>公式サイトでは「福岡市・北九州市より30分圏内」と案内しています。"),
    ('<div class="access-card"><div class="access-icon">✈️</div><div class="access-label">From Fukuoka Airport</div><div class="access-value">車で約45-60分</div></div>',
     '<div class="access-card"><div class="access-icon">🚗</div><div class="access-label">From Fukuoka / Kitakyushu</div><div class="access-value">30分圏内<br><span style="font-size:13px;color:var(--muted);font-weight:500;">公式サイトの案内</span></div></div>'),
    ('<div class="access-card"><div class="access-icon">🚄</div><div class="access-label">From Hakata Station</div><div class="access-value">車で約45-60分</div></div>',
     '<div class="access-card"><div class="access-icon">📍</div><div class="access-label">Address</div><div class="access-value">宗像市朝町1470-1</div></div>'),
    ('<div class="access-value">九州道 若宮IC<br><span style="font-size:13px;color:var(--muted);font-weight:500;">約3-5km</span></div>',
     '<div class="access-value">九州道 若宮IC<br><span style="font-size:13px;color:var(--muted);font-weight:500;">5km以内（じゃらん・楽天GORA）</span></div>'),
    # FAQ (JSON-LD)
    ("（税込総額）です。セルフプレー主体で昼食は別料金。最新の料金・空き状況はじゃらん・楽天GORAでご確認ください。",
     "（税込総額）です。プランにより昼食やカートの条件が違います。最新の料金・空き状況はじゃらん・楽天GORA・公式サイトでご確認ください。"),
    ("じゃらんゴルフ・楽天GORAからビジター枠を予約できます。セルフプレーが主体で、キャディ付プランも選べます。",
     "じゃらんゴルフ・楽天GORA・PGM公式サイトから予約できます。キャディ付きとセルフを選べ、キャディは事前予約制です。"),
    ("の2コースから成ります。予約時にどちらのコースかを選べ、1日で27〜36ホールを回ることも可能。全組GPS付乗用カート（2016年導入）です。",
     "の2コースから成ります。全組GPSナビ付きの乗用カート（2016年4月導入）です。"),
    ("福岡空港から車で約45〜60分、宗像市朝町の丘陵コースです。世界遺産・宗像大社の観光と組み合わせるプランにも向いています。",
     "宗像市朝町の丘陵コースで、九州道・若宮ICから5km以内です。公式サイトでは「福岡市・北九州市より30分圏内」と案内しています。"),
    ("女子プロトーナメントの開催実績もある本格派の丘陵コースです。PGM運営で予約しやすいのも魅力です。",
     "ヤクルトレディーストーナメントを20年にわたって開催した丘陵コースです。"),
    ('{"@type":"Question","name":"コースの特徴を教えてください。"',
     '{"@type":"Question","name":"ドレスコードはありますか?","acceptedAnswer":{"@type":"Answer","text":"クラブハウス内は襟付きシャツで、ジーンズ・サンダル・スリッパは不可、ラウンド中は帽子着用です（じゃらん）。Tシャツ・短パンなどの軽装での来場は遠慮するよう案内されています（楽天GORA）。"}},\n      {"@type":"Question","name":"コースの特徴を教えてください。"'),
    # FAQ (表示)
    ("平日<strong>¥9,500〜</strong>、土日祝¥15,400〜（税込総額）。セルフプレー主体・昼食別。最新はじゃらん・楽天GORAで確認を。",
     "平日<strong>¥9,500〜</strong>、土日祝¥15,400〜（税込総額）。プランにより昼食やカートの条件が違います。最新はじゃらん・楽天GORA・公式サイトで確認を。"),
    ("はい、PGM運営でじゃらん・楽天GORAからビジター予約が可能です。セルフ主体・キャディ付も選べます。",
     "はい。じゃらん・楽天GORA・PGM公式サイトから予約できます。キャディ付きとセルフを選べ、キャディは事前予約制です。"),
    ("各Par72・合計13,354Y）。予約時にコースを選べ、1日で27〜36ホールも可能。全組GPS付乗用カート（2016年導入）。",
     "各Par72・合計13,354Y）。全組GPSナビ付きの乗用カート（2016年4月導入）。"),
    ("福岡空港から車で約45〜60分、宗像市朝町の丘陵コース。世界遺産・宗像大社の観光と組み合わせるのもおすすめです。",
     "宗像市朝町の丘陵コースで、九州道・若宮ICから5km以内（じゃらん・楽天GORA）。公式サイトでは「福岡市・北九州市より30分圏内」と案内しています。"),
    ("福岡県唯一の36ホールで、女子プロトーナメント開催実績もある本格派。PGM運営で予約しやすいのも魅力です。</div>\n      </div>",
     "福岡県唯一の36ホールで、ヤクルトレディーストーナメントを20年にわたって開催した本格派です。</div>\n      </div>\n"
     '      <div style="background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin-top:14px;">\n'
     '        <div style="font-family:var(--serif);font-weight:700;font-size:16px;color:var(--forest);margin-bottom:8px;">Q. ドレスコードは?</div>\n'
     f'        <div style="font-size:14px;color:#4b5563;line-height:1.85;">クラブハウス内は襟付きシャツ。ジーンズ・サンダル・スリッパは不可、ラウンド中は帽子着用です（{SRC_J}）。Tシャツ・短パンなどの軽装での来場は遠慮するよう案内されています（{SRC_R}）。</div>\n'
     "      </div>"),
]

for root in ROOTS:
    p = f"{root}/{F}"
    b = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in b else "\n"
    b = b.replace("\r\n", "\n")
    en = b.find('<div id="c-en"')
    stats = {"replaced": 0, "already": 0, "no_match": 0}
    for old, new in REPL:
        if new in b:
            stats["already"] += 1; continue
        i = b.find(old)
        if i < 0 or i > en:
            stats["no_match"] += 1; print("  no_match:", old[:50]); continue
        assert b.count(old) == 1 or b.find(old, i + 1) > en, old[:40]
        b = b[:i] + new + b[i + len(old):]
        en = b.find('<div id="c-en"')
        stats["replaced"] += 1
    s = b.find(OLD_PLAY_START)
    if s >= 0 and s < en:
        e = b.find(OLD_PLAY_END, s) + len(OLD_PLAY_END)
        b = b[:s] + FACILITY + b[e:]
        stats["replaced"] += 1
    elif "— Facilities &amp; Dress Code" in b:
        stats["already"] += 1
    else:
        stats["no_match"] += 1; print("  no_match: play block")
    print(root[-6:], stats)
    if APPLY:
        open(p, "wb").write(b.replace("\n", nl).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
