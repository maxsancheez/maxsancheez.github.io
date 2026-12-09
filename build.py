#!/usr/bin/env python3
"""Build index.html from projects.json. Standard library only.

    python3 build.py   # write index.html

One page, one sticky top bar. It opens with a short About (name, photo, who I am,
quick facts) and goes straight into the work: Research and Tools as a numbered
index, then a short Experience list (the resume has the rest), More about me and
Contact. Every section is a plain anchor (/#research, /#tools, /#experience,
/#about, /#contact) and works without JavaScript. Mark one project per section
"featured": true to lead with its cover.
"""
import hashlib
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GH = "https://github.com/maxsancheez/"

CSS = """
/* Bone page, ink type, one orange. Hairline rules instead of cards.
   Bricolage Grotesque for reading, IBM Plex Mono for numbers, dates and labels. */
:root{
  --bg:#F4EEE3; --paper:#FBF7F0; --ink:#1C1712; --muted:#6B6054; --line:#DDD2C0; --rule:#1C1712;
  --accent:#E8620C; --accent-ink:#B04A07; --accent-soft:#F6D3B5;
  --display:"Bricolage Grotesque",system-ui,-apple-system,"Segoe UI",sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,"SF Mono",Menlo,monospace;
  color-scheme:light;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#15110D; --paper:#1D1813; --ink:#F1E9DC; --muted:#B3A795; --line:#342A20; --rule:#F1E9DC;
  --accent:#FF8A3D; --accent-ink:#FFA066; --accent-soft:#5A3218; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#15110D; --paper:#1D1813; --ink:#F1E9DC; --muted:#B3A795; --line:#342A20; --rule:#F1E9DC;
  --accent:#FF8A3D; --accent-ink:#FFA066; --accent-soft:#5A3218; color-scheme:dark}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:64px}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.6 var(--display);font-optical-sizing:auto;-webkit-font-smoothing:antialiased}
a{color:inherit}
h1,h2,h3{text-wrap:balance}
p{text-wrap:pretty}
.mono{font:500 .74rem/1.4 var(--mono);text-transform:uppercase;letter-spacing:.07em;color:var(--muted)}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.skip{position:absolute;left:-999px;top:8px;background:var(--ink);color:var(--bg);padding:8px 12px;z-index:30}
.skip:focus{left:8px}
.wrap{max-width:1120px;margin:0 auto;padding:0 max(20px,env(safe-area-inset-left,0px))}

/* the one bar */
.bar{position:sticky;top:0;z-index:20;background:var(--bg);border-bottom:1.5px solid var(--rule)}
.bar .wrap{display:flex;align-items:center;gap:28px;height:58px}
.brand{font:800 1.05rem/1 var(--display);letter-spacing:-.02em;text-decoration:none;white-space:nowrap}
.nav{display:flex;gap:22px;margin-left:auto}
.nav a{position:relative;text-decoration:none;font-weight:600;font-size:.95rem;color:var(--muted);white-space:nowrap;padding:4px 0;transition:color .15s}
.nav a .n{font:500 .68rem var(--mono);margin-left:4px;vertical-align:.12em}
.nav a::after{content:"";position:absolute;left:0;right:0;bottom:-2px;height:2px;background:var(--accent);transform:scaleX(0);transform-origin:left;transition:transform .2s}
.nav a:hover,.nav a[aria-current=true]{color:var(--ink)}
.nav a[aria-current=true]::after{transform:scaleX(1)}
.bar-acts{display:flex;gap:8px}
.btn{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border:1.5px solid var(--ink);border-radius:3px;background:none;color:var(--ink);font:600 .9rem/1.2 var(--display);text-decoration:none;cursor:pointer;transition:background .15s,color .15s;white-space:nowrap}
.btn:hover{background:var(--ink);color:var(--bg)}
.btn.solid{background:var(--accent);border-color:var(--accent);color:#1C1712}
.btn.solid:hover{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.bar .btn{padding:6px 12px;font-size:.85rem}

/* opening: a short About */
.hero{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:64px;align-items:center;padding:56px 0 60px;border-bottom:1.5px solid var(--rule)}
.hero h1{font:800 clamp(2.5rem,5.2vw,4.1rem)/1 var(--display);letter-spacing:-.04em;margin:0 0 22px}
.hero h1 .nick{color:var(--accent-ink)}
.hero .intro{font-size:1.16rem;line-height:1.55;max-width:54ch;margin:0 0 26px}
.facts{display:flex;flex-wrap:wrap;gap:14px 30px;margin:0 0 24px;padding:16px 0 0;border-top:1px solid var(--line)}
.facts dt{margin:0}
.facts dd{margin:2px 0 0;font-weight:700}
.avail{margin:0 0 24px;font-size:.98rem;color:var(--muted);border-left:2px solid var(--accent);padding-left:12px;max-width:54ch}
.acts{display:flex;flex-wrap:wrap;gap:10px}
.photo{margin:0}
.photo img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;object-position:var(--focus,50% 30%);border-radius:3px;background:var(--line)}

/* sections */
.sec{padding:52px 0 60px;border-bottom:1px solid var(--line)}
.sec-h{display:grid;grid-template-columns:52px minmax(0,1fr);gap:0 20px;align-items:baseline;margin-bottom:26px}
.sec-h .mono{color:var(--accent-ink)}
.sec-h h2{font:800 clamp(1.8rem,3vw,2.35rem)/1 var(--display);letter-spacing:-.035em;margin:0}
.sec-h p{grid-column:2;margin:10px 0 0;color:var(--muted);max-width:58ch}

/* lead (featured) entry */
.lead{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:30px;align-items:center;width:100%;padding:0 0 30px;margin:0;border:0;border-bottom:1.5px solid var(--rule);background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}
.lead img,.lead svg{display:block;width:100%;aspect-ratio:2/1;object-fit:cover;border-radius:3px}
.pv svg,dialog svg{display:block;width:100%;height:auto;aspect-ratio:2/1;border-radius:3px}
.lead .t{display:block;font:700 clamp(1.45rem,2.3vw,1.9rem)/1.12 var(--display);letter-spacing:-.025em;margin:10px 0 10px}
.lead .s{display:block;color:var(--muted)}
.go{display:inline-block;margin-top:14px;font-weight:700;color:var(--accent-ink)}
.lead:hover .t,.entry:hover .t{text-decoration:underline;text-decoration-color:var(--accent);text-decoration-thickness:3px;text-underline-offset:5px}

/* numbered index */
.index{list-style:none;margin:0;padding:0}
.entry{display:grid;grid-template-columns:52px minmax(0,1fr) 168px;gap:20px;align-items:start;width:100%;padding:22px 0;border:0;border-bottom:1px solid var(--line);background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}
.entry .num{font:500 .82rem var(--mono);color:var(--muted);padding-top:.4em;transition:color .15s}
.entry:hover .num{color:var(--accent-ink)}
.entry .t{display:block;font:700 1.28rem/1.22 var(--display);letter-spacing:-.018em}
.entry .s{display:block;margin-top:4px;color:var(--muted)}
.tags{display:block;margin-top:10px}
.pv{display:block;opacity:0;transform:translateY(6px);transition:opacity .2s,transform .2s}
.pv img{display:block;width:100%;aspect-ratio:2/1;object-fit:cover;border-radius:3px}
.entry:hover .pv,.entry:focus-visible .pv{opacity:1;transform:none}

/* experience */
.xp{list-style:none;margin:0;padding:0;border-top:1.5px solid var(--rule)}
.xp li{border-bottom:1px solid var(--line)}
.xp summary{display:grid;grid-template-columns:170px minmax(0,1fr) 24px;gap:20px;align-items:baseline;padding:16px 0;cursor:pointer;list-style:none}
.xp summary::-webkit-details-marker{display:none}
.xp .what strong{font-weight:700}
.xp .what span{color:var(--muted)}
.plus{font:500 1.2rem/1 var(--mono);color:var(--accent-ink);transition:transform .2s;justify-self:end}
.xp details[open] .plus{transform:rotate(45deg)}
.xp .body{padding:0 0 20px 190px;max-width:calc(190px + 62ch)}
.xp .body p{margin:0 0 .6em}
.xp .body ul{margin:0;padding-left:18px}
.xp .body li{border:0;margin:4px 0}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin-top:16px;max-width:62ch}
.gal img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 25%;border-radius:3px}
.gal.one{grid-template-columns:1fr}.gal.one img{aspect-ratio:auto}
.pics{margin-left:10px;color:var(--accent-ink)}
.note{margin:18px 0 0;color:var(--muted)}

/* more about me */
.about{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:44px}
.about p{margin:0 0 1em;max-width:60ch}
.route{list-style:none;margin:6px 0 26px;padding:0;display:flex;flex-wrap:wrap;gap:4px 0;font-weight:600}
.route li{white-space:nowrap}
.route li:not(:last-child)::after{content:"→";color:var(--accent-ink);padding:0 .45em}
.skills{margin:0}
.skills div{padding:10px 0;border-top:1px solid var(--line)}
.skills dt{margin:0 0 2px}
.skills dd{margin:0;font-size:.95rem}

/* contact */
.mail{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px 18px;align-items:center;padding:20px 0;border-top:1px solid var(--line)}
.mail:first-of-type{border-top:1.5px solid var(--rule)}
.addr{display:block;font:800 clamp(1.2rem,3vw,1.85rem)/1.15 var(--display);letter-spacing:-.025em;word-break:break-all;user-select:all}
.mail .acts{gap:8px}
.copied{font:500 .74rem var(--mono);color:var(--accent-ink);text-transform:uppercase;letter-spacing:.07em;align-self:center}
.elsewhere{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px;padding-top:22px;border-top:1px solid var(--line)}
.quiet{margin-left:8px;color:var(--muted);font-size:.92rem}
footer{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;padding:22px 0 48px}

/* detail panels */
dialog{border:0;padding:0;border-radius:4px;max-width:740px;width:calc(100% - 32px);max-height:calc(100% - 32px);background:var(--paper);color:var(--ink);box-shadow:0 30px 80px rgba(0,0,0,.4)}
dialog::backdrop{background:rgba(21,17,13,.66)}
dialog img{display:block;width:100%;aspect-ratio:2/1;object-fit:cover}
.dbody{padding:24px 28px 30px}
.dbody h3{font:800 1.6rem/1.12 var(--display);letter-spacing:-.03em;margin:8px 0 12px}
.dbody h4{margin:22px 0 6px}
.dbody ul{margin:0;padding-left:20px}
.dclose{position:absolute;top:12px;right:12px;width:40px;height:40px;border-radius:50%;border:0;background:var(--ink);color:var(--bg);font-size:1.3rem;line-height:1;cursor:pointer}
.dactions{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px}

@media (max-width:980px){
  .bar-acts{display:none}
  .hero{grid-template-columns:minmax(0,1fr) 280px;gap:40px}
}
/* phone: the bar is just the section links */
@media (max-width:720px){
  html{scroll-padding-top:52px}
  .bar .wrap{height:50px;padding:0}
  .brand{display:none}
  .nav{margin:0;width:100%;overflow-x:auto;scrollbar-width:none;padding:0 20px;gap:20px;-webkit-mask-image:linear-gradient(90deg,#000 86%,transparent);mask-image:linear-gradient(90deg,#000 86%,transparent)}
  .nav::-webkit-scrollbar{display:none}
  .nav a:last-child{padding-right:28px}
  .nav a .n{display:none}
  .hero{grid-template-columns:1fr;gap:24px;padding:24px 0 44px}
  .photo{order:-1}
  .photo img{aspect-ratio:4/3;object-position:var(--focus-phone,var(--focus,50% 30%))}
  .hero h1{margin-bottom:16px}
  .facts{gap:12px 24px}
  .sec{padding:44px 0 48px}
  .sec-h{grid-template-columns:1fr}
  .sec-h p{grid-column:1}
  .lead{grid-template-columns:1fr;gap:16px}
  .lead .s{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
  .entry{grid-template-columns:34px minmax(0,1fr);gap:12px}
  .pv{display:none}
  .about{grid-template-columns:1fr;gap:8px}
  .xp summary{grid-template-columns:minmax(0,1fr) 24px;gap:4px 12px}
  .xp .when{grid-column:1/-1}
  .xp .body{padding-left:0}
  .mail{grid-template-columns:1fr}
  .quiet{margin-left:0;width:100%}
}
"""

