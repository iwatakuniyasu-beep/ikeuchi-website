"""案C「Exhibition」（rental_office-aile/03-exhibition/index.html）を作る。build_pages.py の最後から呼ばれます。

- 作品・受賞・スポット・四季の作品は data/ の CSV から（案A・Bと同じ）。レンタルの流れは build_pages.py の RENTAL_STEPS。
- そのほかの文章はこのファイルの中（案Aと同じ文章）。
- 色・大きさ・並び方は rental_office-aile/assets/css/design-c.css（手で編集してOK）。
- class="pc" の部分はパソコンだけに表示（スマホで省く内容は案Aとそろえています）。
"""
import html, pathlib, struct, urllib.parse

VER = "20270116"
e = lambda s: html.escape(s, quote=True)

def nb(s):
    """「|」の位置でだけ折り返す見出し"""
    return "".join(f"<span>{e(p)}</span>" for p in s.split("|"))

def jpg_size(path):
    d = path.read_bytes(); i = 2
    while i < len(d):
        m, n = d[i + 1], struct.unpack(">H", d[i + 2:i + 4])[0]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", d[i + 5:i + 9]); return w, h
        i += 2 + n
    raise ValueError(path)

P = "../assets/photo/"
FILMS = [  # 新着の映像：動画, YouTube, 縦横比, 作品名, 説明
  ("2026-10_yusho", "https://youtube.com/shorts/Dx9S-eYEQqA", "9/16", "湧昇の夢", "美術館の入口・作品のまわりを一周"),
  ("2026-10_wings", "https://youtu.be/qjBPcMqPdrY", "16/9", "君の忘れもの", "ギャラリー・台座のまわりを一周"),
  ("2026-10_sphere", "https://youtube.com/shorts/CLfTIgAI534", "9/16", "死守", "井上ワイナリー・作品のまわりを一周"),
]
NEWS = [  # 新着の写真：写真, 作品名, 場所, 説明(HTML), おすすめ
  (["2026-10_yusho-1", "2026-10_yusho-2", "2026-10_yusho-3"], "湧昇の夢", "中土佐町立美術館（高知県）の入口", "赤・黄・青・白の鉄の羽が、黒い鉄の柱に沿って空へ舞い上がる。美術館の入口で来館者を迎えるモニュメントです。", "本社エントランス・公開空地のシンボルに"),
  (["2026-10_wings-1", "2026-10_wings-2"], "君の忘れもの", "ギャラリー展示", "錆びた鉄の胴体に、レースのように透かし彫りした羽。台座の上で、光と影の模様をつくります。", "受付・応接の展示台に"),
  (["2026-10_sphere-1", "2026-10_sphere-2", "2026-10_winery-sign"], "死守", "井上ワイナリー（高知県香南市）の庭", '細い鉄の帯を幾重にも編んだ大きな球に、身を乗り出すような人の姿。見る角度で表情が変わります。<a href="https://www.tosawine.com/" target="_blank" rel="noopener">井上ワイナリー</a>の高台の庭に設置されています。', "社屋の前庭・屋上に"),
  (["2026-10_bench-real"], "葉っぱベンチ（実物）", "庭（屋外）", "これまで設置イメージでご紹介していたベンチの実物です。木の座面に細い鉄の脚、先端には鉄の頭がつきます。", "屋上テラスの休憩スペースに"),
  (["2026-10_hill-plant-1", "2026-10_hill-plant-2"], "自我", "井上ワイナリー（高知県香南市）", "鉄の葉と種のかたちが、空に向かって伸びる。草木の中に立ち、風景に溶けこむ作品です。", "中庭・植栽帯に"),
  (["2026-10_gate-1"], "ロートアイアンの門扉", "オーダー制作", "花のモチーフを透かしたロートアイアンの門扉。有限会社アイエル物産が手がけてきた、暮らしの鉄の仕事です。", "社屋の門扉のオーダー制作に"),
]
COMPARE = [
  ("はじめやすさ", "期間を決めて、まず試せる", "購入の判断が必要"),
  ("入れ替え", "季節・周年・イベントに合わせて交換できる", "基本は同じ作品を置き続ける"),
  ("移転・レイアウト変更", "新しい空間に合わせて作品を見直せる", "新しい空間に合うか検討が必要"),
  ("気に入ったら", "作品によっては購入のご相談も", "──"),
]
USES = [
  ("use01-entrance", "本社エントランス", "ブランドを体現する一点を、来訪者の動線上に。"),
  ("use02-event", "周年・式典・採用イベント", "期間限定で、特別な日の空間演出に。"),
  ("use03-showroom", "ショールーム", "自社製品とあわせて、世界観をつくる背景に。"),
  ("use04-showwindow", "店舗のショーウィンドウ", "百貨店・ブランド店の季節の展示に。"),
]
JOURNEY = [  # 来訪者の動線
  ("protect-clean", "エレベーターホール", "扉が開いた瞬間", "「この会社は、|何かが違う」と|思わせる一点を。", "エレベーターホールは、会社の世界観が最初に伝わる場所。大きな作品ひとつで、空間の印象が決まります。", "守るべきもの", "第一印象"),
  ("tree-hanger-office", "受付", "名乗るまでの数十秒", "使えるアートで、|コートを預かる。", "受付横のツリーハンガーは、来訪者のコートや傘を掛けられる“使える彫刻”。おもてなしと話題を同時に。", "ツリーハンガー", "おもてなし"),
  ("rust-flower-detail", "応接・待合", "担当者を待つ時間", "待ち時間を、|眺める時間に|変える。", "近くで見るほど発見のある作品は、待ち時間の手持ち無沙汰をやわらげ、最初の雑談のきっかけになります。", "花と石", "会話のきっかけ"),
  ("plant-clean", "会議室・ラウンジ", "話が始まる場所", "会議室の窓際に、|考えるための|余白を。", "ラウンジや会議室の窓際に、鉄の植物を。緊張をほぐし、話しやすい空気をつくります。", "覚醒する自我", "リラックス"),
]
EXAMPLES = [  # オフィスに置ける作品
  ("protect-clean", "守るべきもの", "鉄で編んだ卵と、見守る鳥。", "エントランス"),
  ("tree-hanger-office", "ツリーハンガー", "鉄の葉がフックになるコートかけ。（設置イメージ）", "受付・クローク"),
  ("rust-flower", "花と石", "錆鉄の花と石、透かしの蝶。", "応接・待合"),
  ("plant-clean", "覚醒する自我", "鉄の茎と葉、種のかたち。", "ラウンジ・窓際"),
  ("rebar-tree-2", "鉄筋の木", "ねじった鉄筋の幹と、広がる枝と根。", "吹き抜け・屋外"),
  ("leaf-bench", "葉っぱベンチ", "杉の座面と鉄の脚。（設置イメージ）", "屋上・テラス"),
]
POINTS = [
  ("企画から設置まで一貫", "ご相談・デザイン・制作・設置まで、有限会社アイエル物産と作家が直接担当します。"),
  ("完成前にCGで確認", "設置後の姿を先に映像で見てから制作に入るので、「イメージと違った」を防げます。"),
  ("屋外にも置ける鉄", "美術館の入口、神社の参道、海岸、ワイナリーの庭など、屋外への設置実績があります。"),
]
IDEAS = ["本社エントランスのシンボル", "百貨店・ブランド店のシーズンのショーウィンドウ", "創業・周年の記念モニュメント", "会社のロゴや理念をモチーフにしたオブジェ", "吹き抜け・中庭・公開空地のアート", "門扉・フェンスなどのロートアイアン"]
MAIL = "mailto:ilbussan@coral.ocn.ne.jp?subject="
ORDER_BODY = "パブリックアートレンタル アイエル 御中\n\nリクエストオーダー（オーダー制作）について相談したいです。\n\n【会社名】\n【設置したい場所】\n【目的・イメージ】\n【希望の時期】\n【ご予算の目安】\n【ご連絡先】\n"

