#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""「接待ゴルフ5選」→「7選」(guide-index / sitemap-guide)・外国人向けページと hub-compe のクイーンズヒルの記載を 2027-01-01 の事実に。冪等。
Usage: python scripts/fix_leftovers_2027_01.py [--apply]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
PLAN = {
    "guide-index.html": [("接待ゴルフ・名門 5選", "接待ゴルフ 7選"), ("小倉CC・クラシックGC・芥屋など格式コース。幹事チェックリスト・予算目安つき。", "ネット予約できる4コースと、紹介・公式予約の名門3コース。平日料金・服装・幹事のチェックリストつき。")],
    "sitemap-guide.html": [
        ("🏆 接待ゴルフ5選<span>小倉CC・クラシックGC・芥屋・名門コース幹事チェックリスト付</span>", "🏆 接待ゴルフ7選<span>センチュリー・太宰府・西日本・久山と名門3コース・幹事チェックリスト付</span>"),
        ("Business &amp; Entertainment Golf 5 picks (JA)<span>Kokura CC · Classic GC · Keya · prestige courses · host checklist</span>", "Business &amp; Entertainment Golf 7 picks (JA)<span>Century · Dazaifu · Nishi-Nippon · Hisayama + 3 prestige clubs · host checklist</span>"),
        ("접대 골프 5선 (일본어판)<span>고쿠라CC·클래식GC·케야·명문 코스·간사 체크리스트 포함</span>", "접대 골프 7선 (일본어판)<span>센추리·다자이후·니시니혼·히사야마와 명문 3코스·간사 체크리스트 포함</span>")],
    "book-fukuoka-golf-foreigner.html": [
        ("クイーンズヒルゴルフクラブ</a></div><div class=\"vocab-cell\">日本語でのやりとりが難しい方は会員の同伴が必要です。", "クイーンズヒルゴルフクラブ</a></div><div class=\"vocab-cell\">日本国籍をお持ちでない方は会員の同伴が必要です（2027年1月1日確認）。"),
        ("Queens Hill Golf Club</a></div><div class=\"vocab-cell\">Guests who cannot communicate in Japanese must play with a club member.", "Queens Hill Golf Club</a></div><div class=\"vocab-cell\">Guests who do not hold Japanese nationality must play with a club member (checked 1 Jan 2027)."),
        ("퀸즈힐 골프 클럽</a></div><div class=\"vocab-cell\">일본어 소통이 어려운 고객은 회원 동반이 필요합니다.", "퀸즈힐 골프 클럽</a></div><div class=\"vocab-cell\">일본 국적이 아닌 고객은 회원 동반이 필요합니다 (2027년 1월 1일 확인).")],
    "hub-compe.html": [("若松・クラシック・クイーンズヒル・雷山）は、予約サイトでコンペを予約できないため載せていません。", "若松・クラシック・雷山）は、予約サイトでコンペを予約できないため載せていません。クイーンズヒルは、11月に調べたとき予約サイトに出ていなかったので入っていません。")],
}
for root in ROOTS:
    for f, rules in PLAN.items():
        p = os.path.join(root, f); s = open(p, encoding="utf-8", newline="").read(); new = s
        for a, b in rules:
            assert a in new or b in new, (f, a[:40])
            new = new.replace(a, b)
        assert new.count("G-PENH0Z4VT7") == s.count("G-PENH0Z4VT7")
        print(f, "変更" if new != s else "済")
        if "--apply" in sys.argv and new != s:
            open(p, "w", encoding="utf-8", newline="").write(new)