JS = """
(function(){
  var links=[].slice.call(document.querySelectorAll('.nav a'));
  var map={};links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a;});
  function mark(id){links.forEach(function(a){a.setAttribute('aria-current',map[id]===a?'true':'false');});
    var a=map[id],bar=a&&a.parentNode;if(bar&&bar.scrollWidth>bar.clientWidth)bar.scrollTo({left:a.offsetLeft-20,behavior:'smooth'});}
  if('IntersectionObserver' in window){
    var opts={rootMargin:'-35% 0px -60% 0px'};
    var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting)mark(en.target.id);});},opts);
    Object.keys(map).forEach(function(id){var s=document.getElementById(id);if(s)io.observe(s);});
    var hero=document.querySelector('.hero');
    if(hero)new IntersectionObserver(function(es){if(es[0].isIntersecting)mark('');},opts).observe(hero);
  }
  window.addEventListener('scroll',function(){if(window.innerHeight+window.scrollY>=document.body.scrollHeight-4)mark(links[links.length-1].getAttribute('href').slice(1));},{passive:true});
  document.querySelectorAll('[data-open]').forEach(function(b){b.addEventListener('click',function(){var d=document.getElementById(b.dataset.open);if(d&&d.showModal)d.showModal();});});
  document.querySelectorAll('dialog').forEach(function(d){
    d.addEventListener('click',function(e){if(e.target===d)d.close();});
    d.querySelector('.dclose').addEventListener('click',function(){d.close();});
  });
  document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
    var t=b.dataset.copy,note=document.getElementById(b.dataset.note);
    function done(msg){if(note)note.textContent=msg;}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(function(){done('Copied');},function(){done('Select the address to copy it');});}
    else done('Select the address to copy it');
  });});
})();
"""


