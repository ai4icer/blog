#!/usr/bin/env python3
"""Mirror public WordPress posts to a static GitHub Pages site.
Card layout inspired by Hexo Matery blogs (e.g. zbw0520.github.io):
recommended large card + 3-column cover-card grid, category/tag chips,
date/author meta, excerpt, read-more. Covers are CSS gradients (no hotlink).
Privacy: only public REST posts; scans output for server IP / credentials."""
import hashlib, html, json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repo"
BASE = "https://karing-node.duckdns.org:8443"

def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "blog-mirror-sync"})
    return json.load(urllib.request.urlopen(req, timeout=60))

posts = fetch("/?rest_route=/wp/v2/posts&per_page=100&_fields=id,date,title,content,link,excerpt,categories,tags")
posts = [p for p in posts if p["title"]["rendered"] != "Hello world!"]
cats = {c["id"]: c["name"] for c in fetch("/?rest_route=/wp/v2/categories&per_page=100&_fields=id,name,slug")}
tags = {t["id"]: t["name"] for t in fetch("/?rest_route=/wp/v2/tags&per_page=100&_fields=id,name,slug")}

GRADIENTS = [
    "linear-gradient(135deg,#667eea,#764ba2)", "linear-gradient(135deg,#f093fb,#f5576c)",
    "linear-gradient(135deg,#4facfe,#00f2fe)", "linear-gradient(135deg,#43e97b,#38f9d7)",
    "linear-gradient(135deg,#fa709a,#fee140)", "linear-gradient(135deg,#30cfd0,#330867)",
    "linear-gradient(135deg,#a8edea,#fed6e3)", "linear-gradient(135deg,#ff9a9e,#fecfef)",
    "linear-gradient(135deg,#5ee7df,#b490ca)", "linear-gradient(135deg,#f6d365,#fda085)",
]
ICONS = {"ADPLL与PLL": "📡", "IC设计": "🔬", "AI工具": "🤖", "博客日常": "🌸", "随笔": "✍️"}

def grad(seed):
    return GRADIENTS[int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(GRADIENTS)]

def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

CSS = """
*{box-sizing:border-box}body{font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;margin:0;background:#f4f6fb;color:#26304d;line-height:1.7}
a{color:#d6336c;text-decoration:none}img{max-width:100%;height:auto}pre{background:#f4f4f4;padding:1em;overflow:auto;border-radius:10px}
.wrap{max-width:1140px;margin:0 auto;padding:0 18px 40px}
header.site{background:linear-gradient(135deg,#2b3a67,#7a4a8c 60%,#d6336c);color:#fff;padding:110px 18px 64px;text-align:center}
.topbar{position:fixed;top:0;left:0;right:0;z-index:10;display:flex;justify-content:space-between;align-items:center;gap:14px;padding:12px 22px;background:linear-gradient(180deg,rgba(10,14,40,.55),transparent);backdrop-filter:blur(8px)}
.topbar .logo{color:#fff;font-weight:800;font-size:1.15rem;white-space:nowrap}
.topbar nav{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.topbar nav a{color:#fff;font-size:14px;font-weight:700;padding:7px 12px;border-radius:999px;white-space:nowrap}
.topbar nav a:hover{background:linear-gradient(135deg,#ff7aa2,#ffb36b)}
header.site h1{margin:0;font-size:2rem}header.site p{opacity:.9;margin:.5em 0 0}
.meta{color:#7a86a8;font-size:.88em}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 6px}
.chip{border:1px solid rgba(214,51,108,.45);background:rgba(214,51,108,.08);border-radius:999px;padding:5px 14px;font-size:13px;font-weight:700;cursor:pointer;color:inherit}
.chip.on,.chip:hover{background:linear-gradient(135deg,#ff7aa2,#ffb36b);color:#fff}
.rec{margin:20px 0}.rec .card{display:flex;flex-direction:column}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:22px}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:600px){.grid{grid-template-columns:1fr}}
.card{background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 8px 28px rgba(30,40,90,.13);transition:transform .3s,box-shadow .3s;display:flex;flex-direction:column}
.card:hover{transform:translateY(-6px);box-shadow:0 18px 42px rgba(214,51,108,.22)}
.cover{min-height:150px;display:flex;align-items:flex-end;padding:16px;position:relative}
.rec .cover{min-height:220px}
.cover .ico{position:absolute;top:14px;right:18px;font-size:2.2rem;opacity:.9}
.cover h2,.cover h3{color:#fff;margin:0;font-size:1.12rem;line-height:1.45;text-shadow:0 2px 10px rgba(0,0,0,.35)}
.rec .cover h2{font-size:1.55rem}
.body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
.summary{color:#4a5578;font-size:.94rem;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin:0}
.badges{display:flex;flex-wrap:wrap;gap:6px}
.badge{font-size:11.5px;font-weight:700;border-radius:999px;padding:2px 9px}
.badge.cat{background:linear-gradient(135deg,#ff7aa2,#ffb36b);color:#fff}
.badge.tag{background:rgba(77,182,255,.16);color:#2b7fb8}
.readmore{margin-top:auto;align-self:flex-start;background:linear-gradient(to right,#FF5E3A,#FF2A68);color:#fff!important;padding:6px 18px;border-radius:999px;font-size:.9rem;font-weight:700}
article.post{max-width:820px;margin:2em auto;padding:0 18px;font-family:Georgia,'Noto Serif SC',serif;line-height:1.9}
footer{margin-top:3em;color:#8a94b5;font-size:.88em;text-align:center;padding:22px}
@media(prefers-color-scheme:dark){body{background:#141826;color:#dde4ff}.card{background:#1e2438}.summary{color:#aeb9dd}pre{background:#222}}
"""

