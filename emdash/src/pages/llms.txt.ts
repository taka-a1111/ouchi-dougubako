import type { APIRoute } from "astro";
import { BASE, SITE, livePosts } from "../lib/dougubako";
import tools from "../lib/tools.json";

/** /llms.txt（AI向けの案内）。ツールの一覧は tools/seo/build_seo.py が作る tools.json、記事は公開中のものだけ */
export const GET: APIRoute = async () => {
	const posts = await livePosts();
	const line = (name: string, url: string, d: string) => `- [${name}](${url}): ${d}`;
	const t = tools.map((x) => ({ ...x, url: `${BASE}${x.path}` }));
	const text = [
		`# ${SITE}`,
		"",
		"> 年長〜小学生の保護者に向けた、無料の家庭学習サイトです。登録なしで使えるプリント作成ツール、印刷できる配布プリント（PDF）、家庭学習と通信教育の選び方の記事があります。",
		"",
		"料金を比べた記事には、公式サイトで確かめた日を書いています。広告には「PR」と表示しています。",
		"",
		"## ツール",
		"",
		...t.filter((x) => !x.path.startsWith("/print/")).map((x) => line(x.name, x.url, x.description)),
		"",
		"## 配布プリント（PDF）",
		"",
		...t.filter((x) => x.path.startsWith("/print/")).map((x) => line(x.name, x.url, x.description)),
		"",
		"## 記事",
		"",
		...posts.map((p) => line(p.title, `${BASE}/blog/${p.slug}/`, p.description)),
		"",
		"## サイトについて",
		"",
		line("運営者情報", `${BASE}/about/`, "運営の方針、広告の扱い、連絡先"),
		"",
	].join("\n");
	return new Response(text, { headers: { "content-type": "text/plain; charset=utf-8" } });
};
