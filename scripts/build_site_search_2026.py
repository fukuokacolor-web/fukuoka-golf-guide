#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
サイト内検索 site-search.js を作る (2026-11-29)。
  名前で探して、そのページに飛ぶ検索。外部サービスは使わない (他社広告を出さない・速度を落とさない)。
  候補: course-*.html (福岡・佐賀・大分) + 目的別・エリア・特集ページ。
    名前は各ページの <h1>、所在地は JSON-LD の addressLocality (無ければ title の（…）)。
    読みがな・旧名・略称は下の KANA / ALIAS (編集部が付けた検索用の語。ページには表示しない)。
  表示: ページに <div class="ss-mount"></div> があればそこ (トップのヒーロー内)。無ければ最初のヒーロー (日本語ブロック優先) の直後。ヒーローが無いページは本文の先頭。
  計測: GA4 に search (search_term) と select_content (content_type=site_search, item_id=飛び先) を送る。
Usage: python scripts/build_site_search_2026.py [--apply]
"""
import glob, html as H, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = ["C:/Users/Owner/fukuoka-golf-guide", "C:/Users/Owner/Documents/新しいPJ"]
APPLY = "--apply" in sys.argv
R0 = ROOTS[0]
OUT = "site-search.js"

KANA = {  # slug: 読み (ひらがな)
    "aburayama": "ららひるずあぶらやま あぶらやまごるふくらぶ", "akane": "あかねごるふくらぶ あかねかんとりーくらぶ", "ariake": "ありあけかんとりーくらぶ",
    "asoiizuka": "あそういいづかごるふくらぶ", "central": "せんとらるふくおかごるふくらぶ", "century": "ふくおかせんちゅりーごるふくらぶ",
    "chikushigaoka": "ちくしがおかごるふくらぶ", "chikushino": "ちくしのかんとりーくらぶ", "chisan-onga": "ちさんかんとりーくらぶおんが",
    "classic": "ざくらしっくごるふくらぶ", "daihakata": "だいはかたかんとりーくらぶ", "dazaifu": "だざいふごるふくらぶ",
    "fukuokacc": "ふくおかかんつりーくらぶ わじろこーす", "fukuokakokusai": "ふくおかこくさいかんとりーくらぶ", "genkai": "げんかいごるふくらぶ",
    "hisayama": "ひさやまかんとりーくらぶ", "ito": "いとごるふくらぶ", "jruchino": "じぇいあーるうちのかんとりーくらぶ", "kaho": "かほごるふくらぶ",
    "keya": "けやごるふくらぶ", "kitakyushu": "きたきゅうしゅうかんとりーくらぶ", "koga": "こがごるふくらぶ", "kokura": "こくらかんつりーくらぶ",
    "kurume": "くるめかんとりーくらぶ", "kyushugc": "きゅうしゅうごるふくらぶ やはたこーす", "lakeside": "ふくおかれいくさいどかんとりーくらぶ",
    "mission": "みっしょんばれーごるふくらぶ", "moji": "もじごるふくらぶ", "moonlake": "むーんれいくごるふくらぶ くらてこーす",
    "newui": "にゅーゆーあいごるふくらぶ", "nijo": "にじょうかんとりーくらぶ", "nishinihon": "にしにほんかんとりーくらぶ",
    "ogori": "おごおりかんとりーくらぶ", "pheasant": "ふくおかふぇざんとかんとりーくらぶ", "queenshill": "くいーんずひるごるふくらぶ",
    "raizan": "ふくおからいざんごるふくらぶ", "saitozaki": "さいとざきしーさいどかんとりーくらぶ", "satsuki-ryuoh": "さつきごるふくらぶ りゅうおうこーす",
    "satsuki-tenpai": "さつきごるふくらぶ てんぱいこーす", "seitanomori": "せいたのもりきたきゅうしゅうごるふこーす", "sevenmillion": "せぶんみりおんかんとりーくらぶ",
    "shimaseaside": "しましーさいどかんつりーくらぶ", "sunlake": "ふくおかさんれいくごるふくらぶ", "suonada": "すおうなだかんとりーくらぶ",
    "takaha": "たかはろいやるかんとりーくらぶ", "ukiha": "うきはかんとりーくらぶ", "wakamatsu": "わかまつごるふくらぶ",
    "wakamiya": "わかみやごるふくらぶ とらいあるごるふあんどりぞーと", "yamejoyo": "やめじょうようごるふくらぶ", "yasukogen": "やすこうげんかんとりーくらぶ",
    "saga-bridgestone": "ぶりぢすとんかんつりーくらぶ ぶりじすとん", "saga-classic": "さがくらしっくごるふくらぶ", "saga-fuji": "ふじかんとりーくらぶ",
    "saga-hinokuma": "ひのくまかんつりーくらぶ", "saga-karatsu": "からつごるふくらぶ", "saga-kitayama": "きたやまかんとりーくらぶ",
    "saga-sagacc": "さがかんとりーくらぶ", "saga-sansui": "さんすいかんとりーくらぶ", "saga-wakagi": "わかぎごるふくらぶ",
    "saga-welcome": "うぇるかむごるふくらぶ", "saga-yamatofudo": "やまとふどうかんとりーくらぶ",
    "oita-amagase": "あまがせおんせんかんとりーくらぶ あまがせ", "oita-beppu": "べっぷごるふくらぶ", "oita-beppunomori": "べっぷのもりごるふくらぶ",
    "oita-jyoujima": "きじまこうげんごるふくらぶ じょうじま", "oita-kuju": "くじゅうこうげんごるふくらぶ", "oita-laurel-hita": "ろーれるひたかんとりーくらぶ ひた",
    "oita-nakatsu": "なかつかんとりーくらぶ", "oita-ougiyama": "べっぷおうぎやまごるふくらぶ", "oita-sunnyhill": "おおいたさにーひるごるふくらぶ",
    "oita-yufukogen": "ゆふこうげんごるふくらぶ ゆふいん",
    "kumamoto-kodaisan": "きゅうしゅうごるふくらぶ しょうだいさんこーす", "kumamoto-greenland": "ぐりーんらんどりぞーとごるふこーす",
    "kumamoto-forest-nankan": "ふぉれすとなんかんごるふくらぶ なかきゅうしゅうかんとりーくらぶ", "kumamoto-tsukasa-kikusui": "つかさきくすいごるふくらぶ",
    "kumamoto-tsukasa-royal": "つかさろいやるごるふくらぶ", "kumamoto-tamana": "たまなかんとりーくらぶ", "kumamoto-kao": "かおごるふくらぶ",
    "kumamoto-kahoku": "かほくごるふくらぶ", "kumamoto-trial-minamiaso": "とらいあるごるふあんどりぞーと みなみあそこーす みなみあそかんとりーくらぶ",
}
ALIAS = {  # slug: 略称・旧名・よく使われる呼び方
    "aburayama": "油山 ララヒルズ 油山ゴルフクラブ ショートコース", "fukuokacc": "福岡CC 和白", "fukuokakokusai": "福岡国際 国際カントリー",
    "kokura": "小倉CC 小倉カントリー", "queenshill": "ザ・クイーンズヒル クイーンズ", "shimaseaside": "志摩シーサイド", "saitozaki": "西戸崎",
    "sevenmillion": "7ミリオン セブンミリオンCC", "wakamiya": "WAKAMIYA 若宮 若宮ゴルフクラブ トライアル", "newui": "ユーアイ NEWユーアイ",
    "classic": "クラシック", "satsuki-tenpai": "皐月 天拝", "satsuki-ryuoh": "皐月 竜王", "kyushugc": "九州GC 八幡", "moonlake": "ムーンレイク 鞍手",
    "lakeside": "レイクサイド", "century": "センチュリー", "pheasant": "フェザント", "chisan-onga": "チサン 遠賀", "jruchino": "JR内野 内野",
    "saga-bridgestone": "ブリヂストン ブリジストン", "saga-sagacc": "佐賀CC", "oita-jyoujima": "城島高原 城島", "oita-laurel-hita": "ローレル 日田",
    "oita-kuju": "久住 くじゅう", "oita-sunnyhill": "サニーヒル", "oita-beppu": "別府GC 鶴見",
    "kumamoto-kodaisan": "小岱山 九州GC 荒尾", "kumamoto-greenland": "グリーンランド 荒尾", "kumamoto-forest-nankan": "南関 中九州", "kumamoto-tsukasa-kikusui": "菊水 和水", "kumamoto-tsukasa-royal": "司 玉名", "kumamoto-kao": "KAO 山鹿 鹿央", "kumamoto-trial-minamiaso": "トライアル 南阿蘇 阿蘇 南阿蘇CC",
}
# 各ページ下部の「季節のおすすめ・新着」(2026-11-29 追加・オーナー案)。季節が変わったらここを書き換えて再生成する。
FEATURED = [  # (ファイル, 見出し, 説明, ラベル, 日付)
    ("price-watch.html", "福岡のゴルフ場の料金相場（2026年12月）", "33コースの平日・土日祝の最安と、前回からの変化。", "新着", "2026-12-02"),
    ("book-fukuoka-yearend.html", "年末年始に予約できる福岡のゴルフ場", "12/29〜1/3の空きと料金を、じゃらん・楽天GORAで確認。", "季節のおすすめ", "2026-11-29"),
    ("onsen-wakita-wakamiya.html", "脇田温泉 × WAKAMIYA", "コースから車で2〜6分の温泉宿5軒と、ゴルフ＋温泉1泊2日。", "新着", "2026-12-01"),
    ("yamaguchi-from-fukuoka.html", "福岡から行く山口のゴルフ場", "下関・山陽小野田・美祢・宇部の14コース。平日の中央値は福岡より安め。", "新着", "2026-12-09"),
    ("shortcourse-fukuoka.html", "福岡のショートコースと9ホールのゴルフ場", "予約なしで回れるコースも。", "新着", "2026-11-29"),

]
FEATURED_TRIAL = []  # 試験表示するパス。全ページに出すときは [] にする
SUB_FIX = {"century": "福岡県朝倉市"}  # ページに addressLocality が無い → 楽天GORA c_id 400042 の住所 (朝倉市板屋1-1・2026-11-29)
GUIDES = [  # (ファイル, 表示名, 検索語)
    ("shortcourse-fukuoka.html", "福岡のショートコースと9ホールのゴルフ場", "ショートコース 9ホール ハーフ 大岳 秋月 不知火 しょーとこーす"),
    ("hub-beginner.html", "初心者向けの福岡のゴルフ場", "初心者 ビギナー デビュー しょしんしゃ"),
    ("hub-budget.html", "コスパ重視の福岡のゴルフ場", "安い 格安 コスパ 平日"), ("book-fukuoka-cheap.html", "平日¥8,000以下で回れる福岡のゴルフ場", "安い 格安 激安 やすい"),
    ("hub-business.html", "福岡の名門・接待ゴルフ場", "名門 接待 めいもん せったい"), ("book-fukuoka-business.html", "福岡の接待ゴルフ 5選", "接待 名門"),
    ("hub-traveler.html", "旅行者向けの福岡のゴルフ場", "旅行 観光 絶景"), ("book-fukuoka-onsen.html", "温泉・宿泊つきの福岡のゴルフ", "温泉 宿泊 1泊2日 おんせん"),
    ("price-watch.html", "福岡のゴルフ場の料金相場（毎月の定点観測）", "料金 相場 推移 定点観測 値上がり 値下がり 平日 土日祝 最安 じゃらん 12月 佐賀 大分 熊本 近県"),
    ("onsen-wakita-wakamiya.html", "脇田温泉 × WAKAMIYA（ゴルフ＋温泉1泊2日）", "脇田温泉 わきたおんせん 温泉 宮若 若宮 宿泊 1泊2日 楠水閣 虎の湯"),
    ("book-fukuoka-solo.html", "ひとりで予約できる福岡のゴルフ場", "一人 1人 ひとり ソロ"), ("book-fukuoka-tomorrow.html", "当日・明日でも予約できる福岡のゴルフ場", "当日 明日 今日"),
    ("book-fukuoka-afternoon.html", "福岡の午後スルー", "午後 午後スルー 半日"), ("book-fukuoka-27holes.html", "27ホール回れる福岡のゴルフ場", "27ホール 1.5ラウンド"),
    ("book-fukuoka-yearend.html", "年末年始に回れる福岡のゴルフ場", "年末 年始 正月"), ("hub-compe.html", "福岡のゴルフコンペ（幹事のやることリスト・コンペプラン）", "コンペ 幹事 こんぺ コンペルーム"),
    ("gourmet-fukuoka-golf.html", "福岡のゴルフ場ランチ", "ランチ 食事 昼食 グルメ"), ("airport-access-top5.html", "福岡空港から近いゴルフ場", "空港 近い"),
    ("book-fukuoka-access.html", "駅・空港から行きやすい福岡のゴルフ場", "アクセス 駅 電車"),
    ("area-fukuokacity.html", "福岡市エリアのゴルフ場", "福岡市 博多 天神 早良 東区"), ("area-itoshima.html", "糸島エリアのゴルフ場", "糸島 いとしま 二丈 志摩"),
    ("area-kitakyushu.html", "北九州・宗像エリアのゴルフ場", "北九州 宗像 小倉 若松 八幡 きたきゅうしゅう"),
    ("area-chikugo.html", "筑後・久留米エリアのゴルフ場", "筑後 久留米 八女 大牟田 くるめ"), ("area-chikuho.html", "筑豊・朝倉エリアのゴルフ場", "筑豊 飯塚 田川 朝倉 いいづか"),
    ("hub-munakata.html", "宗像市のゴルフ場", "宗像 むなかた"), ("hub-chikushino.html", "筑紫野市のゴルフ場", "筑紫野 ちくしの"),
    ("saga-near-fukuoka.html", "福岡から近い佐賀のゴルフ場", "佐賀 鳥栖 さが"), ("saga-meimon.html", "佐賀の名門ゴルフ場", "佐賀 名門 唐津"),
    ("oita-from-fukuoka.html", "福岡から行く大分のゴルフ場", "大分 別府 湯布院 日田 おおいた"),
    ("kumamoto-from-fukuoka.html", "福岡から行く熊本のゴルフ場", "熊本 荒尾 南関 玉名 山鹿 くまもと"),
    ("yamaguchi-from-fukuoka.html", "福岡から行く山口のゴルフ場", "山口 下関 山陽小野田 小野田 美祢 宇部 関門 やまぐち 関門菊川 豊田湖 厚狭 山陽国際 朝陽 プレジデント セントラルパーク レークスワン アイランド 宇部72 泉水原 湯田"),
    ("golf-dresscode.html", "ゴルフのドレスコード", "ドレスコード 服装"), ("golf-manner.html", "ゴルフのマナー", "マナー"),
    ("golf-wear.html", "初心者のゴルフウェア選び", "ウェア 服"), ("report-index.html", "編集部のラウンドレポート", "体験記 レポート レビュー 口コミ"),
    ("course-quiz.html", "3つの質問でゴルフ場を診断", "診断 おすすめ"),
]


def page_info(f):
    b = open(os.path.join(R0, f), encoding="utf-8", errors="ignore").read()
    h = re.search(r"<h1[^>]*>(.*?)</h1>", b, re.S)
    name = H.unescape(re.sub(r"<br\s*/?>", "", h.group(1)))
    name = re.sub(r"<span[^>]*>.*?</span>", "", name, flags=re.S) if "旧" in name else name
    name = re.sub(r"<[^>]+>", "", name).strip()
    loc = re.search(r'"addressLocality"\s*:\s*"([^"]+)"', b)
    t = re.search(r"<title>(.*?)</title>", b, re.S).group(1)
    pref = re.search(r"（((?:佐賀県|大分県|熊本県)[^）]+)）", t)
    sub = pref.group(1) if pref else (loc.group(1) if loc else "")
    if sub and not sub.startswith(("佐賀県", "大分県", "熊本県", "福岡県")):
        sub = "福岡県" + sub
    return name, sub


entries = []
for f in sorted(glob.glob(os.path.join(R0, "course-*.html"))):
    f = os.path.basename(f)
    slug = f[7:-5]
    if slug == "quiz":
        continue
    name, sub = page_info(f)
    sub = SUB_FIX.get(slug, sub)
    if slug not in KANA:
        print("WARN no kana", slug, name)
    entries.append([name, f, sub, " ".join(x for x in (KANA.get(slug, ""), ALIAS.get(slug, ""), sub) if x)])
for f, n, k in GUIDES:
    assert os.path.exists(os.path.join(R0, f)), f
    entries.append([n, f, "特集・まとめ", k])

data = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
JS = r"""/* site-search v1 — 名前で探して飛ぶサイト内検索 (scripts/build_site_search_2026.py で生成) */
(function(){
var D=__DATA__;var F=__FEAT__;var FT=__FEATTRIAL__;
function n(s){s=(s||'').normalize('NFKC').toLowerCase();var o='';for(var i=0;i<s.length;i++){var c=s.charCodeAt(i);o+=(c>=0x30a1&&c<=0x30f6)?String.fromCharCode(c-0x60):s[i];}return o.replace(/[\s・･\-ー＆&（）()「」　]/g,'');}
var IDX=D.map(function(e){return{e:e,nm:n(e[0]),k:n(e[0]+' '+e[3])};});
function find(q){q=n(q);if(!q)return[];var r=[];IDX.forEach(function(x,i){var s=-1;if(x.nm.indexOf(q)===0)s=0;else if(x.nm.indexOf(q)>0)s=1;else if(x.k.indexOf(q)>=0)s=2;if(s>=0)r.push([s+(x.e[2]==='特集・まとめ'?0.5:0),i,x.e]);});r.sort(function(a,b){return a[0]-b[0]||a[1]-b[1];});return r.slice(0,8).map(function(a){return a[2];});}
function ga(ev,p){try{if(typeof gtag==='function')gtag('event',ev,p);}catch(e){}}
function css(){if(document.getElementById('ss-css'))return;var s=document.createElement('style');s.id='ss-css';s.textContent='.ss-wrap{background:#f6f2ea;border-bottom:1px solid #e4ddcf;padding:12px 16px;position:relative;z-index:50}.ss-box{max-width:720px;margin:0 auto;position:relative}.ss-in{width:100%;box-sizing:border-box;font-size:16px;padding:11px 14px 11px 38px;border:1px solid #cfc6b4;border-radius:999px;background:#fff url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2718%27 height=%2718%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%23777%27 stroke-width=%272.2%27%3E%3Ccircle cx=%2711%27 cy=%2711%27 r=%277%27/%3E%3Cpath d=%27M20 20l-4-4%27/%3E%3C/svg%3E") no-repeat 13px center;outline:none;font-family:inherit}.ss-in:focus{border-color:#1a5c38;box-shadow:0 0 0 3px rgba(26,92,56,.15)}.ss-list{position:absolute;left:0;right:0;top:calc(100% + 6px);background:#fff;border:1px solid #e0d8c8;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.12);list-style:none;margin:0;padding:6px;display:none;max-height:60vh;overflow:auto}.ss-list.on{display:block}.ss-list a{display:block;padding:9px 12px;border-radius:10px;color:#1f2a24;text-decoration:none;line-height:1.4}.ss-list a:hover,.ss-list a.act{background:#eef5ef}.ss-list small{display:block;color:#7a7468;font-size:12px}.ss-none{padding:10px 12px;color:#7a7468;font-size:13px}.ss-list{text-align:left}.ss-wrap.ss-hero{background:transparent;border:0;padding:16px 0 0}.ss-hero .ss-box{max-width:520px}.ss-hero .ss-in{border-color:rgba(255,255,255,.7);box-shadow:0 6px 20px rgba(0,0,0,.25)}';document.head.appendChild(s);}
function mount(){
  if(document.querySelector('.ss-wrap'))return;
  var ja=document.getElementById('c-ja');var root=ja||document.body;
  var hero=root.querySelector('.hero, section.hero, header.hero, .hero-section');
  css();
  var w=document.createElement('div');w.className='ss-wrap';w.setAttribute('role','search');
  w.innerHTML='<div class="ss-box"><input class="ss-in" type="search" placeholder="ゴルフ場の名前で探す（例：油山、芥屋、別府）" aria-label="ゴルフ場の名前で探す" autocomplete="off" enterkeyhint="go"><ul class="ss-list" role="listbox"></ul></div>';
  var mp=document.querySelector('.ss-mount');
  if(mp){w.className+=' ss-hero';mp.appendChild(w);}
  else if(hero&&hero.parentNode)hero.parentNode.insertBefore(w,hero.nextSibling);
  else if(ja)ja.insertBefore(w,ja.firstChild);
  else{var bl=document.querySelector('.back-link');(bl&&bl.nextSibling)?bl.parentNode.insertBefore(w,bl.nextSibling):document.body.insertBefore(w,document.body.firstChild);}
  var inp=w.querySelector('.ss-in'),ul=w.querySelector('.ss-list'),cur=-1,last='';
  function render(){var q=inp.value.trim();cur=-1;if(!q){ul.className='ss-list';ul.innerHTML='';return;}var r=find(q);
    ul.innerHTML=r.length?r.map(function(e){return '<li><a href="'+e[1]+'" data-u="'+e[1]+'">'+e[0].replace(/</g,'&lt;')+(e[2]?'<small>'+e[2]+'</small>':'')+'</a></li>';}).join(''):'<li class="ss-none">見つかりませんでした。エリア名（糸島・北九州など）でも探せます。</li>';
    ul.className='ss-list on';}
  function go(a){var q=inp.value.trim();ga('search',{search_term:q});ga('select_content',{content_type:'site_search',item_id:a.getAttribute('data-u'),search_term:q});location.href=a.getAttribute('href');}
  inp.addEventListener('input',render);
  inp.addEventListener('focus',render);
  inp.addEventListener('keydown',function(ev){var as=ul.querySelectorAll('a');if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){if(!as.length)return;ev.preventDefault();cur=(cur+(ev.key==='ArrowDown'?1:-1)+as.length)%as.length;as.forEach(function(a,i){a.className=i===cur?'act':'';});}
    else if(ev.key==='Enter'){if(as.length){ev.preventDefault();go(as[cur>=0?cur:0]);}else{var q=inp.value.trim();if(q&&q!==last){last=q;ga('search',{search_term:q,result:'none'});}}}
    else if(ev.key==='Escape'){ul.className='ss-list';}});
  ul.addEventListener('click',function(ev){var a=ev.target.closest('a');if(a){ev.preventDefault();go(a);}});
  document.addEventListener('click',function(ev){if(!w.contains(ev.target))ul.className='ss-list';});
  inp.addEventListener('blur',function(){var q=inp.value.trim();if(q&&q!==last&&!find(q).length){last=q;ga('search',{search_term:q,result:'none'});}});
}
function feat(){
  if(document.querySelector('.wn-wrap'))return;var p=location.pathname.replace(/\.html$/,'')||'/';
  if(FT.length&&FT.map(function(x){return x.replace(/\.html$/,'')}).indexOf(p)<0)return;
  var cur=(location.pathname.split('/').pop()||'index').replace(/\.html$/,'');var items=F.filter(function(f){return f[0].replace(/\.html$/,'')!==cur;}).slice(0,4);if(!items.length)return;
  var st=document.createElement('style');st.textContent='.wn-wrap{background:#f6f2ea;border-top:1px solid #e4ddcf;padding:28px 16px}.wn-in{max-width:1100px;margin:0 auto}.wn-h{font-size:12px;letter-spacing:.12em;color:#7a7468;margin-bottom:4px}.wn-t{font-weight:700;font-size:18px;color:#1f2a24;margin-bottom:14px}.wn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:12px}.wn-card{display:block;background:#fff;border:1px solid #e4ddcf;border-radius:14px;padding:14px 16px;text-decoration:none;color:#1f2a24}.wn-card:hover{border-color:#1a5c38}.wn-card.wn-hot{border:2px solid #c9a24a}.wn-lab{display:inline-block;font-size:11px;font-weight:700;border-radius:6px;padding:1px 7px;margin-bottom:6px;background:#eef5ef;color:#1a5c38}.wn-hot .wn-lab{background:#c9a24a;color:#fff}.wn-ct{font-weight:700;font-size:14.5px;line-height:1.5;margin-bottom:4px}.wn-cd{font-size:12.5px;color:#6b665c;line-height:1.6}';document.head.appendChild(st);
  var w=document.createElement('section');w.className='wn-wrap';
  w.innerHTML='<div class="wn-in"><div class="wn-h">— WHAT’S NEW</div><div class="wn-t">季節のおすすめ・新着ページ</div><div class="wn-grid">'+items.map(function(f){return '<a class="wn-card'+(f[3]==='季節のおすすめ'?' wn-hot':'')+'" href="'+f[0]+'" data-u="'+f[0]+'"><span class="wn-lab">'+f[3]+'</span><div class="wn-ct">'+f[1]+'</div><div class="wn-cd">'+f[2]+'</div></a>';}).join('')+'</div></div>';
  w.addEventListener('click',function(ev){var a=ev.target.closest('a.wn-card');if(a)ga('select_content',{content_type:'whats_new',item_id:a.getAttribute('data-u')});});
  var ft=document.querySelector('footer');if(ft&&ft.parentNode)ft.parentNode.insertBefore(w,ft);else document.body.appendChild(w);
}
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',mount);document.addEventListener('DOMContentLoaded',feat);}else{mount();feat();}
})();
""".replace("__DATA__", data).replace("__FEAT__", json.dumps([list(x) for x in FEATURED], ensure_ascii=False)).replace("__FEATTRIAL__", json.dumps(FEATURED_TRIAL))

for root in ROOTS:
    p = os.path.join(root, OUT)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    print(root[-6:], "new" if old is None else ("same" if old == JS else "update"), len(JS.encode("utf-8")), "bytes", len(entries), "entries")
    if APPLY:
        open(p, "w", encoding="utf-8", newline="\n").write(JS)
for e in entries[:3] + entries[-3:]:
    print(e)
print("APPLIED" if APPLY else "DRY-RUN")