def e(s):
    return html.escape(s, quote=True)


def cover(p):
    """The picture for a project: its own photo ("image"), else a site-drawn cover in covers/site/
    (inlined so it follows light and dark mode), else the repo's cover.svg. Returns HTML or ""."""
    if p.get("image"):
        return f'<img src="{e(p["image"])}" alt="{e(p.get("image_alt", ""))}" loading="lazy">'
    if p.get("repo"):
        site = os.path.join(HERE, "covers", "site", p["repo"] + ".svg")
        if os.path.exists(site):
            return open(site, encoding="utf-8").read()
        if os.path.exists(os.path.join(HERE, "covers", p["repo"] + ".svg")):
            return f'<img src="covers/{e(p["repo"])}.svg" alt="" loading="lazy">'
    return ""


def tagline(ts):
    return f'<span class="tags mono">{" · ".join(e(t) for t in ts)}</span>' if ts else ""


def slug(p):
    return "d-" + (p.get("repo") or re.sub(r"[^a-z0-9]+", "-", p["title"].lower()).strip("-"))


def dialog(p, label):
    did = slug(p)
    img = cover(p)
    built = "".join(f"<li>{e(b)}</li>" for b in p.get("built", []))
    acts = ""
    if p.get("repo"):
        acts += f'<a class="btn solid" href="{GH}{e(p["repo"])}">Read the full case study</a>'
    if p.get("full_image"):
        acts += f'<a class="btn{"" if acts else " solid"}" href="{e(p["full_image"])}" target="_blank" rel="noopener">See the full poster</a>'
    link = f'<div class="dactions">{acts}</div>' if acts else ""
    return (f'<dialog id="{did}" aria-labelledby="{did}-t"><button class="dclose" type="button" aria-label="Close">×</button>'
            f'{img}<div class="dbody"><span class="mono">{e(label)}</span><h3 id="{did}-t">{e(p["title"])}</h3>'
            f'<p>{e(p["detail"])}</p>'
            + (f'<h4 class="mono">Using it in a business</h4>' + "".join(f"<p>{e(a)}</p>" for a in p["apply"])
               if p.get("apply") else "")
            + (f'<h4 class="mono">What I did</h4><ul>{built}</ul>' if built else "")
            + tagline(p.get("tags", [])) + link + "</div></dialog>")


