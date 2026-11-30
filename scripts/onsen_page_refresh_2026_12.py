#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
温泉ページ (book-fukuoka-onsen.html) の冬向け強化 (2026-12-01)。
  背景: GA4 11/2〜11/29 で 42ビュー・予約クリック23 (クリック率が全ページ最高水準)。
  1) 「ゴルフ場から近い福岡の温泉地」セクションを追加 (5温泉地・最寄りコースと車の所要時間・楽天トラベルの温泉宿一覧リンク)
     所要時間: Googleマップの経路検索 (2026-12-01 調べ)。温泉地の説明・掲載宿数: 楽天トラベル温泉ページ (2026-12-01)。
  2) 公式・一次情報と合わない記述を修正
     - 久留米CC: 所在地は八女郡広川町 (久留米市ではない)・原鶴温泉の近くではない・¥4,000〜 → 公式料金 (2026-11-30 確認)
     - 夜須高原CC: 原鶴温泉まで車で約52分 (「近郊」ではない)・楽天評価 4.4/2,629件 → 4.3/2,676件 (2026-12-01)
     - 八女上陽GC: 「最大58名」は公式の部屋割り (ホテル10室・ロッジ5棟) と合わない → 公式の部屋・料金に。大浴場は軟水 (温泉ではない)。
       「ふるさと納税返礼品」は未確認のため削除・料金は公式WEB予約 (2026年12月) に
     - WAKAMIYA の「午後スルー¥4,000台」・麻生飯塚の「嘉穂・穂波温泉エリア」「1969年開場」・各種「予算」・「SPU最大+3%」は根拠未確認のため削除
  3) 楽天トラベルを A8 楽天アフィリエイト経由で追加 (既存のレンタカーリンクと同じ形式)
