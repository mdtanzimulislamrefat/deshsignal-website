#!/usr/bin/env python3
"""Build the Desh Signal static site from articles.json (GitHub Pages)."""
import json, html, pathlib
root = pathlib.Path(__file__).parent
articles = json.loads((root / "articles.json").read_text(encoding="utf-8"))
articles.sort(key=lambda a: a["date"], reverse=True)

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans Bengali','Hind Siliguri',system-ui,sans-serif;background:#f7f5ee;color:#1a1a1a}
header{background:#fff;border-bottom:3px solid #006a4e;position:sticky;top:0;z-index:10}
.wrap{max-width:1080px;margin:0 auto;padding:0 16px}
.brand{display:flex;align-items:center;gap:12px;padding:10px 0}
.brand img{width:52px;height:52px;border-radius:50%;object-fit:cover}
.brand b{font-size:26px;letter-spacing:1px}.brand span{display:block;font-size:11px;letter-spacing:4px;color:#006a4e}
nav{display:flex;gap:18px;padding:8px 0 12px;flex-wrap:wrap}nav a{color:#1a1a1a;text-decoration:none;font-weight:600}nav a:hover{color:#c8102e}
.hero{background:#fff;border-radius:14px;overflow:hidden;margin:22px 0;box-shadow:0 2px 14px rgba(0,0,0,.06)}
.hero img{width:100%;max-height:460px;object-fit:cover;display:block}
.hero .pad,.card .pad{padding:18px}
.cat{color:#c8102e;font-weight:700;font-size:14px}
h1{font-size:30px;line-height:1.35;margin:8px 0}h2{font-size:20px;line-height:1.4;margin:6px 0}
a{color:inherit;text-decoration:none}.date{color:#666;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin:18px 0 40px}
.card{background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 2px 14px rgba(0,0,0,.06)}
.card img{width:100%;height:200px;object-fit:cover;display:block}
article{background:#fff;border-radius:14px;padding:26px;margin:22px 0 40px;box-shadow:0 2px 14px rgba(0,0,0,.06)}
article img{width:100%;border-radius:10px}
article p{font-size:18px;line-height:1.8}
.source{color:#555;border-top:1px solid #eee;padding-top:12px}
footer{background:#07392a;color:#dcefe6;padding:28px 0;margin-top:20px}
footer a{color:#fff;font-weight:600}
"""

def page(title, desc, body, prefix=""):
    return f"""<!DOCTYPE html><html lang="bn"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="icon" href="{prefix}assets/logo.jpg"><style>{CSS}</style></head><body>
<header><div class="wrap"><div class="brand"><img src="{prefix}assets/logo.jpg" alt="Desh Signal">
<div><b>DESH SIGNAL</b><span>BANGLADESH NEWS</span></div></div>
<nav><a href="{prefix}index.html">সর্বশেষ</a><a href="{prefix}index.html">প্রতিরক্ষা</a><a href="{prefix}index.html">রাজনীতি</a><a href="{prefix}index.html">সরকারি প্রকল্প</a><a href="{prefix}index.html">ইতিবাচক বাংলাদেশ</a><a href="https://www.facebook.com/DeshSignalNews">ফেসবুক পেজ</a></nav>
</div></header><main class="wrap">{body}</main>
<footer><div class="wrap"><b>Desh Signal</b> — বাংলাদেশের প্রতিরক্ষা, রাজনীতি, সরকারি প্রকল্প ও ইতিবাচক উন্নয়নের খবর।<br>
<a href="https://www.facebook.com/DeshSignalNews">facebook.com/DeshSignalNews</a></div></footer></body></html>"""

cards = ""
for a in articles:
    cards += f"""<div class="card"><a href="articles/{a['slug']}.html"><img src="{a['image']}" alt="">
<div class="pad"><div class="cat">{a['category']}</div><h2>{html.escape(a['headline'])}</h2>
<div class="date">{a['date_bn']}</div></div></a></div>"""

hero = ""
if articles:
    a = articles[0]
    hero = f"""<section class="hero"><a href="articles/{a['slug']}.html"><img src="{a['image']}" alt="">
<div class="pad"><div class="cat">{a['category']}</div><h1>{html.escape(a['headline'])}</h1>
<div class="date">{a['date_bn']}</div></div></a></section>"""

(root / "index.html").write_text(page(
    "Desh Signal — Bangladesh News",
    "বাংলাদেশের প্রতিরক্ষা, রাজনীতি, সরকারি প্রকল্প ও ইতিবাচক উন্নয়নের সর্বশেষ খবর।",
    hero + f'<div class="grid">{cards}</div>'), encoding="utf-8")

for a in articles:
    paras = "".join(f"<p>{html.escape(p)}</p>" for p in a["body"])
    body = f"""<article><div class="cat">{a['category']}</div><h1>{html.escape(a['headline'])}</h1>
<div class="date">{a['date_bn']}</div><p><img src="../{a['image']}" alt=""></p>
<div class="date">{a.get('image_note','')}</div>{paras}
<p class="source">সূত্র: {html.escape(a['source'])}</p></article>"""
    (root / "articles" / f"{a['slug']}.html").write_text(
        page(a["headline"] + " | Desh Signal", a["headline"], body, prefix="../"), encoding="utf-8")
print(f"built index + {len(articles)} article(s)")
