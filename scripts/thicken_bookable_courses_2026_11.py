#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
予約できる5コースのページを、検索されている疑問 (予約・料金・口コミ・設備・アクセス) に答える内容で厚くする (2026-11-30)。
  GSC 28日: ララヒルズ油山 344表示8位 / 瀬板の森 175・14位 / 久留米CC 132・14位 / 茜 105・14位 / 福岡国際 104・13位。
  事実はすべて 2026-11-30 に公式サイト (と楽天GORA の口コミページ) をブラウザで開いて確認したものだけ:
    久留米CC  greenland-resort.com/golf/kcc/ (料金 page_id=408・施設 page_id=109・OUT page_id=100)・WEB予約 562-489.jp
    瀬板の森  booking.pacificgolf.co.jp/guide/177.html と ?p=guide.access_map&cc_id=177 (電話 093-622-6002)
    茜        akanegc.com/price/
    福岡国際  booking.pacificgolf.co.jp/?p=guide.access_map&cc_id=155
    油山      lalahills.co.jp/reservation
    口コミ    booking.gora.golf.rakuten.co.jp/voice/detail/c_id/400014 (久留米)・400026 (瀬板の森)
  - 久留米CC・瀬板の森: JA「魅力」の定型文 (どのコースにも当てはまる文) を事実に置き換え + FAQ セクション新設 (FAQPage JSON-LD 付き)
  - 茜・福岡国際・油山: 既存 FAQ に質問を追加 (表示と JSON-LD の両方)
  - 瀬板の森の電話番号 093-622-6001 → 093-622-6002 (公式) を course / access の全言語で修正
冪等 (MARKER)・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/thicken_bookable_courses_2026_11.py [--apply]
"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "bookable-thicken-v1"
SRC = "（2026年11月30日に公式サイトで確認）"

FAQ = {
 "course-kurume.html": [
  ("久留米カントリークラブの料金はいくら？",
   "公式サイトのビジター料金（18ホール）は、平日がセルフ¥9,180・キャディ付き¥10,700、土日祝がセルフ¥12,480・キャディ付き¥14,000です。9ホールの早朝・薄暮プレーもあり、平日¥3,950・¥4,150、土日祝¥4,950・¥5,810。70歳以上・18歳未満などはゴルフ場利用税が免除されます" + SRC + "。"),
  ("予約はどうすればいい？",
   "公式サイトのWEB予約（WEB会員登録が必要）か電話（0943-32-3131）、またはじゃらんゴルフ・楽天GORAから予約できます。公式サイトには、連絡なしのキャンセルは1組4,000円を請求すると書かれています" + SRC + "。"),
  ("支払い方法は？",
   "現金とクレジットカードのみです。PayPayやdポイントなどの電子マネーは使えません" + SRC + "。"),
  ("練習場やお風呂はある？",
   "練習場は無料で使え、ボールも練習場に用意されています（コイン不要）。プレー後は大浴場、女性専用のドレッサーもあります。レストランは朝食（和食・洋食）があり、レストランだけの利用もできます" + SRC + "。"),
  ("カートでフェアウェイに入れる？",
   "はい。カートでフェアウェイに乗り入れでき、備え付けのタブレットでスコア入力やグリーンまでの距離の確認ができます" + SRC + "。"),
  ("口コミの評価は？",
   "楽天GORAの総合評価は3.7（1,791件・最新6か月の平均）で、星4〜5が約5割、星3が約45%です（2026年11月30日確認）。"),
 ],
 "course-seitanomori.html": [
  ("予約はどうすればいい？",
   "PGMの公式予約サイト（通常予約と1人予約の入口があります）、じゃらんゴルフ・楽天GORA、または電話（093-622-6002）で予約できます" + SRC + "。"),
  ("キャディは付く？セルフ？",
   "全組セルフプレーで、キャディはいません" + SRC + "。"),
  ("練習場やレンタルはある？",
   "練習場は30ヤード・5打席です。レンタルクラブとレンタルシューズもあります。グリーンはベントの1グリーン" + SRC + "。"),
  ("送迎バスはある？",
   "クラブバスはありません。車で行くのが基本です" + SRC + "。"),
  ("どんなコース？",
   "PGMの公式サイトでは、フラットな地形に起伏を配したアウトコースと、森に囲まれ池のふちをめぐるインコースと紹介されています。1997年9月開場。ドラコン推奨はOUT9番・IN10番、ニアピン推奨はOUT6番・IN17番です" + SRC + "。"),
  ("口コミの評価は？",
   "楽天GORAの総合評価は3.7（557件・最新6か月の平均）で、星4〜5が約7割です（2026年11月30日確認）。"),
 ],
 "course-akane.html": [
  ("公式サイトの料金は？",
   "18ホールのセット料金（カート代・利用税込み）で、通常料金（2026年1月5日〜2027年1月4日）は平日¥15,000・土日祝¥21,000。公式サイトのネット予約で使えるWEB会員料金は、2026年9月1日〜12月24日が平日¥14,000・土日祝¥20,000です。2027年1月5日〜2月28日は冬季料金で平日¥12,000・土日祝¥17,000。午後の薄暮9ホールは平日¥6,000・土日祝¥8,500（当日に電話で予約）" + SRC + "。"),
  ("2人でも回れる？",
   "2サムは追加料金がかかります。ビジター1人あたり、平日は¥3,000（4・5・10・11月は¥5,000）、土日祝は¥5,000（4・5・10・11月は¥7,000）。1・2月の平日は割増なし。土日祝は2サム保証がなく、ほかの組と一緒になることがあります" + SRC + "。"),
  ("予約はいつから？定休日は？",
   "プレー日の3か月前の1日から、電話またはWEBで予約できます。定休日は毎週月曜日です" + SRC + "。"),
  ("練習場はある？",
   "80ヤード・8打席の練習場があります（25球¥300）。貸クラブは1セット¥5,000、貸靴¥2,000（ソフトスパイクのみ）" + SRC + "。"),
 ],
 "course-fukuokakokusai.html": [
  ("電車で行ける？送迎バスは？",
   "クラブバスはありません（公式）。最寄りはJR鹿児島本線の赤間駅で、タクシーで約10分です（楽天GORA掲載）。基本は車で、九州道・若宮ICから5km以内です。"),
  ("練習場はある？",
   "220ヤード・12打席の練習場があり、1カゴ23球¥430です。池の水位低下のため2026年8月19日から閉鎖していましたが、11月7日に再開しました。レンタルクラブ（1セット¥4,400）とシューズ（¥1,100）は数に限りがあるので事前に問い合わせを" + SRC + "。"),
  ("カートでフェアウェイに入れる？",
   "GPSナビ付きの乗用カートで、フェアウェイ乗り入れはビジター1人¥1,100（組単位・天候やコース状態によって使えない日あり）です" + SRC + "。"),
  ("キャディは頼める？",
   "キャディ付きとセルフの選択制です。キャディは事前予約制で、人数に限りがあります" + SRC + "。"),
 ],
 "course-aburayama.html": [
  ("予約の方法と受付時間は？",
   "公式サイトのWeb予約（24時間受付）、電話（092-871-2515）、外部の予約サイトから予約できます。最終スタートの受付時間は平日8:00〜14:30、土日7:00〜14:30（冬季の土日は7:30から）" + SRC + "。"),
 ],
}

