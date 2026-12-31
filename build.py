#!/usr/bin/env python3
"""Build the Desh Signal static site from articles.json (GitHub Pages).

Generates: index.html, latest.html, category/<slug>.html, articles/<slug>.html
"""
import html, json, pathlib, re, unicodedata
from urllib.parse import quote

root = pathlib.Path(__file__).parent
SITE = "https://" + (root / "CNAME").read_text(encoding="utf-8").strip()
FACEBOOK = "https://www.facebook.com/DeshSignalNews"
ABOUT = "বাংলাদেশের প্রতিরক্ষা, রাজনীতি, সরকারি প্রকল্প ও ইতিবাচক উন্নয়নের খবর।"

# Category name in articles.json -> page name in category/. Add new categories here.
# The first MENU_COUNT are shown in the menu bar, the rest under "আরও".
CATEGORIES = {
    "জাতীয়": "national",
    "রাজনীতি": "politics",
    "প্রতিরক্ষা": "defence",
    "অর্থনীতি": "economy",
    "আন্তর্জাতিক": "international",
    "সরকারি প্রকল্প": "projects",
    "প্রযুক্তি": "technology",
    "খেলা": "sports",
    "ইতিবাচক বাংলাদেশ": "positive-bangladesh",
    "শিক্ষা ও চাকরি": "education-jobs",
    "প্রবাস": "expatriates",
    "সারাদেশ": "countrywide",
    "ফ্যাক্ট চেক": "fact-check",
}
MENU_COUNT = 8

articles = json.loads((root / "articles.json").read_text(encoding="utf-8"))
for a in articles:  # Bangla letters like য় can be typed two ways; make them match CATEGORIES
    a["category"] = unicodedata.normalize("NFC", a["category"].strip())
articles.sort(key=lambda a: a["date"], reverse=True)

