#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
写真提供を受けた4コースの EN / KO セクションのヒーロー写真と「魅力」写真を、JA と同じ実写に替える (2026-11-30)。
  JA は add_*_photo(s)_2026_11.py と swap_character_img_2026_11.py で替え済み。撮影者クレジット付き。
  掲載取り下げの申し出があれば、OLD のイメージ写真に戻す。
冪等 (MARKER)・EN/KO のみ・改行コードはそのまま・両ディレクトリ。
Usage: python scripts/swap_en_ko_photos_2026_11.py [--apply]
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
MARKER = "en-ko-photo-v1"

# file: (old, hero, hero_pos, char, char_pos, who, en_name, en_desc, ko_name, ko_desc)
PAGES = {
    "course-kitakyushu.html": ("island-view.webp", "kitakyushu-mountain-view.jpg", "center 58%",
        "kitakyushu-tree-lined.jpg", "center 60%", "hisatsugu.ueno.nkmr.desire",
        "Kitakyushu Country Club", "a hole surrounded by mountains",
        "기타큐슈 컨트리 클럽", "산으로 둘러싸인 홀"),
    "course-shimaseaside.html": ("itoshima-sea.webp", "shimaseaside-palm-tee.jpg", "center 88%",
        "shimaseaside-sea-hole.jpg", "78% center", "tommy.ebifly.golf",
        "Shima Seaside Country Club", "palm-lined fairway with the sea beyond",
        "시마 시사이드 컨트리 클럽", "야자수가 늘어선 페어웨이와 바다"),
    "course-saitozaki.html": ("saitozaki-bridge.webp", "saitozaki-pine-tee.jpg", "center 68%",
        "saitozaki-pine-tee.jpg", "center 65%", "kumizo118",
        "Saitozaki Seaside Country Club", "fairway between pine trees",
        "사이토자키 시사이드 컨트리 클럽", "소나무 숲 사이의 페어웨이"),
    "course-fukuokakokusai.html": ("fukuoka-overview.webp", "fukuokakokusai-autumn.jpg", "center 80%",
        "fukuokakokusai-autumn.jpg", "center 75%", "k_trgrm",
        "Fukuoka Kokusai Country Club", "fairway surrounded by autumn trees",
        "후쿠오카 국제 컨트리 클럽", "단풍으로 둘러싸인 페어웨이"),
}
LABEL = {"en": ("Photo", "November 2026", "Course photo (by @{w})"),
         "ko": ("사진", "2026년 11월", "코스 사진 (촬영: @{w})")}
OVER = "color:rgba(255,255,255,0.85);text-shadow:0 1px 3px rgba(0,0,0,0.6);"

for f, (old, hero, hpos, char, cpos, who, en_n, en_d, ko_n, ko_d) in PAGES.items():
    for root in ROOTS:
        p = f"{root}/{f}"
        t = open(p, "rb").read().decode("utf-8")
        st = []
        for lang, name, desc, start, end in (("en", en_n, en_d, '<div id="c-en"', '<div id="c-ko"'),
                                             ("ko", ko_n, ko_d, '<div id="c-ko"', None)):
            i = t.find(start)
            j = t.find(end, i) if end else -1
            # KO セクションの終わり: 次の <script または </body> の手前まで
            if j < 0:
                j = min(x for x in (t.find("<script", i), t.find("</body>", i)) if x > 0)
            sec = t[i:j]
            if MARKER in sec:
                st.append(f"{lang}:already"); continue
            lab, month, aria = LABEL[lang]
            link = f'<a href="https://www.threads.com/@{who}" target="_blank" rel="noopener" style="color:inherit;">@{who}</a>'
            old_hero_head = f'<img class="hero-photo" src="images/{old}" alt="'
            a = sec.find(old_hero_head)
            b = sec.find(">", a) + 1 if a >= 0 else -1
            old_char = f"<div class=\"character-img\" style=\"background-image:url('images/{old}');\"></div>"
            if a < 0 or old_char not in sec:
                st.append(f"{lang}:no_match"); continue
            new_hero = (f'<img class="hero-photo" src="images/{hero}" style="object-position:{hpos};" '
                        f'alt="{name} — {desc}" fetchpriority="high"><!-- {MARKER} -->'
                        f'<div style="position:absolute;right:12px;bottom:10px;z-index:3;font-size:11px;{OVER}">'
                        f'{lab}: {link} ({month})</div>')
            new_char = (f"<div class=\"character-img\" style=\"background-image:url('images/{char}');"
                        f"background-position:{cpos};position:relative;\" role=\"img\" aria-label=\"{aria.format(w=who)}\">"
                        f'<span style="position:absolute;right:10px;bottom:8px;font-size:11px;color:rgba(255,255,255,0.9);'
                        f'text-shadow:0 1px 3px rgba(0,0,0,0.6);">{lab}: @{who}</span></div>')
            sec = sec[:a] + new_hero + sec[b:]
            sec = sec.replace(old_char, new_char, 1)
            t = t[:i] + sec + t[j:]
            st.append(f"{lang}:hero+char")
        print(f, root[-6:], st)
        if APPLY and any("hero+char" in s for s in st):
            open(p, "wb").write(t.encode("utf-8"))
print("APPLIED" if APPLY else "DRY-RUN")