INTRO = {
 "course-kurume.html": (
  "八女郡広川町にある18ホールのゴルフ場です。公式サイトによると、OUTコースはパー36・バックティ3,018ヤード（レギュラーティ2,778ヤード）。カートはフェアウェイに乗り入れでき、備え付けのタブレットでスコア入力やグリーンまでの距離を確認できます。",
  [("練習場は無料", "ボールは練習場に用意されていて、コインも要りません（公式）。"),
   ("大浴場とレストラン", "プレー後は大浴場。レストランは朝食（和食・洋食）もあり、レストランだけの利用もできます（公式）。"),
   ("平日セルフ¥9,180", "公式のビジター料金は平日セルフ18ホール¥9,180、土日祝¥12,480。9ホールの早朝・薄暮プレーもあります。")]),
 "course-seitanomori.html": (
  "北九州市八幡西区の18ホールで、1997年9月開場、PGMが運営しています。PGMの公式サイトでは、フラットな地形に起伏を配したアウトコースと、森に囲まれ池のふちをめぐるインコースと紹介されています。",
  [("全組セルフプレー", "キャディはいません。気軽に回れるパブリックコースです（公式）。"),
   ("練習場とレンタル", "練習場は30ヤード・5打席。レンタルクラブ・シューズもあります（公式）。"),
   ("1人予約の入口あり", "PGMの公式予約サイトに1人予約の入口があります（公式）。")]),
}
OLD_INTRO_P = {
 "course-kurume.html": "<p>八女郡広川町に広がるコース。整備の行き届いたフェアウェイと、戦略性のあるレイアウトで、初心者から上級者まで幅広く楽しめます。福岡空港から車で約55分、日帰りでも十分アクセス可能です。</p>",
 "course-seitanomori.html": "<p>北九州市八幡西区に広がるコース。整備の行き届いたフェアウェイと、戦略性のあるレイアウトで、初心者から上級者まで幅広く楽しめます。福岡空港から車でアクセスでき、日帰りでも十分に楽しめます。</p>",
}

