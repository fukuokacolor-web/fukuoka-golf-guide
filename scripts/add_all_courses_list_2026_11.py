#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
トップページを「福岡 ゴルフ場」の受け皿にする (2026-11-30)。
  背景: GSC 28日で「福岡 ゴルフ場」1,352表示・「福岡ゴルフ場」1,059表示。出ているのは hub-business (名門・接待・8.8位・CTR0.8%) で、
        トップページは21位。トップは「50コース」と題しているのに、コースページへのリンクは23コースだけだった。
  1) index.html の JA「エリアから探す」に全50コースの一覧 (エリア別・コース名＋市町村・各コースページへのリンク) を追加
     市町村は各コースページの JSON-LD (公式確認済みの住所) から。
  2) index.html の title を「福岡のゴルフ場一覧・おすすめ50コース…」に
  3) hub-business.html の JA ヒーロー直後に「福岡のゴルフ場をすべて見る → 全50コース一覧」の案内
冪等 (MARKER)・JA のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/add_all_courses_list_2026_11.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "all-courses-list-v1"

AREAS = [
    ("福岡市エリア", "area-fukuokacity.html", [
        ("aburayama", "ララヒルズ油山", "福岡市城南区"), ("fukuokacc", "福岡カンツリー倶楽部 和白コース", "福岡市東区"),
        ("saitozaki", "西戸崎シーサイドCC", "福岡市東区"), ("sevenmillion", "セブンミリオンCC", "福岡市早良区"),
        ("chikushigaoka", "筑紫ヶ丘GC", "那珂川市"), ("daihakata", "大博多CC", "那珂川市"),
        ("hisayama", "久山CC", "糟屋郡久山町"), ("koga", "古賀ゴルフ・クラブ", "古賀市")]),
    ("糸島エリア", "area-itoshima.html", [
        ("keya", "芥屋GC", "糸島市"), ("ito", "伊都GC", "糸島市"), ("nijo", "二丈CC", "糸島市"),
        ("queenshill", "クイーンズヒルGC", "糸島市"), ("raizan", "福岡雷山GC", "糸島市"),
        ("shimaseaside", "志摩シーサイドCC", "糸島市")]),
    ("北九州・宗像エリア", "area-kitakyushu.html", [
        ("moji", "門司GC", "北九州市門司区"), ("kokura", "小倉CC", "北九州市小倉南区"),
        ("kyushugc", "九州GC 八幡コース", "北九州市八幡東区"), ("seitanomori", "瀬板の森北九州GC", "北九州市八幡西区"),
        ("wakamatsu", "若松GC", "北九州市若松区"), ("fukuokakokusai", "福岡国際CC", "宗像市"),
        ("genkai", "玄海GC", "宗像市"), ("newui", "NEWユーアイGC", "宗像市"),
        ("classic", "ザ・クラシックGC", "宮若市"), ("wakamiya", "トライアルゴルフ＆リゾート WAKAMIYA", "宮若市"),
        ("kitakyushu", "北九州CC", "飯塚市"), ("chisan-onga", "チサンCC遠賀", "遠賀郡遠賀町"),
        ("moonlake", "ムーンレイクGC 鞍手コース", "鞍手郡鞍手町"), ("mission", "ミッションバレーGC", "鞍手郡小竹町"),
        ("suonada", "周防灘CC", "築上郡築上町")]),
    ("筑後・久留米エリア", "area-chikugo.html", [
        ("dazaifu", "太宰府GC", "太宰府市"), ("central", "セントラル福岡GC", "筑紫野市"),
        ("chikushino", "筑紫野CC", "筑紫野市"), ("satsuki-tenpai", "皐月GC 天拝コース", "筑紫野市"),
        ("yasukogen", "夜須高原CC", "朝倉郡筑前町"), ("ogori", "小郡CC", "小郡市"),
        ("kurume", "久留米CC", "八女郡広川町"), ("ukiha", "浮羽CC", "うきは市"),
        ("yamejoyo", "八女上陽GC", "八女市"), ("sunlake", "福岡サンレイクGC", "みやま市"),
        ("ariake", "有明CC", "大牟田市")]),
    ("筑豊・朝倉エリア", "area-chikuho.html", [
        ("akane", "茜GC", "飯塚市"), ("jruchino", "JR内野CC", "飯塚市"), ("kaho", "かほGC", "飯塚市"),
        ("lakeside", "福岡レイクサイドCC", "飯塚市"), ("satsuki-ryuoh", "皐月GC 竜王コース", "飯塚市"),
        ("asoiizuka", "麻生飯塚GC", "嘉穂郡桂川町"), ("nishinihon", "西日本CC", "直方市"),
        ("pheasant", "福岡フェザントCC", "田川郡川崎町"), ("takaha", "鷹羽ロイヤルCC", "田川郡大任町"),
        ("century", "福岡センチュリーGC", "朝倉市")]),
]
assert sum(len(c) for _, _, c in AREAS) == 50

