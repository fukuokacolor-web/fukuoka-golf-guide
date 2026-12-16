#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-16 の全ページ点検 (sitemap 207 URL) で見つかった不具合を直す。
  1. book-fukuoka-golf-foreigner: 存在しない hub-international.html への「準備中」カードを外す・「35コース全件」→ 50コース一覧へ
  2. rental-and-transport: 存在しない /#courses-list → JA は /#all-courses-ja・EN は en.html・KO は ko.html
  3. sitemap.xml: canonical が course-kokura を向く report-kokura を外す (generate_sitemap.py の EXCLUDE_FILES にも追加)
冪等・--dry-run・両ディレクトリ・GA4 タグ数不変を assert。
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
DRY = "--dry-run" in sys.argv
JOBS = {
    "book-fukuoka-golf-foreigner.html": [
        (r'[ \t]*<a href="hub-international\.html"[^\n]*\n', "", 1),
        (r'<a href="/" class="related-card"><span class="related-name">🏠 トップ\(35コース全件\)</span>', '<a href="/#all-courses-ja" class="related-card"><span class="related-name">🏠 福岡のゴルフ場 全50コース一覧</span>', 1)],
    "rental-and-transport.html": [
        (r'<a href="/#courses-list" class="cta-btn green">⛳ コース一覧を見る</a>', '<a href="/#all-courses-ja" class="cta-btn green">⛳ コース一覧を見る</a>', 1),
        (r'<a href="/#courses-list" class="cta-btn green">⛳ Browse 50 Courses</a>', '<a href="en.html" class="cta-btn green">⛳ Browse 50 Courses</a>', 1),
        (r'<a href="/#courses-list" class="cta-btn green">⛳ 50개 코스 보기</a>', '<a href="ko.html" class="cta-btn green">⛳ 50개 코스 보기</a>', 1)],
    "sitemap.xml": [(r'[ \t]*<url>\r?\n\s*<loc>https://fukuoka-golf-guide\.com/report-kokura\.html</loc>.*?</url>\r?\n', "", 1)],
    "scripts/generate_sitemap.py": [(r'EXCLUDE_FILES = \{"404\.html", "seo-meta\.html", "menu-multilang\.html"\}', 'EXCLUDE_FILES = {"404.html", "seo-meta.html", "menu-multilang.html", "report-kokura.html"}  # report-kokura は canonical が course-kokura', 1)],
}
for root in ROOTS:
    for f, reps in JOBS.items():
        t = t0 = open(f"{root}/{f}", "rb").read().decode("utf-8")
        out = []
        for pat, new, cnt in reps:
            t, n = re.subn(pat, lambda m: new, t, flags=re.S if f == "sitemap.xml" else 0)
            assert n in (0, cnt), (f, pat, n)
            out.append(n)
        assert t.count("G-PENH0Z4VT7") == t0.count("G-PENH0Z4VT7") and "\r\r\n" not in t
        print(root[-8:], f, out, "urls=%d->%d" % (t0.count("<loc>"), t.count("<loc>")) if f == "sitemap.xml" else "", "[dry-run]" if DRY else "")
        if not DRY and t != t0:
            open(f"{root}/{f}", "wb").write(t.encode("utf-8"))
