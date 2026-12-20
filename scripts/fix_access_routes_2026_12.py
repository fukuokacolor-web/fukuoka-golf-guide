# -*- coding: utf-8 -*-
"""アクセスページの経路の誤りを直す (2026-12-20・7コース+西戸崎のコースページ)
出典 (12/20 確認): 西戸崎=公式 access.html / 小郡=公式 access / 志摩=公式 access+じゃらん(今宿IC 13km) /
クラシック=公式(若宮ICは福岡ICより北) / 茜・油山・芥屋=楽天GORA の交通情報 (筑穂IC 5km以内・堤 5km以内・前原IC 10km以内)
使い方: python scripts/fix_access_routes_2026_12.py <DIR> [--apply]   冪等
"""
import sys, os
D = sys.argv[1]; APPLY = '--apply' in sys.argv; GA = 'G-PENH0Z4VT7'
# (旧, 新, 想定件数)
R = {
'access-aburayama.html': [
 ('野芥IC（のけIC）', '堤IC（つつみIC）', 2), ('<li>油山方面へ一般道で約5〜10分走行</li>', '<li>堤ICから一般道で約8分</li>', 1),
 ('<li>ICから油山方面へ約5〜10分</li>', '<li>堤ICから約8分</li>', 1), ('最寄インターは「野芥IC」です', '最寄インターは「堤IC」です', 1),
 ('Noke IC (野芥IC)', 'Tsutsumi IC (堤IC)', 2), ('Head toward Mt. Aburayama on local roads — approx. 5–10 min', 'Head toward Mt. Aburayama on local roads — approx. 8 min', 1),
 ('Head toward Aburayama — approx. 5–10 min from IC', 'Head toward Aburayama — approx. 8 min from IC', 1), ('Nearest interchange: Noke IC.', 'Nearest interchange: Tsutsumi IC.', 1),
 ('노케 IC(野芥IC)', '쓰쓰미 IC(堤IC)', 2), ('일반도로 약 5〜10분 주행', '일반도로 약 8분 주행', 1), ('IC에서 아부라야마 방면 약 5〜10분', 'IC에서 아부라야마 방면 약 8분', 1), ('IC는 노케 IC입니다', 'IC는 쓰쓰미 IC입니다', 1)],
'access-akane.html': [
 ('<li>福岡空港から福岡都市高速・福北ゆたか線方面へ</li>', '<li>福岡空港から国道201号・八木山バイパス（有料）へ</li>', 1),
 ('<li>八木山バイパス経由で飯塚市へ（約40〜45分）</li>', '<li>筑穂ICで降りる</li>', 1),
 ('<li>飯塚市内から大分地区方面へ約10〜15分</li>', '<li>筑穂ICからコースまで5km以内（楽天GORA）</li>', 1),
 ('福岡北九州自動車道利用', '八木山バイパス利用', 1), ('<li>博多から福岡北九州自動車道（北九州方面）へ</li>', '<li>博多から国道201号・八木山バイパス（有料）へ</li>', 1),
 ('<li>筑穂ICで降りる（約35〜40分）</li>', '<li>筑穂ICで降りる</li>', 1), ('<li>ICから飯塚市大分方面へ約15分</li>', '<li>筑穂ICからコースまで5km以内（楽天GORA）</li>', 1),
 ('八木山バイパス（国道201号線）経由でもアクセス可能。飯塚市街地からコースまで約15分です。', '最寄りは八木山バイパス（国道201号線）の筑穂ICです。', 1),
 ('Take the Fukuoka Urban Expressway toward Fukuhoku Yutaka Line', 'Take Route 201 and the Yagiyama Bypass (toll road)', 1),
 ('Via Yagiyama Bypass (Route 201) toward Iizuka City (approx. 40–45 min)', 'Exit at Chikuho IC', 1), ('Head toward Daibun district in Iizuka — approx. 10–15 min', 'The course is within 5 km of Chikuho IC', 1),
 ('Via Fukuoka-Kitakyushu Expressway', 'Via Yagiyama Bypass', 1), ('Take the Fukuoka-Kitakyushu Expressway from Hakata', 'Take Route 201 and the Yagiyama Bypass (toll road) from Hakata', 1),
 ('Exit at Chikuho IC (approx. 35–40 min from Hakata)', 'Exit at Chikuho IC', 1), ('Head toward Iizuka Daibun — approx. 15 min from IC', 'The course is within 5 km of Chikuho IC', 1),
 ('Also reachable via Yagiyama Bypass (Route 201). Approx. 15 min from Iizuka city center to the course.', 'The nearest interchange is Chikuho IC on the Yagiyama Bypass (Route 201).', 1),
 ('후쿠오카 도시 고속도로 → 후쿠호쿠 유타카선 방면 진입', '국도 201호선·야기야마 바이패스(유료) 이용', 1), ('야기야마 바이패스 (국도 201호선) 경유 이이즈카시 방면 (약 40〜45분)', '치쿠호 IC에서 하차', 1),
 ('이이즈카시내에서 다이분 지구 방면으로 약 10〜15분', '치쿠호 IC에서 5km 이내', 1), ('하카타에서 후쿠오카 기타큐슈 자동차도로 진입', '하카타에서 국도 201호선·야기야마 바이패스(유료) 이용', 1),
 ('치쿠호 IC에서 하차 (하카타에서 약 35〜40분)', '치쿠호 IC에서 하차', 1), ('<li>이이즈카 다이분 방면으로 약 15분</li>', '<li>치쿠호 IC에서 5km 이내</li>', 1),
 ('茜カントリークラブ', '茜ゴルフクラブ', None), ('Akane Country Club', 'Akane Golf Club', None), ('아카네 컨트리 클럽', '아카네 골프 클럽', None)],
'access-classic.html': [
 ('<li>福岡空港から九州自動車道（鳥栖方面）へ</li>', '<li>福岡空港から九州自動車道（北九州方面）へ</li>', 1), ('Take the Kyushu Expressway toward Tosu', 'Take the Kyushu Expressway toward Kitakyushu', 1),
 ('규슈 자동차도로 (도스 방면) 진입', '규슈 자동차도로 (기타큐슈 방면) 진입', 1)],
'access-keya.html': [
 ('前原ICを降りてからも約15kmあります。時間に余裕を持ってお越しください。', '前原ICから10km以内です（楽天GORA）。時間に余裕を持ってお越しください。', 1),
 ('芥屋方面へ県道54号線を約15km走行', '芥屋方面へ県道54号線を走行（10km以内）', 1), ('前原ICから芥屋方面へ約15km・20分', '前原ICから芥屋方面へ10km以内', 1),
 ('about 15 km from Maebaru IC', 'within 10 km of Maebaru IC', 1), ('toward Keya — approx. 15 km</li>', 'toward Keya — within 10 km</li>', 1), ('toward Keya — approx. 15 km / 20 min from IC', 'toward Keya — within 10 km of the IC', 1),
 ('마에바루 IC에서도 약 15km 있으므로', '마에바루 IC에서 10km 이내이지만', 1), ('케야 방면으로 약 15km 주행', '케야 방면으로 주행 (10km 이내)', 1), ('케야 방면으로 약 15km·20분', '케야 방면으로 10km 이내', 1)],
'access-shimaseaside.html': [
 ('糸島半島の西端に位置します。前原ICを降りてからも約15kmあります。時間に余裕を持ってお越しください。', '今宿ICから約13kmです（じゃらん）。朝のラッシュ時は、公式が前原ICの利用をすすめています。', 1),
 ('<li>前原ICで降りる（約35〜40分）</li>', '<li>今宿ICで降りる（朝のラッシュ時は前原ICがおすすめ・公式）</li>', 1), ('<li>前原ICから糸島市西部・志摩野北方面へ県道54号線を約15km走行</li>', '<li>今宿ICから約13km走行</li>', 1),
 ('<li>前原ICで降りる（天神から約30〜35分）</li>', '<li>今宿ICで降りる（朝のラッシュ時は前原ICがおすすめ・公式）</li>', 1), ('<li>前原ICから志摩野北方面へ約15km・20分</li>', '<li>今宿ICから志摩野北方面へ約13km</li>', 1),
 ('The course is at the western tip of the Itoshima Peninsula — about 15 km from Maebaru IC. Allow extra travel time.', 'The course is about 13 km from Imajuku IC. During the morning rush, the club recommends using Maebaru IC instead.', 1),
 ('Exit at Maebaru IC (approx. 35–40 min)', 'Exit at Imajuku IC (Maebaru IC is recommended during the morning rush)', 1), ('Head west on Prefectural Road 54 toward Shima-Nogita — approx. 15 km', 'Drive about 13 km from Imajuku IC', 1),
 ('Exit at Maebaru IC (approx. 30–35 min from Tenjin)', 'Exit at Imajuku IC (Maebaru IC is recommended during the morning rush)', 1), ('Head toward Shima-Nogita — approx. 15 km / 20 min from IC', 'Drive about 13 km from Imajuku IC', 1),
 ('이토시마 반도 서쪽 끝에 위치합니다. 마에바루 IC에서도 약 15km 있으므로 시간 여유를 갖고 출발하세요.', '이마주쿠 IC에서 약 13km입니다. 아침 러시아워에는 마에바루 IC 이용을 권장합니다(공식).', 1),
 ('마에바루 IC에서 하차 (약 35〜40분)', '이마주쿠 IC에서 하차 (아침 러시아워에는 마에바루 IC 권장)', 1), ('현도 54호선으로 이토시마시 서부·시마노기타 방면으로 약 15km 주행', '이마주쿠 IC에서 약 13km 주행', 1),
 ('마에바루 IC에서 하차 (텐진에서 약 30〜35분)', '이마주쿠 IC에서 하차 (아침 러시아워에는 마에바루 IC 권장)', 1), ('시마노기타 방면으로 약 15km·20분', '이마주쿠 IC에서 약 13km', 1)],
'access-ogori.html': [
 ('<li>ICから国道322号線経由で小郡市三沢方面へ約15分</li>', '<li>鳥栖ICから国道3号線・基山経由で小郡（三沢）方面へ約10分（公式）</li>', 1), ('<li>ICから小郡市三沢方面へ約15分</li>', '<li>鳥栖ICから小郡（三沢）方面へ約10分（公式）</li>', 1),
 ('大分自動車道の小郡ICからも約10分。久留米・太宰府方面からもアクセス良好です。', '九州自動車道の筑紫野ICからは約15分です（公式）。', 1),
 ('Head toward Ogori City Misawa via Route 322 — approx. 15 min', 'Take Route 3 via Kiyama toward Ogori (Misawa) — approx. 10 min', 1), ('Head toward Misawa, Ogori — approx. 15 min from IC', 'Head toward Misawa, Ogori — approx. 10 min from IC', 1),
 ('Also accessible from Ogori IC on the Oita Expressway (approx. 10 min). Easy access from Kurume and Dazaifu.', 'Also about 15 min from Chikushino IC on the Kyushu Expressway.', 1),
 ('국도 322호선 경유 오고리시 미사와 방면으로 약 15분', '국도 3호선·기야마 경유 오고리(미사와) 방면으로 약 10분', 1), ('미사와·오고리 방면으로 약 15분', '미사와·오고리 방면으로 약 10분', 1),
 ('오이타 자동차도로 오고리 IC에서도 약 10분. 구루메·다자이후 방면에서도 접근이 좋습니다.', '규슈 자동차도로 지쿠시노 IC에서는 약 15분입니다.', 1)],
'access-saitozaki.html': [
 ('最寄りIC：福岡都市高速「香椎浜IC」', '最寄りの出入口：福岡都市高速6号線「アイランドシティ」', 1), ('<li>福岡空港から国道3号線または福岡都市高速に乗る</li>', '<li>福岡空港から福岡都市高速に乗る</li>', 1),
 ('<li>福岡都市高速「香椎浜IC」で降りる（約15分）</li>', '<li>6号線の「アイランドシティ」出入口で降りる</li>', 1), ('<li>海の中道方面へ進み、西戸崎へ一般道を走行（約15〜20分）</li>', '<li>県道59号線を志賀島方面へ約15分（公式）</li>', 1),
 ('<li>福岡都市高速「香椎東IC」または「香椎浜IC」で降りる</li>', '<li>福岡都市高速6号線「アイランドシティ」出入口で降り、県道59号線を約15分（公式）</li>', 1), ('<li>海の中道（国道3号線）を経由し西戸崎へ（約15〜25分）</li>', '<li>九州自動車道からは古賀ICで降り、国道3号線・県道59号線で約25分（公式）</li>', 1),
 ('（博多駅から乗り換えなし約30分）。駅からゴルフ場まではタクシーで約10〜15分。', '（博多駅からは鹿児島本線の香椎駅で香椎線に乗り換え）。駅からゴルフ場まではタクシーで約5分です（公式）。西戸崎渡船場からの送迎バスもあります（事前予約が必要・公式）。', 1),
 ('Nearest IC: Kashiihama IC (Fukuoka Urban Expressway)', 'Nearest exit: Island City (Fukuoka Urban Expressway Route 6)', 1), ('From Fukuoka Airport, take National Route 3 or the Fukuoka Urban Expressway', 'From Fukuoka Airport, take the Fukuoka Urban Expressway', 1),
 ('Exit at Kashiihama IC (approx. 15 min)', 'Exit at Island City on Route 6', 1), ('Continue on local roads via Uminonakamichi toward Saitozaki (approx. 15–20 min)', 'Take Prefectural Road 59 toward Shikanoshima (approx. 15 min)', 1),
 ('Exit at "Kashii Higashi IC" or "Kashiihama IC" on the Fukuoka Urban Expressway', 'Exit at Island City on the Fukuoka Urban Expressway Route 6, then take Prefectural Road 59 (approx. 15 min)', 1),
 ('Take the Uminonakamichi road (Route 3) west toward Saitozaki (approx. 15–25 min)', 'From the Kyushu Expressway: exit at Koga IC, then Route 3 and Prefectural Road 59 (approx. 25 min)', 1),
 ('(direct ~30 min from Hakata Station). From the station, take a taxi approx. 10–15 min to the course.', '(from Hakata, take the Kagoshima Line and change at Kashii Station). The course is about 5 min from the station by taxi. The club also runs a shuttle bus from the Saitozaki ferry terminal (advance booking required).', 1),
 ('가장 가까운 IC：후쿠오카 도시 고속도로 「가시이하마 IC」', '가장 가까운 출입구: 후쿠오카 도시 고속도로 6호선 「아일랜드시티」', 1), ('후쿠오카 공항에서 국도 3호선 또는 후쿠오카 도시 고속도로 진입', '후쿠오카 공항에서 후쿠오카 도시 고속도로 진입', 1),
 ('도시 고속도로 「가시이하마 IC」에서 하차（약 15분）', '6호선 「아일랜드시티」 출입구에서 하차', 1), ('우미노나카미치를 경유하여 사이토자키 방면으로 일반 도로 약 15〜20분', '현도 59호선으로 시카노시마 방면 약 15분', 1),
 ('후쿠오카 도시 고속도로 「가시이 히가시 IC」또는 「가시이하마 IC」에서 하차', '후쿠오카 도시 고속도로 6호선 「아일랜드시티」 출입구에서 하차 후 현도 59호선으로 약 15분', 1),
 ('우미노나카미치（국도 3호선）를 경유하여 사이토자키로（약 15〜25분）', '규슈 자동차도로 고가 IC에서는 국도 3호선·현도 59호선으로 약 25분', 1),
 ('（하카타역에서 직통 약 30분）. 역에서 골프장까지 택시로 약 10〜15분.', ' (하카타역에서 가고시마 본선을 타고 가시이역에서 환승). 역에서 골프장까지 택시로 약 5분입니다. 사이토자키 선착장에서 셔틀버스도 있습니다 (사전 예약 필요).', 1)],
'book-fukuoka-access.html': [
 ('JR西戸崎駅・博多駅から乗り換えなし約30分', 'JR西戸崎駅・博多駅から香椎駅で乗り換え', 2),
 ('（<b>博多駅から乗り換えなし約30分</b>／駅からタクシー約10〜15分）', '（<b>博多駅から香椎駅で香椎線に乗り換え</b>／駅からタクシー約5分。予約制の送迎バスもあり・公式）', 1)],
'course-saitozaki.html': [
 ('<div class="access-value">香椎浜ランプ</div>', '<div class="access-value">アイランドシティ出入口から約15分</div>', 1), ('<div class="access-value">Kashiihama ramp</div>', '<div class="access-value">Island City exit (~15 min)</div>', 1),
 ('<div class="access-value">가시이하마 램프</div>', '<div class="access-value">아일랜드시티 출입구에서 약 15분</div>', 1)],
}
for f, L in R.items():
    p = os.path.join(D, f); s = o = open(p, encoding='utf-8', newline='').read(); c = 0
    for a, b, n in L:
        k = s.count(a)
        if k == 0: assert b in s, (f, a); continue
        assert n is None or k == n, (f, a, k); s = s.replace(a, b); c += k
    assert s.count(GA) == o.count(GA) and s.count('\r\n') == o.count('\r\n')
    print(f'{f:28} {c}')
    if APPLY and s != o: open(p, 'w', encoding='utf-8', newline='').write(s)
print('APPLIED' if APPLY else 'dry-run')
