"""教材の案内（PR）を静的ページに差し込む道具。

使い方: emdash/ で python3 tools/pr/build_pr.py
- 案内の文・広告コード・載せるページは、このファイルだけで直す。何度実行しても同じ結果になる
- 広告コードは A8.net の「広告リンク作成」（掲載サイト＝おうち学習のどうぐばこ）で出たものを、変えずにそのまま貼る
- 子どもが遊ぶ画面（/kuku/）には載せない
"""
import pathlib, re

PUB = pathlib.Path(__file__).resolve().parents[2] / "public"

SURALA = {
    "code": '<a href="https://px.a8.net/svt/ejp?a8mat=4BIYCT+ZZZ3M+4CT0+6S4KX" rel="nofollow">\n<img border="0" width="320" height="100" alt="" src="https://www22.a8.net/svt/bgt?aid=261224813060&wid=465&eno=01&mid=s00000020322001139000&mc=1"></a>\n<img border="0" width="1" height="1" src="https://www15.a8.net/0.gif?a8mat=4BIYCT+ZZZ3M+4CT0+6S4KX" alt="">',
    "cls": "pr-link",
    "body": """<ul>
<li>小学1年生から使えるオンライン教材です。学年に関係なく、前の学年の内容に戻ることも、先に進むこともできます</li>
<li>小学コースは国語・算数・理科・社会。理科と社会は小3の内容からです</li>
<li>小学コースは月8,800円、4か月継続割なら月8,228円。ほかに入会金11,000円がかかります（すべて税込）</li>
</ul>
<p>紙のプリントで進めたいご家庭には向きません。月の料金も安くはないので、資料請求や無料体験で、お子さんに合うかを確かめてから決めるのがおすすめです。</p>""",
    "small": "料金は2026年12月24日に公式サイトで確かめたものです。キャンペーンなどで変わるため、申し込みの前に公式サイトをご覧ください。",
}
NOVAKID = {
    "code": '<a href="https://px.a8.net/svt/ejp?a8mat=4BIYCT+21IA7M+4KYW+5YRHE" rel="nofollow">【NovaKid】お試しレッスン</a>\n<img border="0" width="1" height="1" src="https://www13.a8.net/0.gif?a8mat=4BIYCT+21IA7M+4KYW+5YRHE" alt="">',
    "cls": "pr-link text",
    "body": """<ul>
<li>4歳から受けられる、子ども向けのオンライン英会話です。1回は25分です</li>
<li>レッスンは英語で進みます</li>
<li>体験レッスンは無料で、クレジットカードの登録もいりません</li>
<li>公式サイトの料金ページの表示は月17,800円。回数・先生・期間で変わります</li>
</ul>
<p>英語だけの時間に戸惑う子もいます。体験レッスンで、画面の前に25分いられるか、楽しめるかを見てから決めると安心です。</p>""",
    "small": "料金と体験の条件は2026年12月24日に公式サイトで確かめたものです。変わることがあるため、申し込みの前に公式サイトをご覧ください。",
}
WONDERBOX = {
    "code": '<a href="https://px.a8.net/svt/ejp?a8mat=4BIYCT+1T67QQ+4GM8+61C2Q" rel="nofollow">話題のSTEAM教育をおうちで学ぶ【ワンダーボックス】</a>\n<img border="0" width="1" height="1" src="https://www10.a8.net/0.gif?a8mat=4BIYCT+1T67QQ+4GM8+61C2Q" alt="">',
    "cls": "pr-link text",
    "body": """<ul>
<li>4〜10歳向け。パズルやプログラミング、アートなどのアプリと、手を動かすキットが毎月届きます</li>
<li>12か月一括払いで月あたり3,700円、毎月払いは4,200円（どちらも税込）。最短2か月から受けられます</li>
<li>アプリは手持ちのタブレットかスマートフォンで使います。端末は付いていません</li>
</ul>
<p>計算や漢字など、学校で習う内容はほとんど扱いません。テストの点を上げたいご家庭には向かないので、まず資料請求で届く体験教材で、夢中になるかを見てください。</p>""",
    "small": "料金と条件は2026年12月24日に公式サイトで確かめたものです。変わることがあるため、申し込みの前に公式サイトをご覧ください。",
}

