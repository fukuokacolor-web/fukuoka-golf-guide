# -*- coding: utf-8 -*-
"""コースページの使い回しの紹介文を、公式情報にもとづく固有の内容に置き換える (2026-12-20・第1弾5コース)
出典はすべて 2026-12-20 に公式サイトで確認。距離はホール別の値を足して合計する。
使い方: python scripts/rewrite_course_intro_2026_12.py <DIR> [--apply]   冪等 (MARKER course-guide-v1)
"""
import sys, os, re
D = sys.argv[1]; APPLY = '--apply' in sys.argv
GA = 'G-PENH0Z4VT7'; MARK = 'course-guide-v1'
n = lambda s: [int(x) for x in s.split()]

C = {
'suonada': dict(
  url='https://suonada-cc.co.jp/course/index.html', green='メイングリーン使用時',
  tees=[('チャンピオン', n('437 384 526 477 193 365 577 187 428'), n('511 212 477 402 342 496 389 206 460')),
        ('バック', n('359 347 500 443 178 365 549 167 395'), n('465 179 443 373 342 496 354 171 434')),
        ('レギュラー', n('345 330 479 421 166 347 526 167 364'), n('451 168 367 347 327 478 339 143 366')),
        ('ゴールド', n('313 316 459 364 135 327 526 147 346'), n('425 130 336 329 314 465 324 143 349')),
        ('レディース', n('287 270 459 364 135 327 450 147 314'), n('368 130 336 291 314 465 324 143 349'))],
  par=(n('4 4 5 4 3 4 5 3 4'), n('5 3 4 4 4 5 4 3 4')),
  holes=[('7番 パー5（難易度1位）', 'レギュラー526ヤード。ティーショットの落ち場所は広めですが、2打目は長いクラブほど左右が絞られます。刻む判断が大事なホールです。'),
         ('8番 パー3（名物ホール）', 'レギュラー167ヤード。グリーンの後ろに水平線が広がります。見た目より奥は広く、右のOBに注意。'),
         ('12番 パー4', 'レギュラー367ヤード。池の横のティーからだと、グリーンまで約26メートルの打ち上げになります。'),
         ('17番 パー3', 'レギュラー143ヤード、約20メートルの打ち下ろし。谷風が吹くので、風を見て番手を決めます。'),
         ('18番 パー4', 'レギュラー366ヤード。2打目の地点から周防灘が見渡せます。')],
  note='難易度は公式の「ハンディキャップ1」のホールです。合計は各ホールの距離を足した数字で、公式の表の合計欄とは一部違います。',
  h2='料金と、早朝・午後のスルー', src='https://suonada-cc.co.jp/green%20fee/index.html',
  rows=[('18ホール セルフ', '平日 ¥9,200 ／ 土日祝 ¥15,900'), ('早朝・午後の18ホールスルー', '平日 ¥7,500 ／ 土日祝 ¥12,000'), ('2人で回るとき', '1人 ¥550 の割増'),
        ('レンタル', 'クラブ ¥3,300・シューズ ¥1,100'), ('キャンセル料', '土日祝・特別営業日は7日前から1組 ¥8,000')],
  text='公式サイトに載っている税込の料金です。早朝は日の出とともに、午後は13時から14時ごろのスタートで、予約制です（午後は当日予約もできます）。スルーのときは、ロッカー・浴場・レストラン・練習場・レンタル用品は使えません。1人で参加できるオープンコンペも毎月あります。',
  ja=('周防灘を望む、なだらかな丘のコースです。グリーンの奥に水平線が見える8番が名物。打ち上げと打ち下ろし、OBのかかるホールが多く、番手選びがスコアを分けます。東九州道の椎田南ICから約2分なので、北九州や大分からも行きやすい場所です。',
      'カートのフェアウェイ乗り入れ可', 'カートナビ付き。2022年10月から乗り入れできます。'),
  en=('Set on gentle hills overlooking the Suo-nada Sea. The par-3 8th, with the horizon behind the green, is the signature hole. Expect uphill and downhill shots and out-of-bounds on many holes. About 2 minutes from Shiida-minami IC.',
      'Carts allowed on the fairway', 'Carts have GPS navigation.'),
  ko=('스오나다 바다가 보이는 완만한 언덕 위의 코스입니다. 그린 뒤로 수평선이 펼쳐지는 8번 홀이 명물입니다. 오르막·내리막 샷과 OB가 있는 홀이 많습니다. 시이다미나미 IC에서 약 2분입니다.',
      '카트 페어웨이 진입 가능', '카트에 내비게이션이 있습니다.')),
'shimaseaside': dict(
  url='https://simascc.com/courseguide/', green='',
  tees=[('バック', n('393 206 514 426 435 380 493 194 300'), n('382 215 357 424 480 341 555 168 397')),
        ('レギュラー', n('351 180 479 397 413 370 478 182 285'), n('361 165 344 386 466 325 532 148 388')),
        ('フロント', n('328 144 442 380 391 340 460 171 270'), n('349 149 324 369 450 301 508 126 366')),
        ('レディース', n('320 123 407 340 296 298 368 130 260'), n('330 138 300 283 440 272 475 120 335'))],
  par=(n('4 3 5 4 4 4 5 3 4'), n('4 3 4 4 5 4 5 3 4')),
  holes=[('4番 パー4（難易度1位）', 'レギュラー397ヤードの打ち上げ。フェアウェイは広めで、2打目の距離感が決め手です。'),
         ('13番 パー4（難易度2位）', 'レギュラー386ヤード。眺めが開けるぶん、風と距離の読みが難しくなります。'),
         ('2番 パー3（難易度3位）', 'レギュラー180ヤード。バンカーに守られたグリーンをねらいます。'),
         ('11番 パー3', 'レギュラー165ヤードの池越え。バックからは215ヤードあります。'),
         ('17番 パー3', 'レギュラー148ヤード。水平線を見ながら打つ、海沿いらしいホールです。')],
  note='難易度は公式のハンデキャップ順です。',
  h2='練習場とコンペの目安', src='https://simascc.com/facility/',
  rows=[('練習場', '打撃練習場のほか、バンカー・アプローチ（2か所）・パッティング'), ('ドラコン向き', '4番・16番'), ('ニアピン向き', '8番・17番'), ('コンペルーム', 'あり（2階）'), ('食事', '海の見えるレストラン（2階）')],
  text='ドラコンとニアピンは、公式がすすめているホールです。コンペの幹事さんは、そのまま使えます。',
  ja=('海沿いに広がるコースで、ヤシの木と水平線の景色が持ち味です。レギュラーで6,250ヤード。フェアウェイは広めのホールもありますが、公式のコース紹介でも「風」が何度も出てくるほど、海風の読みがスコアを左右します。',
      '海風がいちばんの難所', '公式がいちばん難しいとしているのは、打ち上げの4番パー4です。'),
  en=('A seaside course with palm trees and ocean views, 6,250 yards from the regular tees. Reading the sea breeze is the key to scoring here. About 50 minutes from Fukuoka Airport by car.',
      'Wind is the main challenge', 'The club rates the uphill par-4 4th as the hardest hole.'),
  ko=('야자수와 바다 풍경이 매력인 해안 코스입니다. 레귤러 티 기준 6,250야드이며, 바닷바람을 읽는 것이 스코어의 열쇠입니다. 후쿠오카공항에서 차로 약 50분입니다.',
      '가장 큰 변수는 바닷바람', '가장 어려운 홀은 오르막 파4인 4번 홀입니다(공식 핸디캡 기준).')),
'nijo': dict(
  url='https://reserve.accordiagolf.com/golfCourse/fukuoka/nijo/layout', green='',
  tees=[('青', n('380 600 160 392 338 163 513 314 350'), n('371 226 547 459 505 381 207 358 354')),
        ('白', n('337 552 148 376 303 152 437 297 333'), n('360 155 459 430 459 360 150 343 337')),
        ('緑', n('316 477 137 233 292 90 437 237 313'), n('346 155 459 363 368 338 140 323 318')),
        ('赤', n('202 375 70 179 180 90 340 180 239'), n('332 138 323 318 287 274 122 172 229'))],
  par=(n('4 5 3 4 4 3 5 4 4'), n('4 3 5 4 5 4 3 4 4')),
  holes=[('13番 パー4（難易度1位）', '白430ヤード。パー4でいちばん長く、2打で届かせるのが難しい距離です。'),
         ('4番 パー4（難易度2位）', '白376ヤード。緑ティーは233ヤードと、ぐっと前に出ます。'),
         ('12番 パー5（難易度3位）', '白459ヤード。青からは547ヤードあります。'),
         ('2番 パー5（難易度4位）', '白552ヤード、青はちょうど600ヤード。このコースでいちばん長いホールです。'),
         ('3番 パー3（難易度18位）', '白148ヤード、赤は70ヤード。はじめての人もグリーンをねらえる距離です。')],
  note='難易度は公式のハンデキャップ順です。距離のもとは公式のヤーデージ表です。',
  h2='行く前に知っておきたいこと', src='https://reserve.accordiagolf.com/golfCourse/fukuoka/nijo/detail',
  rows=[('練習場', '9打席・150ヤード（15球 ¥220）'), ('ロッカー', 'ビジター ¥550'), ('カートの乗り入れ', 'ビジター 平日 ¥840 ／ 土日祝 ¥1,210（1人・希望制）'), ('浴場', '7〜9月はシャワーのみ。平日の午後スルーは使えません'), ('送迎バス', 'なし'), ('ドラコン／ニアピン向き', '7番・14番 ／ 3番・16番')],
  text='ラウンド後のバッグの片付けとクラブの清掃は、2026年7月27日からセルフです。料金は公式サイトの税込の金額です。',
  ja=('海を望む、1974年開場のコースです。設計は赤星弥次。白ティーで5,988ヤードと長くはありませんが、Threadsでは「短いけれど狭くて難しい」という声が目立ちます。赤ティーは4,050ヤードとかなり前にあるので、女性や始めたばかりの人を含む組でも回りやすいコースです。',
      'ティーで難しさが大きく変わる', '青は6,618ヤード、赤は4,050ヤード。2番パー5は青で600ヤードあります。'),
  en=('A course with sea views, opened in 1974. It is not long (5,988 yards from the white tees), but players often mention the narrow fairways. The red tees are far forward at 4,050 yards. About 55 minutes from Fukuoka Airport by car.',
      'Tees change the challenge', '6,618 yards from blue, 4,050 from red. The par-5 2nd is 600 yards from blue.'),
  ko=('바다가 보이는 1974년 개장 코스입니다. 화이트 티 5,988야드로 길지는 않지만, 페어웨이가 좁다는 평이 많습니다. 레드 티는 4,050야드로 앞쪽에 있습니다. 후쿠오카공항에서 차로 약 55분입니다.',
      '티에 따라 달라지는 난이도', '블루 6,618야드, 레드 4,050야드. 2번 파5는 블루 티에서 600야드입니다.')),
'satsuki-tenpai': dict(
  url='https://booking.pacificgolf.co.jp/?p=guide.course_layout&amp;cc_id=129', green='',
  tees=[('青', n('542 334 150 410 340 550 388 172 405'), n('410 530 160 570 372 356 390 145 400')),
        ('白', n('512 316 127 386 326 499 368 151 387'), n('380 505 145 532 358 341 375 127 389')),
        ('赤', n('450 232 109 301 304 452 291 120 318'), n('311 353 123 507 304 307 311 92 356'))],
  par=(n('5 4 3 4 4 5 4 3 4'), n('4 5 3 5 4 4 4 3 4')),
  holes=[('4番 パー4（難易度1位）', '白386ヤード。前半のヤマ場です。'),
         ('10番 パー4（難易度2位）', '白380ヤード。後半は、いきなり難しいホールから始まります。'),
         ('9番 パー4（難易度3位）', '白387ヤード。前半の最後に、長めのパー4が待っています。'),
         ('13番 パー5（難易度6位）', '白532ヤード、青570ヤード。このコースでいちばん長いホールです。'),
         ('17番 パー3（難易度18位）', '白127ヤード。青でも145ヤードなので、スコアを取り返したいホールです。')],
  note='難易度は公式のハンデキャップ順です。距離のもとは公式のヤーデージ表です。',
  h2='行く前に知っておきたいこと', src='https://booking.pacificgolf.co.jp/?p=guide.access_map&amp;cc_id=129',
  rows=[('回り方', 'キャディ付きとセルフから選べます（GPSナビ付き乗用カート）'), ('グリーン', 'バミューダとベントの2グリーン'), ('練習場', '8打席・220ヤード（25球 ¥330）'), ('レンタル', 'クラブ ¥3,300・シューズ ¥1,100（数に限りあり）'), ('クラブバス', 'なし')],
  text='料金は公式サイトの税込の金額です。レンタルは事前に問い合わせるよう案内されています。',
  ja=('筑紫野ICから車で約7分の、1982年開場のコースです。バンカーや池、木が効いていて、打ち上げ・打ち下ろしと平らなホールが混ざります。Threadsでは「グリーンが難しく、アップダウンが多い」という声があります。福岡市内から近い場所で、しっかり回りたい人に向いています。',
      '筑紫野ICから約7分', '白ティーで6,224ヤード、青で6,624ヤードです。'),
  en=('Opened in 1982, about 7 minutes from Chikushino IC. Bunkers, ponds and trees come into play, with a mix of uphill, downhill and flat holes. Players mention tricky greens and plenty of elevation change.',
      'About 7 min from Chikushino IC', '6,224 yards from the white tees, 6,624 from blue.'),
  ko=('1982년 개장, 지쿠시노 IC에서 차로 약 7분 거리의 코스입니다. 벙커·연못·나무가 효과적으로 배치되어 있고, 오르막과 내리막, 평탄한 홀이 섞여 있습니다. 그린이 어렵다는 평이 있습니다.',
      '지쿠시노 IC에서 약 7분', '화이트 티 6,224야드, 블루 티 6,624야드입니다.')),
'central': dict(
  url='https://reserve.accordiagolf.com/golfCourse/fukuoka/central_fukuoka/layout', green='Aグリーン使用時',
  tees=[('青', n('500 148 385 324 564 155 388 400 407'), n('488 204 383 331 307 446 167 488 423')),
        ('白', n('480 119 355 300 513 132 361 361 340'), n('461 151 365 298 285 384 153 460 405')),
        ('緑', n('470 119 330 272 494 132 336 291 315'), n('429 146 345 283 254 317 153 442 365')),
        ('赤', n('324 119 241 210 360 132 238 204 263'), n('349 133 241 210 200 266 153 367 290'))],
  par=(n('5 3 4 4 5 3 4 4 4'), n('5 3 4 4 4 4 3 5 4')),
  holes=[('5番 パー5（難易度1位）', '白513ヤード。青からは564ヤードで、このコースでいちばん長いホールです。'),
         ('18番 パー4（難易度2位）', '白405ヤード。最後に長いパー4が待っています。'),
         ('8番 パー4（難易度3位）', '白361ヤード。赤は204ヤードまで前に出ます。'),
         ('14番 パー4（難易度18位）', '白285ヤードの短いパー4。スコアを取り返したいホールです。'),
         ('2番 パー3（難易度9位）', '白119ヤード。赤ティーも同じ119ヤードです。')],
  note='難易度は公式のハンデキャップ順です。距離のもとは公式のヤーデージ表です。',
  h2='行く前に知っておきたいこと', src='https://reserve.accordiagolf.com/golfCourse/fukuoka/central_fukuoka/detail',
  rows=[('練習場', '5打席・30ヤード（30球 ¥300）。バンカー練習場あり'), ('ロッカー', 'ビジター ¥600'), ('カートの乗り入れ', 'ビジター 平日 ¥840 ／ 土日祝 ¥1,210（1人・希望制）'), ('レンタル', 'クラブ ¥4,400・シューズ ¥1,650'), ('送迎バス', 'なし'), ('ドラコン／ニアピン向き', '5番・12番 ／ 6番・16番')],
  text='バッグの積み下ろしは、2026年10月13日からセルフです。平日の午後スルーでは、ロッカーと浴場は使えません。料金は公式サイトの税込の金額です。',
  ja=('白ティーで5,923ヤード、赤ティーなら4,300ヤードと、距離の短い丘陵コースです。Threadsでも「距離が短く初心者向き」という声が集まっています。ただし18番は白405ヤードのパー4で、最後まで気は抜けません。クラブハウスは2024年にリニューアルしています。',
      '短めで回りやすい', '1975年開場。白で400ヤードを超えるパー4は18番だけです。'),
  en=('A short hillside course: 5,923 yards from the white tees and 4,300 from red, so it suits beginners and mixed groups. The 405-yard par-4 18th is a tough finish. About 35–45 minutes from Fukuoka Airport by car.',
      'Short and friendly', 'Opened in 1975; the clubhouse has been renovated.'),
  ko=('화이트 티 5,923야드, 레드 티 4,300야드의 짧은 구릉 코스로, 초보자가 있는 팀에도 어울립니다. 마지막 18번은 405야드의 긴 파4입니다. 후쿠오카공항에서 차로 약 35~45분입니다.',
      '짧고 편안한 코스', '1975년 개장. 클럽하우스를 리뉴얼했습니다.')),
}

