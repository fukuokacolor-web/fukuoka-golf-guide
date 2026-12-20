# -*- coding: utf-8 -*-
"""course-mission.html に公式情報にもとづく固有の内容を入れる (2026-12-20)
出典: https://www.missionvalley-gc.com/ の courses / access / facility / announcements (2026-12-20 確認) と report-mission.html
使い方: python scripts/rewrite_mission_2026_12.py <DIR> [--apply]   冪等 (MARKER mission-unique-v1)
"""
import sys, os, re
D = sys.argv[1]; APPLY = '--apply' in sys.argv
GA = 'G-PENH0Z4VT7'; MARK = 'mission-unique-v1'

TEES = [('フルバック（黒）', 3555, 3331), ('レギュラー（青）', 3341, 3150), ('フロント（白）', 3111, 2999), ('ゴールド（金）', 2778, 2645), ('レディース（赤）', 2667, 2515)]
td = 'style="padding:10px 12px;border-top:1px solid var(--line);text-align:right;white-space:nowrap;"'
tl = 'style="padding:10px 12px;border-top:1px solid var(--line);text-align:left;"'
rows = '\n'.join(f'        <tr><td {tl}>{n}</td><td {td}>{o:,}</td><td {td}>{i:,}</td><td {td}><strong>{o+i:,}</strong></td></tr>' for n, o, i in TEES)
HOLES = [
 ('4番 パー4（難易度1位）', '白406ヤード。ティーは右側を使うとコースを広く使え、ねらいはフェアウェイ右。'),
 ('15番 パー4（難易度2位）', '白372ヤードのやや上り。ティーショットは左、2打目は左のバンカーを避けて右から。'),
 ('10番 パー4（難易度4位）', '白342ヤードと短めですが、ドライバーだと難しくなるホール。残り150ヤード付近に刻むのが公式のすすめです。'),
 ('17番 パー3（名物ホール）', '白153ヤードの池越え。自信がなければグリーン左に逃げて、寄せとパットでパーをねらう手もあります。'),
 ('18番 パー5（名物ホール）', '白509ヤード。グリーン手前の池を2打目で越えるか、刻むかの判断になります。'),
]
holes = '\n'.join(f'      <li style="padding:12px 0;border-top:1px solid var(--line);font-size:14px;line-height:1.8;"><strong>{a}</strong><br>{b}</li>' for a, b in HOLES)
PRICES = [
 ('毎週火曜のセルフデー', '¥8,500（1・2・7・8月）<br>¥9,000（そのほかの月）', '電話予約のみ。ロッカー・練習場・コース売店は使えません。'),
 ('冬の感謝ウィーク<br>1/27〜2/11（火曜を除く）', '平日 ¥9,000<br>土日祝 ¥13,000', 'セルフ・4人1組。木・金は食事付き。'),
 ('1/20（水）プレミアムデー', '¥9,000', 'セルフ・昼食付き・人数割増なし。'),
 ('1/11（月・祝）', '¥13,000', 'セルフ・4人1組。'),
 ('薄暮ハーフ<br>当日予約のみ・火曜を除く', '平日 ¥5,700（13:00〜）<br>土日祝 ¥7,700（14:30〜）', '2人で回るときは ¥500 の割増。'),
]
prices = '\n'.join(f'        <tr><td {tl}>{a}</td><td {tl}><strong>{b}</strong></td><td {tl}>{c}</td></tr>' for a, b, c in PRICES)
TBL = 'style="width:100%;border-collapse:collapse;background:#fff;font-size:14px;line-height:1.7;"'
TH = 'style="padding:10px 12px;text-align:left;font-size:12px;color:var(--muted);"'
THR = TH.replace('left', 'right')
H3 = 'style="font-size:18px;font-weight:700;margin:32px 0 12px;color:var(--forest);"'
BLOCK = f'''<!-- {MARK} -->
  <section class="section">
    <div class="sec-eyebrow">— Course Guide</div>
    <h2 class="sec-title">距離と難しいホール</h2>
    <p class="sec-desc">パー72・ベントグリーン。公式サイトのコース紹介（2026年12月20日確認）を編集部がまとめました。</p>
    <div style="overflow-x:auto;"><table {TBL}>
        <tr><th {TH}>ティー（ヤード）</th><th {THR}>OUT</th><th {THR}>IN</th><th {THR}>合計</th></tr>
{rows}
    </table></div>
    <h3 {H3}>押さえておきたい5ホール</h3>
    <ul style="list-style:none;margin:0;padding:0;">
{holes}
    </ul>
    <p style="margin-top:14px;font-size:12px;line-height:1.7;color:var(--muted);">難易度は公式のハンデキャップ順です。編集部が回った感想は<a href="report-mission.html" style="color:var(--forest);font-weight:700;text-decoration:underline;">ミッションバレーのラウンドレポート</a>にあります。</p>
  </section>
  <section class="section section-sand">
    <div class="sec-eyebrow">— Official Offers</div>
    <h2 class="sec-title">公式の割安な日</h2>
    <p class="sec-desc">公式サイトのお知らせに載っているビジター料金です（税込・2026年12月20日確認）。セルフデーと薄暮ハーフのお知らせは2026年2月の掲載です。変わることがあるので、予約のときにご確認ください。</p>
    <div style="overflow-x:auto;"><table {TBL}>
        <tr><th {TH}>日</th><th {TH}>料金</th><th {TH}>条件</th></tr>
{prices}
    </table></div>
    <p style="margin-top:14px;font-size:14px;line-height:1.8;">冬の感謝ウィーク・プレミアムデー・1/11 は、電話（0949-62-6200）か公式サイトのネット予約で受け付けています。キャディ付きは ¥3,850 増し（4人1組）。このほか、祝日を除く木・金は食事無料のサービスがあります。</p>
    <p style="margin-top:8px;font-size:14px;line-height:1.8;"><a href="https://www.missionvalley-gc.com/announcements" target="_blank" rel="noopener" style="color:var(--forest);font-weight:700;text-decoration:underline;">公式サイトのお知らせを見る ↗</a></p>
  </section>
<!-- /{MARK} -->
'''
R = [
 ('<p>鞍手郡小竹町に広がるコース。整備の行き届いたフェアウェイと、戦略性のあるレイアウトで、初心者から上級者まで幅広く楽しめます。福岡空港から車で約50分、日帰りでも十分アクセス可能です。</p>',
  '<p>池越えのホールと、うねりのあるフェアウェイが特徴の、難しめのコースです。編集部が2026年5月に回ったときは、平らなライで打てるホールのほうが少ない印象でした。公式サイトも「難度の高いゴルフ場」と紹介しています。スコアより攻略を楽しみたい人に向いています。</p>'),
 ('<strong>年間通して良好なコースコンディション</strong>整備されたフェアウェイとグリーンで、気持ちよくプレーできます。', '<strong>天然芝から打てる練習場</strong>300ヤード・20打席。アプローチ・バンカー・パッティングの練習場もあります（火曜のセルフデーは使えません）。'),
 ('<strong>福岡空港から50分</strong>レンタカーや送迎でスムーズに到着できます。', '<strong>全カートにGPSナビ</strong>前の組のカート位置がわかり、コンペのスコア登録で順位も表示できます。'),
 ('<div class="access-value">最寄IC</div>', '<div class="access-value">若宮ICから約12km・20分</div>'),
 ('<p>A well-balanced layout in 鞍手郡小竹町, with nicely maintained fairways and a course design suited to all skill levels. About 50 minutes from Fukuoka Airport by car — a perfect day-trip destination.</p>',
  '<p>A demanding layout in Kotake, with water carries and rolling fairways where flat lies are rare. The club itself describes the course as difficult, so it suits golfers who enjoy a challenge. About 50 minutes from Fukuoka Airport by car.</p>'),
 ('<strong>Year-round great conditions</strong>Consistently maintained fairways and greens, enjoyable for every skill level.', '<strong>Grass driving range</strong>300 yards, 20 bays, plus chipping, bunker and putting areas (closed on Tuesdays).'),
 ('Easy by rental car or courtesy bus.', 'A rental car is the easiest way to get here.'),
 ('<div class="access-value">Nearest IC</div>', '<div class="access-value">Wakamiya IC (12 km, ~20 min)</div>'),
 ('<p>鞍手郡小竹町에 위치한 균형 잡힌 코스. 잘 정비된 페어웨이와 전략적인 레이아웃으로 초보자부터 상급자까지 모두 즐길 수 있습니다. 후쿠오카공항에서 차로 약 50분로 당일치기 여행에도 최적입니다.</p>',
  '<p>고타케마치에 있는 난이도 높은 코스입니다. 연못을 넘기는 홀과 굴곡이 큰 페어웨이가 특징이며, 평평한 라이가 많지 않습니다. 공략을 즐기는 골퍼에게 어울립니다. 후쿠오카공항에서 차로 약 50분입니다.</p>'),
 ('<strong>연중 쾌적한 코스 컨디션</strong>정비된 페어웨이와 그린으로 편안하게 플레이할 수 있습니다.', '<strong>천연잔디 연습장</strong>300야드·20타석. 어프로치·벙커·퍼팅 연습장도 있습니다 (화요일은 이용 불가).'),
 ('렌터카나 셔틀로 간편하게 도착합니다.', '렌터카 이용이 편리합니다.'),
 ('<div class="access-value">최근 IC</div>', '<div class="access-value">와카미야 IC에서 약 12km·20분</div>'),
]
def save(p, s, nl): 
    s = s.replace('\r\n', '\n').replace('\n', nl); assert '\r\r' not in s
    if APPLY: open(p, 'w', encoding='utf-8', newline='').write(s)