def build(g):
    W5, BY, WORKS, SEASONS, SPOTS, note = g["W5"], g["BY"], g["WORKS"], g["SEASONS"], g["SPOTS"], g["note"]
    thumb_of, rel = g["thumb_of"], g["rel"]
    def dims(src): return jpg_size(W5 / src[3:])
    def img(src, alt, extra=""):
        w, h = dims(src)
        return f'<img src="{src}" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async"{extra}>'
    work = lambda s: f"../works/{s}.html"

    # ---- 四季の作品：ひと続きの壁。季節ごとに壁の色が変わる
    rooms = []
    for key, jp, mood, items in SEASONS:
        figs = ""
        items = list(items)   # CG映像の絵で始まる部屋は、同じ作品の実物の写真と順番を入れ替える（最初に見えるのは実物）
        if "/poster/" in items[0][1]:
            j = next((n for n, (s, p) in enumerate(items) if s == items[0][0] and "/poster/" not in p), 0)
            items[0], items[j] = items[j], items[0]
        for slug, src in items:
            w = BY[slug]; k, v = note(w); iw, ih = dims(src)
            figs += (f'<a class="piece" href="{work(slug)}" style="--r:{iw / ih:.4f}">{img(src, w["title"])}'
                     f'<span class="label"><b>{e(w["title"])}</b><small>{e(v)}</small></span></a>')
        rooms.append(f'<div class="room" data-season="{key}"><p class="room-name"><b>{jp}</b><span>{e(mood)}</span></p>{figs}</div>')
    season_btns = "".join(f'<button type="button" data-season="{k}" aria-pressed="false">{jp}<small>{e(m)}</small></button>' for k, jp, m, _ in SEASONS)

    # ---- 新着
    TALL = ' data-lb-aspect="9/16"'
    films = "".join(
        f'<button class="film" type="button" style="--r:{a}" data-lb="{y}" data-lb-type="youtube"{TALL if a == "9/16" else ""} data-lb-cap="{t}（2026年10月撮影）">'
        f'<video muted loop playsinline preload="none" poster="../assets/video/{f}-poster.jpg" src="../assets/video/{f}-loop.mp4"></video>'
        f'<span class="label"><b>{t}</b><small>{d}</small><em>▶ 全編を見る</em></span></button>' for f, y, a, t, d in FILMS)
    news = ""
    for i, (ph, t, place, text, rec) in enumerate(NEWS):
        rest = "".join(f'<button type="button" data-lb="{P}{p}.jpg" data-lb-cap="{e(t)}" data-lb-group="n{i}" aria-label="{e(t)}の写真">{img(P + p + ".jpg", "")}</button>' for p in ph[1:])
        news += (f'<article><button class="main" type="button" data-lb="{P}{ph[0]}.jpg" data-lb-cap="{e(t)}（{e(place)}）" data-lb-group="n{i}">{img(P + ph[0] + ".jpg", t)}</button>'
                 f'<div><h3>{e(t)}</h3><p class="place">{e(place)}</p><p>{text}</p><p class="rec">おすすめ：{e(rec)}</p>{f"<div class=thumbs>{rest}</div>" if rest else ""}</div></article>')

    # ---- 作家・受賞・スポット・作品リスト
    career = "".join(f"<li><span>{y or '─'}</span><p>{e(t)}</p></li>" for y, t in g["CAREER_TOP"])
    rows = [(y, t, s) for y, k, t, s in g["AWARDS"] if k == "受賞"]
    awards = ""
    for y, t, s in reversed(rows):
        w = BY.get(s)
        if w and w["photos"]:
            awards += (f'<li><a href="{work(s)}"><span class="y">{y}</span><span class="t">{e(w["title"])}</span><span class="a">{e(t)}</span>'
                       f'<img src="{thumb_of(w["photos"][0])}" alt="" loading="lazy"><i>→</i></a></li>')
        else:
            awards += f'<li><div><span class="y">{y}</span><span class="t long">{e(t)}</span></div></li>'
    spots = ""
    for s in SPOTS:
        names = "・".join(f'「{BY[w]["title"]}」' for w in s["works"] if w in BY)
        spots += (f'<a href="../spots/{s["slug"]}.html">{img(rel(s["photo"]), s["name"])}<b>{e(s["name"])}</b><small>{e(s["area"])}　{e(names)}</small><em>見に行く →</em></a>')
    works = ""
    for w in WORKS:
        if not w["photos"]: continue
        iw, ih = dims(w["photos"][0]); k, v = note(w)
        works += (f'<a href="{work(w["slug"])}" style="--r:{iw / ih:.4f}">{img(w["photos"][0], w["title"])}'
                  f'<b>{e(w["title"])}</b><small>{w["year"] or "年度確認中"}　{k}：{e(v)}</small></a>')

    # ---- レンタル
    cmp_rows = "".join(f"<tr><th scope=row>{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in COMPARE)
    uses = "".join(f'<a href="../{f}/index.html"><span class="ph"><img src="../assets/use/{f}/hero.jpg" alt="" loading="lazy"></span><small>USE {i:02d}</small><b>{t}</b><p>{d}</p><em>詳しく →</em></a>' for i, (f, t, d) in enumerate(USES, 1))
    steps = "".join(f"<li><span>{i}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>" for i, (t, d) in enumerate(g["RENTAL_STEPS"], 1))
    journey = "".join(f'<li>{img(P + p + ".jpg", a)}<p class="place">{a}<small>{b}</small></p><h3 class="nb">{nb(h)}</h3><p>{d}</p><dl><dt>おすすめ</dt><dd>{r}</dd><dt>効果</dt><dd>{f}</dd></dl></li>' for p, a, b, h, d, r, f in JOURNEY)
    examples = "".join(f'<li>{img(P + p + ".jpg", t)}<b>{t}</b><p>{d}</p><small>{w}</small></li>' for p, t, d, w in EXAMPLES)
    points = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in POINTS)
    ideas = "".join(f"<li>{t}</li>" for t in IDEAS)
    panes = "".join(f'<span class="pane"><img src="../assets/window/{w}.jpg" alt="" loading="lazy"></span>' for w in ("souga", "tou", "shishu-winery", "mamoru"))
    order_mail = MAIL + urllib.parse.quote("リクエストオーダーのご相談") + "&amp;body=" + urllib.parse.quote(ORDER_BODY)
    office_mail = MAIL + urllib.parse.quote("オフィス向けレンタルのご相談")
    CUT = '../assets/cut/moyuru.webp" width="1176" height="1498'

    page = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>パブリックアートレンタル アイエル｜オフィス向け 案C</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=M+PLUS+1:wght@100..700&display=swap">