td = 'style="padding:10px 12px;border-top:1px solid var(--line);text-align:right;white-space:nowrap;"'
tl = 'style="padding:10px 12px;border-top:1px solid var(--line);text-align:left;"'
TBL = 'style="width:100%;border-collapse:collapse;background:#fff;font-size:14px;line-height:1.7;"'
TH = 'style="padding:10px 12px;text-align:left;font-size:12px;color:var(--muted);"'; THR = TH.replace('left', 'right')
H3 = 'style="font-size:18px;font-weight:700;margin:32px 0 12px;color:var(--forest);"'
A = 'style="color:var(--forest);font-weight:700;text-decoration:underline;" target="_blank" rel="noopener"'

def block(c):
    for nme, o, i in c['tees']: assert len(o) == len(i) == 9, nme
    assert sum(c['par'][0]) == sum(c['par'][1]) == 36
    rows = '\n'.join(f'        <tr><td {tl}>{a}</td><td {td}>{sum(o):,}</td><td {td}>{sum(i):,}</td><td {td}><strong>{sum(o)+sum(i):,}</strong></td></tr>' for a, o, i in c['tees'])
    holes = '\n'.join(f'      <li style="padding:12px 0;border-top:1px solid var(--line);font-size:14px;line-height:1.8;"><strong>{a}</strong><br>{b}</li>' for a, b in c['holes'])
    info = '\n'.join(f'        <tr><td {tl}><strong>{a}</strong></td><td {tl}>{b}</td></tr>' for a, b in c['rows'])
    g = f'{c["green"]}の距離です。' if c['green'] else ''
    return f'''<!-- {MARK} -->
  <section class="section">
    <div class="sec-eyebrow">— Course Guide</div>
    <h2 class="sec-title">距離と注目のホール</h2>
    <p class="sec-desc">パー72。{g}<a href="{c['url']}" {A}>公式サイトのコース紹介</a>（2026年12月20日確認）を編集部がまとめました。</p>
    <div style="overflow-x:auto;"><table {TBL}>
        <tr><th {TH}>ティー（ヤード）</th><th {THR}>OUT</th><th {THR}>IN</th><th {THR}>合計</th></tr>
{rows}
    </table></div>
    <h3 {H3}>押さえておきたい5ホール</h3>
    <ul style="list-style:none;margin:0;padding:0;">
{holes}
    </ul>
    <p style="margin-top:14px;font-size:12px;line-height:1.7;color:var(--muted);">{c['note']}</p>
  </section>
  <section class="section section-sand">
    <div class="sec-eyebrow">— Before You Go</div>
    <h2 class="sec-title">{c['h2']}</h2>
    <div style="overflow-x:auto;margin-top:20px;"><table {TBL}>
{info}
    </table></div>
    <p style="margin-top:14px;font-size:14px;line-height:1.8;">{c['text']}</p>
    <p style="margin-top:8px;font-size:12px;line-height:1.7;color:var(--muted);">2026年12月20日に<a href="{c['src']}" {A}>公式サイト</a>で確認しました。変わることがあるので、予約のときにご確認ください。</p>
  </section>
<!-- /{MARK} -->
'''