def page(title, body):
    return ("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)} — IC 与 AI 笔记（镜像）</title>"
            f"<style>{CSS}</style></head><body>{body}"
            f"<footer>静态镜像 · 原站 <a href='{BASE}/'>IC 与 AI 笔记</a> · "
            "<a href='https://github.com/ai4icer'>GitHub</a></footer>"
            "</body></html>")

def card(p, rec=False):
    title = strip(p["title"]["rendered"]); date = p["date"][:10]
    cat = cats.get((p.get("categories") or [0])[0], ""); cat = "" if cat=="Uncategorized" else cat
    ptags = [tags[t] for t in (p.get("tags") or []) if t in tags][:4]
    summary = strip(p.get("excerpt", {}).get("rendered", "")) or strip(p["content"]["rendered"])[:160]
    badges = (f"<span class='badge cat'>{html.escape(cat)}</span>" if cat else "") + \
             "".join(f"<span class='badge tag'>#{html.escape(t)}</span>" for t in ptags)
    h = "h2" if rec else "h3"
    return (f"<div class='card' data-cat='{html.escape(cat)}'>"
            f"<a href='posts/{p['id']}.html'><div class='cover' style=\"background:{grad(cat+title)}\">"
            f"<span class='ico'>{ICONS.get(cat,'📝')}</span><{h}>{html.escape(title)}</{h}></div></a>"
            f"<div class='body'><div class='meta'>🕐 {date} · ✍️ ai4icer</div>"
            f"<p class='summary'>{html.escape(summary)}</p>"
            f"<div class='badges'>{badges}</div>"
            f"<a class='readmore' href='posts/{p['id']}.html'>阅读更多 →</a></div></div>")

(REPO / "posts").mkdir(parents=True, exist_ok=True)
for p in posts:
    title = strip(p["title"]["rendered"]); date = p["date"][:10]
    body = (f"<article class='post'><p><a href='../index.html'>← 全部文章</a></p>"
            f"<h1>{html.escape(title)}</h1>"
            f"<p class='meta'>{date} · <a href='{p['link']}'>原文</a></p>{p['content']['rendered']}</article>")
    out = page(title, body)
    assert not re.search(r"129\.225\.|wordpress-password|oracle_karing", out), title
    (REPO / f"posts/{p['id']}.html").write_text(out, encoding="utf-8")

used_cats = []
for p in posts:
    c = cats.get((p.get("categories") or [0])[0], ""); c = "" if c=="Uncategorized" else c
    if c and c not in used_cats: used_cats.append(c)
chips = "<button class='chip on' data-cat='all'>全部</button>" + "".join(
    f"<button class='chip' data-cat='{html.escape(c)}'>{html.escape(c)}</button>" for c in used_cats)
rec = f"<section class='rec'><h2>👍 推荐文章</h2>{card(posts[0], rec=True)}</section>" if posts else ""
grid = "".join(card(p) for p in posts[1:])
index = page("IC 与 AI 笔记",
    "<div class='topbar'><a class='logo' href='index.html'>✿ IC 与 AI 笔记</a><nav>"
    "<a href='index.html'>首页</a><a href='#tags'>标签</a><a href='#cats'>分类</a><a href='#all'>归档</a>"
    "<a href='posts/7.html'>关于</a><a href='https://karing-node.duckdns.org:8443/?p=7#comments'>留言板</a>"
    "<a href='https://github.com/ai4icer'>友情链接</a><a href='#' id='search-link'>🔍 搜索</a></nav></div>"
    "<header class='site'><h1>IC 与 AI 笔记</h1>"
    "<p>IC 设计、PLL/ADPLL 与 AI 工具的笔记 · 静态镜像站，文章同步自原站</p></header>"
    f"<div class='wrap'>{rec}<div class='chips' id='cats'>{chips}</div>"
    f"<h2 id='all'>📚 全部文章（{len(posts)} 篇）</h2><div class='grid'>{grid}</div>"
    "<p style='margin-top:28px'>项目：<a href='https://ai4icer.github.io/phase-locked-loop-survey/'>PLL Survey</a> · "
    "<a href='https://github.com/ai4icer/analog-agent-skills'>analog-agent-skills</a> · "
    "<a href='https://github.com/ai4icer'>GitHub</a></p></div>"
    "<div id='tags'></div><script>document.getElementById('search-link').onclick=function(e){e.preventDefault();var q=prompt('搜索文章');if(q)location.href='https://karing-node.duckdns.org:8443/?s='+encodeURIComponent(q)};"
    "document.querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>{"
    "document.querySelectorAll('.chip').forEach(x=>x.classList.remove('on'));ch.classList.add('on');"
    "document.querySelectorAll('.grid .card').forEach(c=>c.style.display="
    "(ch.dataset.cat==='all'||c.dataset.cat===ch.dataset.cat)?'':'none')});</script>")
assert not re.search(r"129\.225\.|wordpress-password|oracle_karing", index)
(REPO / "index.html").write_text(index, encoding="utf-8")
(REPO / "README.md").write_text(
    "# IC 与 AI 笔记 — static mirror\n\n"
    "Auto-mirrored from the WordPress blog for fast access via GitHub Pages. "
    "Posts sync daily; original site remains the source of truth.\n", encoding="utf-8")
print(f"mirrored {len(posts)} posts, cats={used_cats}")
