"""サイトマップのURLを IndexNow（Bing など）に知らせる。デプロイして公開ページを確かめたあとに実行する。

使い方: python3 tools/seo/indexnow.py            … サイトマップの全URL
        python3 tools/seo/indexnow.py /blog/xxx/ … 指定したURLだけ
"""
import json, re, subprocess, sys

HOST = "ouchidougubako.com"
KEY = "36de372d058e9f49cd676225d5fdedd5"  # 公開してよい鍵（https://ouchidougubako.com/<KEY>.txt と同じ）
curl = lambda *a: subprocess.run(["curl", "-s", "-m", "40", *a], capture_output=True, text=True).stdout
urls = [f"https://{HOST}{p}" for p in sys.argv[1:]] or re.findall(r"<loc>([^<]+)", curl(f"https://{HOST}/sitemap.xml"))
assert curl(f"https://{HOST}/{KEY}.txt").strip() == KEY, "鍵のファイルが公開されていない"
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls})
print(len(urls), "件", curl("-X", "POST", "https://api.indexnow.org/indexnow", "-H", "Content-Type: application/json; charset=utf-8", "-d", body, "-w", "HTTP %{http_code}"))
