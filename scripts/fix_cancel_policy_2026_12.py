# -*- coding: utf-8 -*-
"""「キャンセル無料（前日まで）」の誤りを、コースごとの実際の規定に置き換える (2026-12-20)
出典: じゃらんゴルフ「キャンセル規定」・楽天GORA「キャンセル料」(2026-12-20 取得)。2組以下の予約の場合。
使い方: python scripts/fix_cancel_policy_2026_12.py <DIR> [--apply]   冪等
"""
import sys, os, re
D = sys.argv[1]; APPLY = '--apply' in sys.argv; GA = 'G-PENH0Z4VT7'
def both(d, a, b): # 平日・土日祝とも d 日前から 1組
    if a == b: return (f'{d}日前から1組¥{a:,}', f'¥{a:,} per group from {d} days before', f'{d}일 전부터 1팀 ¥{a:,}')
    return (f'{d}日前から1組 平日¥{a:,}・土日祝¥{b:,}', f'from {d} days before, ¥{a:,} per group (weekdays) / ¥{b:,} (weekends, holidays)', f'{d}일 전부터 1팀 평일 ¥{a:,}·주말/공휴일 ¥{b:,}')
def we(d, b): return (f'土日祝は{d}日前から1組¥{b:,}', f'weekends/holidays: ¥{b:,} per group from {d} days before', f'주말·공휴일은 {d}일 전부터 1팀 ¥{b:,}')
ACC = both(7, 4000, 8000); PGM = we(7, 8000)
NOSHOW = ('連絡なしのキャンセルだけ', 'only if you cancel without notice', '연락 없이 취소한 경우에만 발생')
C = {
 'ariake': NOSHOW, 'kurume': ('当日までに連絡がないと全額', 'full fee if you do not cancel by the day of play', '당일까지 연락이 없으면 전액'),
 'ukiha': NOSHOW, 'mission': ('なし（じゃらん掲載）', 'none (per Jalan Golf)', '없음 (자란골프 게재)'), 'newui': ('規定なし（じゃらん掲載）', 'no set policy (per Jalan Golf)', '규정 없음 (자란골프 게재)'),
 'asoiizuka': ('3日前からプレー料金×人数', 'full play fee for everyone from 3 days before', '3일 전부터 플레이 요금×인원'),
 'central': ACC, 'kaho': ACC, 'nijo': ACC, 'pheasant': ACC,
 'century': ('1週間前から1組¥13,200・当日は全額', '¥13,200 per group from 1 week before, full fee on the day', '1주일 전부터 1팀 ¥13,200·당일은 전액'),
 'chikushigaoka': both(7, 8000, 10000),
 'chikushino': ('7日前から1人¥2,000（2027年1月からは3日前の正午以降1人¥3,000）', '¥2,000 per person from 7 days before (from Jan 2027: ¥3,000 per person after noon, 3 days before)', '7일 전부터 1인 ¥2,000 (2027년 1월부터는 3일 전 정오 이후 1인 ¥3,000)'),
 'chisan-onga': PGM, 'daihakata': PGM, 'kitakyushu': PGM, 'moonlake': PGM, 'satsuki-ryuoh': PGM, 'satsuki-tenpai': PGM, 'seitanomori': PGM, 'suonada': PGM,
 'dazaifu': both(7, 4000, 12000),
 'fukuokakokusai': we(14, 8000),
 'hisayama': ('3日前の17時以降 1人 平日¥1,000・土日祝¥3,000', 'per person after 5 pm, 3 days before: ¥1,000 (weekdays) / ¥3,000 (weekends, holidays)', '3일 전 17시 이후 1인 평일 ¥1,000·주말/공휴일 ¥3,000'),
 'ito': both(7, 6600, 6600),
 'jruchino': ('前日と当日は1人¥2,000（キャディ付きの当日は¥3,000）', '¥2,000 per person on the day before or the day of play (¥3,000 on the day with a caddie)', '전날·당일 1인 ¥2,000 (캐디 동반 당일은 ¥3,000)'),
 'lakeside': ('3日前から1組¥4,000・当日¥8,000（2027年3月まで）', '¥4,000 per group from 3 days before, ¥8,000 on the day (until March 2027)', '3일 전부터 1팀 ¥4,000·당일 ¥8,000 (2027년 3월까지)'),
 'nishinihon': ('平日は3日前・土日祝は7日前から1組¥5,000', '¥5,000 per group from 3 days before (weekdays) / 7 days before (weekends, holidays)', '평일 3일 전·주말/공휴일 7일 전부터 1팀 ¥5,000'),
 'ogori': ('1週間前から1組¥5,000〜10,000', '¥5,000–10,000 per group from 1 week before', '1주일 전부터 1팀 ¥5,000~10,000'),
 'sevenmillion': ('土日祝は1週間を切ると1組¥10,000', 'weekends/holidays: ¥10,000 per group within 1 week', '주말·공휴일은 1주일 이내 1팀 ¥10,000'),
 'shimaseaside': both(10, 10000, 10000),
 'takaha': we(3, 5500), 'wakamiya': both(5, 4000, 4000),
 'yamejoyo': ('前日から1組 平日¥4,000・土日祝¥8,000', 'from the day before, ¥4,000 per group (weekdays) / ¥8,000 (weekends, holidays)', '전날부터 1팀 평일 ¥4,000·주말/공휴일 ¥8,000'),
}
PAT = [(re.compile(r'✅ <strong>キャンセル無料</strong>\s*（前日まで）'), 0), (re.compile(r'✅ <strong>Free cancel</strong>\s*\(until day before\)'), 1), (re.compile(r'✅ <strong>무료 취소</strong>\s*[（(]전날까지[）)]'), 2)]
FMT = ['<strong>キャンセル料</strong> {}（12/20確認）', '<strong>Cancellation fee</strong>: {} (checked Dec 20)', '<strong>취소 수수료</strong> {} (12/20 확인)']
# 3組以上だと対象になる日が早まるコース
G2 = set('central kaho nijo pheasant chisan-onga daihakata kitakyushu moonlake satsuki-ryuoh satsuki-tenpai seitanomori lakeside hisayama'.split())
FMT2 = [FMT[0].replace('（12/20確認）', '（2組以下・12/20確認）'), FMT[1].replace('(checked', '(up to 2 groups; checked'), FMT[2].replace('(12/20', '(2팀 이하·12/20')]
GEN = ['<strong>キャンセル料</strong>はコースごとに違います（多くは3〜14日前から）', '<strong>Cancellation fees</strong> vary by course (often from 3–14 days before)', '<strong>취소 수수료</strong>는 코스마다 다릅니다 (대부분 3~14일 전부터)']
def run(f, fn):
    p = os.path.join(D, f); s = o = open(p, encoding='utf-8', newline='').read(); s, info = fn(s)
    assert s.count(GA) == o.count(GA) and s.count('\r\n') == o.count('\r\n')
    print(f'{f:32}', info)
    if APPLY and s != o: open(p, 'w', encoding='utf-8', newline='').write(s)