CSS = """
:root{--bg:#fff;--soft:#f1f6f3;--ink:#17211d;--muted:#5b6862;--line:#d9e1dd;--green:#006a4e;--red:#c8102e;--foot:#07392a;
--serif:'Noto Serif Bengali','Tiro Bangla',serif;--sans:'Hind Siliguri','Noto Sans Bengali',system-ui,sans-serif}
[data-theme=dark]{--bg:#14201b;--soft:#1c2b25;--ink:#edf3f0;--muted:#a3b3ab;--line:#31433b;--green:#4fc49c;--red:#ff7a86;--foot:#0c1713;color-scheme:dark}
*{box-sizing:border-box}
html{scroll-padding-top:120px}
body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.65 var(--sans);-webkit-text-size-adjust:100%}
a{color:inherit;text-decoration:none}
img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;object-position:top;background:var(--soft)}
h1,h2,h3,p{margin:0}
h1,h2,h3{font-family:var(--serif);font-weight:700;line-height:1.42;text-wrap:pretty}
a:focus-visible,summary:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.wrap{max-width:1240px;margin:0 auto;padding-left:20px;padding-right:20px}
.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;background:var(--bg);padding:8px 14px;z-index:30}

.top{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:16px;padding-bottom:14px}
.brand{display:flex;align-items:center;gap:12px;font:700 29px/1 var(--sans);white-space:nowrap}
.brand svg{width:54px;height:48px;flex:none}
.tools{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:16px}
.icon{display:grid;place-items:center;width:44px;height:44px;border:1px solid var(--line);border-radius:50%;background:none;color:var(--ink);cursor:pointer;padding:0}
.icon:hover{border-color:var(--green);color:var(--green)}
.icon svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.bar{position:sticky;top:0;z-index:10;background:var(--bg);border-top:2px solid var(--green);border-bottom:2px solid var(--green)}
.bar .wrap{display:flex;gap:28px}
.links{display:flex;gap:28px;min-width:0;overflow-x:auto;scrollbar-width:none}
.links::-webkit-scrollbar{display:none}
.more{position:relative;flex:none}
.more summary{display:flex;align-items:center;gap:7px;padding:12px 0 9px;border-bottom:3px solid transparent;font-weight:600;font-size:18px;white-space:nowrap;cursor:pointer;list-style:none}
.more summary::-webkit-details-marker{display:none}
.more summary::after{content:"";width:8px;height:8px;border:solid;border-width:0 2px 2px 0;transform:translateY(-2px) rotate(45deg)}
.more[open] summary::after{transform:translateY(2px) rotate(225deg)}
.more summary:hover{color:var(--green)}.more.on summary{color:var(--red);border-color:var(--red)}
.more div{position:absolute;right:0;top:100%;min-width:220px;background:var(--bg);border:1px solid var(--line);border-top:2px solid var(--green);box-shadow:0 10px 24px rgba(7,57,42,.16);padding:6px 0}
.more div a{display:block;padding:10px 18px;border:0}.more div a:hover{background:var(--soft)}
.bar a{padding:12px 0 9px;border-bottom:3px solid transparent;font-weight:600;font-size:18px;white-space:nowrap}
.bar a:hover{color:var(--green)}.bar a[aria-current]{color:var(--red);border-color:var(--red)}
body{display:flex;flex-direction:column;min-height:100vh;min-height:100dvh}
.top,main{width:100%}main{flex:1 0 auto;padding-top:26px;padding-bottom:56px}

.story h2,.story h3{transition:color .15s}.story:hover h2,.story:hover h3{color:var(--green)}
.meta{color:var(--muted);font-size:15px}.meta b{color:var(--red);font-weight:600;margin-right:10px}
.text{color:var(--muted);margin-top:8px}
.lead{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.15fr) minmax(0,1.1fr)}
.lead>*{padding:0 22px;border-left:1px solid var(--line)}
.lead>:first-child{padding-left:0;border:0}.lead>:last-child{padding-right:0}
.lead.solo{grid-template-columns:minmax(0,2.6fr) minmax(0,1fr)}
.side{display:grid;gap:18px;align-content:start}
.side h3{font-size:18px;margin-top:9px}.side .story+.story{border-top:1px solid var(--line);padding-top:18px}
.main{display:block;text-align:center}.main h2{text-wrap:balance;font-size:33px;margin:16px 0 8px}
.main .text{font-size:18px;max-width:62ch;margin:8px auto 0}
.pic{position:relative;display:block}
.pic small{position:absolute;left:0;bottom:0;background:rgba(7,57,42,.88);color:#fff;font-size:14px;padding:2px 10px}
.rail h2{font-size:21px;border-bottom:2px solid var(--green);padding-bottom:7px}
.rail .story{display:block;padding:12px 0;border-bottom:1px solid var(--line)}.rail .row{display:grid}.rail h3{font-size:17px}
.fb{background:var(--soft);border-top:4px solid var(--green);padding:20px;margin-top:22px}
.rail .fb:first-child{margin-top:0}
.fb p{font-family:var(--serif);font-weight:700;font-size:18px;line-height:1.5}
.btn{display:inline-block;margin-top:14px;background:#006a4e;color:#fff;font-weight:600;padding:9px 18px;border:0;border-radius:4px}
.btn:hover{background:#00523c}

.sec{margin-top:46px}
.sechead{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid var(--green);padding-bottom:8px;margin-bottom:22px}
.sechead h2,.sechead h1{font-size:27px}.sechead a{color:var(--green);font-weight:600}.sechead a:hover{text-decoration:underline}
.secgrid{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:32px}
.feature{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:24px;align-items:start}
.feature h3{font-size:24px}.secgrid.solo{grid-template-columns:minmax(0,1fr)}
.row{display:grid;grid-template-columns:minmax(0,1fr) 112px;gap:14px;padding:14px 0;border-bottom:1px solid var(--line)}
.row:first-child{padding-top:0}.row h3{font-size:17px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:30px 24px}
.cards h3{font-size:19px;margin:10px 0 4px}
.search{display:flex;margin-bottom:26px;max-width:560px}
.search input{flex:1;min-width:0;font:inherit;color:inherit;background:var(--bg);border:1px solid var(--muted);border-radius:4px;padding:10px 14px}
.empty{background:var(--soft);padding:26px;font-size:18px}.empty a{color:var(--green);font-weight:600;text-decoration:underline}
[hidden]{display:none!important}

.read{display:grid;grid-template-columns:minmax(0,760px) minmax(0,1fr);gap:48px}
.read article h1{font-size:36px;margin:6px 0 14px}
.crumb{color:var(--red);font-weight:600;font-size:17px}
.byline{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:18px}
.share{display:flex;gap:8px}.share a,.share button{font:600 15px/1 var(--sans);background:none;color:var(--ink);border:1px solid var(--line);border-radius:4px;padding:11px 14px;cursor:pointer}
.share a:hover,.share button:hover{border-color:var(--green);color:var(--green)}
figure{margin:0 0 24px}figcaption{background:var(--soft);border-left:3px solid var(--green);color:var(--muted);font-size:15px;padding:6px 12px}
.copy p{font-family:var(--serif);font-size:19px;line-height:1.95;margin-bottom:22px}
.copy .source{font-family:var(--sans);font-size:16px;color:var(--muted);border-top:1px solid var(--line);padding-top:14px}

footer{background:var(--foot);color:#dcefe6;padding:34px 0}
footer .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:18px 40px}
footer p{max-width:46ch}footer b{color:#fff;font-size:20px}
footer nav{max-width:660px;display:flex;flex-wrap:wrap;gap:8px 22px;align-content:start}footer a:hover{text-decoration:underline}

@media(max-width:980px){
.lead,.lead.solo{grid-template-columns:minmax(0,1fr)}.lead>*{padding:0;border:0}.main{order:-1}
.lead{gap:28px}.side{grid-template-columns:1fr 1fr}.side .story+.story{border:0;padding:0}
.secgrid,.read{grid-template-columns:minmax(0,1fr);gap:28px}}
@media(max-width:640px){
.wrap{padding-left:16px;padding-right:16px}.brand{font-size:22px;gap:9px}.brand svg{width:42px;height:38px}
#today{display:none}.tools{gap:8px}.bar .wrap,.links{gap:20px}.bar a,.more summary{font-size:17px}main{padding-top:18px}
.main{text-align:left}.main h2{font-size:25px;margin-top:12px}.main .text{font-size:17px}
.side{gap:14px}.side h3{font-size:16px}.feature{grid-template-columns:minmax(0,1fr);gap:12px}.feature h3{font-size:21px}
.read article h1{font-size:27px}.copy p{font-size:18px}.sec{margin-top:36px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

MARK = """<svg viewBox="334 240 426 398" aria-hidden="true"><circle cx="398" cy="573" r="63" fill="#00704f"/><g fill="none" stroke-width="51"><path d="M380 445A162 151 0 0 1 542 596" stroke="#00704f"/><path d="M380 357A256 239 0 0 1 636 596" stroke="#00704f"/><path d="M380 269A352 327 0 0 1 732 596" stroke="#dc1020"/></g></svg>"""

SCRIPT = """
document.getElementById('today').textContent=new Date().toLocaleDateString('bn-BD',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'Asia/Dhaka'});
document.getElementById('theme').onclick=function(){var r=document.documentElement,d=r.dataset.theme==='dark'?'light':'dark';r.dataset.theme=d;try{localStorage.setItem('theme',d)}catch(e){}};
(function(){var m=document.getElementById('more'),l=document.querySelector('.links'),c=l.querySelector('[aria-current]');
if(c)l.scrollLeft=c.offsetLeft-l.offsetLeft-60;
document.addEventListener('click',function(e){if(!m.contains(e.target))m.open=false});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.open){m.open=false;m.firstElementChild.focus()}})})();
"""

esc = html.escape


def bold(text):
    """Escape text, then turn **...** into <strong>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(text), flags=re.S)


