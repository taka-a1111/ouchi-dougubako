import type { APIRoute } from "astro";
import { SITE, htmlResponse, layout } from "../../lib/dougubako";

const BODY = `<article><h1>運営者情報</h1>
<h2>サイトについて</h2>
<ul>
<li>サイト名：${SITE}</li>
<li>URL：https://ouchidougubako.com/</li>
<li>対象：年長〜小学生のお子さんがいる保護者の方</li>
<li>内容：家庭学習のプリントを作れる無料ツール、印刷して使える配布プリント（PDF）、家庭学習の記事</li>
<li>連絡先：<a href="/contact/">お問い合わせページ</a></li>
</ul>
<h2>運営の方針</h2>
<ul>
<li>ツールと配布プリントは、登録なし・無料で使えます。</li>
<li>文部科学省の学習指導要領や自治体の資料などを参考にした記事には、最後に資料の名前を載せています。</li>
<li>学校によって違うこと（持ち物や提出物など）は、学校の案内を優先してください。</li>
</ul>
<h2>広告について</h2>
<p>当サイトは、広告（アフィリエイトプログラム）を掲載することがあります。広告のリンクから申し込みや購入があると、当サイトが報酬を受け取る場合があります。広告を載せるところには「PR」と表示します。</p>
<p>くわしくは<a href="/privacy/">プライバシーポリシー</a>をご覧ください。</p>
<h2>内容の誤りについて</h2>
<p>プリントの答えや記事に誤りを見つけたときは、<a href="/contact/">お問い合わせページ</a>からお知らせください。確かめたうえで直します。</p>
</article>`;

export const GET: APIRoute = () =>
	htmlResponse(layout({ title: "運営者情報", description: "おうち学習のどうぐばこの運営方針と、広告の扱い、連絡先をまとめています。", path: "/about/", body: BODY }));
