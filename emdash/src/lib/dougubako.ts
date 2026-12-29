import { getEmDashCollection, getEmDashEntry } from "emdash";

export const BASE = "https://ouchidougubako.com";
export const SITE = "おうち学習のどうぐばこ";

export interface Post {
	slug: string;
	title: string;
	date: string;
	modified?: string;
	cat: string;
	description: string;
	eyecatch?: string;
	eyecatch_alt?: string;
	body_html: string;
}

/** 日本時間の今日（YYYY-MM-DD） */
export function todayJST(): string {
	return new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
}

function toPost(e: { id: string; data: Record<string, unknown> }): Post {
	const d = e.data as any;
	return {
		slug: String(d.slug ?? e.id),
		title: String(d.title ?? ""),
		date: String(d.date ?? ""),
		modified: d.modified ? String(d.modified) : undefined,
		cat: String(d.cat ?? ""),
		description: String(d.description ?? ""),
		eyecatch: d.eyecatch ? String(d.eyecatch) : undefined,
		eyecatch_alt: d.eyecatch_alt ? String(d.eyecatch_alt) : undefined,
		body_html: String(d.body_html ?? ""),
	};
}

/** 公開日が来ているか（公開日は日本時間のその日から） */
export function isLive(p: Post, today = todayJST()): boolean {
	return !!p.date && p.date <= today;
}

/** 公開済みの記事（新しい順） */
export async function livePosts(): Promise<Post[]> {
	const { entries } = await getEmDashCollection("posts", { status: "published", limit: 1000 });
	const today = todayJST();
	return entries.map(toPost).filter((p) => isLive(p, today)).sort((a, b) => (a.date < b.date ? 1 : -1));
}

export async function livePost(slug: string): Promise<Post | null> {
	const { entry } = await getEmDashEntry("posts", slug);
	if (!entry || (entry as any).data?.status === "draft") return null;
	const p = toPost(entry as any);
	return isLive(p) ? p : null;
}

export function esc(s: string): string {
	return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
}

const STYLE = `:root{--navy:#1f2d4d;--cream:#fff9ee;--yellow:#f5c542;--teal:#2a9d8f;--line:#e6dccb;
--ui-font:"Hiragino Maru Gothic ProN","ヒラギノ丸ゴ ProN","Zen Maru Gothic","游ゴシック","Yu Gothic","メイリオ",Meiryo,"Noto Sans JP","Noto Sans CJK JP",sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--navy);font-family:var(--ui-font);line-height:1.9}
a{color:var(--teal)}.topbar{background:var(--navy);padding:10px 16px;position:sticky;top:0;z-index:50;box-shadow:0 2px 6px rgba(31,45,77,.15)}.topbar a{color:#fff;text-decoration:none;font-weight:700}
.wrap{max-width:760px;margin:0 auto;padding:20px 16px}h1{font-size:1.5rem;line-height:1.5;margin:8px 0 12px}
.meta{font-size:.85rem;color:#5a6577;margin:0 0 16px}.eye{width:100%;height:auto;border-radius:12px;display:block;margin:0 0 20px}
article h2{font-size:1.25rem;margin:32px 0 10px;padding:6px 12px;background:#fff;border-left:6px solid var(--teal);border-radius:6px}
article h3{font-size:1.08rem;margin:24px 0 8px}article img{max-width:100%;height:auto}
article figure{margin:20px auto;max-width:440px;text-align:center}article figure img{border-radius:12px;border:1px solid var(--line)}article figcaption{font-size:.85rem;color:#5a6577;margin-top:4px}
article ol,article ul{padding-left:1.4em}article li{margin:4px 0}
article strong.red{color:#c8323c;font-weight:700}article mark{background:linear-gradient(transparent 55%,#f8dc7a 55%);color:inherit;padding:0 1px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;list-style:none;padding:0}
.cards a{display:block;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;text-decoration:none;color:inherit}
.cards a:hover{border-color:var(--teal)}.cards .t{font-weight:700}.cards .d{font-size:.8rem;color:#5a6577}
.tbl{overflow-x:auto;margin:14px 0}.tbl table{width:100%;border-collapse:collapse;background:#fff;font-size:.9rem;line-height:1.6}
.tbl th,.tbl td{border:1px solid var(--line);padding:9px 10px;text-align:left;vertical-align:top}.tbl thead th{background:#eaf4f2}.tbl tbody th{font-weight:700;min-width:6.5em}.tbl b{white-space:nowrap}.tbl.num th,.tbl.num td{padding:9px 7px;min-width:0}.tbl.num td{white-space:nowrap}.tbl small{color:#4a5670}
footer{font-size:.8rem;color:#5a6577;text-align:center;padding:24px 16px}`;