def block():
    out = [f'<!-- {MARKER} -->',
           '      <div id="all-courses-ja" style="margin-top:40px;background:#fff;border:1px solid var(--line);border-radius:var(--radius-md);padding:24px 20px;">',
           '        <h3 style="font-family:var(--serif);font-size:20px;color:var(--forest-deep);margin:0 0 6px;">福岡のゴルフ場 全50コース一覧</h3>',
           '        <p style="font-size:13px;color:var(--ink-soft);margin:0 0 18px;line-height:1.7;">福岡県内のゴルフ場を、エリアごとに全部並べました。コース名から、料金・予約方法・アクセスをまとめた各コースのページへ進めます。</p>',
           '        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px 28px;">']
    for area, href, cs in AREAS:
        out.append('          <div>')
        out.append(f'            <h4 style="font-size:14px;margin:0 0 8px;padding-bottom:6px;border-bottom:2px solid var(--fairway);"><a href="{href}" style="color:var(--forest);text-decoration:none;">{area}（{len(cs)}）→</a></h4>')
        out.append('            <ul style="list-style:none;margin:0;padding:0;font-size:13.5px;line-height:1.5;">')
        for slug, name, city in cs:
            out.append(f'              <li style="padding:5px 0;border-bottom:1px dashed var(--line);"><a href="course-{slug}.html" style="color:var(--ink);text-decoration:none;">{name}</a> <span style="color:var(--ink-soft);font-size:11.5px;">{city}</span></li>')
        out.append('            </ul>')
        out.append('          </div>')
    out += ['        </div>',
            '        <p style="font-size:12.5px;margin:16px 0 0;"><a href="fees.html" style="color:var(--orange-deep);">全コースの料金を横並びで比べる（料金比較表）→</a></p>',
            '      </div>']
    return "\n".join(out) + "\n"

OLD_TITLE = "<title>福岡のゴルフ場おすすめ50コース｜料金・エリア・アクセスで比較【2026年版】</title>"
NEW_TITLE = "<title>福岡のゴルフ場一覧・おすすめ50コース｜料金・エリア・アクセスで比較【2026年版】</title>"
AREA_END = '<div class="area-count">10 courses</div></a>\n      </div>\n'

HUB_ANCHOR = '福岡の名門・接待 10コース。</h1>'
HUB_NOTE = (f'<!-- {MARKER} --><section style="background:var(--paper,#FAF8F3);border-bottom:1px solid #e6ddc8;padding:12px 16px;text-align:center;font-size:13.5px;">'
            '名門・接待向けではなく、福岡のゴルフ場を<strong>全部見て選びたい方</strong>は → '
            '<a href="/#all-courses-ja" style="color:#D15A34;font-weight:600;">福岡のゴルフ場 全50コース一覧</a></section>\n')

for root in ROOTS:
    # index.html
    p = f"{root}/index.html"
    t = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    st = []
    if MARKER in t:
        st.append("index:already")
    else:
        if OLD_TITLE in t:
            t = t.replace(OLD_TITLE, NEW_TITLE, 1); st.append("title")
        i = t.find('<div id="c-ja"'); j = t.find('<div id="c-en"') if '<div id="c-en"' in t else len(t)
        a = t.find(AREA_END.replace("\n", nl), i)
        if 0 < a < j:
            k = a + len(AREA_END.replace("\n", nl))
            t = t[:k] + block().replace("\n", nl) + t[k:]; st.append("list")
        else:
            st.append("list:no_match")
        if APPLY and "list" in st:
            open(p, "wb").write(t.encode("utf-8"))
    # hub-business.html
    p = f"{root}/hub-business.html"
    h = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in h else "\n"
    if MARKER in h:
        st.append("hub:already")
    else:
        a = h.find(HUB_ANCHOR)
        e = h.find("</section>", a) if a > 0 else -1
        if e > 0:
            e = h.find(nl, e) + len(nl)
            h = h[:e] + HUB_NOTE.replace("\n", nl) + h[e:]; st.append("hub")
            if APPLY:
                open(p, "wb").write(h.encode("utf-8"))
        else:
            st.append("hub:no_match")
    print(root[-6:], st)
print("APPLIED" if APPLY else "DRY-RUN")
