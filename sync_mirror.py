#!/usr/bin/env python3
"""Mirror public WordPress posts to a static GitHub Pages site.
Fetches published posts via REST (?rest_route=, pretty routes broken),
renders minimal static HTML, writes into repo/. Privacy: only posts the
public REST API returns; scans output for server IP / credentials."""
import html, json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT/"repo"
BASE = "https://karing-node.duckdns.org:8443"
URL = BASE+"/?rest_route=/wp/v2/posts&per_page=100&_fields=id,date,title,content,link,excerpt"

req = urllib.request.Request(URL, headers={"User-Agent": "blog-mirror-sync"})
posts = json.load(urllib.request.urlopen(req, timeout=60))
posts = [p for p in posts if p["title"]["rendered"] != "Hello world!"]

CSS = """body{font-family:Georgia,'Noto Serif SC',serif;max-width:760px;margin:2em auto;padding:0 1em;line-height:1.8;color:#222;background:#fff}
a{color:#0b5cad}img{max-width:100%;height:auto}pre{background:#f4f4f4;padding:1em;overflow:auto}
.meta{color:#777;font-size:.9em}h1{line-height:1.4}footer{margin-top:3em;color:#999;font-size:.85em}
@media(prefers-color-scheme:dark){body{background:#16181d;color:#ddd}pre{background:#222}}"""

def page(title, body):
    return (f"<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)} — Hill 的 IC 与 AI 笔记（镜像）</title>"
            f"<style>{CSS}</style></head><body>{body}"
            f"<footer>静态镜像 · 原站 <a href='{BASE}/'>Hill 的 IC 与 AI 笔记</a></footer>"
            f"</body></html>")

(REPO/"posts").mkdir(parents=True, exist_ok=True)
items = []
for p in posts:
    title = html.unescape(re.sub(r"<[^>]+>", "", p["title"]["rendered"]))
    date = p["date"][:10]
    content = p["content"]["rendered"]
    # point internal links at mirror/original sensibly: keep as-is
    body = (f"<p><a href='../index.html'>← 全部文章</a></p><h1>{html.escape(title)}</h1>"
            f"<p class='meta'>{date} · <a href='{p['link']}'>原文</a></p>{content}")
    out = page(title, body)
    assert not re.search(r"129\.225\.|wordpress-password|oracle_karing", out), title
    (REPO/f"posts/{p['id']}.html").write_text(out, encoding="utf-8")
    items.append(f"<li><span class='meta'>{date}</span> <a href='posts/{p['id']}.html'>{html.escape(title)}</a></li>")

index = page("Hill 的 IC 与 AI 笔记",
             "<h1>Hill 的 IC 与 AI 笔记</h1>"
             "<p>IC 设计、PLL/ADPLL 与 AI 工具的笔记。静态镜像站，文章同步自原站。</p>"
             f"<ul>{''.join(items)}</ul>"
             "<p>项目：<a href='https://ai4icer.github.io/phase-locked-loop-survey/'>PLL Survey</a> · "
             "<a href='https://github.com/ai4icer'>GitHub</a></p>")
(REPO/"index.html").write_text(index, encoding="utf-8")
(REPO/"README.md").write_text(
    "# Hill 的 IC 与 AI 笔记 — static mirror\n\n"
    "Auto-mirrored from the WordPress blog for fast access via GitHub Pages. "
    "Posts sync daily; original site remains the source of truth.\n",
    encoding="utf-8")
print(f"mirrored {len(posts)} posts")