INTRO = re.compile(r'(<div class="sec-eyebrow">— (?:The Course|코스 소개)</div>\s*<h2 class="sec-title">[\s\S]*?</h2>\s*<p>)([\s\S]*?)(</p>\s*<ul class="check-list">\s*<li><span class="check-icon">✓</span><div>)([\s\S]*?)(</div></li>)')
for k, c in C.items():
    p = os.path.join(D, f'course-{k}.html'); b = open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in b else '\n'; s = b.replace('\r\n', '\n'); g = s.count(GA)
    L = [c['ja'], c['en'], c['ko']]; hits = len(INTRO.findall(s)); assert hits == 3, (k, hits)
    it = iter(L)
    def rep(m):
        t, h, d = next(it); return f'{m[1]}{t}{m[3]}<strong>{h}</strong>{d}{m[5]}'
    s = INTRO.sub(rep, s)
    if MARK in s: s = re.sub(rf'<!-- {MARK} -->[\s\S]*?<!-- /{MARK} -->\n', lambda m: block(c), s); how = 'refresh'
    else:
        a = '<!-- /course-voices-v1 -->\n'; assert s.count(a) == 1, k; s = s.replace(a, a + block(c)); how = 'insert'
    assert s.count(GA) == g and '初心者から上級者まで幅広く' not in s
    s = s.replace('\n', nl); assert '\r\r' not in s
    print(f'{k:15} {how} intro3 ', [(t, sum(o) + sum(i)) for t, o, i in c['tees']], 'changed' if s != b else 'same')
    if APPLY: open(p, 'w', encoding='utf-8', newline='').write(s)
print('APPLIED' if APPLY else 'dry-run')
