#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小倉カンツリー倶楽部 (course-kokura.html) の日本語部分を公式サイトで確認した内容に直す (2026-11-29)。
  GSC 28日: 「小倉カンツリー倶楽部」178表示9.2位・「レビュー」62表示6.6位0クリック・「口コミ」57表示16位・「ドレスコード」43表示6.0位・「料金」
  確認元 (kokura-cc.com・2026-11-29):
    /price/  ビジター 平日18,800円・土日祝23,800円 (税込・グリーンフィ・キャディフィ・カートフィ・ロッカーフィ込み・3〜4バッグ)、
             特例 (70歳以上・18歳未満などゴルフ場利用税の免除) 18,300円・23,300円、2バッグ割増 ビジター3,800円
    /reserve/ ビジターは会員の紹介を受けた後に電話予約
    /history/ 1961年10月1日開場・上田治設計・貫山の麓
    /course/  2段グリーンのホールあり (ホール番号の一覧はなし)・「鶴の首」の記載なし
    /practice-area/ ドライビングレンジ240ヤード12打席・25球330円・全日14時まで・2025年10月1日から練習のみの来場は会員限定
    /restaurant/ 小倉名物焼うどん1,550円 など / /guide/ レストラン AM7:00〜PM2:00
    /access/ 北九州空港からタクシー約25分・小倉駅から約30分・JR下曽根駅からタクシー約8分
  消すもの: 「ビジターも予約可能」(CLAUDE.md §9.4 に反する)・「一般的な目安料金」(金額なし)・「鶴の首」・2段グリーンのホール番号・
           「九州の厳選食材」・「福岡空港から約70分」(出典なし)
  EN/KO は触らない。冪等。改行コードはそのまま。両ディレクトリ。
Usage: python scripts/fix_kokura_2026_11.py [--apply]
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
F = "course-kokura.html"
TITLE = "小倉カンツリー倶楽部の口コミ・実プレーレビュー｜料金・ドレスコード・予約方法（会員紹介制）"
DESC = ("小倉カンツリー倶楽部（北九州市小倉南区・1961年開場・上田治設計）を編集部が4ラウンドした実プレーレビューと、Threadsの口コミ。"
        "ビジター料金は平日¥18,800・土日祝¥23,800（キャディ・カート込み・税込・公式）。ビジターは会員の紹介を受けてから電話で予約します。ジャケット着用のドレスコードもまとめました。")
P = '<a href="https://kokura-cc.com/price/" target="_blank" rel="noopener">公式の料金表</a>'

FAQ_Q = [
    ("小倉カンツリー倶楽部のビジター料金はいくらですか?",
     "公式の料金表では、ビジターは平日18,800円・土日祝23,800円（税込）です。グリーンフィ・キャディフィ・カートフィ・ロッカーフィが含まれ、3〜4バッグの料金です。2バッグはビジター1人3,800円の割増、70歳以上・18歳未満などゴルフ場利用税が免除になる方は500円安くなります（2026年11月29日確認）。"),
    ("ビジターでも予約できますか?",
     "会員の紹介が必要です。公式サイトの案内では、ビジターは会員から紹介を受けた後に、倶楽部へ電話で予約します。じゃらんゴルフ・楽天GORAでは予約を受け付けていません。"),
    ("ドレスコードはありますか?",
     "来場時とクラブハウス内はジャケットかブレザーの着用をお願いしています（フード付きは不可・夏は持参）。プレー中は襟付きシャツと帽子、シャツの裾はズボンに入れます。サンダル・スリッパ・ゴルフシューズでの来場は不可です（公式サイトのご利用案内）。"),
    ("練習場だけ使えますか?",
     "2025年10月1日から、練習のみの来場は会員限定です。ラウンドで来場したビジターは、240ヤード・12打席のドライビングレンジ（25球330円・14時まで）を使えます（公式サイト）。"),
]


def faq_block(nl):
    import json
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ_Q]}
    L = ["  <!-- kokura-faq-v1 -->",
         '  <script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>",
         '  <section class="section section-sand">',
         '    <div class="sec-eyebrow">— FAQ</div>',
         '    <h2 class="sec-title" style="margin-bottom:28px;">よくある質問</h2>',
         '    <div style="max-width:880px;">']
    for q, a in FAQ_Q:
        L += ['      <div style="background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin-bottom:14px;">',
              f'        <div style="font-family:var(--serif);font-weight:700;font-size:16px;color:var(--forest);margin-bottom:8px;">Q. {q.replace("小倉カンツリー倶楽部の", "")}</div>',
              f'        <div style="font-size:14px;color:#4b5563;line-height:1.85;">{a}</div>',
              "      </div>"]
    L += ["    </div>", "  </section>", ""]
    return nl.join(L)