def excerpt(a, words=26):
    parts = (a["body"][0] if a["body"] else "").replace("**", "").split()
    return esc(" ".join(parts[:words]) + ("…" if len(parts) > words else ""))


def link(a, prefix):
    return f'{prefix}articles/{a["slug"]}.html'


def img(a, prefix, eager=False):
    return f'<img src="{prefix}{esc(a["image"])}" alt="" {"fetchpriority=high" if eager else "loading=lazy"}>'


def meta(a, cat=True):
    label = f'<b>{esc(a["category"])}</b>' if cat else ""
    return f'<div class="meta">{label}{esc(a["date_bn"])}</div>'


def card(a, prefix, cat=True):
    return f"""<a class="story" href="{link(a, prefix)}">{img(a, prefix)}<h3>{esc(a['headline'])}</h3>{meta(a, cat)}</a>"""


def row(a, prefix):
    return f"""<a class="story row" href="{link(a, prefix)}"><div><h3>{esc(a['headline'])}</h3>{meta(a, False)}</div>{img(a, prefix)}</a>"""


def fb_box():
    return f"""<div class="fb"><p>নতুন খবর সবার আগে পেতে ফেসবুকে আমাদের সঙ্গে থাকুন</p><a class="btn" href="{FACEBOOK}">ফেসবুক পেজ দেখুন</a></div>"""