def micro(txt):
    def g(s):
        n = []
        for rx, i in PAT: s, c = rx.subn(lambda m: txt[i], s); n.append(c)
        return s, n
    return g
for k, v in C.items(): run(f'course-{k}.html', micro([(FMT2 if k in G2 else FMT)[i].format(v[i]) for i in range(3)]))
run('area-chikuho.html', micro(GEN))
def rep(pairs):
    def g(s):
        n = 0
        for a, b in pairs:
            c = s.count(a); assert c or b in s, a; s = s.replace(a, b); n += c
        return s, n
    return g
run('book-fukuoka-beginner.html', rep([('前日まではキャンセル無料が多い', 'キャンセル料がかかる日を確かめる'),
 ('天候や体調に不安がある場合でも、多くのプランは前日まで無料でキャンセル可能。予約画面のキャンセルポリシーを確認してください。', '福岡のコースは、プレー日の3〜14日前からキャンセル料がかかるところが多く、1組¥4,000〜10,000ほどが目安です。予約画面のキャンセル規定で、いつまで無料かを先に見ておきましょう。')]))
run('book-fukuoka-tomorrow.html', rep([('③通常は前日まで無料キャンセル可ですが、直前予約の一部プランは即時キャンセル料が発生する場合があるため、予約画面の「キャンセル規定」を必ず確認してください。', '③福岡では3〜14日前からキャンセル料がかかるコースが多く、明日や明後日の予約は、予約した時点で対象になることがあります。予約画面の「キャンセル規定」を必ず確認してください。')]))
run('book-wakamiya-ko.html', rep([('당일 취소 시 캔슬료가 발생합니다. 전일까지는 무료 취소 가능.', '플레이 5일 전부터 취소 시 1팀당 4,000엔의 취소 수수료가 발생합니다 (2026년 12월 20일 확인).')]))
print('APPLIED' if APPLY else 'dry-run')