<link rel="preload" as="image" href="../assets/cut/moyuru.webp">
<link rel="stylesheet" href="../assets/css/design-c.css?v={VER}">
</head>
<body>
<!-- このページは tools/aile-site/design_c.py が作ります（直接直しても上書きされます）。色・大きさは assets/css/design-c.css -->
<header class="bar">
  <a class="logo" href="#" aria-label="ページの一番上へ戻る">パブリックアートレンタル <span>アイエル</span></a>
  <nav aria-label="ページ内メニュー"><a href="#aile-top">四季の作品</a><a href="#new">新着の作品</a><a href="#aile-career">作家と作品</a><a href="#why">レンタルの理由</a><a href="#journey">来訪者の動線</a><a href="#aile-order">リクエストオーダー</a><a href="#showwindow">ショーウィンドウ</a></nav>
  <a class="ask" href="#contact">相談する</a>
</header>

<main>
<section class="hero">
  <h1><small>パブリックアートレンタル</small><span class="name"><span>ア</span><span>イ</span><i></i><span>エ</span><span>ル</span></span></h1>
  <a class="stand" href="{work('moyuru')}" aria-label="燃ゆる思いの作品ページへ"><img src="{CUT}" alt="黒い鉄板を炎のように透かし彫りした彫刻「燃ゆる思い」。赤い床の上に立つ" fetchpriority="high"></a>
  <p class="lead">鉄の作家・池内卓也の作品を、オフィスや百貨店・ブランド店のショーウィンドウにレンタルでお届け。季節ごとに入れ替えて、毎日の景色に新しい出会いを。</p>
  <a class="label" href="{work('moyuru')}"><b>燃ゆる思い</b><small>2019　高知県展 先端美術の部</small></a>
