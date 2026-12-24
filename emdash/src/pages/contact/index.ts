import type { APIRoute } from "astro";
import { env } from "cloudflare:workers";
import { esc, htmlResponse, layout } from "../../lib/dougubako";

const FORM_STYLE = `<style>.cf label{display:block;font-weight:700;margin:18px 0 6px}.cf small{font-weight:400;color:#5a6577}
.cf input[type=text],.cf input[type=email],.cf textarea{width:100%;font:inherit;font-size:16px;padding:10px 12px;border:1px solid #b9ad98;border-radius:8px;background:#fff;color:inherit}
.cf textarea{min-height:180px}.cf button{margin-top:20px;width:100%;font:inherit;font-weight:700;padding:14px;border:0;border-radius:10px;background:#1f7a70;color:#fff;cursor:pointer}
.cf .hp{position:absolute;left:-9999px;height:1px;overflow:hidden}.err{background:#fdecec;border:1px solid #c8323c;border-radius:8px;padding:10px 14px}</style>`;

type V = { name: string; email: string; message: string };

const page = (v: V, errors: string[] = []) => `${FORM_STYLE}<h1>お問い合わせ</h1>
<p>ツールの不具合、プリントや記事の誤り、作ってほしいプリントの希望などをお送りください。返信が必要な方は、メールアドレスを書いてください。</p>
${errors.length ? `<div class="err" role="alert">${errors.map(esc).join("<br>")}</div>` : ""}
<form class="cf" method="post" action="/contact/">
<label for="cf-name">お名前 <small>（ニックネーム可・任意）</small></label>
<input id="cf-name" type="text" name="name" maxlength="60" autocomplete="nickname" value="${esc(v.name)}">
<label for="cf-email">メールアドレス <small>（返信が必要な方だけ）</small></label>
<input id="cf-email" type="email" name="email" maxlength="200" autocomplete="email" value="${esc(v.email)}">
<label for="cf-message">内容 <small>（必須）</small></label>
<textarea id="cf-message" name="message" maxlength="3000" required>${esc(v.message)}</textarea>
<div class="hp" aria-hidden="true"><label for="cf-website">この欄は空のままにしてください</label><input id="cf-website" type="text" name="website" tabindex="-1" autocomplete="off"></div>
<p><small>お子さんの名前や学校名など、個人が分かる情報は書かないでください。送られた情報の扱いは<a href="/privacy/">プライバシーポリシー</a>をご覧ください。</small></p>
<button type="submit">送信する</button>
</form>`;

const wrap = (title: string, body: string) =>
	layout({ title, description: "おうち学習のどうぐばこへのお問い合わせページです。不具合や誤り、作ってほしいプリントの希望をお送りください。", path: "/contact/", body });

const DONE = `<h1>送信しました</h1><p>お送りいただき、ありがとうございます。内容を確かめ、返信が必要なものには順番にお答えします。</p><p><a href="/">ツールの一覧へ戻る</a></p>`;

export const GET: APIRoute = () => htmlResponse(wrap("お問い合わせ", page({ name: "", email: "", message: "" })));

export const POST: APIRoute = async ({ request }) => {
	if (request.headers.get("origin") !== new URL(request.url).origin) return htmlResponse(wrap("お問い合わせ", page({ name: "", email: "", message: "" }, ["送信できませんでした。もう一度お試しください。"])), 403);
	const f = await request.formData();
	const get = (k: string, n: number) => String(f.get(k) ?? "").trim().slice(0, n);
	const v: V = { name: get("name", 60), email: get("email", 200), message: get("message", 3000) };
	// 人には見えない欄が埋まっていたら自動投稿とみなし、保存せずに終える
	if (get("website", 100)) return htmlResponse(wrap("送信しました", DONE));
	const errors: string[] = [];
	if (!v.message) errors.push("内容を書いてください。");
	if (v.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) errors.push("メールアドレスの形を確かめてください。");
	if (errors.length) return htmlResponse(wrap("お問い合わせ", page(v, errors)), 400);
	try {
		const db = (env as any).DB as D1Database;
		// 1時間に30件を超えたら受け付けない（大量投稿よけ）
		const c = await db.prepare("SELECT COUNT(*) AS n FROM contact_messages WHERE created_at > datetime('now','-1 hour')").first<{ n: number }>();
		if ((c?.n ?? 0) >= 30) return htmlResponse(wrap("お問い合わせ", page(v, ["ただいま混み合っています。時間をおいてお試しください。"])), 429);
		await db.prepare("INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)").bind(v.name, v.email, v.message).run();
	} catch (e) {
		console.error("contact save failed", e);
		return htmlResponse(wrap("お問い合わせ", page(v, ["送信できませんでした。時間をおいてお試しください。"])), 500);
	}
	return htmlResponse(wrap("送信しました", DONE));
};