# ページ: (案内, 見出し, はじめの1文)
PAGES = {
    "keisan": (SURALA, "前の学年の計算からやり直せる教材「すらら」", "プリントで同じ型を何度もまちがえるときは、前の学年の内容でつまずいていることがあります。"),
    "bunshodai": (SURALA, "国語と算数を学年をまたいで学べる教材「すらら」", "文章題は、計算だけでなく文を読む力も使います。国語と算数をいっしょに見直したいときの選択肢です。"),
    "hyakumasu": (SURALA, "計算の次の単元まで学べる教材「すらら」", "計算の練習に慣れて、ほかの単元も家で進めたくなったときの選択肢です。"),
    "kanji": (SURALA, "国語も算数も家で学べる教材「すらら」", "漢字のほかに、読み取りや算数も家で進めたいときの選択肢です。"),
    "tokei": (SURALA, "算数の苦手な単元に戻って学べる教材「すらら」", "時計のほかにも苦手な単元があるときの選択肢です。"),
    "kukucard": (SURALA, "かけ算の次の単元まで学べる教材「すらら」", "九九を覚えたあと、かけ算のひっ算やわり算まで家で進めたいときの選択肢です。"),
    "print/matome1": (SURALA, "たし算・ひき算からやり直せる教材「すらら」", "まとめシートを見ても手が止まるときは、少し前の内容に戻ると進みやすくなることがあります。"),
    "print/kanji80": (SURALA, "国語も算数も家で学べる教材「すらら」", "漢字のほかに、読み取りや算数も家で進めたいときの選択肢です。"),
    "print/kanji160": (SURALA, "国語も算数も家で学べる教材「すらら」", "漢字のほかに、読み取りや算数も家で進めたいときの選択肢です。"),
    "print/kukuhyo": (SURALA, "かけ算の次の単元まで学べる教材「すらら」", "九九を覚えたあと、かけ算のひっ算やわり算まで家で進めたいときの選択肢です。"),
    "print/gohoubi": (SURALA, "毎日の家庭学習に使える教材「すらら」", "台紙の「まいにち すること」を家庭学習にしたいけれど、何をするか迷っているときの選択肢です。"),
    "nyugaku-calendar": (NOVAKID, "入学前に英語を試したい方へ「NovaKid」", "入学前に習い事も考えているご家庭向けの案内です。"),
    "print/nyugaku3": (NOVAKID, "入学前に英語を試したい方へ「NovaKid」", "入学前に習い事も考えているご家庭向けの案内です。"),
    "print/mokuhyo": (NOVAKID, "「やってみたいこと」に英語が入ったら「NovaKid」", "新年の目標に英語を書いたお子さんがいるご家庭向けの案内です。"),
    "print/gakunen-mokuhyo": (NOVAKID, "新しい学年で英語を始めたい方へ「NovaKid」", "新学年に合わせて習い事を考えているご家庭向けの案内です。"),
}
BUILD_TAG = "2026-12-24b"
CSS = '<!--PR-CSS--><link rel="stylesheet" href="/assets/pr.css?v=1"><!--/PR-CSS-->\n'


def strip(s):
    s = re.sub(r"<!--PR-CSS-->.*?<!--/PR-CSS-->\n", "", s, flags=re.S)
    s = re.sub(r"  <!--PR-NOTE-->.*?<!--/PR-NOTE-->\n", "", s, flags=re.S)
    return re.sub(r"  <!--PR-->.*?<!--/PR-->\n", "", s, flags=re.S)


def build(path, item):
    ad, title, lead = item
    f = PUB / path / "index.html"
    s = strip(f.read_text(encoding="utf-8"))
    note = "  <!--PR-NOTE--><p class=\"pr-note\">このページには広告（PR）があります。</p><!--/PR-NOTE-->\n"
    box = f'''  <!--PR-->
  <aside class="pr-box" aria-label="広告">
<span class="pr-tag">PR（広告）</span>
<h2>{title}</h2>
<p>{lead}</p>
{ad["body"]}
<div class="{ad["cls"]}">{ad["code"]}</div>
<p class="pr-small">{ad["small"]}</p>
  </aside>
  <!--/PR-->
'''
    assert s.count("</head>") == 1 and s.count("</main>") == 1, path
    s = s.replace("</head>", CSS + "</head>")
    m = re.search(r'  <p class="lead">.*?</p>\n', s, flags=re.S)
    s = s[: m.end()] + note + s[m.end():]
    if path.startswith("print/"):
        k = '  <div class="card">\n    <strong>ほかの無料ツール</strong>'
        assert s.count(k) == 1, path
        s = s.replace(k, box + k)
    else:
        s = s.replace("</main>", box + "</main>")
    s = re.sub(r"BUILD_TAG: [0-9]{4}-[0-9]{2}-[0-9]{2}[a-z]+", f"BUILD_TAG: {BUILD_TAG}", s)
    f.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    for f in PUB.glob("**/index.html"):  # 載せるのをやめたページから案内を外す
        s = f.read_text(encoding="utf-8")
        if strip(s) != s and str(f.parent.relative_to(PUB)) not in PAGES:
            f.write_text(strip(s), encoding="utf-8")
    for p, i in PAGES.items():
        build(p, i)
    print(len(PAGES), "ページ")