</section>

<section class="seasons" id="aile-top" data-season="winter">
  <div class="seasons-head"><h2>四季の作品</h2><div class="pick" role="group" aria-label="季節を選ぶ">{season_btns}</div></div>
  <div class="wall" tabindex="0" aria-label="四季の作品（横にスクロールできます）">{"".join(rooms)}</div>
  <div class="move pc"><button type="button" data-move="-1" aria-label="前の作品へ">←</button><button type="button" data-move="1" aria-label="次の作品へ">→</button></div>
</section>

<section class="new pc" id="new">
  <div class="w"><div class="head"><h2 class="nb">{nb("新しく届いた、|作品の写真と映像。")}</h2><p>2026年10月に撮影した写真と映像です。社屋のエントランスや受付、屋上テラスに置いたときの存在感を、映像でご確認ください。</p></div>
  <div class="films">{films}</div>
  <div class="news">{news}</div>
  <p class="note">※ ページ上で流れる短い映像は音声なしです。「全編を見る」はYouTubeで再生します。掲載作品のレンタル可否・時期は作品の設置状況により異なります。門扉はレンタルではなくオーダー制作のご紹介です。</p></div>
</section>

<section class="artist" id="aile-career">
  <div class="w">
    <a class="who" href="../works/artist.html"><h2><small>作家</small>池内卓也</h2><span class="reel"><video muted loop playsinline preload="none" poster="../assets/video/artist-loop-poster.jpg" src="../assets/video/artist-loop.mp4"></video></span></a>
    <div class="bio"><p>鉄芸家・エクステリアプランナー。生家の鉄工所で磨いた溶接の技術で、門扉やガーデンの鉄製品から彫刻までを手がける。高知県展 特選、新象展 大阪府知事賞ほか受賞。高知の工房で、一点ずつ手で仕上げています。</p>
    <a class="more" href="../works/artist.html">作家ページへ →</a></div>
    <ol class="career pc">{career}</ol>
    <div class="awards"><h3>主な受賞<small>受賞 {len(rows)}回</small></h3><ol>{awards}</ol><a class="more pc" href="../works/artist.html">受賞・出品の一覧 →</a></div>
    <div class="spots pc"><div class="head"><h2>パブリックアートスポット</h2><a class="more" href="../spots/index.html">地図と一覧 →</a></div><div class="spot-row">{spots}</div></div>
    <div class="works pc"><div class="head"><h2>作品リスト</h2></div><div class="hang">{works}</div>
    <p class="note">※ 作成年度が「確認中」の作品は調べています。写真の一部は公式サイト（il-teitetsu.com・iwatakuniyasu.wixsite.com/ikeuchi）掲載のものです。</p></div>
    <a class="all" href="../works/index.html">すべての作品を見る（{len(WORKS)}点）<i>→</i></a>
  </div>