冪等 (MARKER)・JA のみのページ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/onsen_page_refresh_2026_12.py [--apply]
"""
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "onsen-refresh-v1"
FILE = "book-fukuoka-onsen.html"

def travel(path):
    """楽天トラベルへの A8 楽天アフィリエイトリンク (access-*.html のレンタカーリンクと同じ形式)"""
    enc = "https%253A%252F%252Ftravel.rakuten.co.jp%252F" + path.replace("/", "%252F")
    return ("https://rpx.a8.net/svt/ejp?a8mat=4B1D5J+4P34KY+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
            "%2Fhgc%2F0eb4cf04.fd65a65c.0eb4cf05.fa3f041c%2Fa26040498058_4B1D5J_4P34KY_2HOM_7O29U"
            f"%3Fpc%3D{enc}%26m%3D{enc}")

# (温泉名, 楽天トラベルID, 場所, 説明, 掲載宿数, [(コース, slug, 所要, 距離)])
ONSEN = [
    ("脇田温泉", "OK01120", "宮若市",
     "宮若市の温泉地。トライアルゴルフ＆リゾート WAKAMIYA から車で約6分と、このページで紹介するコースから最も近い温泉です。",
     5, [("トライアルゴルフ＆リゾート WAKAMIYA", "wakamiya", "約6分", "3.2km")]),
    ("筑後川温泉", "OK00818", "うきは市",
     "筑後川沿いの温泉地で、夏は鵜飼いが行われます。周辺の山すそには果樹園が多く、季節のフルーツ狩りもできます。",
     4, [("浮羽CC", "ukiha", "約16分", "9.2km")]),
    ("二日市温泉", "OK00817", "筑紫野市",
     "天拝山のふもとにある温泉地。旅館のほかに日帰り入浴の施設もあります。",
     4, [("筑紫野CC", "chikushino", "約19分", "7.5km"), ("夜須高原CC", "yasukogen", "約30分", "14.6km")]),
    ("原鶴温泉", "OK00819", "朝倉市",
     "筑後川のほとりに宿が並び、耳納連山を正面に望む温泉地。夏の鵜飼いでも知られます。大分自動車道の杷木ICから近い宿が多いです。",
     11, [("福岡センチュリーGC", "century", "約25分", "14.4km"), ("夜須高原CC", "yasukogen", "約52分", "")]),
    ("船小屋温泉", "OK01213", "JR筑後船小屋駅の近く",
     "JR筑後船小屋駅から歩ける距離に宿がある温泉地。久留米CC・八女上陽GC のどちらからも車で30分以内です。",
     1, [("久留米CC", "kurume", "約24分", "13.5km"), ("八女上陽GC", "yamejoyo", "約29分", "16.5km")]),
]

def onsen_section():
    o = [f'  <!-- {MARKER} -->',
         '  <div class="section" id="onsen-near">',
         '    <div class="sec-eyebrow">— Onsen near the Course</div>',
         '    <h2 class="sec-title">ゴルフ場から近い、福岡の温泉地 5つ。</h2>',
         '    <p class="sec-subtitle">寒い時期はプレー後の温泉がいちばんのごほうび。福岡県内の温泉地と、そこから近いゴルフ場をまとめました。車の所要時間は Googleマップの経路検索（2026年12月1日調べ）で、道路状況で変わります。宿の数は楽天トラベルの温泉ページの掲載数（同日時点）です。</p>',
         '    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px;">']
    for name, oid, place, desc, n, courses in ONSEN:
        o.append('      <div style="background:#fff;border:1px solid #e6ddc8;border-radius:12px;padding:20px 18px;">')
        o.append(f'        <h3 style="font-family:\'Noto Serif JP\',serif;font-size:19px;margin:0 0 4px;color:#1B5E20;">♨️ {name}</h3>')
        o.append(f'        <p style="font-size:12.5px;color:#777;margin:0 0 10px;">{place} ／ 楽天トラベル掲載 {n}件</p>')
        o.append(f'        <p style="font-size:14px;line-height:1.8;margin:0 0 12px;">{desc}</p>')
        o.append('        <ul style="list-style:none;margin:0 0 14px;padding:0;font-size:13.5px;">')
        for cname, slug, mins, km in courses:
            dist = f"（{km}）" if km else ""
            o.append(f'          <li style="padding:6px 0;border-top:1px dashed #e6ddc8;">⛳ <a href="course-{slug}.html" style="color:#1B5E20;font-weight:600;">{cname}</a> から車で{mins}{dist}</li>')
        o.append('        </ul>')
        o.append(f'        <a href="{travel("onsen/fukuoka/" + oid + ".html")}" target="_blank" rel="nofollow sponsored noopener" '
                 'style="display:block;text-align:center;background:#BF0000;color:#fff;border-radius:8px;padding:11px 12px;font-weight:700;font-size:14px;text-decoration:none;">'
                 f'🏨 楽天トラベルで{name}の宿を見る →</a>')
        o.append('      </div>')
    o += ['    </div>',
          '    <p style="font-size:12px;color:#777;margin:14px 0 0;line-height:1.7;">※ 宿の料金・空室は楽天トラベルでご確認ください。ゴルフ場の予約は各コースのページ、または上のコース紹介のボタンからどうぞ。</p>',
          '  </div>',
          '']
    return "\n".join(o) + "\n"

KURUME_FEE = "平日セルフ¥9,180・土日祝セルフ¥12,480（公式ビジター料金・2026年11月30日確認）"

REPL = [
    # --- head ---
    ('原鶴温泉エリアの夜須高原CC・久留米CC、リゾート型のWAKAMIYA COURSEなど。じゃらん・楽天GORA予約リンク付き。',
     '夜須高原CC・久留米CC・WAKAMIYAなど。脇田・二日市・原鶴・筑後川・船小屋温泉とゴルフ場の距離、楽天トラベルの宿リンク付き。'),
    ('"headline": "福岡ゴルフ 1泊2日・温泉プラン 5選 — 宿泊施設完備コース＆原鶴温泉エリア【2026年版】"',
     '"headline": "福岡ゴルフ 1泊2日・温泉プラン 5選 — 宿泊施設完備コース＆ゴルフ場から近い温泉地【2026年版】"'),
    ('原鶴温泉エリアの夜須高原CC・久留米CC、リゾート型のWAKAMIYA COURSE、27Hの麻生飯塚GC。1泊2日ゴルフプランを徹底解説。',
     '夜須高原CC・久留米CC・WAKAMIYA COURSE・麻生飯塚GC。ゴルフ場から近い福岡の温泉地5つと所要時間も紹介。'),
    ('"dateModified": "2026-05-30"', '"dateModified": "2026-12-01"'),
    ('八女上陽GC（宿泊完備）・原鶴温泉エリア・WAKAMIYA COURSE。1泊2日ゴルフプランをじゃらん・楽天GORAで予約。モデルプラン付き。',
     '八女上陽GC（宿泊完備）・WAKAMIYA・夜須高原CCなど。ゴルフ場から近い福岡の温泉地5つと楽天トラベルの宿リンク付き。'),
    # FAQ JSON-LD
    ('はい。八女上陽ゴルフ倶楽部（八女市）がコース内にホテル10室・ロッジ5棟（最大58名）を備えたリゾートゴルフ施設です。最大58名まで収容できるため、コンペや合宿にも対応しています。じゃらんゴルフ・楽天GORAから予約可能です。',
     'はい。八女上陽ゴルフ倶楽部（八女市）がホテル10室とロッジ5棟を備えています（公式サイト）。ゴルフをしない方も泊まれます。プレーはじゃらんゴルフ・楽天GORA・公式WEB予約から予約できます。'),
    ('原鶴温泉（朝倉市）エリアには夜須高原カントリークラブ（朝倉郡筑前町・標高300m高原・27H）が近く、セットプランを組み合わせやすいです。久留米カントリークラブも同エリアから車圏内で、ゴルフ後に原鶴温泉の旅館に宿泊するプランが人気です。',
     '原鶴温泉（朝倉市）から最も近いのは福岡センチュリーゴルフ倶楽部（朝倉市）で、車で約25分です。夜須高原カントリークラブからは約52分かかります（Googleマップ・2026年12月1日調べ）。'),
    ('ゴルフ2ラウンド（or 1ラウンド+観光）+宿泊+食事で、1名あたり¥20,000〜¥45,000程度が目安です。八女上陽GCの宿泊パック（グリーンフィー+ロッジ泊+食事）、または近隣温泉旅館（1泊2食¥8,000〜¥15,000）との組み合わせが一般的です。じゃらんゴルフで「宿泊パック」プランを検索するとお得なセットが見つかります。',
     'プレー料金と宿代の合計です。例えば八女上陽GCは、公式の宿泊料金がロッジ素泊り¥8,000・ホテル素泊り¥10,000から（税込）、プレーは公式WEB予約で平日セルフ¥8,400からのプランがあります（2026年12月）。温泉旅館の料金は楽天トラベルなどでご確認ください。'),
    ('じゃらんゴルフは「ゴルフ+宿泊」セットプランが豊富で、1泊2日プランを一括予約できます。楽天GORAはポイント還元率が高く（SPU最大+3%）、楽天トラベルと組み合わせると宿泊もお得。両サイトを比較して空き状況とセット価格を確認することをおすすめします。',
     'コースによって、じゃらんと楽天GORAのどちらで予約できるかが違います（夜須高原CCは楽天GORAのみ）。楽天GORAと楽天トラベルはどちらも楽天ポイントが貯まるので、ゴルフと宿を楽天でまとめる方法もあります。空き状況と料金は両方で比べるのがおすすめです。'),
    # --- hero ---
    ('宿泊施設完備のリゾートGCから、原鶴温泉エリアの高原コースまで。', '宿泊施設のあるゴルフ場から、温泉地に近いコースまで。'),
    ('<span class="hero-badge">♨️ 原鶴温泉エリア</span>', '<span class="hero-badge">♨️ 近くの温泉地 5つ</span>'),
    ('<span class="hero-badge">💴 ¥4,000〜</span>\n', ''),
    ('<span class="hero-badge">📅 じゃらん・楽天GORA予約可</span>', '<span class="hero-badge">🏨 楽天トラベルで宿探し</span>'),
    ('料金はビジター料金の目安（税込・カートフィー込）。最新の料金・空き状況は各予約サイトでご確認ください。',
     '料金は公式サイトで確認できたものだけを載せています。最新の料金・空き状況は各予約サイトでご確認ください。'),
    # --- 八女上陽 ---
    ('<span class="course-tag">最大58名収容</span>', '<span class="course-tag">大浴場・サウナ</span>'),
    ('コース内にホテル10室・ロッジ5棟（最大58名）を備えた福岡県有数のリゾートゴルフ施設。耳納連山と筑後平野を望む130万㎡の広大な丘陵コースに宿泊できる、九州でも珍しいインコース完結型のゴルフリゾート。グループコンペや合宿にも対応。ふるさと納税返礼品としても登録されており、地域に根ざしたコースです。',
     'ホテル10室（デラックス4室・スタンダード6室）とロッジ5棟（平屋4棟・2階建て1棟）を備えたゴルフ場。耳納連山と筑後平野を望む130万㎡の丘陵コースで、泊まって2日続けて回れます。大浴場とサウナは軟水のお風呂で（温泉ではありません）、宿泊者は22時まで使えます。宿泊料金はロッジ素泊り¥8,000・ホテル素泊り¥10,000から、朝夕食付きはロッジ¥14,350からです（税込・公式サイト・2026年12月1日確認）。'),
    ('<div class="price-main">¥7,146<span class="unit">〜（平日）</span></div>\n            <div class="price-note-small">土日祝¥7,146〜¥14,873 ／ 宿泊パック別途</div>',
     '<div class="price-main">¥8,400<span class="unit">〜（平日セルフ）</span></div>\n            <div class="price-note-small">公式WEB予約の2026年12月のプラン（月・金のセルフデー）／ 通常の平日セルフ¥11,200・土日祝の朝スルー¥16,900</div>'),
    # --- 夜須高原 ---
    ('<span class="course-tag tag-forest">楽天評価 4.4 ★</span>', '<span class="course-tag tag-forest">楽天評価 4.3 ★</span>'),
    ('<span class="course-tag tag-onsen">原鶴温泉エリア近郊</span>', '<span class="course-tag tag-onsen">二日市温泉まで約30分</span>'),
    ('夏の暑い時期でも涼しいプレー環境が魅力で、楽天GORA評価4.4（2,629件）という高評価を誇る福岡屈指の高評価コース。朝倉エリアに位置し、コース近郊の原鶴温泉（朝倉市）と組み合わせた1泊2日プランに人気があります。27ホールのため、午前・午後で異なる9ホールを回る1日2ラウンドも可能。',
     '夏の暑い時期でも涼しいプレー環境が魅力で、楽天GORAの評価は4.3（2,676件・2026年12月1日時点）。温泉と組み合わせるなら、二日市温泉まで車で約30分、原鶴温泉まで約52分です。27ホールあるので、2日目は前日と違う組み合わせで回れます。'),
    ('<div class="price-main">¥10,510<span class="unit">〜（平日）</span></div>\n            <div class="price-note-small">土日祝¥18,100〜 ／ 近郊原鶴温泉旅館と組み合わせ可</div>\n            <div class="price-disclaimer">最新料金は予約サイトでご確認ください</div>',
     '<div class="price-main" style="font-size:18px;">料金は楽天GORAで確認</div>\n            <div class="price-note-small">オンライン予約は楽天GORAのみ</div>\n            <div class="price-disclaimer">最新料金は予約サイトでご確認ください</div>'),
    # --- 久留米 ---
    ('<p class="course-sub">久留米市 ／ 18H ／ 福岡空港から約60分</p>', '<p class="course-sub">八女郡広川町 ／ 18H ／ 福岡空港から約60分</p>'),
    ('<span class="course-tag tag-onsen">原鶴温泉エリア</span>\n            <span class="course-tag">筑後川沿い</span>\n            <span class="course-tag">コスパ抜群</span>',
     '<span class="course-tag tag-onsen">船小屋温泉まで約24分</span>\n            <span class="course-tag">大浴場あり</span>'),
    ('久留米市・筑後川エリアに位置するカントリークラブ。原鶴温泉（朝倉市・久留米市近郊）のある筑後エリアでゴルフと温泉を組み合わせる拠点として人気。ゴルフ後に原鶴温泉の宿に泊まり、翌日ゴルフを繰り返す旅ゴルファーの定番コースです。料金も¥4,000〜とコスパが高く、グループ旅行の予算を抑えながら本格的なコースを楽しめます。',
     '八女郡広川町にあるゴルフ場（名前は久留米ですが、所在地は広川町です）。クラブハウスに大浴場があり、練習場は無料です（公式サイト）。泊まるなら、船小屋温泉まで車で約24分です。'),
    ('<div class="price-main">¥4,000<span class="unit">〜</span></div>\n            <div class="price-note-small">原鶴温泉旅館（1泊2食 ¥8,000〜）と組み合わせ可</div>',
     f'<div class="price-main">¥9,180<span class="unit">〜（平日セルフ）</span></div>\n            <div class="price-note-small">{KURUME_FEE}</div>'),
    # --- WAKAMIYA ---
    ('<span class="course-tag">コスパ良好</span>', '<span class="course-tag tag-onsen">脇田温泉まで約6分</span>'),
    ('じゃらんゴルフ・楽天GORAからの予約が可能で、午後スループランなら¥4,000台からプレーできます。1泊2日プランでは近隣の温泉・宿泊施設との組み合わせで充実した旅ゴルフが楽しめます。',
     'じゃらんゴルフ・楽天GORAから予約できます（楽天GORAの評価4.2・2,860件・2026年12月1日時点）。同じ宮若市の脇田温泉まで車で約6分と、5コースの中で温泉にいちばん近いコースです。'),
    ('<div class="price-main">¥4,000<span class="unit">〜</span></div>\n            <div class="price-note-small">平日¥8,000〜¥15,500 ／ 土日¥12,500〜¥17,000</div>',
     '<div class="price-main" style="font-size:18px;">料金は予約サイトで確認</div>\n            <div class="price-note-small">午後スルーなどのプランは日によって変わります</div>'),
    # --- 麻生飯塚 ---
    ('<p class="course-sub">嘉穂郡桂川町 ／ 27H ／ 1969年開場 ／ 福岡空港から約50分</p>', '<p class="course-sub">嘉穂郡桂川町 ／ 27H ／ 福岡空港から約50分</p>'),
    ('1969年開場の老舗カントリークラブ。27ホールを備えており、1泊2日で2ラウンドをじっくり楽しみたいゴルファーに向いています。飯塚市は筑豊エリアの中心地で、近隣には嘉穂・穂波温泉エリアがあり、ゴルフと温泉の組み合わせが可能。麻生グループ系の安定した施設管理で、コースコンディションも整っています。',
     '27ホールを備えたゴルフ場で、1泊2日で2ラウンドをじっくり楽しみたいゴルファーに向いています。近くに楽天トラベル掲載の温泉地はないため、泊まるなら飯塚市内のホテルなどになります。'),
    ('<div class="price-main">¥9,000<span class="unit">〜</span></div>\n            <div class="price-note-small">27H・飯塚市 ／ 近隣に温泉施設あり</div>',
     '<div class="price-main" style="font-size:18px;">料金は予約サイトで確認</div>\n            <div class="price-note-small">27ホール・嘉穂郡桂川町</div>'),
    # --- モデルプラン ---
    ('ゴルフの目的・予算・メンバー構成に合わせて選べる、定番の旅ゴルフスタイルを紹介します。',
     'ゴルフの目的やメンバーに合わせた、1泊2日の回り方の例です。料金は各予約サイト・宿でご確認ください。'),
    ('            <li><span class="plan-time">予算</span>1名¥18,000〜¥30,000（グリーンフィー2R+宿泊+食事）</li>\n',
     '            <li><span class="plan-time">宿</span>ロッジ素泊り¥8,000〜・朝夕食付き¥14,350〜（税込・公式）</li>\n'),
    ('<div class="plan-day-badge">PLAN B ▸ 原鶴温泉セット型</div>\n          <div class="plan-title">夜須高原CC + 原鶴温泉宿<br>高原ゴルフ × 名湯</div>',
     '<div class="plan-day-badge">PLAN B ▸ 温泉宿泊型</div>\n          <div class="plan-title">WAKAMIYA + 脇田温泉<br>プレー後6分で温泉</div>'),
    ('<li><span class="plan-time">DAY1</span>夜須高原CC 27H → 原鶴温泉旅館チェックイン（1泊2食）→ 大浴場でリカバリー</li>\n            <li><span class="plan-time">DAY2</span>朝食 → 久留米CCまたは夜須高原で18H → 帰路</li>\n            <li><span class="plan-time">予算</span>1名¥20,000〜¥38,000（ゴルフ2R+旅館1泊2食）</li>',
     '<li><span class="plan-time">DAY1</span>WAKAMIYA で18H → 車で約6分の脇田温泉にチェックイン → 温泉と夕食</li>\n            <li><span class="plan-time">DAY2</span>朝食 → 帰路、またはもう1ラウンド</li>\n            <li><span class="plan-time">宿</span><a href="#onsen-near" style="color:inherit;">脇田温泉の宿を見る ↓</a></li>'),
    ('<div class="plan-title">八女上陽GC コンペパック<br>最大58名・施設完結</div>', '<div class="plan-title">八女上陽GC コンペ<br>宴会・宿泊まで施設内で</div>'),
    ('<li><span class="plan-time">DAY1</span>チームごとにラウンド（18H）→ クラブハウスで表彰式・宴会 → 施設内宿泊</li>',
     '<li><span class="plan-time">DAY1</span>ラウンド（18H）→ コンペルームで表彰式（最大100名・無料）→ 宴会場・カラオケ → 施設内宿泊</li>'),
    ('            <li><span class="plan-time">予算</span>1名¥15,000〜¥25,000（グループ割・コンペプラン）</li>\n', ''),
    # --- FAQ 本文 (原鶴・予約サイトの2問は JSON-LD 側の置換で本文も同時に置換される) ---
    ('<p class="faq-a">はい。八女上陽ゴルフ倶楽部（八女市）がコース内にホテル10室・ロッジ5棟（最大58名）を備えたリゾートゴルフ施設です。コンペや合宿にも対応しています。じゃらんゴルフ・楽天GORAから予約可能です。</p>',
     '<p class="faq-a">はい。八女上陽ゴルフ倶楽部（八女市）がホテル10室とロッジ5棟を備えています（公式サイト）。ゴルフをしない方も泊まれます。プレーはじゃらんゴルフ・楽天GORA・公式WEB予約から予約できます。</p>'),
    ('<p class="faq-a">ゴルフ2ラウンド（or 1ラウンド+観光）+宿泊+食事で、1名あたり¥20,000〜¥45,000程度が目安です。八女上陽GCの宿泊パック（グリーンフィー+ロッジ泊+食事）、または近隣温泉旅館（1泊2食¥8,000〜¥15,000）との組み合わせが一般的です。</p>',
     '<p class="faq-a">プレー料金と宿代の合計です。例えば八女上陽GCは、公式の宿泊料金がロッジ素泊り¥8,000・ホテル素泊り¥10,000から（税込）、プレーは公式WEB予約で平日セルフ¥8,400からのプランがあります（2026年12月）。温泉旅館の料金は楽天トラベルなどでご確認ください。</p>'),
    # --- 注記 ---
    ('※ 本ページのじゃらんゴルフ・楽天GORAリンクは、A8.netを経由するアフィリエイトリンクです。',
     '※ 本ページのじゃらんゴルフ・楽天GORA・楽天トラベルのリンクは、A8.netを経由するアフィリエイトリンクです。'),
]

NEW_FAQ = [
    ("福岡でゴルフ場から近い温泉はどこですか?",
     "車で30分以内の組み合わせでは、WAKAMIYA から脇田温泉（宮若市）が約6分、浮羽CC から筑後川温泉（うきは市）が約16分、筑紫野CC から二日市温泉（筑紫野市）が約19分、久留米CC から船小屋温泉が約24分、福岡センチュリーGC から原鶴温泉（朝倉市）が約25分です（Googleマップ・2026年12月1日調べ）。"),
    ("八女上陽ゴルフ倶楽部の大浴場は温泉ですか?",
     "温泉ではなく、軟水を使った大浴場とサウナです（公式サイト）。プレーヤーは無料で、宿泊者は22時まで使えます。温泉に入りたい場合は、船小屋温泉まで車で約29分です。"),
]

for root in ROOTS:
    p = f"{root}/{FILE}"
    t = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    if MARKER in t:
        print(root[-6:], "already"); continue
    miss = []
    for old, new in REPL:
        o, n = old.replace("\n", nl), new.replace("\n", nl)
        if o not in t:
            miss.append(old[:40]); continue
        t = t.replace(o, n)
    # 温泉地セクション: モデルプランの前
    anchor = "  <!-- Model Plans -->"
    assert anchor in t
    t = t.replace(anchor, onsen_section().replace("\n", nl) + anchor, 1)
    # FAQ (本文): 最後の faq-item の後 = faq-list の閉じタグの前
    end = t.find("      </div>" + nl + "    </div>" + nl + "  </div>" + nl + nl + "  <!-- CTA Banner -->")
    assert end > 0
    items = "".join(f'        <div class="faq-item">{nl}          <div class="faq-q">{q}</div>{nl}          <p class="faq-a">{a}</p>{nl}        </div>{nl}{nl}' for q, a in NEW_FAQ)
    t = t[:end] + items + t[end:]
    # FAQ (JSON-LD)
    i = t.find('"@type": "FAQPage"'); j = t.find("</script>", i)
    s = t.find("{", t.rfind("<script", 0, i)); block = t[s:j]
    d = json.loads(block)
    d["mainEntity"] += [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in NEW_FAQ]
    t = t[:s] + json.dumps(d, ensure_ascii=False, indent=2).replace("\n", nl) + nl + "  " + t[j:]
    t = t.replace("  <!-- Model Plans -->", "  <!-- Model Plans -->", 1)
    print(root[-6:], "replaced", len(REPL) - len(miss), "/", len(REPL), "missing:", miss)
    if APPLY and not miss:
        open(p, "wb").write(t.encode("utf-8"))
    elif APPLY:
        print("  -> NOT written (missing)")
print("APPLIED" if APPLY else "DRY-RUN")