def page(title, desc, body, path, active="", prefix="", image="assets/logo.jpg", kind="website"):
    def item(href, name):
        current = ' aria-current="page"' if name == active else ""
        return f'<a href="{prefix}{href}"{current}>{name}</a>'
    cats = [item(f"category/{slug}.html", name) for name, slug in CATEGORIES.items()]
    first = item("index.html", "প্রচ্ছদ") + item("latest.html", "সর্বশেষ")
    links = first + "".join(cats)
    on = " on" if active in list(CATEGORIES)[MENU_COUNT:] else ""
    menu = f'''<div class="links">{first}{"".join(cats[:MENU_COUNT])}</div>
<details class="more{on}" id="more"><summary>আরও</summary><div>{"".join(cats[MENU_COUNT:])}</div></details>'''
    url = f"{SITE}/{path}"
    return f"""<!DOCTYPE html><html lang="bn"><head><meta charset="utf-8">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-CS9P8D1XBM"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-CS9P8D1XBM');</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}"><meta property="og:site_name" content="Desh Signal">
<meta property="og:type" content="{kind}"><meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/{esc(image)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}assets/logo.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;600;700&family=Noto+Serif+Bengali:wght@400;700&display=swap">
<style>{CSS}</style>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('theme')||'light'}}catch(e){{}}</script></head><body>
<a class="skip" href="#main">মূল খবরে যান</a>
<header class="wrap top"><a class="brand" href="{prefix}index.html">{MARK}DESH SIGNAL</a>
<div class="tools"><span id="today"></span>
<a class="icon" href="{prefix}latest.html#search" aria-label="খবর খুঁজুন"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg></a>
<button class="icon" id="theme" aria-label="লাইট বা ডার্ক মোড"><svg viewBox="0 0 24 24"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z"/></svg></button></div></header>
<nav class="bar" aria-label="বিভাগ"><div class="wrap">{menu}</div></nav>
<main class="wrap" id="main">{body}</main>
<footer><div class="wrap"><p><b>Desh Signal</b><br>{ABOUT}</p>
<nav aria-label="ফুটার">{links}<a href="{FACEBOOK}">ফেসবুক পেজ</a></nav></div></footer>
<script>{SCRIPT}</script></body></html>
"""