</section>

<section class="why" id="why">
  <figure><img src="{P}tree-hanger-office.jpg" alt="受付の横にツリーハンガーを置いたオフィス" loading="lazy"><figcaption>ツリーハンガー（設置イメージ）</figcaption></figure>
  <div class="why-text"><h2 class="nb">{nb("見ていた作品が、|あなたの|オフィスや|エントランスに。")}</h2>
  <p>ここでご覧いただいた作品は、作品によってはレンタルでお届けできます。期間を決めて、まず試すところから始めませんか。</p>
  <table class="pc"><thead><tr><td></td><th scope="col">レンタル</th><th scope="col">購入</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
</section>
<section class="uses"><div class="w use-row">{uses}</div></section>

<section class="journey pc" id="journey"><div class="w">
  <div class="head"><h2 class="nb">{nb("来訪者は、|どこで|会社を|感じているか。")}</h2><p>エレベーターを降りてから会議室に着くまで。来訪者の動線に沿って、作品の置き方を考えました。</p></div>
  <ol class="stops">{journey}</ol>
  <h3 class="sub">オフィスに置ける作品 ── 例</h3>
  <ul class="examples">{examples}</ul>
  <p class="note">※ 掲載作品のレンタル可否・時期は作品の設置状況により異なります。「設置イメージ」は雰囲気を伝えるための画像です。</p>
</div></section>

<section class="flow" id="flow"><div class="w">
  <div class="head"><h2 class="nb">{nb("レンタルのご依頼から|設置までの流れ")}</h2><p class="pc">期間・料金は、作品・設置場所・搬入条件をうかがってお見積りします。</p></div>
  <ol class="steps">{steps}</ol>
</div></section>