def qa_block_p(q, a):
    return ('      <div style="background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px 22px;margin-bottom:14px;">\n'
            f'        <p style="font-weight:700;color:var(--forest);margin-bottom:8px;">Q. {q}</p>\n'
            f'        <p style="color:var(--charcoal);line-height:1.9;margin:0;">{a}</p>\n'
            '      </div>\n')

def qa_block_div(q, a):
    return ('      <div style="background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin-bottom:14px;">\n'
            f'        <div style="font-family:var(--serif);font-weight:700;font-size:16px;color:var(--forest);margin-bottom:8px;">Q. {q}</div>\n'
            f'        <div style="font-size:14px;color:#4b5563;line-height:1.85;">{a}</div>\n'
            '      </div>\n')

def ld_items(qas):
    return [json.dumps({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}, ensure_ascii=False) for q, a in qas]

def new_faq_section(qas):
    ld = ('  <script type="application/ld+json">\n  {\n    "@context": "https://schema.org",\n    "@type": "FAQPage",\n    "mainEntity": [\n      '
          + ",\n      ".join(ld_items(qas)) + '\n    ]\n  }\n  </script>\n')
    return (f'  <!-- {MARKER} -->\n' + ld + '  <section class="section section-sand">\n    <div class="sec-eyebrow">— FAQ</div>\n'
            '    <h2 class="sec-title">よくある質問</h2>\n    <div style="max-width:820px;margin-top:8px;">\n'
            + "".join(qa_block_p(q, a) for q, a in qas) + '    </div>\n  </section>\n\n')

def process(t, f, nl, st):
    i = t.find('<div id="c-ja"'); j = t.find('<div id="c-en"')
    ja = t[i:j]
    if MARKER in ja:
        st.append("already"); return t
    qas = FAQ[f]
    if f in INTRO:
        p, bullets = INTRO[f]
        old_p = OLD_INTRO_P[f]
        a = ja.find(old_p)
        b = ja.find("</ul>", a)
        if a > 0 and b > 0:
            ul = ("<ul class=\"check-list\">" + nl + "".join(
                f'          <li><span class="check-icon">✓</span><div><strong>{h}</strong>{d}</div></li>{nl}' for h, d in bullets) + "        ")
            ja = ja[:a] + f"<p>{p}</p><!-- {MARKER} -->" + nl + "        " + ul + ja[b:]
            st.append("intro")
        else:
            st.append("intro:no_match")
        r = ja.find('<section class="related">')
        if r > 0:
            ja = ja[:r] + new_faq_section(qas).replace("\n", nl).lstrip(" ") + "  " + ja[r:]
            st.append("faq:new")
        else:
            st.append("faq:no_match")
    else:
        # 既存 FAQ に追記
        h = ja.find("よくある質問</h2>")
        end = ja.find(nl + "  </section>", h) if h > 0 else -1
        ins = ja.rfind(nl + "    </div>", h, end) if end > 0 else -1
        if ins < 0:
            st.append("faq:no_match html"); return t
        block = qa_block_div if f == "course-fukuokakokusai.html" else qa_block_p
        html = (f"<!-- {MARKER} -->\n" + "".join(block(q, a) for q, a in qas)).replace("\n", nl)
        ja = ja[:ins] + nl + html.rstrip("\r\n") + ja[ins:]
        t = t[:i] + ja + t[j:]
        # JSON-LD は head 側 (茜・油山) か JA 本文側 (福岡国際)。ファイル内の最初の FAQPage に追記
        ld = t.find('"@type": "FAQPage"')
        k = t.find(nl + "    ]", ld) if ld > 0 else -1
        if k < 0:
            st.append("ld:no_match"); return t
        t = t[:k] + "," + nl + "      " + ("," + nl + "      ").join(ld_items(qas)) + t[k:]
        st.append(f"faq:+{len(qas)}")
        return t
    return t[:i] + ja + t[j:]

for root in ROOTS:
    for f in FAQ:
        p = f"{root}/{f}"
        t = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in t else "\n"
        st = []
        t2 = process(t, f, nl, st)
        if f == "course-seitanomori.html" and "093-622-6001" in t2:
            st.append(f"tel x{t2.count('093-622-6001')}"); t2 = t2.replace("093-622-6001", "093-622-6002")
        print(root[-6:], f, st)
        if APPLY and t2 != t:
            open(p, "wb").write(t2.encode("utf-8"))
    p = f"{root}/access-seitanomori.html"
    t = open(p, "rb").read().decode("utf-8")
    n = t.count("093-622-6001")
    print(root[-6:], "access-seitanomori.html", f"tel x{n}" if n else "tel:already")
    if APPLY and n:
        open(p, "wb").write(t.replace("093-622-6001", "093-622-6002").encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
