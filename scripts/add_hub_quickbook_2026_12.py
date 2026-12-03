#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
まとめページの冒頭 (楽天GORA の帯の直後・JA) に「ネットで予約できるコースと最安」の表を置く (2026-12-03・予約の入り口を上にする)。
  airport-access-top5.html (fix_airport_access_2026_12.py) の2・3ページ目。
  表の中身は、そのページ自身のコースカード (article.course-card) から読む:
    コース名・詳細ページ・カードの「平日 ¥X〜」「土日祝 ¥Y〜」・カード内のじゃらん/楽天のリンク (そのまま流用)
  予約リンクの無いカード (会員制・公式のみ・予約不要) は表の下に名前だけ並べる
  料金はカードの値 (コースページと一致を確認・12/3)。平日が安い順
冪等 (MARKER)・改行コードはそのまま・両ディレクトリ・GA4 タグ数不変を assert。
Usage: python scripts/add_hub_quickbook_2026_12.py [--apply] [--only file.html]
"""
import re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
MARKER = "hub-quickbook-v1"
PAGES = {"area-fukuokacity.html": "福岡市エリアの", "hub-beginner.html": "初心者におすすめの"}
FIXES = {}  # あかねGC の ¥16,000/¥22,000 は 12月の楽天の値 (1〜2月は ¥12,000/¥17,000・course-akane) なので直さない
BTN = 'display:inline-block;padding:5px 10px;border-radius:999px;font-size:12px;font-weight:700;text-decoration:none;color:#fff;margin:2px 4px 2px 0;'


def plain(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x)).strip()


def cards(ja):
    out = []
    for a in re.findall(r'<article class="course-card.*?</article>', ja, re.S):
        slug = re.search(r'href="(course-[a-z0-9-]+\.html)"', a).group(1)
        nm = re.search(r'<div class="course-name">(.*?)</div>', a, re.S).group(1)
        nm = plain(re.sub(r'<span[^>]*>.*?</span>', "", nm, flags=re.S)).strip()
        nm = re.sub(r"^[^\w（(]+", "", nm).strip()  # 先頭の絵文字 (🏆🌿 等) を外す
        price = plain(re.search(r'<div class="course-price">(.*?)</div>', a, re.S).group(1))
        wk = re.search(r"平日 ¥([\d,]+)〜?", price)
        we = re.search(r"土日祝 ¥([\d,]+)〜?", price)
        J = re.search(r'href="(https://px\.a8\.net/svt/ejp\?[^"]*golf-jalan[^"]*)"', a)
        R = re.search(r'href="(https://rpx\.a8\.net/svt/ejp\?[^"]*rakuten[^"]*)"', a)
        out.append(dict(file=slug, name=nm, wk=int(wk.group(1).replace(",", "")) if wk else None,
                        we=int(we.group(1).replace(",", "")) if we else None, J=J.group(1) if J else None, R=R.group(1) if R else None))
    return out


def box(title, cs):
    book = sorted([c for c in cs if (c["J"] or c["R"]) and c["wk"]], key=lambda c: c["wk"])
    other = [c for c in cs if c not in book]
    o = [f'  <!-- {MARKER} -->',
         '  <div style="max-width:1100px;margin:0 auto;padding:16px 20px 0;">',
         '    <div style="background:#fff;border:1px solid #e3ddcf;border-radius:14px;padding:16px 16px 12px;">',
         f'      <div style="font-weight:800;font-size:16px;color:#1a5c38;margin-bottom:4px;">{title}コースの予約先と最安（平日が安い順）</div>',
         '      <div style="font-size:12px;color:#666;line-height:1.6;margin-bottom:10px;">料金は下のコース紹介と同じ、予約サイトの18ホール最安（税込総額・調べた日は各コースの紹介に記載）。くわしい条件は各コースのページへ。</div>',
         '      <div style="overflow-x:auto;"><table style="border-collapse:collapse;width:100%;min-width:520px;font-size:13.5px;">',
         '        <thead><tr style="background:#f3efe6;"><th style="text-align:left;padding:7px 8px;">コース</th><th style="text-align:right;padding:7px 8px;">平日</th><th style="text-align:right;padding:7px 8px;">土日祝</th><th style="text-align:left;padding:7px 8px;">予約</th></tr></thead><tbody>']
    for c in book:
        b = ""
        if c["J"]:
            b += f'<a href="{c["J"]}" target="_blank" rel="nofollow sponsored noopener" style="{BTN}background:#e8620c;">じゃらん</a>'
        if c["R"]:
            b += f'<a href="{c["R"]}" target="_blank" rel="nofollow sponsored noopener" style="{BTN}background:#bf0000;">楽天GORA</a>'
        we = f'¥{c["we"]:,}〜' if c["we"] else '<span style="color:#999;">—</span>'
        o.append(f'          <tr style="border-top:1px solid #eee;"><td style="padding:8px;"><a href="{c["file"]}" style="color:#1a5c38;font-weight:700;">{c["name"]}</a></td>'
                 f'<td style="padding:8px;text-align:right;white-space:nowrap;">¥{c["wk"]:,}〜</td><td style="padding:8px;text-align:right;white-space:nowrap;">{we}</td><td style="padding:8px;">{b}</td></tr>')
    o.append('        </tbody></table></div>')
    if other:
        o.append('      <div style="font-size:12px;color:#666;margin-top:8px;">ネット予約の表に入れていないコース: '
                 + "・".join(f'<a href="{c["file"]}" style="color:#1a5c38;">{c["name"]}</a>' for c in other)
                 + '（予約サイトに18ホールの最安が出ていないコース。予約のしかたは各コースのページで案内しています）</div>')
    o += ['      <div style="font-size:11.5px;color:#777;margin-top:6px;">「—」= 予約サイトで土日祝の18ホールが見つからなかったコース（販売なし・空きなし）。予約の前に、日付・人数・プランの条件を予約サイトで確かめてください。</div>',
          '    </div>', '  </div>', f'  <!-- /{MARKER} -->', '']
    return "\n".join(o), len(book), len(other)


for root in ROOTS:
    for f, title in PAGES.items():
        if ONLY and f != ONLY:
            continue
        p = f"{root}/{f}"
        t0 = open(p, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in t0 else "\n"
        t = t0.replace("\r\n", "\n")
        st = []
        for a, b in FIXES.get(f, []):
            if a in t:
                t = t.replace(a, b, 1); st.append("fix")
            elif b in t:
                st.append("fix:already")
            else:
                st.append("fix:NO_MATCH")
        i, j = t.find('<div id="c-ja"'), t.find('<div id="c-en"')
        if MARKER in t[i:j]:
            st.append("box:already")
        else:
            anchor = "<!-- /hub-rakuten-cta-v1 -->\n"
            k = t.find(anchor, i)
            if 0 < k < j:
                html, nb, no = box(title, cards(t[i:j]))
                t = t[:k + len(anchor)] + html + t[k + len(anchor):]
                st.append(f"box(予約{nb}・その他{no})")
            else:
                st.append("box:NO_MATCH")
        new = t.replace("\n", nl)
        assert new.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7")
        print(root[-6:], f, st, "(変更なし)" if new == t0 else "")
        if APPLY and new != t0:
            open(p, "wb").write(new.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