<section class="order" id="aile-order"><div class="w">
  <div class="head"><h2 class="nb"><small>リクエストオーダー</small>{nb("あなたの場所の|ための、|一点を。")}</h2><div><p>レンタル作品のほかに、設置する場所のために新しい作品を企画・制作する「リクエストオーダー」も承ります。会社やブランドの想い、場所の歴史をうかがい、その空間にしかない一点をつくります。</p><a class="more" href="../order/index.html">制作の流れ・料金など、詳しく見る →</a></div></div>
  <div class="cases">
    <figure style="--r:.75"><img src="{P}2026-10_yusho-1.jpg" alt="湧昇の夢" loading="lazy"><figcaption>モニュメント<small>湧昇の夢（中土佐町立美術館）</small></figcaption></figure>
    <figure class="pair" style="--r:1.6"><div><img src="../assets/poster/protect.jpg" alt="CGでの提案" loading="lazy"><img src="{P}protect-clean.jpg" alt="設置した実物" loading="lazy"></div><figcaption>CGで提案 → 実物に<small>守るべきもの（神社の参道）</small></figcaption></figure>
    <figure style="--r:1.25"><img src="{P}2026-10_gate-1.jpg" alt="ロートアイアンの門扉" loading="lazy"><figcaption>暮らしの鉄<small>ロートアイアンの門扉（施工例）</small></figcaption></figure>
  </div>
  <ul class="points pc">{points}</ul>
  <div class="ask-row pc"><div><h3>たとえば、こんなご依頼に</h3><ul>{ideas}</ul></div>
  <dl><dt>料金</dt><dd>打ち合わせのうえでお見積りします</dd><dt>制作期間</dt><dd>打ち合わせのうえでご案内します</dd></dl>
  <p>作品の大きさ・設置場所・ご希望の時期をうかがってから決めます。まずはお気軽にご相談ください。</p></div>
  <a class="btn" href="{order_mail}">リクエストオーダーを相談する</a><p class="tel">有限会社アイエル物産　<a href="tel:0887540711">TEL 0887-54-0711</a></p>
</div></section>

<section class="window pc" id="showwindow">
  <a class="pane big" href="../use04-showwindow/index.html" aria-label="ショーウィンドウ向けのご案内へ"><img src="../assets/window/moyuru.jpg" alt="「燃ゆる思い」をショーウィンドウに飾ったイメージ" loading="lazy"></a>
  <div class="window-text"><h2 class="nb">{nb("百貨店・|ブランド店の|ショーウィンドウ|にも。")}</h2><p>パブリックアートの延長として、店舗のショーウィンドウにも鉄の作品をレンタルします。シーズンの展示に合わせて借りて、会期が終われば次の作品へ。通りを歩く人の足を止めるウィンドウをつくります。</p>
  <div class="panes">{panes}</div><a class="more" href="../use04-showwindow/index.html">ショーウィンドウ向けのご案内 →</a></div>
</section>

<section class="contact" id="contact">
  <div class="contact-text">
    <h2 class="nb">{nb("御社の受付に、|まず一点。")}</h2>
    <p>受付やエントランスの写真を添えて、お気軽にご相談ください。</p>
    <p class="fine">ショーウィンドウの場合は、ウィンドウの写真と寸法、会期をお知らせください。</p>
    <div class="btns"><a class="btn" href="{office_mail}">メールで相談する</a><a class="btn line" href="tel:0887540711">0887-54-0711</a></div>
    <dl><dt>社名</dt><dd>有限会社アイエル物産</dd><dt>所在地</dt><dd>高知県香南市野市町土居1073-2</dd><dt>FAX</dt><dd>0887-54-0712</dd><dt>メール</dt><dd>ilbussan@coral.ocn.ne.jp</dd></dl>
  </div>
  <div class="stand" aria-hidden="true"><img src="{CUT}" alt="" loading="lazy"></div>
</section>
</main>

<footer><span>IKEUCHI — Iron Sculpture Rental for Offices &amp; Show Windows</span><span>案C「Exhibition」 ・ <a href="../index.html">ほかの案を見る</a></span></footer>
<nav class="tabs" aria-label="スマホ用メニュー"><a href="#aile-top">作品</a><a href="#aile-career">作家</a><a href="#aile-order">オーダー</a><a href="#contact">相談</a></nav>

<script src="../assets/js/lightbox.js"></script>
<script src="../assets/js/design-c.js?v={VER}"></script>
</body>
</html>
"""
    out = W5 / "03-exhibition"; out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print("design C ->", out / "index.html")