def load(p):
    b = open(p, encoding='utf-8', newline='').read(); return b.replace('\r\n', '\n'), ('\r\n' if '\r\n' in b else '\n')
p = os.path.join(D, 'course-mission.html'); s, nl = load(p); g = s.count(GA)
for a, b in R:
    n = s.count(a); print('replace' if n == 1 else ('already' if b in s else f'NO MATCH {n}'), a[:50])
    assert n == 1 or b in s; s = s.replace(a, b)
if MARK in s:
    s = re.sub(rf'<!-- {MARK} -->[\s\S]*?<!-- /{MARK} -->\n', lambda m: BLOCK, s); print('block refresh')
else:
    k = '<!-- /course-voices-v1 -->\n'; assert s.count(k) == 1; s = s.replace(k, k + BLOCK); print('block insert')
assert s.count(GA) == g; save(p, s, nl)
p = os.path.join(D, 'report-mission.html'); s, nl = load(p); g = s.count(GA)
a = '<div class="stats-band-num">¥5,000<span class="unit">+</span></div>'; b = '<div class="stats-band-num">¥10,300<span class="unit">〜</span></div>'
print('report', s.count(a)); assert a in s or b in s; s = s.replace(a, b); assert s.count(GA) == g; save(p, s, nl)
print('APPLIED' if APPLY else 'dry-run')
