"""静的ページ（ツール・配布プリント・トップ）に、SEOとAI検索の情報と、比較記事への案内を差し込む道具。

使い方: emdash/ で python3 tools/pr/build_pr.py → python3 tools/seo/build_seo.py の順に実行してからデプロイする
- 何度実行しても同じ結果になる（目印 SEO・REL の間だけを書き換える）
- 新しいツール・プリントを足したら、RELATED に1行足して実行する。src/lib/tools.json（llms.txt の一覧）も作り直される
- 子どもが遊ぶ画面（/kuku/）には、記事への案内を載せない
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
PUB = ROOT / "public"
BASE = "https://ouchidougubako.com"
SITE = "おうち学習のどうぐばこ"
BUILD_TAG = "2026-12-29a"
OG_DEFAULT = "/assets/ogp.jpg"

ARTICLES = {  # slug: (見出し, ひとこと, カテゴリ)
    "nencho-tsushin-kyoiku-erabikata": ("年長の通信教育の選び方", "入学前だけの場合と、1年続ける場合の料金を比べました。"),
    "sho1-tsushin-kyoiku-kami-tablet": ("小1の通信教育、紙とタブレットの選び方", "7つの教材の、1年目の総額を比べました。"),
    "shogakusei-tablet-gakushu-erabikata": ("小学生のタブレット学習の選び方", "目的・端末・お試しの順で、2つにしぼる方法です。"),
    "smilezemi-shinkenzemi-hikaku": ("スマイルゼミと進研ゼミの比較", "会費は同じ。端末代とやめるときのお金を比べました。"),
    "zkai-shinkenzemi-hikaku": ("Ｚ会と進研ゼミの比較", "学年ごとの会費と、添削の違いをまとめました。"),
}
N, S, T, M, Z = ARTICLES  # 年長・小1・タブレット・スマイルゼミ・Ｚ会
NYU, KEI, HIKAKU = (N, S), (T, Z), (T, M)
RELATED = {
    "nazori": NYU, "tokei": NYU, "bunkai": NYU, "suuji": NYU, "nyugaku-calendar": NYU, "namae-label": NYU, "shitaku": NYU,
    "print/checklist": NYU, "print/nyugaku3": NYU, "print/mochimono": NYU, "print/otetsudai": NYU, "print/namae": NYU,
    "print/jikanwari": NYU, "print/renrakucho": NYU, "print/gakki1": NYU, "print/kotoba": NYU,
    "keisan": KEI, "bunshodai": KEI, "hyakumasu": KEI, "kanji": KEI, "kukucard": KEI,
    "print/matome1": KEI, "print/kanji80": KEI, "print/kanji160": KEI, "print/kukuhyo": KEI, "print/kata-miwake": KEI,
    "ondoku": HIKAKU, "shukudai": HIKAKU, "jikanwari-maker": HIKAKU, "fuyuyasumi": HIKAKU, "print/schedule": HIKAKU,
    "print/yakusoku": HIKAKU, "print/mokuhyo": HIKAKU, "print/gakunen-mokuhyo": HIKAKU, "print/furikaeri": HIKAKU, "print/gohoubi": HIKAKU,
}
NO_REL = {"kuku"}


def one(p, s):
    m = re.search(p, s, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def strip(s):
    s = re.sub(r"<!--SEO-->.*?<!--/SEO-->\n", "", s, flags=re.S)
    return re.sub(r"  <!--REL-->.*?<!--/REL-->\n", "", s, flags=re.S)


def ld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + "</script>\n"


def build(f):
    path = str(f.parent.relative_to(PUB)).replace("\\", "/")
    top = path == "."
    s = strip(f.read_text(encoding="utf-8"))
    title, desc = one(r"<title>(.*?)</title>", s), one(r'<meta name="description" content="([^"]*)"', s)
    name = one(r"<h1[^>]*>(.*?)</h1>", s) if top else title.split("｜")[0]
    url = f"{BASE}/" if top else f"{BASE}/{path}/"
    thumb = f"/assets/thumbs/{path.replace('/', '-')}.jpg"
    img = one(r'property="og:image" content="([^"]*)"', s) or BASE + (thumb if (PUB / thumb[1:]).exists() else OG_DEFAULT)
    e = lambda x: html.escape(x, quote=True)
    head = ""
    for k, v in (("og:title", title), ("og:description", desc), ("og:url", url), ("og:site_name", SITE), ("og:locale", "ja_JP"), ("og:type", "website"), ("og:image", img)):
        if f'property="{k}"' not in s:
            head += f'<meta property="{k}" content="{e(v)}">\n'
    if 'name="twitter:card"' not in s:
        head += '<meta name="twitter:card" content="summary_large_image">\n'
    org = {"@type": "Organization", "name": SITE, "url": f"{BASE}/"}
    if top:
        head += ld({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": url, "description": desc, "inLanguage": "ja", "publisher": org})
    else:
        base = {"@context": "https://schema.org", "name": name, "url": url, "description": desc, "image": img, "inLanguage": "ja", "isAccessibleForFree": True, "publisher": org,
                "audience": {"@type": "Audience", "audienceType": "年長〜小学生の保護者"}}
        if path.startswith("print/"):
            base |= {"@type": "LearningResource", "learningResourceType": "プリント（PDF・A4）"}
        else:
            base |= {"@type": "WebApplication", "applicationCategory": "EducationalApplication", "operatingSystem": "ブラウザ", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
        head += ld(base)
        head += ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE, "item": f"{BASE}/"}, {"@type": "ListItem", "position": 2, "name": name, "item": url}]})
    if "/assets/pr.css" not in s:
        head += '<link rel="stylesheet" href="/assets/pr.css?v=2">\n'
    s = re.sub(r"/assets/pr\.css\?v=\d+", "/assets/pr.css?v=2", s)
    assert s.count("</head>") == 1 and s.count("</main>") == 1, path
    s = s.replace("</head>", f"<!--SEO-->{head}<!--/SEO-->\n</head>")

    if top:
        cards = "".join(f'    <a class="card" href="/blog/{k}/">\n      <span class="tag open">記事</span>\n      <h3>{a}</h3>\n      <p>{b}</p>\n      <span class="go">読んでみる →</span>\n    </a>\n' for k, (a, b) in ARTICLES.items())
        k = '  <h2 style="margin-top:28px">配布プリント（PDF）</h2>\n'
        assert s.count(k) == 1
        s = s.replace(k, f'  <!--REL--><h2 style="margin-top:28px">通信教育・タブレット学習の選び方</h2>\n  <div class="cards">\n{cards}  </div><!--/REL-->\n{k}')
    elif path not in NO_REL:
        items = "".join(f'<li><a href="/blog/{k}/">{ARTICLES[k][0]}</a><br>{ARTICLES[k][1]}</li>\n' for k in RELATED[path])
        box = f'  <!--REL--><nav class="rel-box" aria-label="関連する記事"><h2>教材選びに迷っている保護者の方へ</h2>\n<ul>\n{items}</ul></nav><!--/REL-->\n'
        k = '  <div class="card">\n    <strong>ほかの無料ツール</strong>'
        s = s.replace(k, box + k) if path.startswith("print/") and s.count(k) == 1 else s.replace("</main>", box + "</main>")
    s = re.sub(r"BUILD_TAG: [0-9]{4}-[0-9]{2}-[0-9]{2}[a-z]+", f"BUILD_TAG: {BUILD_TAG}", s)
    f.write_text(s, encoding="utf-8")
    return None if top else {"path": f"/{path}/", "name": name, "description": desc}


if __name__ == "__main__":
    tools = [t for t in (build(f) for f in sorted(PUB.glob("**/index.html"))) if t]
    (ROOT / "src/lib/tools.json").write_text(json.dumps(tools, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(tools) + 1, "ページ")