def section(sid, n, title, intro, body):
    return (f'<section class="sec" id="{sid}" aria-labelledby="{sid}-h"><header class="sec-h">'
            f'<span class="mono">{n:02d}</span><h2 id="{sid}-h">{e(title)}</h2>'
            + (f"<p>{e(intro)}</p>" if intro else "") + f"</header>{body}</section>")


def work_section(n, s):
    """A numbered index; the featured project leads with its cover."""
    projects = sorted(s["projects"], key=lambda p: not p.get("featured"))
    body, dialogs, items = "", [], []
    for i, p in enumerate(projects, 1):
        num = f"{i:02d}"
        did = slug(p)
        dialogs.append(dialog(p, f'{s["title"]} · {num}'))
        if i == 1 and p.get("featured") and cover(p):
            body += (f'<button class="lead" type="button" data-open="{did}" aria-haspopup="dialog">'
                     f'<span class="art">{cover(p)}</span><span><span class="mono">{num} · Featured</span>'
                     f'<span class="t">{e(p["title"])}</span><span class="s">{e(p["detail"])}</span>'
                     f'{tagline(p.get("tags", []))}<span class="go">Read more →</span></span></button>')
            continue
        pv = f'<span class="pv" aria-hidden="true">{cover(p)}</span>' if cover(p) else ""
        items.append(f'<li><button class="entry" type="button" data-open="{did}" aria-haspopup="dialog">'
                     f'<span class="num">{num}</span><span><span class="t">{e(p["title"])}</span>'
                     f'<span class="s">{e(p["summary"])}</span>{tagline(p.get("tags", []))}</span>{pv}</button></li>')
    body += f'<ol class="index">{"".join(items)}</ol>'
    return section(s["tab"], n, s["title"], s.get("intro", ""), body), dialogs, len(projects)