/** ページの枠（記事一覧・記事ページで共通） */
export function layout(o: { title: string; description: string; path: string; body: string; jsonld?: unknown; image?: string }): string {
	const full = o.path === "/blog/" ? `${o.title}｜${SITE}` : `${o.title}｜${SITE}`;
	return `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(full)}</title>
<meta name="description" content="${esc(o.description)}">
<link rel="canonical" href="${BASE}${o.path}">
<meta property="og:title" content="${esc(full)}">
<meta property="og:description" content="${esc(o.description)}">
<meta property="og:url" content="${BASE}${o.path}">
<meta property="og:site_name" content="${SITE}">
<meta property="og:locale" content="ja_JP">
<meta property="og:image" content="${BASE}${o.image ?? "/assets/ogp.jpg"}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:type" content="${o.path.startsWith("/blog/") && o.path !== "/blog/" ? "article" : "website"}">
${o.jsonld ? `<script type="application/ld+json">${JSON.stringify(o.jsonld).replace(/</g, "\\u003c")}</script>` : ""}
<style>${STYLE}</style>
<link rel="stylesheet" href="/assets/pr.css?v=2">
</head>
<body>
<div class="topbar"><a href="/">📦 ${SITE}</a></div>
<main class="wrap">
${o.body}
</main>
<footer><a href="/">ツールの一覧</a>　<a href="/blog/">記事</a>　<a href="https://www.instagram.com/ouchi_dougubako/" target="_blank" rel="noopener">Instagram @ouchi_dougubako</a><br><a href="/about/">運営者情報</a>　<a href="/privacy/">プライバシーポリシー</a>　<a href="/contact/">お問い合わせ</a><br>当サイトは広告（アフィリエイトプログラム）を掲載しています。広告には「PR」と表示します。<br>© ${SITE}</footer>
</body>
</html>`;
}

export function blogIndex(posts: Post[]): string {
	const items = posts
		.map((p) => `<li><a href="/blog/${esc(p.slug)}/"><span class="t">${esc(p.title)}</span><br><span class="d">${esc(p.date.replace(/-/g, "."))}・${esc(p.cat)}</span></a></li>`)
		.join("\n");
	return layout({
		title: "記事の一覧",
		description: "年長〜小学生の家庭学習に役立つ記事の一覧です。",
		path: "/blog/",
		body: `<h1>記事の一覧</h1>${items ? `<ul class="cards">${items}</ul>` : "<p>記事は準備中です。</p>"}`,
	});
}

export function renderPost(p: Post): string {
	const path = `/blog/${p.slug}/`;
	const eye = p.eyecatch ? `<img class="eye" src="/blog/img/${esc(p.eyecatch)}" alt="${esc(p.eyecatch_alt || p.title)}" width="1200" height="630">` : "";
	const jsonld = [{
		"@context": "https://schema.org",
		"@type": "BlogPosting",
		headline: p.title,
		description: p.description,
		datePublished: p.date,
		dateModified: p.modified || p.date,
		mainEntityOfPage: `${BASE}${path}`,
		publisher: { "@type": "Organization", name: SITE, url: `${BASE}/` },
		inLanguage: "ja",
		author: { "@type": "Organization", name: SITE, url: `${BASE}/about/` },
		...(p.eyecatch ? { image: `${BASE}/blog/img/${p.eyecatch}` } : {}),
	}, {
		"@context": "https://schema.org",
		"@type": "BreadcrumbList",
		itemListElement: [
			{ "@type": "ListItem", position: 1, name: SITE, item: `${BASE}/` },
			{ "@type": "ListItem", position: 2, name: "記事の一覧", item: `${BASE}/blog/` },
			{ "@type": "ListItem", position: 3, name: p.title, item: `${BASE}${path}` },
		],
	}];
	return layout({
		title: p.title,
		description: p.description,
		path,
		jsonld,
		image: p.eyecatch ? `/blog/img/${p.eyecatch}` : undefined,
		body: `<article><h1>${esc(p.title)}</h1><p class="meta">${esc(p.date.replace(/-/g, "."))}${p.modified ? `（更新 ${esc(p.modified.replace(/-/g, "."))}）` : ""}・${esc(p.cat)}</p>${eye}${p.body_html}</article>`,
	});
}

export const SECURITY_HEADERS: Record<string, string> = {
	"x-content-type-options": "nosniff",
	"referrer-policy": "strict-origin-when-cross-origin",
	"x-frame-options": "DENY",
};

export function htmlResponse(body: string, status = 200): Response {
	return new Response(body, { status, headers: { "content-type": "text/html; charset=utf-8", ...SECURITY_HEADERS } });
}

export function notFound(): Response {
	return htmlResponse(
		layout({ title: "ページが見つかりません", description: "お探しのページは見つかりませんでした。", path: "/404", body: `<h1>ページが見つかりません</h1><p><a href="/">ツールの一覧へ戻る</a></p>` }),
		404,
	);
}