REPL = [
    ("<title>小倉カンツリー倶楽部の実プレーレビュー｜株主会員制の名門・ビジターは会員紹介制 | 福岡ゴルフ場ガイド</title>", f"<title>{TITLE} | 福岡ゴルフ場ガイド</title>"),
    ('<meta property="og:title" content="小倉カンツリー倶楽部の実プレーレビュー｜株主会員制の名門・ビジターは会員紹介制">', f'<meta property="og:title" content="{TITLE}">'),
    ('<meta name="description" content="小倉カンツリー倶楽部（北九州市小倉南区）を編集部が4ラウンドした実プレーレビュー付き。5番ドッグレッグ・11番の狭さ・速い2段グリーンなど戦略性が高く、接待に最適の名門。株主会員制で、ビジターは会員の紹介が必要（公式案内）。1961年開場・上田治設計、ジャケット着用のクラシッククラブ。">',
     f'<meta name="description" content="{DESC}">'),
    ("Kokura Country Club ｜ 株主会員制名門、ビジターも予約可能 ｜ 上田治設計・1961年開場",
     "Kokura Country Club ｜ 株主会員制の名門・ビジターは会員の紹介が必要 ｜ 上田治設計・1961年開場"),
    ('<h2 class="sec-title">料金の目安</h2>\n    <p class="sec-desc">下記は一般的な目安料金です。小倉CCは予約サイト掲載が限定的なため、<strong style="color:var(--forest);">最新のプラン・空き状況は公式サイトでのご確認を推奨</strong>します。</p>',
     f'<h2 class="sec-title">ビジター料金</h2>\n    <p class="sec-desc">{P}の金額です（2026年11月29日確認・税込）。グリーンフィ・キャディフィ・カートフィ・ロッカーフィ込みで、3〜4バッグの料金です。2バッグはビジター1人3,800円の割増、70歳以上・18歳未満などゴルフ場利用税が免除になる方は500円安くなります。<strong style="color:var(--forest);">ビジターは会員の紹介が必要です。</strong></p>'),
    ('<div class="price-amount" style="font-size:19px;">公式サイトで確認</div>\n          <div class="price-note">月〜金（祝日除く）。',
     '<div class="price-amount"><span class="yen">¥</span>18,800</div>\n          <div class="price-note">月〜金（祝日除く）。キャディ・カート込み。'),
    ('<div class="price-amount" style="font-size:19px;">公式サイトで確認</div>\n          <div class="price-note">土・日・祝日。',
     '<div class="price-amount"><span class="yen">¥</span>23,800</div>\n          <div class="price-note">土・日・祝日。キャディ・カート込み。'),
    ("1961年開場、日本ゴルフ界の名匠・上田治による設計。貫山を背景に打ち下ろし・打ち上げが組み合わされ、2段グリーンや池・バンカーの巧みな配置で、飛距離以上に「考える力」を試される名コース。11番「鶴の首」に代表される難ホールが、プレーヤーを飽きさせません。",
     "1961年10月1日開場、上田治の設計で、貫山の麓にある九州で17番目のゴルフ倶楽部です（公式サイトの沿革）。2段グリーンのホールもあり、ピンの位置で狙う距離が変わります。"),
    ("<strong>2段グリーンの妙</strong>1・2・4・8・9・14番など、ピン位置で難易度が大きく変わる2段グリーンを多数配置。",
     "<strong>2段グリーンのホールあり</strong>公式のコース紹介でも、奥ピンと手前ピンの距離の判断を求めるホールが案内されています。"),
    ("福岡空港からは九州自動車道経由で約70分。Google Maps",
     "電車ならJR日豊本線の下曽根駅からタクシーで約8分（公式サイト）。Google Maps"),
    ('<div class="play-card-title">九州食材のレストラン</div>\n        <div class="play-card-desc">クラブハウス内レストランでは九州の厳選食材を使用した料理を提供。ハーフターンの昼食も上質な体験です。</div>',
     '<div class="play-card-title">レストラン</div>\n        <div class="play-card-desc">小倉名物焼うどん（1,550円）や長崎ちゃんぽん、御膳など。営業はAM7:00〜PM2:00です（<a href="https://kokura-cc.com/restaurant/" target="_blank" rel="noopener">公式メニュー</a>・2026年11月29日確認）。</div>'),
    ('<div class="play-card-title">ドライビングレンジ完備</div>\n        <div class="play-card-desc">AM7:00〜PM2:00、プレー前の調整に。パッティンググリーンも最終組アウトまで使用可。</div>',
     '<div class="play-card-title">練習場</div>\n        <div class="play-card-desc">ドライビングレンジは240ヤード・12打席、25球330円でPM2:00まで。アプローチ・バンカー練習場とパッティンググリーンは最終組のホールアウトまで使えます。2025年10月から、練習だけの来場は会員限定です（<a href="https://kokura-cc.com/practice-area/" target="_blank" rel="noopener">公式</a>）。</div>'),
]

for root in ROOTS:
    p = f"{root}/{F}"
    b = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in b else "\n"
    b = b.replace("\r\n", "\n")
    st = {"replaced": 0, "already": 0, "no_match": 0}
    for old, new in REPL:
        en = b.find('<div id="c-en"')
        if new in b:
            st["already"] += 1; continue
        i = b.find(old)
        if i < 0 or (i > en and not old.startswith(("<title", "<meta"))):
            st["no_match"] += 1; print("  no_match:", old[:60]); continue
        b = b[:i] + new + b[i + len(old):]
        st["replaced"] += 1
    if "kokura-faq-v1" in b:
        st["already"] += 1
    else:
        en = b.find('<div id="c-en"')
        k = b.rfind('<section', 0, b.find("— Book Your Tee Time"))
        if 0 < k < en:
            b = b[:k] + faq_block("\n") + b[k:]
            st["replaced"] += 1
        else:
            st["no_match"] += 1; print("  no_match: faq anchor")
    print(root[-6:], st)
    if APPLY:
        open(p, "wb").write(b.replace("\n", nl).encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