def main():
    d = json.load(open(os.path.join(HERE, "projects.json"), encoding="utf-8"))
    sections, dialogs, nav = [], [], []

    # resumes keep fixed file names; ?v= changes with the contents so nobody gets a stale copy
    resumes = []
    for r in d.get("resumes", []):
        with open(os.path.join(HERE, r["file"]), "rb") as f:
            v = hashlib.sha1(f.read()).hexdigest()[:8]
        resumes.append({**r, "href": f'{r["file"]}?v={v}'})
    cv = resumes[0]["href"] if resumes else ""
    user, domain = d["emails"][0]["address"].split("@")
    mailto = f"mailto:{e(user)}&#64;{e(domain)}"
    resume_btn = f'<a class="btn" href="{e(cv)}" target="_blank" rel="noopener">Resume</a>' if cv else ""

    # 1-2: the work
    n = 0
    for s in d["sections"]:
        n += 1
        html_, dls, count = work_section(n, s)
        sections.append(html_)
        dialogs += dls
        nav.append((s["tab"], s["title"], f"{count:02d}"))

    # 3: experience, short; the resume has the full story
    n += 1
    rows = ""
    for x in d["experience"]:
        paras = "".join(f"<p>{e(p)}</p>" for p in x.get("detail", []))
        bl = "".join(f"<li>{e(b)}</li>" for b in x.get("bullets", []))
        g = x.get("gallery", [])
        gal = (f'<div class="gal{" one" if len(g) == 1 else ""}">'
               + "".join(f'<img src="{e(p)}" alt="{e(x["role"])}, {e(x["org"])}" loading="lazy">' for p in g) + "</div>") if g else ""
        pics = f'<span class="pics mono">{len(g)} photo{"s" if len(g) > 1 else ""}</span>' if g else ""
        rows += (f'<li><details><summary><span class="when mono">{e(x.get("when", ""))}</span>'
                 f'<span class="what"><strong>{e(x["role"])}</strong> <span>· {e(x["org"])}</span>{pics}</span>'
                 f'<span class="plus" aria-hidden="true">+</span></summary>'
                 f'<div class="body">{paras}' + (f"<ul>{bl}</ul>" if bl else "") + gal + "</div></details></li>")
    cv_note = (f'<p class="note">The short version. The full story is in my '
               f'<a href="{e(cv)}" target="_blank" rel="noopener">resume</a>.</p>') if cv else ""
    sections.append(section("experience", n, "Experience", "", f'<ol class="xp">{rows}</ol>{cv_note}'))
    nav.append(("experience", "Experience", ""))

    # 4: more about me (the short version opens the page, so skip the research paragraph here)
    n += 1
    paras = "".join(f"<p>{e(p)}</p>" for p in d["about"] if not p.startswith("My research"))
    route = '<ol class="route">' + "".join(f"<li>{e(p)}</li>" for p in d["places"]) + "</ol>"
    skills = '<dl class="skills">' + "".join(
        f'<div><dt class="mono">{e(s["name"])}</dt><dd>{e(s["detail"])}</dd></div>' for s in d["skills"]) + "</dl>"
    about = (f'<div class="about"><div>{paras}</div><div><p class="mono">Where I\'ve lived and worked</p>{route}'
             f'<p class="mono">Skills</p>{skills}</div></div>')
    sections.append(section("about", n, "More about me", "", about))
    nav.append(("about", "About", ""))

    # 5: contact; LinkedIn stays here, quietly
    n += 1
    mails = ""
    for i, m in enumerate(d["emails"]):
        u, dom = m["address"].split("@")
        mails += (f'<div class="mail"><div><span class="mono">{e(m["label"])}</span>'
                  f'<span class="addr">{e(u)}&#64;{e(dom)}</span></div>'
                  f'<div class="acts"><a class="btn solid" href="mailto:{e(u)}&#64;{e(dom)}">Email me</a>'
                  f'<button class="btn" type="button" data-copy="{e(m["address"])}" data-note="copy-note-{i}">Copy</button>'
                  f'<span class="copied" id="copy-note-{i}" aria-live="polite"></span></div></div>')
    elsewhere = ('<div class="elsewhere">'
                 + "".join(f'<a class="btn" href="{e(r["href"])}" target="_blank" rel="noopener">{e(r["label"])}</a>' for r in resumes)
                 + "".join(f'<a class="quiet" href="{e(l["url"])}">Also on {e(l["label"])}</a>' for l in d["links"])
                 + "</div>")
    sections.append(section("contact", n, "Contact", "Email is the best way to reach me. Either address works.", mails + elsewhere))
    nav.append(("contact", "Contact", ""))

    navhtml = "".join(f'<a href="#{t}">{e(l)}' + (f'<span class="n">{c}</span>' if c else "") + "</a>" for t, l, c in nav)
    m = re.match(r"(.*?)\s*(\([^)]*\))\s*(.*)", d["name"])
    name_html = (f'{e(m.group(1))} <span class="nick">{e(m.group(2))}</span> {e(m.group(3))}' if m else e(d["name"]))
    focus = d.get("photo_focus", "")
    fphone = d.get("photo_focus_phone", "")
    style = "".join(f"{k}:{e(v)};" for k, v in (("--focus", focus), ("--focus-phone", fphone)) if v)
    style = f' style="{style}"' if style else ""
    # a tall crop for desktop; phones show the wider shot (photo_wide) if there is one
    wide = (f'<source media="(max-width:720px)" srcset="{e(d["photo_wide"])}">' if d.get("photo_wide") else "")
    photo = (f'<figure class="photo"{style}><picture>{wide}<img src="{e(d["photo"])}" alt="{e(d["short_name"])}"></picture></figure>'
             if d.get("photo") else "")
    facts = '<dl class="facts">' + "".join(
        f'<div><dt class="mono">{e(f["label"])}</dt><dd>{e(f["value"])}</dd></div>' for f in d["facts"]) + "</dl>"
    grad = next((f["value"] for f in d["facts"] if f["label"] == "Graduation"), "")

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(d["short_name"])}</title>
<meta name="description" content="{e(d["headline"])}. {e(d["pitch"])}">
<meta property="og:title" content="{e(d["short_name"])} · {e(d["headline"])}">
<meta property="og:description" content="{e(d["pitch"])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=IBM+Plex+Mono:wght@500&display=swap">
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#{nav[0][0]}">Skip to the work</a>
<header class="bar"><div class="wrap">
<a class="brand" href="#top">{e(d["short_name"])}</a>
<nav class="nav" aria-label="Sections">{navhtml}</nav>
<div class="bar-acts">{resume_btn}<a class="btn solid" href="{mailto}">Email</a></div>
</div></header>
<main class="wrap" id="top">
<div class="hero">
<div>
<h1>{name_html}</h1>
<p class="intro">{e(d.get("intro") or d["pitch"])}</p>
{facts}
<p class="avail">{e(d["open_to"])}</p>
<div class="acts"><a class="btn solid" href="#{nav[0][0]}">See my research ↓</a>{resume_btn}<a class="btn" href="{mailto}">Email me</a></div>
</div>
{photo}
</div>
{"".join(sections)}
<footer class="mono"><span>© 2026 {e(d["short_name"])}</span><span>Florida State University · Class of {e(grad.split()[-1] if grad else "")}</span></footer>
</main>
{"".join(dialogs)}
<script>{JS}</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
    print(f"wrote index.html ({len(sections)} sections, {len(dialogs)} detail panels)")


if __name__ == "__main__":
    main()