def write(path, text):
    target = root / path
    target.parent.mkdir(exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def build_home():
    if not articles:
        return '<p class="empty">এখনো কোনো খবর প্রকাশিত হয়নি।</p>'
    top, side, rest = articles[0], articles[1:3], articles[3:7]
    left = f'<div class="side">{"".join(card(a, "") for a in side)}</div>' if side else ""
    note = f'<small>{esc(top["image_note"])}</small>' if top.get("image_note") else ""
    latest = ""
    if rest:
        latest = "<h2>সর্বশেষ</h2>" + "".join(
            f'<a class="story" href="{link(a, "")}"><h3>{esc(a["headline"])}</h3>{meta(a)}</a>' for a in rest)
    out = f"""<div class="lead{'' if side else ' solo'}">{left}
<a class="story main" href="{link(top, '')}"><span class="pic">{img(top, '', True)}{note}</span>
<h2>{esc(top['headline'])}</h2>{meta(top)}<p class="text">{excerpt(top, 34)}</p></a>
<aside class="rail">{latest}{fb_box()}</aside></div>"""

    shown = {a["slug"] for a in articles[:3]}
    for name, slug in CATEGORIES.items():
        items = [a for a in articles if a["category"] == name and a["slug"] not in shown][:5]
        if not items:
            continue
        first, others = items[0], items[1:]
        rows = f'<div>{"".join(row(a, "") for a in others)}</div>' if others else ""
        out += f"""<section class="sec"><div class="sechead"><h2>{name}</h2><a href="category/{slug}.html">সব খবর</a></div>
<div class="secgrid{'' if others else ' solo'}"><a class="story feature" href="{link(first, '')}">{img(first, '')}
<div><h3>{esc(first['headline'])}</h3>{meta(first, False)}<p class="text">{excerpt(first)}</p></div></a>{rows}</div></section>"""
    return out


SEARCH = """<form class="search" role="search" onsubmit="return false"><input id="search" type="search" placeholder="শিরোনাম লিখে খবর খুঁজুন" aria-label="খবর খুঁজুন"></form>"""
SEARCH_JS = """<p class="empty" id="none" hidden>এই শব্দে কোনো খবর মেলেনি। অন্য শব্দ দিয়ে খুঁজে দেখুন।</p>
<script>(function(){var q=document.getElementById('search'),c=[].slice.call(document.querySelectorAll('.cards .story'));
if(location.hash==='#search')q.focus();
q.oninput=function(){var w=q.value.normalize('NFC').toLowerCase().trim(),n=0;c.forEach(function(e){var ok=e.textContent.normalize('NFC').toLowerCase().indexOf(w)>-1;e.hidden=!ok;if(ok)n++});document.getElementById('none').hidden=n>0}})()</script>"""


def build_list(title, items, prefix, search=False):
    head = f'<div class="sechead"><h1>{title}</h1></div>'
    if not items:
        return head + f'<p class="empty">এই বিভাগে এখনো কোনো খবর নেই। <a href="{prefix}latest.html">সর্বশেষ খবর দেখুন</a></p>'
    cards = f'<div class="cards">{"".join(card(a, prefix, search) for a in items)}</div>'
    return head + (SEARCH + cards + SEARCH_JS if search else cards)


def build_article(a):
    url = f"{SITE}/articles/{a['slug']}.html"
    slug = CATEGORIES.get(a["category"])
    crumb = f'<a class="crumb" href="../category/{slug}.html">{esc(a["category"])}</a>' if slug else f'<span class="crumb">{esc(a["category"])}</span>'
    note = f'<figcaption>{esc(a["image_note"])}</figcaption>' if a.get("image_note") else ""
    paras = "".join(f"<p>{bold(p)}</p>" for p in a["body"])
    others = [b for b in articles if b is not a]
    more = ([b for b in others if b["category"] == a["category"]] + [b for b in others if b["category"] != a["category"]])[:6]
    related = "<h2>আরও পড়ুন</h2>" + "".join(row(b, "../") for b in more) if more else ""
    return f"""<div class="read"><article>{crumb}<h1>{esc(a['headline'])}</h1>
<div class="byline"><span class="meta">{esc(a['date_bn'])}</span><div class="share">
<a href="https://www.facebook.com/sharer/sharer.php?u={quote(url, safe='')}">ফেসবুক</a>
<a href="https://wa.me/?text={quote(a['headline'] + ' ' + url, safe='')}">হোয়াটসঅ্যাপ</a>
<button onclick="var b=this;navigator.clipboard.writeText('{url}').then(function(){{b.textContent='কপি হয়েছে'}})">লিংক কপি</button></div></div>
<figure>{img(a, '../', True)}{note}</figure><div class="copy">{paras}
<p class="source">সূত্র: {esc(a['source'])}</p></div></article>
<aside class="rail">{related}{fb_box()}</aside></div>"""


write("index.html", page("Desh Signal — Bangladesh News", ABOUT, build_home(), "", "প্রচ্ছদ"))
write("latest.html", page("সর্বশেষ খবর | Desh Signal", ABOUT, build_list("সর্বশেষ", articles, "", True), "latest.html", "সর্বশেষ"))
for name, slug in CATEGORIES.items():
    items = [a for a in articles if a["category"] == name]
    path = f"category/{slug}.html"
    write(path, page(f"{name} | Desh Signal", f"{name} বিভাগের সব খবর। {ABOUT}", build_list(name, items, "../"), path, name, "../"))
for a in articles:
    path = f"articles/{a['slug']}.html"
    write(path, page(a["headline"] + " | Desh Signal", html.unescape(excerpt(a)), build_article(a), path, a["category"], "../", a["image"], "article"))
urls = [(f"{SITE}/", articles[0]["date"] if articles else None),
        (f"{SITE}/latest.html", articles[0]["date"] if articles else None)]
urls += [(f"{SITE}/category/{slug}.html", next((a["date"] for a in articles if a["category"] == name), None))
         for name, slug in CATEGORIES.items()]
urls += [(f"{SITE}/articles/{a['slug']}.html", a["date"]) for a in articles]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, lastmod in urls:
    sitemap.append(f"  <url><loc>{esc(loc)}</loc>" + (f"<lastmod>{esc(lastmod)}</lastmod>" if lastmod else "") + "</url>")
sitemap.append("</urlset>")
write("sitemap.xml", "\n".join(sitemap) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

unknown = {a["category"] for a in articles} - set(CATEGORIES)
if unknown:
    print("warning: add to CATEGORIES in build.py:", ", ".join(sorted(unknown)))
print(f"built index, latest, {len(CATEGORIES)} categories + {len(articles)} article(s)")
