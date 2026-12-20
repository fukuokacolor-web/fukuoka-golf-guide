# -*- coding: utf-8 -*-
"""アクセス欄の値が「最寄IC」のままだったコースに IC 名を入れ、確認できない「送迎」の表記を消す (2026-12-20)
出典 (12/20 確認): 公式サイト / じゃらんゴルフ / 楽天GORA の交通情報。距離が出典で食い違うコースは IC 名だけ。
使い方: python scripts/fix_nearest_ic_2026_12.py <DIR> [--apply]   冪等
"""
import sys, os, glob, re
D = sys.argv[1]; APPLY = '--apply' in sys.argv; GA = 'G-PENH0Z4VT7'
K = lambda j, e, k, src: (j, e, k, src)
IC = {
 'aburayama': (None, 'Tsutsumi IC (~8 min)', '쓰쓰미 IC에서 약 8분', 'JA表示と同じ'),
 'central': ('筑紫野ICから約15km', 'Chikushino IC (~15 km)', '지쿠시노 IC에서 약 15km', '公式(アコーディア)'),
 'chikushino': ('筑紫野ICから10km以内', 'Chikushino IC (within 10 km)', '지쿠시노 IC에서 10km 이내', 'じゃらん・楽天'),
 'chisan-onga': ('鞍手ICから10km以内', 'Kurate IC (within 10 km)', '구라테 IC에서 10km 이내', '楽天'),
 'classic': ('若宮ICから車で約10分', 'Wakamiya IC (~10 min)', '와카미야 IC에서 약 10분', '公式'),
 'daihakata': ('野多目ICから約14km', 'Notame IC (~14 km)', '노타메 IC에서 약 14km', 'じゃらん(10km+4km)・楽天15km以内'),
 'dazaifu': ('太宰府ICから約7km・15分', 'Dazaifu IC (~7 km, 15 min)', '다자이후 IC에서 약 7km·15분', 'じゃらん'),
 'jruchino': ('穂波東ICから約13km・20分', 'Honami-higashi IC (~13 km, 20 min)', '호나미히가시 IC에서 약 13km·20분', 'じゃらん'),
 'kaho': ('福岡ICから約29km', 'Fukuoka IC (~29 km)', '후쿠오카 IC에서 약 29km', '公式(アコーディア)'),
 'keya': ('前原IC', 'Maebaru IC', '마에바루 IC', '楽天 (10km以内。アクセスページは約15kmなので距離は書かない)'),
 'koga': ('古賀IC', 'Koga IC', '고가 IC', 'アクセスページ'),
 'kyushugc': ('山路ランプから5km以内', 'Sanji ramp (within 5 km)', '산지 램프에서 5km 이내', '楽天'),
 'lakeside': ('穂波西ICから約5分', 'Honami-nishi IC (~5 min)', '호나미니시 IC에서 약 5분', 'じゃらん'),
 'moonlake': ('鞍手ICから約9分', 'Kurate IC (~9 min)', '구라테 IC에서 약 9분', '公式(アクセスページに記録)'),
 'newui': ('古賀IC・若宮ICから約18km', 'Koga IC / Wakamiya IC (~18 km)', '고가 IC·와카미야 IC에서 약 18km', 'じゃらん'),
 'nishinihon': ('八幡ICから車で約11分', 'Yahata IC (~11 min)', '야하타 IC에서 약 11분', '公式'),
 'queenshill': ('前原IC', 'Maebaru IC', '마에바루 IC', '楽天 (15km以内。アクセスページは約5km)'),
 'raizan': ('今宿ICから約9km', 'Imajuku IC (~9 km)', '이마주쿠 IC에서 약 9km', '公式'),
 'saitozaki': ('香椎浜ランプ', 'Kashiihama ramp', '가시이하마 램프', '楽天・アクセスページ'),
 'satsuki-ryuoh': ('福岡ICから約20分', 'Fukuoka IC (~20 min)', '후쿠오카 IC에서 약 20분', 'じゃらん'),
 'satsuki-tenpai': ('筑紫野ICから5km以内', 'Chikushino IC (within 5 km)', '지쿠시노 IC에서 5km 이내', 'じゃらん・楽天'),
 'seitanomori': ('黒崎ランプから約4km', 'Kurosaki ramp (~4 km)', '구로사키 램프에서 약 4km', 'じゃらん'),
 'sevenmillion': ('野芥ランプ', 'Noke ramp', '노케 램프', '楽天・アクセスページ'),
 'shimaseaside': ('今宿ICから約13km', 'Imajuku IC (~13 km)', '이마주쿠 IC에서 약 13km', 'じゃらん'),
 'sunlake': ('みやま柳川ICから10km以内', 'Miyama-Yanagawa IC (within 10 km)', '미야마야나가와 IC에서 10km 이내', '楽天'),
 'suonada': ('椎田南ICから約2km・2分', 'Shiida-minami IC (~2 km, 2 min)', '시이다미나미 IC에서 약 2km·2분', '公式'),
 'yamejoyo': ('八女ICから15km以内', 'Yame IC (within 15 km)', '야메 IC에서 15km 이내', 'じゃらん・楽天'),
 'yasukogen': ('筑後小郡IC・筑紫野IC', 'Chikugo-Ogori IC / Chikushino IC', '지쿠고오고리 IC·지쿠시노 IC', '公式'),
}
BUS = {  # 公式に送迎の案内があるコース
 'saitozaki': ('車のほか、西戸崎渡船場からの送迎バスがあります（事前予約が必要・公式）。', 'Come by car, or use the club shuttle from the Saitozaki ferry terminal (advance booking required).', '차량 외에 사이토자키 선착장에서 셔틀버스가 있습니다 (사전 예약 필요).'),
 'koga': ('車での来場が便利です。クラブバスは予約制です（公式）。', 'A car is the easiest way to get here. The club bus runs by reservation only.', '차량 이용이 편리합니다. 클럽 버스는 예약제입니다.'),
}
CAR = ('レンタカーなど車での来場が便利です。', 'A rental car is the easiest way to get here.', '렌터카 이용이 편리합니다.')
OLD = (['レンタカーや送迎でスムーズに到着できます。'], ['Easy by rental car or courtesy bus.', 'Reach the course by rental car or courtesy bus.'], ['렌터카나 셔틀로 간편하게 도착합니다.'])
PH = ('最寄IC', 'Nearest IC', '최근 IC')
tot = [0, 0]; files = 0
for p in sorted(glob.glob(os.path.join(D, 'course-*.html'))):
    k = os.path.basename(p)[7:-5]; s = o = open(p, encoding='utf-8', newline='').read(); a = b = 0
    if k in IC:
        for i in range(3):
            q = f'<div class="access-value">{PH[i]}</div>'
            if IC[k][i]: a += s.count(q); s = s.replace(q, f'<div class="access-value">{IC[k][i]}</div>')
    new = BUS.get(k, CAR)
    for i in range(3):
        for q in OLD[i]: b += s.count(q); s = s.replace(q, new[i])
    assert s.count(GA) == o.count(GA) and s.count('\r\n') == o.count('\r\n')
    if s != o:
        files += 1; tot[0] += a; tot[1] += b
        print(f'{k:16} IC {a} 送迎 {b}  {IC.get(k, ("-",)*4)[0] or "-"}  [{IC.get(k, ("",)*4)[3]}]')
        if APPLY: open(p, 'w', encoding='utf-8', newline='').write(s)
    for q in [f'access-value">{x}<' for x in PH] + sum(OLD, []): 
        if q in s: print('  !! 残り', k, q)
print('files', files, 'IC', tot[0], '送迎', tot[1], 'APPLIED' if APPLY else 'dry-run')
