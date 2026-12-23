"""TruNrth v2 — static site generator.
Builds every page from content.py + shared partials, in two flavours:
  site/  — deploy build: clean URLs (/systems/rasie), canonical, schema, sitemap
  demo/  — review build: same pages with relative .html links, opens from disk by double-click
Usage: python3 _tools/gen.py <src_dir> <out_dir>
  src_dir holds index.html (home template), assets/ ; out_dir gets site/ and demo/."""
import os, re, sys, json, html, shutil, datetime
sys.path.insert(0, os.path.dirname(__file__))
from content import SYSTEMS, INDUSTRIES, IND_ORDER, SYS_ORDER, SYS_SEO, IND_SEO, BLOG, RELATED, UPDATED, IND_SYS_H2

SRC, OUT = sys.argv[1], sys.argv[2]
SITE = "https://www.trunrth.co.za"
ORG, LB = SITE + "/#organization", SITE + "/#localbusiness"
TODAY = datetime.date.today().isoformat()
esc = html.escape

def text(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()

# ───────────────────────── partials ─────────────────────────
def head(title, desc, path, schema, geo=False, og_title=None):
    url = SITE + path
    g = ('<meta name="geo.region" content="ZA-MP">\n<meta name="geo.placename" content="Middelburg, Mpumalanga">\n'
         '<meta name="geo.position" content="-25.7751;29.4645">\n<meta name="ICBM" content="-25.7751, 29.4645">\n') if geo else ""
    return f'''<!DOCTYPE html>
<html lang="en-ZA">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.classList.add('js')</script>
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#17130F">
{g}<meta property="og:type" content="website">
<meta property="og:site_name" content="TruNrth Intelligence">
<meta property="og:locale" content="en_ZA">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(og_title or title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;1,300;1,400&family=Outfit:wght@300;400;500&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
<script type="application/ld+json">
{json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
'''

NAV_ITEMS = [("/", "Home", "home"), ("/systems/", "Systems", "systems"), ("/industries/", "Industries", "industries"),
             ("/how-it-works", "How it works", "how"), ("/about", "About", "about"), ("/blog/", "Insights", "blog")]

def nav(current, dark_start=True):
    cur_attr = ' aria-current="page"'
    li = "".join(f'<li><a href="{h}"{cur_attr if k == current else ""}>{t}</a></li>' for h, t, k in NAV_ITEMS)
    mi = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t, k in NAV_ITEMS)
    cta = "#form" if current == "contact" else "/contact"
    return f'''<header class="nav{" over-dark" if dark_start else ""}" id="top">
  <a class="logo" href="/" aria-label="TruNrth Intelligence — home">
    <img class="on-light" src="/assets/img/logo-dark.png" alt="TruNrth Intelligence" width="146" height="34">
    <img class="on-dark" src="/assets/img/logo-light.png" alt="" aria-hidden="true" width="146" height="34">
  </a>
  <nav aria-label="Main"><ul class="nav-links">{li}</ul></nav>
  <a class="btn btn-dark nav-cta" href="{cta}" data-open-modal>Let's Talk</a>
  <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><span></span><span></span></button>
</header>
<div class="menu" id="menu" aria-hidden="true">
  <ol>{mi}</ol>
  <div class="menu-foot">
    <a class="btn btn-dark" href="{cta}" data-open-modal>Let's Talk</a>
    <span>admin@trunrth.co.za · 082 303 0857<br>Middelburg, Mpumalanga</span>
  </div>
</div>
'''

def contact_band():
    return '''<section class="band" id="contact" aria-labelledby="contact-title">
  <div class="contact-inner">
    <div>
      <p class="eyebrow reveal">Find us</p>
      <h2 class="h2 reveal d1" id="contact-title">Contact us in Middelburg, <em>working nationwide</em></h2>
      <p class="lead reveal d2">We are based in Middelburg, Mpumalanga, and build for businesses across South Africa — on site where it matters, remote where it doesn't.</p>
      <a class="btn btn-dark reveal d2" href="/contact" data-open-modal>Let's Talk</a>
    </div>
    <div class="reveal d2">
      <p class="contact-h">Location</p>
      <p class="contact-l">Middelburg<br>Mpumalanga<br>South Africa</p>
      <p class="contact-note">Serving clients throughout South Africa.</p>
    </div>
    <div class="reveal d3">
      <p class="contact-h">Get in touch</p>
      <p class="contact-l"><a href="mailto:admin@trunrth.co.za">admin@trunrth.co.za</a><br><a href="tel:+27823030857">082 303 0857</a></p>
      <p class="contact-note">Mon–Fri, 09:00–17:00<br>We reply within 24 hours.</p>
    </div>
  </div>
</section>
'''

FOOT = '''<footer class="footer" data-nav="dark">
  <div class="footer-top">
    <div class="footer-brand">
      <img src="/assets/img/logo-light.png" alt="TruNrth Intelligence" width="146" height="34" loading="lazy">
      <p>Intelligence for the Visionary</p>
    </div>
    <ul class="footer-nav" aria-label="Footer">
      <li><a href="/">Home</a></li>
      <li><a href="/systems/">Systems</a></li>
      <li><a href="/industries/">Industries</a></li>
      <li><a href="/how-it-works">How it works</a></li>
      <li><a href="/about">About</a></li>
      <li><a href="/blog/">Insights</a></li>
      <li><a href="/contact">Contact</a></li>
      <li><a href="/#faq">FAQ</a></li>
      <li class="break" aria-hidden="true"></li>
      <li><a href="/custom-software-development-south-africa">Custom software development</a></li>
      <li><a href="/business-systems-south-africa">Business management systems</a></li>
      <li><a href="/business-automation-mpumalanga">Business automation</a></li>
      <li><a href="/ai-automation-middelburg">AI automation</a></li>
      <li class="break" aria-hidden="true"></li>
      <li><a href="/software-development-middelburg">Middelburg</a></li>
      <li><a href="/software-company-witbank-emalahleni">Witbank / eMalahleni</a></li>
      <li><a href="/software-company-secunda">Secunda</a></li>
      <li><a href="/software-company-nelspruit-mbombela">Nelspruit / Mbombela</a></li>
      <li class="break" aria-hidden="true"></li>
      <li class="dim"><a href="/privacy">Privacy Policy</a></li>
      <li class="dim"><a href="/paia">PAIA Manual</a></li>
      <li class="dim"><a href="/legal">Legal &amp; Terms</a></li>
    </ul>
    <a class="btn btn-line" href="/contact" data-open-modal>Let's Talk</a>
  </div>
  <div class="footer-bottom">
    <span>© 2026 TruNrth Intelligence. All rights reserved.</span>
    <span class="facts"><span>Middelburg, Mpumalanga, South Africa</span><a href="mailto:admin@trunrth.co.za">admin@trunrth.co.za</a><a href="tel:+27823030857">082 303 0857</a></span>
  </div>
</footer>
'''

def form_html(focus=""):
    opts = ["Agriculture", "Logistics &amp; distribution", "Mining &amp; construction", "Accounting practice", "Medical practice",
            "Manufacturing", "Retail &amp; wholesale", "Hospitality", "Something else"]
    o = "".join(f'<option>{x}</option>' for x in opts)
    return f'''<form name="contact" method="POST" action="/" data-netlify="true" netlify-honeypot="bot-field">
      <input type="hidden" name="form-name" value="contact">
      <p hidden><label>Leave this empty <input name="bot-field"></label></p>
      <div class="fg"><label for="f-name">Your name</label><input id="f-name" type="text" name="name" autocomplete="name" placeholder="How should we address you?" required></div>
      <div class="fg"><label for="f-email">Business email</label><input id="f-email" type="email" name="email" autocomplete="email" placeholder="you@yourcompany.co.za" required></div>
      <div class="fg"><label for="f-company">Company</label><input id="f-company" type="text" name="company" autocomplete="organization" placeholder="Your company name"></div>
      <div class="fg"><label for="f-focus">Your industry</label>
        <select id="f-focus" name="focus"><option value="" selected>Select one</option>{o}</select>
      </div>
      <div class="fg"><label for="f-challenge">Where does the admin pile up? (optional)</label><textarea id="f-challenge" name="challenge" rows="3" placeholder="e.g. orders come in on WhatsApp and someone retypes every one"></textarea></div>
      <button type="submit" class="btn btn-dark form-submit">Send →</button>
    </form>'''

def modal(focus=""):
    return f'''<div class="modal-overlay" id="modal" aria-hidden="true">
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
    <button class="modal-close" type="button" aria-label="Close" data-close-modal>×</button>
    <h2 id="modal-title">Let's Talk</h2>
    <p class="modal-sub">No pitch, no pressure. Tell us what you're working on and we'll be in touch within 24 hours.</p>
    {form_html()}
  </div>
</div>
'''

def tail(home=False, with_modal=True):
    s = FOOT + (modal() if with_modal else "") + '<script src="/assets/js/site.js" defer></script>\n'
    return s + "</body>\n</html>\n"

def faq_block(items, title='Questions about <em>{}</em>', subject="", extra=""):
    rows = "".join(f'''
      <details class="faq-item"{" open" if i == 0 else ""}>
        <summary>{esc(q)}</summary>
        <div class="faq-a"><p>{esc(a)}</p></div>
      </details>''' for i, (q, a) in enumerate(items))
    return f'''<section class="band alt" id="faq" aria-labelledby="faq-title">
  <div class="faq-wrap">
    <div class="band-side">
      <p class="eyebrow reveal">Common questions</p>
      <h2 class="h2 reveal d1" id="faq-title">{title.format(esc(subject))}</h2>
    </div>
    <div class="faq-list reveal d1">{rows}
    </div>
  </div>
  {extra}
</section>
'''

def faq_schema(items, path):
    return {"@type": "FAQPage", "@id": SITE + path + "#faq",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def crumbs_schema(path, trail):
    return {"@type": "BreadcrumbList", "@id": SITE + path + "#breadcrumb",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]}

def crumbs_html(trail):
    parts = []
    for i, (n, u) in enumerate(trail):
        parts.append(f'<li><a href="{u}">{esc(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{esc(n)}</li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(parts) + "</ol></nav>"

ORG_NODE = {"@type": "Organization", "@id": ORG, "name": "TruNrth Intelligence", "url": SITE + "/",
            "email": "admin@trunrth.co.za", "telephone": "+27823030857",
            "address": {"@type": "PostalAddress", "addressLocality": "Middelburg", "addressRegion": "Mpumalanga", "addressCountry": "ZA"},
            "sameAs": ["https://www.linkedin.com/company/trunrth-intelligence", "https://github.com/TruNrth-Intelligence"],
            "logo": {"@type": "ImageObject", "url": SITE + "/logo.png"}, "image": SITE + "/og-image.png",
            "slogan": "Intelligence for the Visionary", "foundingLocation": {"@type": "Place", "name": "Middelburg, Mpumalanga, South Africa"},
            "contactPoint": [{"@type": "ContactPoint", "telephone": "+27823030857", "email": "admin@trunrth.co.za", "contactType": "sales",
                              "areaServed": "ZA", "availableLanguage": ["en", "af"]}],
            "areaServed": [{"@type": "State", "name": "Mpumalanga"}, {"@type": "State", "name": "Gauteng"}, {"@type": "Country", "name": "South Africa"}],
            "knowsAbout": ["Custom software development", "Business process automation", "AI automation", "Business management systems",
                           "WhatsApp order automation", "Document data extraction", "Farm management software", "Depot and distribution software",
                           "Practice management software", "Workshop tool-store control"],
            "knowsLanguage": ["en", "af"]}

def sys_card(k, delay="", lazy=True):
    s = SYSTEMS[k]
    lis = "".join(f"<li>{esc(b)}</li>" for b in s["card_bullets"])
    return f'''    <a class="sys-card reveal{delay}" href="/systems/{k}" style="--acc:{s["acc"]}">
      <div class="sys-shot"><img src="/assets/img/systems/{k}-960.webp" width="960" height="541"{' loading="lazy"' if lazy else ''} decoding="async" alt="{esc(s["card_alt"])}"></div>
      <div class="sys-body">
        <h3 class="sys-name"><span class="sys-code">{s["code"]}</span><span class="sys-title">{esc(s["name"])}</span></h3>
        <p class="sys-tag">{esc(s["industry"])}</p>
        <p class="sys-desc">{esc(s["card_sentence"])}</p>
        <ul class="sys-list">{lis}</ul>
        <span class="link-arrow">See the system</span>
      </div>
    </a>
'''

def ind_card(k, i, delay=""):
    d = INDUSTRIES[k]
    sysline = " · ".join(SYSTEMS[s]["code"].title() if s == "signet" else SYSTEMS[s]["code"] for s in d["systems"]) or "Built to order"
    return f'''    <a class="ind-card reveal{delay}{" first" if i == 1 else ""}" href="/industries/{k}">
      <span class="ind-num">{i:02d}</span>
      <h3>{esc(d["name"])}</h3>
      <p>{esc(d["card"])}</p>
      <span class="ind-sys">{sysline}</span>
      <span class="link-arrow">Systems for this</span>
    </a>
'''

DELAYS = ["", " d1", " d2"]

def related(key):
    slugs = RELATED.get(key, [])
    if not slugs: return ""
    li = "".join(f'<li><a href="/blog/{sl}"><span>{esc(BLOG[sl])}</span><span class="link-arrow">Read</span></a></li>' for sl in slugs)
    return f'''<aside class="band related" aria-labelledby="rel-title">
  <p class="eyebrow reveal">Related reading</p>
  <h2 class="h3-ish reveal d1" id="rel-title">Guides on this topic</h2>
  <ul class="rel-list reveal d2">{li}</ul>
</aside>
'''

def updated_line():
    # Not shown on the page; the date lives in the schema (dateModified) for search engines.
    return ""

# ───────────────────────── system page ─────────────────────────
def system_page(k):
    s = SYSTEMS[k]; path = f"/systems/{k}"
    trail = [("Home", "/"), ("Systems", "/systems/"), (s["code"].title() if k == "signet" else s["code"], path)]
    steps = ""
    nsteps = len(s["steps"])
    for i, (label, cap, expl) in enumerate(s["steps"], 1):
        w, h = (1280, 800) if k == "rasie" else (1280, 721)
        steps += f'''
    <li class="step{" flip" if i % 2 == 0 else ""}">
      <div class="step-text reveal">
        <p class="step-num"><span>{i:02d}</span>{esc(label)}</p>
        <h3 class="step-cap">{esc(cap)}</h3>
        <p>{esc(expl)}</p>
      </div>
      <figure class="step-fig reveal d1">
        <div class="frame zoomable" role="button" tabindex="0" aria-label="Open screenshot full size"><img src="/assets/img/steps/{k}-{i}.webp" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{esc(s['code'])} step {i} of {nsteps}, {esc(label.lower())}: {esc(cap)}"></div>
        <figcaption>{i:02d} · {esc(label)} — {esc(cap)}</figcaption>
      </figure>
    </li>'''
    res = "".join(f'<li class="reveal{DELAYS[i]}"><span class="res-big">{esc(a)}</span><span class="res-sub">{esc(b)}</span></li>' for i, (a, b) in enumerate(s["result"]))
    built = "".join(f'<li><a href="/industries/{i}"><span>{esc(INDUSTRIES[i]["name"])}</span><span class="link-arrow">Systems for this</span></a></li>' for i in s["industries"])
    others = [o for o in SYS_ORDER if o != k][:3]
    schema = [ORG_NODE,
              {"@type": "SoftwareApplication", "@id": SITE + path + "#software", "name": f'{s["code"].title() if k=="signet" else s["code"]} — {s["name"]}',
               "alternateName": SYS_SEO[k]["h1"], "applicationCategory": "BusinessApplication", "operatingSystem": "Web browser", "description": SYS_SEO[k]["answer"],
               "image": f'{SITE}/assets/img/systems/{k}-1600.webp', "url": SITE + path, "provider": {"@id": ORG}, "creator": {"@id": ORG}},
              {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": SYS_SEO[k]["title"], "isPartOf": {"@id": SITE + "/#website"},
               "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "inLanguage": "en-ZA", "dateModified": UPDATED[0]},
              crumbs_schema(path, trail), faq_schema(s["faq"], path)]
    dn = s["code"].title() if k == "signet" else s["code"]
    body = f'''{nav("systems")}
<main id="main">
<section class="sys-front" data-nav="dark" style="--acc:{s["acc"]}">
  <div class="sys-front-top">
    {crumbs_html(trail)}
    <p class="sys-front-code">{"&nbsp;".join(esc(s["code"]))}</p>
    <p class="sys-front-name">{esc(s["name"])}</p>
    <p class="sys-front-tag">{esc(s["tagline"])}</p>
    <h1 class="h1 sys-front-h1">{esc(SYS_SEO[k]["h1"])}</h1>
    <p class="sys-front-lead answer">{esc(SYS_SEO[k]["answer"])}</p>
    <div class="hero-actions"><a class="btn btn-light" href="#how">See how it works</a><a class="text-link" href="/contact" data-open-modal>Start a conversation →</a></div>
  </div>
  <figure class="sys-front-shot"><div class="frame zoomable" role="button" tabindex="0" aria-label="Open screenshot full size"><img src="/assets/img/systems/{k}-1600.webp" srcset="/assets/img/systems/{k}-960.webp 960w, /assets/img/systems/{k}-1600.webp 1600w" sizes="(max-width: 980px) 94vw, 1240px" width="1600" height="902" decoding="async" fetchpriority="high" alt="{esc(s["card_alt"])}"></div></figure>
  <ul class="sys-front-facts">{"".join(f'<li><span class="sf-big">{esc(a)}</span><span class="sf-small">{esc(b)}</span></li>' for a, b in s["result"])}</ul>
</section>

<section class="band" id="how-intro" aria-labelledby="problem-title">
  <div class="split">
    <div><p class="eyebrow reveal">The problem</p><h2 class="h2 reveal d1" id="problem-title">What {dn} <em>replaces</em></h2></div>
    <div class="prose reveal d2">{"".join(f"<p>{esc(p)}</p>" for p in s["problem"])}</div>
  </div>
</section>

<section class="band alt" aria-labelledby="steps-title">
  <p class="eyebrow reveal">How it works</p>
  <h2 class="h2 reveal d1 steps-title" id="steps-title">How {dn} works, <em>step by step</em></h2>
  <ol class="steps">{steps}
  </ol>
  <p class="demo-note">Screens show {dn} with illustrative demo data — never live client data.</p>
</section>

<section class="band dark" data-nav="dark" aria-labelledby="result-title">
  <p class="eyebrow reveal">The result</p>
  <h2 class="h2 reveal d1 results-title" id="result-title">What changes <em>with {dn}</em></h2>
  <ul class="results">{res}</ul>
</section>

<section class="band alt" aria-labelledby="hood-title">
  <div class="split">
    <div><p class="eyebrow reveal">Under the hood</p><h2 class="h2 reveal d1" id="hood-title">What {dn} is <em>built on</em></h2></div>
    <dl class="hood reveal d2">
      <div><dt>Built with</dt><dd>{esc(s["built_with"])}</dd></div>
      {(f'<div><dt>AI is used for</dt><dd>{esc(s["ai_for"])}</dd></div>' if s.get("ai_for") else f'<div><dt>What it automates</dt><dd>{esc(s["automates"])}</dd></div>')}
      <div class="trust"><dt>{"And never for" if s.get("ai_for") else "Always yours"}</dt><dd>{esc(s["ai_not_for"])}</dd></div>
    </dl>
  </div>
</section>

<section class="band" aria-labelledby="built-title">
  <p class="eyebrow reveal">Built for</p>
  <h2 class="h2 reveal d1" id="built-title">Who {dn} <em>is for</em></h2>
  <ul class="builtfor reveal d2">{built}</ul>
  <div class="more-sys">
    <p class="eyebrow reveal">Other systems</p>
    <div class="sys-grid">
{"".join(sys_card(o, DELAYS[i]) for i, o in enumerate(others))}    </div>
  </div>
</section>

{related(k)}
{faq_block(s["faq"], 'Questions about <em>{}</em>', dn, updated_line())}
{contact_band()}
</main>
'''
    return head(SYS_SEO[k]["title"], s["desc"], path, schema, og_title=SYS_SEO[k]["h1"] + " | TruNrth Intelligence") + body + tail()

# ───────────────────────── industry page ─────────────────────────
LOCAL_POINTS = [("On-site discovery", "We start where the work happens — the depot, the farm, the site, the reception desk."),
                ("Same time zone", "Support from Middelburg, in South African business hours, by people who know the system."),
                ("Afrikaans and English", "In the meetings, in the WhatsApp messages and in the system itself."),
                ("South African realities", "SARS and VAT, load shedding, and WhatsApp as the order book.")]

def industry_page(k):
    d = INDUSTRIES[k]; path = f"/industries/{k}"
    trail = [("Home", "/"), ("Industries", "/industries/"), (d["name"], path)]
    probs = "".join(f'<li class="reveal{DELAYS[i % 3]}"><span class="p-num">{i + 1:02d}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(d["problems"]))
    if d["systems"]:
        sysblock = '<div class="sys-grid">\n' + "".join(sys_card(s, DELAYS[i % 3]) for i, s in enumerate(d["systems"]))
        if len(d["systems"]) % 3 != 0:
            span = " span-2" if len(d["systems"]) % 3 == 1 else ""
            sysblock += f'''    <div class="sys-next reveal{span}" data-nav="dark">
      <div><p class="eyebrow">Next</p><h3>Your operation, <em>next.</em></h3></div>
      <p>Every system here began with one conversation about where the admin piles up. Tell us where yours does.</p>
      <a class="btn btn-light" href="/contact" data-open-modal>Start a conversation</a>
    </div>\n'''
        sysblock += "</div>"
        sys_lead = "Systems already running in South African businesses. Each one is adapted to how your operation works."
    else:
        carry = "".join(f'<li><a href="/systems/{c}"><span class="sys-code" style="--acc:{SYSTEMS[c]["acc"]}">{SYSTEMS[c]["code"]}</span><span>{esc(SYSTEMS[c]["name"])}</span><span class="link-arrow">See the system</span></a></li>' for c in d["carry"])
        sysblock = f'''<div class="bto reveal">
      <div class="bto-text"><p class="vs-h">Built to order</p><p>{esc(d["built_to_order"])}</p>
        <a class="btn btn-dark" href="/contact" data-open-modal>Start a conversation</a></div>
      <div><p class="eyebrow">Proven pieces that carry over</p><ul class="carry">{carry}</ul></div>
    </div>'''
        sys_lead = "No packaged system here yet — and we'd rather say so. This is what we would build from."
    lp = "".join(f'<li class="reveal{DELAYS[i % 3]}"><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(LOCAL_POINTS))
    schema = [ORG_NODE,
              {"@type": ["ProfessionalService", "LocalBusiness"], "@id": LB, "name": "TruNrth Intelligence", "url": SITE + "/",
               "telephone": "+27823030857", "email": "admin@trunrth.co.za",
               "address": ORG_NODE["address"], "geo": {"@type": "GeoCoordinates", "latitude": -25.7751, "longitude": 29.4645},
               "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "17:00"}],
               "parentOrganization": {"@id": ORG}},
              {"@type": "Service", "@id": SITE + path + "#service", "name": d["h1"], "serviceType": f'Business software and automation for {d["name"].lower()}',
               "description": IND_SEO[k]["answer"], "provider": {"@id": LB},
               "areaServed": [{"@type": "State", "name": "Mpumalanga"}, {"@type": "Country", "name": "South Africa"}], "url": SITE + path},
              {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": d["title"], "isPartOf": {"@id": SITE + "/#website"},
               "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "inLanguage": "en-ZA", "dateModified": UPDATED[0]},
              crumbs_schema(path, trail), faq_schema(d["faq"], path)]
    body = f'''{nav("industries")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">Industries · Mpumalanga &amp; South Africa</p>
    <h1 class="h1 sub-h1">{esc(d["h1"])}</h1>
    <p class="subhero-lead answer">{esc(IND_SEO[k]["answer"])}</p>
    <div class="hero-actions"><a class="btn btn-light" href="#systems">{"See the systems" if d["systems"] else "What we'd build"}</a><a class="text-link" href="/contact" data-open-modal>Start a conversation →</a></div>
  </div>
</section>

<section class="band" aria-labelledby="problems-title">
  <div class="band-head">
    <div><p class="eyebrow reveal">The problems we keep seeing</p>
    <h2 class="h2 reveal d1" id="problems-title">Common admin problems in <em>{esc(d["name"].lower())}</em></h2></div>
    <p class="lead reveal d2">{esc(IND_SEO[k]["context"])}</p>
  </div>
  <ol class="problems">{probs}</ol>
</section>

<section class="band alt" id="systems" aria-labelledby="systems-title">
  <div class="band-head">
    <div><p class="eyebrow reveal">Systems for this industry</p>
    <h2 class="h2 reveal d1" id="systems-title">{IND_SYS_H2[k]}</h2></div>
    <p class="lead reveal d2">{esc(sys_lead)}</p>
  </div>
  {sysblock}
</section>

<section class="band dark" data-nav="dark" aria-labelledby="local-title">
  <div class="split">
    <div><p class="eyebrow reveal">Why local matters</p><h2 class="h2 reveal d1" id="local-title">Why work with a <em>local software company</em></h2>
      <p class="lead reveal d2">{esc(d["local"])}</p></div>
    <ul class="local">{lp}</ul>
  </div>
</section>

{related(k)}
{faq_block(d["faq"], 'Questions about software for <em>{}</em>', d["name"].lower(), updated_line())}
{contact_band()}
</main>
'''
    return head(d["title"], d["desc"], path, schema, geo=True, og_title=d["h1"] + " | TruNrth Intelligence") + body + tail()

# ───────────────────────── home ─────────────────────────
def home_page():
    src = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()
    h = src[:src.index("<body>")]
    main = src[src.index('<main id="main">'):src.index("</main>") + 7]
    cards = "".join(sys_card(k, DELAYS[i % 3]) for i, k in enumerate(SYS_ORDER))
    main = re.sub(r'(<div class="sys-grid">\n)(.*?)(    <div class="sys-next)', lambda m: m.group(1) + cards + "\n" + m.group(3), main, count=1, flags=re.S)
    inds = "".join(ind_card(k, i + 1, [""," d1"," d2"," d3"][i % 4]) for i, k in enumerate(IND_ORDER))
    main, n = re.subn(r'(<div class="ind-grid">\n)(.*?)(  </div>\n  <p class="band-more)', lambda m: m.group(1) + inds + m.group(3), main, count=1, flags=re.S)
    assert n == 1, "industry grid not found in home template"
    if len(SYS_ORDER) % 3 != 1: main = main.replace('<div class="sys-next span-2 ', '<div class="sys-next ')
    main = main.replace('href="/#contact" data-open-modal', 'href="/contact" data-open-modal')
    main = main.replace('<a class="btn btn-light" href="#systems">See the systems</a>', '<a class="btn btn-light" href="/systems/">See the systems</a>')
    return h + '<body>\n<a class="skip-link" href="#main">Skip to content</a>\n' + \
        nav("home") + "\n" + main + "\n" + tail(home=True)

# ───────────────────────── section pages: /systems/, /industries/, /how-it-works ─────────────────────────
HOME_SRC = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()
def home_section(start_marker, end_marker):
    a = HOME_SRC.index(start_marker); b = HOME_SRC.index(end_marker, a); return HOME_SRC[a:b]

JOBS = [("Orders arrive on WhatsApp and someone retypes them", "rasie"), ("Stock across depots and agents never agrees", "rasie"),
        ("Nobody takes minutes, actions get lost", "matty"), ("SARS letters and deadlines in different inboxes", "aria"),
        ("Handwritten delivery notes typed up every week", "ora"), ("Transporters paid on loads minus diesel, by hand", "ora"),
        ("Supplier invoices matched to POs by hand", "cobi"), ("Project margins only known at month-end", "cobi"),
        ("Purchases approved on WhatsApp, POs typed afterwards", "signet"), ("Vendor contracts signed on paper and lost", "signet"),
        ("Registers and job cards added up before every pay run", "rick"), ("Overtime the client won't pay back, found after payday", "rick"),
        ("Which land to plant next is decided from memory, in the bakkie", "agriplan"), ("The co-op order is placed from a guess, not the plan", "agriplan"), ("The herd in a notebook, the costs in a shoebox", "oubaas"), ("Diesel logbooks for the SARS rebate rebuilt at year-end", "oubaas"), ("Tools signed out in a book, found missing at stocktake", "tooltag"), ("FICA and mandate dates copied into a diary that drifts", "prime")]

def index_systems():
    path = "/systems/"; trail = [("Home", "/"), ("Systems", path)]
    cards = "".join(sys_card(k, DELAYS[i % 3]) for i, k in enumerate(SYS_ORDER))
    NEXT_SPAN = " span-2" if len(SYS_ORDER) % 3 == 1 else ""
    rows = "".join(f'<tr><td>{esc(j)}</td><td><a href="/systems/{k}"><span class="sys-code" style="--acc:{SYSTEMS[k]["acc"]}">{SYSTEMS[k]["code"]}</span> {esc(SYSTEMS[k]["name"])}</a></td></tr>' for j, k in JOBS)
    schema = [ORG_NODE,
              {"@type": "CollectionPage", "@id": SITE + path, "url": SITE + path, "name": "Business systems built by TruNrth Intelligence",
               "isPartOf": {"@id": SITE + "/#website"}, "breadcrumb": {"@id": SITE + path + "#breadcrumb"},
               "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/systems/{k}",
                              "name": f'{SYSTEMS[k]["code"].title() if k=="signet" else SYSTEMS[k]["code"]} — {SYSTEMS[k]["name"]}'} for i, k in enumerate(SYS_ORDER)]}},
              crumbs_schema(path, trail)]
    body = f"""{nav("systems")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">What we've built</p>
    <h1 class="h1 sub-h1">Business software and automation <em>systems we've built</em></h1>
    <p class="subhero-lead answer">TruNrth Intelligence has built eleven business systems in Middelburg, Mpumalanga: depot and distribution software, crop planning, livestock and whole-farm management, meeting minutes, accounting practice management, quarry operations, project finance, workshop tool-store control, financial adviser practice management, procurement and timesheets. Each one replaced admin someone did by hand, and each is adapted to how the next business works.</p>
    <div class="hero-actions"><a class="btn btn-light" href="#all">See all eleven</a><a class="text-link" href="#which">Which one fits my problem? →</a></div>
  </div>
</section>

<section class="band" id="all" aria-labelledby="all-title">
  <div class="band-head">
    <div><p class="eyebrow reveal">Eleven systems</p><h2 class="h2 reveal d1" id="all-title">Eleven systems <em>and what each one does</em></h2></div>
    <p class="lead reveal d2">Open any system to see the problem it solved, how it works step by step, and the screens with demo data.</p>
  </div>
  <div class="sys-grid">
{cards}    <div class="sys-next{NEXT_SPAN} reveal d1" data-nav="dark">
      <div><p class="eyebrow">Next</p><h3>Your operation, <em>next.</em></h3></div>
      <p>Every system here began with one conversation about where the admin piles up. Tell us where yours does.</p>
      <a class="btn btn-light" href="/contact" data-open-modal>Start a conversation</a>
    </div>
  </div>
</section>

<section class="band alt" id="which" aria-labelledby="which-title">
  <div class="band-head">
    <div><p class="eyebrow reveal">Which system for which job</p><h2 class="h2 reveal d1" id="which-title">Which system <em>solves which problem</em></h2></div>
    <p class="lead reveal d2">The jobs below are the ones we hear about most. If yours isn't here, it's usually a variation of one that is.</p>
  </div>
  <table class="jobs reveal d1"><thead><tr><th scope="col">The job that eats the day</th><th scope="col">The system that does it</th></tr></thead><tbody>{rows}</tbody></table>
</section>

{contact_band()}
</main>
"""
    return head("Business Systems We've Built | TruNrth Intelligence",
                "Eleven business systems built in Mpumalanga: distribution, crop planning, farm management, meetings, accounting, quarries, projects, tools, advisers, payroll.",
                path, schema, og_title="Systems that run the work | TruNrth Intelligence") + body + tail()

def index_industries():
    path = "/industries/"; trail = [("Home", "/"), ("Industries", path)]
    cards = "".join(ind_card(k, i + 1, [""," d1"," d2"," d3"][i % 4]) for i, k in enumerate(IND_ORDER))
    lp = "".join(f'<li class="reveal{DELAYS[i % 3]}"><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(LOCAL_POINTS))
    schema = [ORG_NODE,
              {"@type": "CollectionPage", "@id": SITE + path, "url": SITE + path, "name": "Industries TruNrth Intelligence builds software for",
               "isPartOf": {"@id": SITE + "/#website"}, "breadcrumb": {"@id": SITE + path + "#breadcrumb"},
               "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/industries/{k}",
                              "name": INDUSTRIES[k]["h1"]} for i, k in enumerate(IND_ORDER)]}},
              crumbs_schema(path, trail)]
    body = f"""{nav("industries")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">Who we build for · Mpumalanga &amp; South Africa</p>
    <h1 class="h1 sub-h1">Industries we build <em>software and automation for</em></h1>
    <p class="subhero-lead answer">TruNrth Intelligence builds business software and automation for nine industries in Mpumalanga and across South Africa: agriculture, logistics and distribution, mining and construction, accounting practices, financial advisers, medical practices, manufacturing, retail and wholesale, and hospitality. Different industries, same pattern: the admin was eating the day.</p>
  </div>
</section>

<section class="band" aria-labelledby="ind-title">
  <div class="band-head">
    <div><p class="eyebrow reveal">Nine industries</p><h2 class="h2 reveal d1" id="ind-title">Software for <em>nine industries</em></h2></div>
    <p class="lead reveal d2">Agriculture first — it's where WhatsApp orders, seasonal peaks and paper tickets meet.</p>
  </div>
  <div class="ind-grid">
{cards}  </div>
</section>

<section class="band dark" data-nav="dark" aria-labelledby="local-title">
  <div class="split">
    <div><p class="eyebrow reveal">Why local matters</p><h2 class="h2 reveal d1" id="local-title">Why work with a <em>local software company</em></h2>
      <p class="lead reveal d2">We start where the work happens and build for South African realities — in Afrikaans and English, in your time zone.</p></div>
    <ul class="local">{lp}</ul>
  </div>
</section>

{contact_band()}
</main>
"""
    return head("Industries We Build Software For | TruNrth",
                "Software and automation for agriculture, logistics, mining and construction, accounting, medical, manufacturing, retail and hospitality in Mpumalanga.",
                path, schema, geo=True, og_title="Industries we build for | TruNrth Intelligence") + body + tail()

HOW_FAQ_Q = ["Do I need to replace the software I already use?", "How long does a system take to build?", "What does it cost?", "Is my business data safe?"]
def how_page():
    path = "/how-it-works"; trail = [("Home", "/"), ("How it works", path)]
    flow = home_section('  <ol class="flow">', '  </ol>') + "  </ol>"
    oc = home_section('<section class="band dark" data-nav="dark" aria-label="What changes">', '<!-- ═══ HOW IT WORKS')
    faqs = []
    for q in HOW_FAQ_Q:
        m = re.search(r"<summary>" + re.escape(html.escape(q, quote=False)) + r"</summary>\s*<div class=\"faq-a\"><p>(.*?)</p>", HOME_SRC, re.S)
        faqs.append((q, html.unescape(m.group(1))))
    pts = [("The first phase pays for itself", "We automate the process that costs you the most time first, and scope it so the return is visible before you commit further."),
           ("You see it working early", "Short build cycles: working software you can use and steer, not a big reveal months later."),
           ("Your tools stay", "We connect to the accounting package, WhatsApp, spreadsheets and systems you already run, rather than replacing them."),
           ("Honest about fit", "Where an off-the-shelf tool fits your need better than a custom build, we will tell you that.")]
    pl = "".join(f'<li class="reveal{DELAYS[i % 3]}"><span class="p-num">{i + 1:02d}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(pts))
    schema = [ORG_NODE,
              {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": "How it works | TruNrth Intelligence",
               "isPartOf": {"@id": SITE + "/#website"}, "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "inLanguage": "en-ZA"},
              {"@type": "HowTo", "name": "How TruNrth Intelligence builds a business system",
               "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t} for i, (n, t) in enumerate(
                   re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", flow, re.S))]},
              crumbs_schema(path, trail), faq_schema(faqs, path)]
    body = f"""{nav("how")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">How it works</p>
    <h1 class="h1 sub-h1">How we build <em>business software and automation</em></h1>
    <p class="subhero-lead answer">TruNrth Intelligence builds every system in five stages: discover how the work moves today, model the data and rules, engineer it in short cycles you can see and steer, integrate it with the tools you already use, and operate and improve it after go-live. The first phase is scoped to pay for itself.</p>
    <div class="hero-actions"><a class="btn btn-light" href="#stages">The five stages</a><a class="text-link" href="/contact" data-open-modal>Start a conversation →</a></div>
  </div>
</section>

<section class="band" id="stages" aria-labelledby="flow-title">
  <p class="eyebrow reveal">Five stages</p>
  <h2 class="h2 flow-title reveal d1" id="flow-title">The five stages <em>of a build</em></h2>
{flow}
</section>

<section class="band alt" aria-labelledby="principles-title">
  <div class="band-head">
    <div><p class="eyebrow reveal">How we scope it</p><h2 class="h2 reveal d1" id="principles-title">How we scope <em>a project</em></h2></div>
    <p class="lead reveal d2">Every engagement is different. These don't change.</p>
  </div>
  <ol class="problems four">{pl}</ol>
</section>

{oc}
{related("how")}
{faq_block(faqs, 'Questions about <em>cost, time and data</em>')}
{contact_band()}
</main>
"""
    return head("How We Build Business Systems | TruNrth Intelligence",
                "How TruNrth Intelligence builds business software and automation: discover, model, engineer, integrate, operate — in short cycles, from Middelburg, Mpumalanga.",
                path, schema, og_title="How it works | TruNrth Intelligence") + body + tail()

# ───────────────────────── About + Contact ─────────────────────────
AREAS = ["Middelburg", "eMalahleni (Witbank)", "Secunda", "Belfast", "Hendrina", "Bethal", "Ermelo", "Standerton", "Lydenburg", "Mbombela (Nelspruit)"]
SYS_JOB = {"rasie": "depot and distribution", "matty": "meeting minutes", "aria": "accounting practice management", "ora": "quarry and construction operations",
           "cobi": "project finance and job costing", "signet": "procurement and approvals", "rick": "timesheets and overtime", "agriplan": "crop planning and farm management", "oubaas": "livestock and whole-farm management", "tooltag": "tool-store and workshop control", "prime": "financial adviser practice management"}

# Systems listed on the About page that have no system page (yet). job=None shows a yellow placeholder.
ABOUT_EXTRA = []

def ph(text):  # visible yellow placeholder for copy still to be supplied before go-live
    return f'<mark class="ph">[{esc(text)}]</mark>'

def about_page():
    path = "/about"; trail = [("Home", "/"), ("About", path)]
    sys_li = "".join(f'<li><a href="/systems/{k}"><span class="sys-code" style="--acc:{SYSTEMS[k]["acc"]}">{SYSTEMS[k]["code"]}</span><span>{esc(SYS_JOB[k].capitalize())} software</span><span class="link-arrow">See the system</span></a></li>' for k in SYS_ORDER)
    sys_li += "".join(f'<li><a href="/contact"><span class="sys-code" style="--acc:{x["acc"]}">{x["code"]}</span><span>{esc(x["job"].capitalize()) + " software" if x["job"] else ph(x["code"].title() + ": what it does, in 3–5 words")}</span><span class="link-arrow">Ask about it</span></a></li>' for x in ABOUT_EXTRA)
    all_codes = [SYSTEMS[k]["code"] for k in SYS_ORDER] + [x["code"] for x in ABOUT_EXTRA]
    NUM = {7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen"}
    n_sys = NUM.get(len(all_codes), str(len(all_codes)))
    facts = [("Company", "TruNrth Intelligence"), ("Based in", "Middelburg, Mpumalanga, South Africa"),
             ("What we build", "Bespoke business software and automation systems"),
             ("Industries", ", ".join(INDUSTRIES[k]["name"] for k in IND_ORDER)),
             ("Serving", "Mpumalanga, Gauteng and clients across South Africa"), ("Languages", "English and Afrikaans"),
             ("Hours", "Monday–Friday, 09:00–17:00"), ("Contact", '<a href="mailto:admin@trunrth.co.za">admin@trunrth.co.za</a> · <a href="tel:+27823030857">082 303 0857</a>'),
             ("LinkedIn", '<a href="https://www.linkedin.com/company/trunrth-intelligence" rel="noopener">TruNrth Intelligence</a>')]
    fr = "".join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in facts)
    about_faq = [
        ("What does TruNrth Intelligence do?", f"TruNrth Intelligence builds bespoke business software and automation systems for South African companies. Each system takes over a business's repetitive admin — orders, delivery notes, invoices, SARS correspondence, timesheets, approvals — and connects to the tools the business already uses. {n_sys.capitalize()} systems are running in South African businesses today."),
        ("Where is TruNrth Intelligence based?", "TruNrth Intelligence is based in Middelburg, Mpumalanga, South Africa. It works with businesses across Mpumalanga — including eMalahleni, Secunda, Ermelo and Mbombela — and in Gauteng and the rest of South Africa, on site for discovery and rollout and remotely for the rest."),
        ("Which industries does TruNrth Intelligence build software for?", "TruNrth Intelligence builds software for " + ", ".join(INDUSTRIES[k]["name"].lower() for k in IND_ORDER[:-1]) + " and " + INDUSTRIES[IND_ORDER[-1]]["name"].lower() + ". The industry matters less than the pattern: if people retype the same information every day, it can be automated."),
        ("Does TruNrth Intelligence use artificial intelligence?", "Only where it is literally the best tool for the job, such as reading handwritten delivery notes or transcribing a meeting in Afrikaans and English. Prices, totals, approvals and business rules always come from the client's own data and settings."),
        ("Is TruNrth Intelligence software off the shelf?", "No. Every TruNrth Intelligence system is built around how the business actually works, using building blocks proven in the systems already running. Where an off-the-shelf tool fits the need better than a custom build, TruNrth Intelligence says so."),
    ]
    sys_items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/systems/{k}",
                  "name": f'{SYSTEMS[k]["code"]} — {SYS_JOB[k]} software'} for i, k in enumerate(SYS_ORDER)]
    sys_items += [{"@type": "ListItem", "position": len(sys_items) + i + 1, "name": x["code"] + (f' — {x["job"]} software' if x["job"] else "")} for i, x in enumerate(ABOUT_EXTRA)]
    schema = [{**ORG_NODE, "slogan": "Intelligence for the Visionary", "knowsLanguage": ["en", "af"],
               "description": "TruNrth Intelligence is a software company in Middelburg, Mpumalanga, building bespoke business software and automation systems for South African companies.",
               "knowsAbout": ["Custom business software", "Business process automation", "WhatsApp order automation"] + [f"{SYS_JOB[k].capitalize()} software" for k in SYS_ORDER],
               "areaServed": [{"@type": "State", "name": "Mpumalanga"}, {"@type": "State", "name": "Gauteng"}, {"@type": "Country", "name": "South Africa"}]},
              {"@type": "AboutPage", "@id": SITE + path, "url": SITE + path, "name": "About TruNrth Intelligence", "about": {"@id": ORG}, "mainEntity": {"@id": ORG},
               "isPartOf": {"@id": SITE + "/#website"}, "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "inLanguage": "en-ZA", "dateModified": UPDATED[0]},
              {"@type": "ItemList", "@id": SITE + path + "#systems", "name": "Systems built by TruNrth Intelligence", "itemListElement": sys_items},
              crumbs_schema(path, trail), faq_schema(about_faq, path)]
    body = f"""{nav("about")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">About us</p>
    <h1 class="h1 sub-h1">About <em>TruNrth Intelligence</em></h1>
    <p class="subhero-lead answer">TruNrth Intelligence is a software company in Middelburg, Mpumalanga. It builds bespoke business software and automation systems for South African companies — depots and distributors, accounting practices, quarries and construction groups, farms and agri suppliers — so their people spend less time on admin and more on the work that grows the business.</p>
  </div>
</section>

<section class="band" aria-labelledby="what-title">
  <div class="split">
    <div><p class="eyebrow reveal">What we do</p><h2 class="h2 reveal d1" id="what-title">What TruNrth Intelligence <em>does</em></h2></div>
    <div class="prose reveal d2">
      <p>We map how work actually moves through a business — every hand-off, every re-type, every place an order or a document waits — and build a system around it. The system takes over the repetitive admin, connects to the accounting package, WhatsApp and spreadsheets the business already uses, and leaves people with the exceptions that need a person.</p>
      <p>Every system is bespoke, but none starts from scratch: the {n_sys} systems below are running in South African businesses today, and their building blocks carry over to the next one.</p>
    </div>
  </div>
</section>

<section class="band alt" aria-labelledby="built-title">
  <p class="eyebrow reveal">What we've built</p>
  <h2 class="h2 reveal d1" id="built-title">Systems we have <em>built and run</em></h2>
  <ul class="carry about-sys reveal d2">{sys_li}</ul>
</section>

<section class="band dark" data-nav="dark" aria-labelledby="believe-title">
  <div class="split">
    <div><p class="eyebrow reveal">How we think</p><h2 class="h2 reveal d1" id="believe-title">How we think about <em>software</em></h2></div>
    <ul class="local">
      <li class="reveal"><h3>Remove the admin</h3><p>The goal is always the same: the owner's people spend their hours where it counts, not retyping.</p></li>
      <li class="reveal d1"><h3>The right tool, not the newest</h3><p>We use AI where it is literally the best tool — reading handwriting, transcribing a meeting — and nowhere else. Prices, totals, approvals and rules are always your own.</p></li>
      <li class="reveal d2"><h3>Honest about fit</h3><p>If an off-the-shelf tool fits better than a custom build, we will say so.</p></li>
      <li class="reveal"><h3>Built for South Africa</h3><p>Afrikaans and English, SARS and VAT, load shedding and WhatsApp as the order book.</p></li>
    </ul>
  </div>
</section>

<section class="band" aria-labelledby="facts-title">
  <div class="split">
    <div><p class="eyebrow reveal">At a glance</p><h2 class="h2 reveal d1" id="facts-title">TruNrth Intelligence <em>at a glance</em></h2>
      <p class="lead reveal d2">We work across Mpumalanga — {", ".join(AREAS)} — and with businesses in Gauteng and the rest of South Africa.</p></div>
    <dl class="hood reveal d2">{fr}</dl>
  </div>
</section>

{faq_block(about_faq, 'Questions about <em>TruNrth Intelligence</em>', "", updated_line())}
{contact_band()}
</main>
"""
    return head("About TruNrth Intelligence | Software Company, Middelburg",
                "TruNrth Intelligence is a software company in Middelburg, Mpumalanga, building bespoke business software and automation systems for South African companies.",
                path, schema, geo=True, og_title="About TruNrth Intelligence") + body + tail()

def contact_page():
    path = "/contact"; trail = [("Home", "/"), ("Contact", path)]
    maps = "https://www.google.com/maps/search/?api=1&query=Middelburg%2C+Mpumalanga%2C+South+Africa"
    schema = [ORG_NODE,
              {"@type": ["ProfessionalService", "LocalBusiness"], "@id": LB, "name": "TruNrth Intelligence", "url": SITE + "/",
               "telephone": "+27823030857", "email": "admin@trunrth.co.za", "address": ORG_NODE["address"],
               "geo": {"@type": "GeoCoordinates", "latitude": -25.7751, "longitude": 29.4645}, "hasMap": maps,
               "areaServed": [{"@type": "City", "name": a} for a in AREAS] + [{"@type": "State", "name": "Mpumalanga"}, {"@type": "State", "name": "Gauteng"}, {"@type": "Country", "name": "South Africa"}],
               "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "17:00"}],
               "parentOrganization": {"@id": ORG}},
              {"@type": "ContactPage", "@id": SITE + path, "url": SITE + path, "name": "Contact TruNrth Intelligence", "about": {"@id": LB},
               "isPartOf": {"@id": SITE + "/#website"}, "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "inLanguage": "en-ZA"},
              crumbs_schema(path, trail)]
    areas = "".join(f"<li>{esc(a)}</li>" for a in AREAS)
    body = f"""{nav("contact")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">Contact</p>
    <h1 class="h1 sub-h1">Contact <em>TruNrth Intelligence</em></h1>
    <p class="subhero-lead answer">Contact TruNrth Intelligence on 082 303 0857 or admin@trunrth.co.za, Monday to Friday, 09:00–17:00. We are based in Middelburg, Mpumalanga, reply within 24 hours, and work with businesses across Mpumalanga, Gauteng and the rest of South Africa.</p>
  </div>
</section>

<section class="band" aria-labelledby="reach-title">
  <div class="contact-page">
    <div>
      <p class="eyebrow reveal">Reach us</p>
      <h2 class="h2 reveal d1" id="reach-title">Phone, email <em>and hours</em></h2>
      <dl class="hood reveal d2">
        <div><dt>Phone</dt><dd><a href="tel:+27823030857">082 303 0857</a> <span class="muted">(+27 82 303 0857)</span></dd></div>
        <div><dt>Email</dt><dd><a href="mailto:admin@trunrth.co.za">admin@trunrth.co.za</a></dd></div>
        <div><dt>Hours</dt><dd>Monday–Friday, 09:00–17:00 · we reply within 24 hours</dd></div>
        <div><dt>Location</dt><dd>Middelburg, Mpumalanga, South Africa · <a href="{maps}" rel="noopener">Open in Google Maps</a></dd></div>
        <div><dt>LinkedIn</dt><dd><a href="https://www.linkedin.com/company/trunrth-intelligence" rel="noopener">TruNrth Intelligence</a></dd></div>
      </dl>
      <h3 class="areas-h reveal">Areas we serve</h3>
      <ul class="areas reveal">{areas}<li>Gauteng</li><li>Nationwide</li></ul>
    </div>
    <div class="contact-form reveal d1" id="form">
      <h2 class="vs-h">Tell us where the admin piles up</h2>
      <p class="modal-sub">No pitch, no pressure. We'll be in touch within 24 hours.</p>
      {form_html()}
    </div>
  </div>
</section>
</main>
"""
    return head("Contact TruNrth Intelligence | Middelburg, Mpumalanga",
                "Contact TruNrth Intelligence in Middelburg, Mpumalanga: 082 303 0857, admin@trunrth.co.za, Mon–Fri 09:00–17:00. Software for businesses across South Africa.",
                path, schema, geo=True, og_title="Contact TruNrth Intelligence") + body + tail(with_modal=False)

# ───────────────────────── local-SEO landing pages (copy carried over verbatim from the September pages) ─────────────────────────
WHERE_WE_WORK = "Based in Middelburg, Mpumalanga. We work with businesses in Middelburg, Witbank and eMalahleni, Secunda, Belfast, Hendrina, Bethal, Ermelo, Standerton, Lydenburg, Nelspruit and Mbombela, and across Gauteng — on site where it matters, remote where it doesn't."
LOCAL = {
 "software-development-middelburg": dict(
   crumb="Software development in Middelburg",
   title="Software Development Company in Middelburg | TruNrth",
   desc="Custom software development in Middelburg, Mpumalanga: business software, web applications, automation and operational systems for South African companies.",
   service="Custom software development",
   eyebrow="Software development · Middelburg, Mpumalanga",
   h1="Software development in Middelburg",
   lead="We build custom business software for companies in Middelburg, Witbank, Secunda and across Mpumalanga — systems designed around how your business actually works, not around a template.",
   h2="Custom software, built for one business at a time",
   body="We are a software development company in Middelburg, Mpumalanga. We design and build custom business software, web applications and operational systems for South African companies — from a single tool that fixes one expensive process, to a full platform that runs a division.",
   items=["Custom business software and web applications", "Operational platforms (orders, stock, dispatch, jobs)", "Document and invoice data extraction",
          "Booking, scheduling and reminder systems", "Quoting, invoicing and costing tools", "Dashboards and live reporting",
          "Integrations between systems you already use", "Workflow and admin automation"],
   band=("Why local matters", "We can sit at your table", [
     ("On site where it counts", "Discovery works best in the room. We come to your offices, depot, plant or practice and watch how the work actually happens before we design anything.", None),
     ("Same time zone, same language", "No offshore hand-offs, no overnight delays. Afrikaans or English, and systems that understand South African realities — SARS, VAT, PAYE, load shedding, WhatsApp.", None),
     ("You own what we build", "Custom software built around your process, documented and handed over properly. Not a template, not a licence you rent forever.", None)]),
   steps=("How we work", [("Discover", "We map how work moves through your business — every hand-off, every re-type, every place things wait."),
                          ("Model", "We define the data, rules and decisions in plain language, then as technical architecture."),
                          ("Engineer", "We build in short cycles. You see working software early and steer it."),
                          ("Integrate", "We wire it into your existing tools so data is entered once and flows everywhere."),
                          ("Operate", "It runs. We monitor, refine, and expand once the first process is proving its value.")]),
   faq=[("Do you build custom software, or do you resell existing products?", "We build custom software. Where an off-the-shelf product genuinely fits your need better than a custom build, we will tell you that instead of selling you a project you do not need."),
        ("Are you actually based in Middelburg?", "Yes. We are based in Middelburg, Mpumalanga, and work with businesses across the province, Gauteng and the rest of South Africa. We come on site for discovery and rollout, and work remotely for the rest."),
        ("What does custom software cost in South Africa?", "There is no flat price, because no two businesses have the same process. The useful measure is payback: if capturing orders by hand costs your team two days a week, that is what the system is measured against. We scope the first phase so the return is visible before you commit further."),
        ("What technologies do you build with?", "We work primarily in modern web technologies — JavaScript and TypeScript on the front end, Python and SQL databases on the back end — and choose the stack to fit the problem, not the other way round."),
        ("Do you work with businesses outside Mpumalanga?", "Yes. Most delivery happens remotely, so distance is rarely a constraint. We travel for discovery and go-live where it matters.")]),
 "business-automation-mpumalanga": dict(
   crumb="Business automation in Mpumalanga",
   title="Business Automation in Mpumalanga | TruNrth Intelligence",
   desc="Business process automation for companies in Middelburg, Witbank, Secunda and across Mpumalanga: admin, invoicing, bookings and reporting. Call 082 303 0857.",
   service="Business process automation",
   eyebrow="Business automation · Mpumalanga",
   h1="Business automation in Mpumalanga",
   lead="We automate the repetitive admin that eats your team's week — order capture, invoicing, paperwork, reporting — for businesses in Middelburg, Witbank, Secunda and across the province.",
   h2="Automation that removes the admin, not the people",
   body="Most businesses in our area run on people doing repetitive admin: capturing orders, re-typing invoices, chasing paperwork, reconciling deliveries, building timesheets. We automate that work so your team can spend their hours on what actually grows the business.",
   items=["Order capture from WhatsApp, email or forms", "Invoice and document data extraction", "Automatic quoting and invoicing",
          "Delivery note and weighbridge reconciliation", "Timesheet and payroll preparation", "Booking confirmations and reminders",
          "Stock and reorder automation", "Reporting that builds itself"],
   band=("Where this pays off fastest", "Industries we know", [
     ("Mining & industrial supply", "Middelburg and Witbank run on mining supply chains. Delivery notes, weighbridge tickets, diesel and site paperwork reconcile themselves instead of piling up for month-end.", "mining-construction"),
     ("Construction & plant hire", "Job cards, site registers, plant hours and progress claims captured once and carried through to invoicing.", "mining-construction"),
     ("Logistics & distribution", "Orders arrive however the customer wants to send them, and get priced, invoiced, assigned and dispatched without retyping.", "logistics-distribution"),
     ("Accounting & professional practices", "Correspondence read and diarised, deadlines tracked, statements structured, client registers current.", "accounting-practices"),
     ("Medical & dental practices", "Bookings, confirmations, reminders and billing handled automatically so reception can look after patients.", "medical-practices"),
     ("Retail & wholesale", "Stock, orders, suppliers and invoices in one place, with reorder points that trigger themselves.", "retail-wholesale")]),
   steps=None,
   faq=[("What does business automation actually mean?", "It means software doing the repetitive parts of your admin without a person. Capturing an order, reading an invoice, matching a delivery note, building a timesheet, sending a reminder — work that follows the same rules every time can run itself."),
        ("Will automation replace my staff?", "In our experience it moves them, not replaces them. The admin load drops and the same people do the work that needs judgement — customers, quality, growth. Most of our clients automate because they cannot find or afford more admin staff, not because they want fewer."),
        ("Do I need to replace my accounting or existing software?", "Usually not. We connect to what you already run — accounting packages, spreadsheets, messaging platforms, legacy systems — rather than forcing a rip-and-replace."),
        ("How quickly do we see a result?", "We automate the highest-value process first and get it live before expanding, so you see the effect on one real bottleneck early rather than waiting for a full system."),
        ("Is my data safe?", "Yes. We build with access control, encryption in transit and data minimisation from the start, and process personal information in line with POPIA.")]),
 "ai-automation-middelburg": dict(
   crumb="AI automation in Middelburg",
   title="AI Automation Company in Middelburg, Mpumalanga | TruNrth",
   desc="AI automation for businesses in Middelburg and Mpumalanga: documents read, orders captured, meetings minuted, reports written. Built by a local company.",
   service="AI automation",
   eyebrow="AI automation · Middelburg, Mpumalanga",
   h1="AI automation in Middelburg",
   lead="We help businesses in Middelburg, Witbank, Secunda and across Mpumalanga put AI to work: reading documents, capturing orders, minuting meetings and writing reports. We build the software around it, connect it to what you already use, and keep a person in charge of what gets sent.",
   h2="Practical AI, built into the software you run on",
   body="Most businesses know AI could save them time but do not know where to start, and a chatbot on the website is not it. We start with the jobs AI is actually good at in a business like yours: reading a handwritten delivery note, turning a WhatsApp voice note into an order, transcribing a meeting in Afrikaans and English, pulling the fields off a supplier invoice, drafting the weekly report from your own numbers. We then build the system around that work. Prices, stock, approvals and the ledger run on exact rules and your own data, not on a model's guess, and a person checks what matters before anything is sent or filed. We are based in Middelburg, so discovery happens at your depot, plant or practice, and the result fits how your team already works.",
   items=["Invoice, delivery note and statement data extraction", "WhatsApp and email order capture into your system", "Meeting transcription and minutes (Afrikaans / English)",
          "Reading forms, contracts and correspondence into records", "Reports and summaries written from your own data", "Assistants that answer from your company documents",
          "Photo and voice-note capture from the field", "Human-in-the-loop checks before anything is sent"],
   band=("What AI should and should not do", "Our rule for every system", [
     ("AI for reading, listening, writing", "Handwriting, voice notes, scanned PDFs, long email threads — the unstructured inputs that used to need a person to retype them.", None),
     ("Rules for money and stock", "Prices, VAT, quantities, approvals and ledgers run on exact logic and your own data. A model never decides a number.", None),
     ("A person before anything leaves", "Every system prepares; a person presses send. The record shows who checked what, and when.", None)]),
   steps=("How an AI automation project runs", [("Find the retyping", "We look for the places where a person reads something and types it somewhere else. That is where AI pays back first."),
                          ("Prove it on your documents", "Before we build, we run your real invoices, notes or recordings through the approach and show you the accuracy."),
                          ("Build the guard rails", "Confidence thresholds, blank-if-unsure fields, and a review queue — so the system is useful on day one and trusted by month three."),
                          ("Connect it", "The output lands in the tools you already run: accounting, stock, CRM, spreadsheets, WhatsApp."),
                          ("Measure the hours", "We track the admin hours the system removes, because that is the only number that justifies it.")]),
   faq=[("What is AI automation for a small or mid-sized business?", "It is software that uses AI for the parts of admin that need reading, listening or writing — extracting invoice data, capturing orders from WhatsApp, minuting meetings, drafting reports — and exact rules for everything else. TruNrth Intelligence builds these systems for businesses in Middelburg and across Mpumalanga and South Africa."),
        ("Is AI accurate enough to trust with invoices and orders?", "For reading documents and messages, yes — and where the model is unsure the field is left blank and flagged for a person rather than guessed. Totals, VAT and stock are never calculated by AI; they run on rules and your data."),
        ("Does it work in Afrikaans?", "Yes. Our meeting-minutes system transcribes Afrikaans and English in the same meeting, and our capture systems read Afrikaans WhatsApp messages, voice notes and documents."),
        ("Is my data used to train AI models?", "No. Your documents and data are processed to do your job and stored on your own account. We do not use client data to train models, and we process personal information in line with POPIA."),
        ("How much does AI automation cost in South Africa?", "It depends on the process, not the technology. We price against the admin hours a system removes and get the first process live quickly so the payback is visible early. Tell us what is being retyped and we will give you an honest estimate."),
        ("Do you serve businesses outside Middelburg?", "Yes. We work with businesses in Witbank, Secunda, Nelspruit, Gauteng and across South Africa. Discovery and go-live are on site where it matters; the rest is remote.")]),
 "custom-software-development-south-africa": dict(
   crumb="Custom software development",
   title="Custom Software Development Company, South Africa | TruNrth",
   desc="Custom software development for South African businesses: operational systems, web applications, integrations and automation, built around how you work.",
   service="Custom software development",
   eyebrow="Custom software · South Africa",
   h1="Custom software development for South African businesses",
   lead="We design and build business software for companies across South Africa: operational systems, web applications, integrations, automation and practical AI. Based in Middelburg, Mpumalanga.",
   h2="Software built around your process, not a template",
   body="Off-the-shelf software makes your business fit its screens. Custom software starts from how your orders, jobs, stock, clients and money actually move, and builds the system around that. We have built eleven systems this way — depot and distribution, crop planning, farm management, meeting minutes, accounting practice management, quarry operations, project finance, tool-store control, financial-adviser practice management, procurement and timesheets — each designed for one business first. We build in modern web technology (TypeScript front ends, Python and SQL back ends), use AI where it does a job better than a person retyping, connect to the tools you already run, and hand over documented software.",
   items=["Operational systems (orders, stock, dispatch, jobs, costing)", "Web applications and client portals", "Mobile-friendly field capture (WhatsApp, photos, voice notes)",
          "Integrations with accounting, payroll and existing software", "Document and data extraction with AI", "Dashboards and reporting from your own data",
          "Bilingual systems (Afrikaans / English)", "Hosting, monitoring and ongoing development"],
   band=("What we have built", "Eleven systems built", [
     ("Operations", "RASIE runs a multi-depot distribution business from WhatsApp order to invoice. ORA runs quarry loads, weighbridge tickets and diesel. ToolTag runs the workshop tool store on a wristband tap.", "logistics-distribution"),
     ("Farming", "AgriPlan puts 597 lands on the map with crop, cultivar, seed, fertiliser and chemicals. Oubaas runs a mixed cattle and crop farm — tasks, herd, costs and SARS diesel logbooks.", "agriculture"),
     ("Practices", "ARIA runs a multi-branch accounting practice. PRIME runs a financial adviser's compliance dates, forms and record of work. MATTY turns meetings into minutes in Afrikaans and English.", "accounting-practices")]),
   steps=("How we build", [("Discover", "On site, watching the real work. We map every hand-off and every re-type before we design anything."),
                          ("Model", "Data, rules and decisions written in plain language first, then as architecture you can read."),
                          ("Engineer", "Short cycles. You use working software early and steer it."),
                          ("Integrate", "Data entered once, flowing to accounting, stock, payroll and the tools you already use."),
                          ("Operate", "We host, monitor and keep building once the first process is paying for itself.")]),
   faq=[("What is custom software development?", "Custom software development is designing and building software for one business's specific process, rather than configuring a generic product. TruNrth Intelligence builds custom operational systems, web applications and automation for South African businesses from Middelburg, Mpumalanga."),
        ("When does custom software make sense instead of an off-the-shelf product?", "When the product makes you change how you work, when you are running three products plus spreadsheets to cover one process, or when the admin cost of the gaps between tools is bigger than the cost of building one system that fits. If an existing product genuinely fits, we will tell you."),
        ("How long does custom software take to build?", "It depends on the scope, and we give a timeline after discovery. We get one process live and proving its value before we expand, rather than building everything before you see anything."),
        ("What does custom software development cost in South Africa?", "It is priced per project against the process it replaces, not per seat. We give an estimate after discovery and measure the result in admin hours removed."),
        ("Who owns the software?", "The system is built for your business, documented and handed over; ownership and licensing terms are agreed in the project contract."),
        ("Which technologies do you use?", "TypeScript and modern web front ends, Python services and SQL databases, with AI used for reading documents, messages and recordings. We choose the stack to fit the problem."),
        ("Do you work with businesses outside Mpumalanga?", "Yes. We build for businesses across South Africa. Discovery and go-live are on site; development and support are remote.")]),
 "business-systems-south-africa": dict(
   crumb="Business management systems",
   title="Business Management Systems for SMEs, South Africa | TruNrth",
   desc="Business management systems for South African SMEs: orders, stock, jobs, costing, clients and reporting in one system built around your operation.",
   service="Business management systems",
   eyebrow="Business systems · South Africa",
   h1="Business management systems that fit the business",
   lead="One system for orders, stock, jobs, costs, clients and reporting, built for your operation instead of a generic ERP you have to bend your business around.",
   h2="Everything your business runs on, in one place",
   body="Most South African SMEs run on an accounting package plus a dozen spreadsheets, a WhatsApp group and someone's memory. A business management system replaces the spreadsheets and the memory: orders, quotes, jobs, stock, deliveries, costs, clients, staff hours and the reports that come from them, in one place, with the accounting package still doing the accounts. The big ERPs do this for corporates at corporate prices and with corporate complexity. We build the same thing for one business at a time — only the modules you need, in the language your team speaks, connected to what you already have.",
   items=["Orders and quoting", "Stock, stores and reorder levels", "Jobs, sites and job costing",
          "Deliveries, dispatch and proof of delivery", "Client and supplier registers", "Timesheets, overtime and payroll preparation",
          "Approvals and procurement", "Live dashboards and month-end reporting"],
   band=("Built for the way SA businesses run", "What makes our systems different", [
     ("Only the modules you need", "A distribution business and a farm do not need the same system. We build the parts that move your business and leave out the rest.", None),
     ("Your accounting stays", "Sage, Xero, Pastel or QuickBooks keep doing the accounts. The system feeds them clean data instead of replacing them.", None),
     ("Works where your people are", "WhatsApp, photos, voice notes, a tablet at the store door, a kiosk in the yard — capture happens where the work happens, in Afrikaans or English.", None)]),
   steps=None,
   faq=[("What is a business management system?", "It is software that runs a business's day-to-day operations — orders, stock, jobs, costs, clients, staff and reporting — in one place. It sits beside the accounting package rather than replacing it. TruNrth Intelligence builds these systems for South African SMEs from Middelburg, Mpumalanga."),
        ("Is this an ERP?", "It does what an SME actually needs from an ERP, without the licence fees, consultants and modules you will never use. Each system is built for one business's operation."),
        ("Can it connect to Sage, Xero or Pastel?", "Yes. Our systems feed accounting packages with invoices, payments and stock movements so the books stay correct without double capture."),
        ("What if my business is small?", "Then the system is small. We start with the one process that costs the most time — order capture, stock, job costing — and expand only when it is paying for itself."),
        ("Does it work offline or with load shedding?", "Capture apps queue movements and sync when the connection returns, and the system is hosted off site so a power cut at the office does not take it down."),
        ("How is it priced?", "Per project against the process it replaces, with an estimate after discovery, plus hosting and support.")]),
 "software-company-witbank-emalahleni": dict(
   crumb="Software company in Witbank",
   title="Software Company in Witbank (eMalahleni) | TruNrth Intelligence",
   desc="Software development and automation for businesses in Witbank and eMalahleni: mining supply, industrial, logistics and professional firms. Based nearby in Middelburg.",
   service="Custom software development",
   eyebrow="Software development · Witbank / eMalahleni",
   h1="Software development for Witbank and eMalahleni businesses",
   lead="We build custom software and automation for companies in Witbank and eMalahleni — mining supply, industrial services, logistics, engineering and professional practices — from our base in Middelburg, just down the N4.",
   h2="Software for the businesses that keep the coalfields running",
   body="Witbank runs on supply chains: parts, plant, diesel, people and paperwork moving between suppliers, contractors and mines. The paperwork is where the time goes — delivery notes, weighbridge tickets, job cards, site registers, timesheets, quotes, invoices — and most of it is captured by hand two or three times. We build systems that capture it once and carry it through to invoicing, costing and the accounts. We are in Middelburg, so we come to your yard, workshop or office for discovery and rollout, and you get a system built around how your business actually works.",
   items=["Delivery note and weighbridge reconciliation", "Job cards, site registers and plant hours", "Quotes, orders and invoicing without retyping",
          "Workshop and tool-store control", "Timesheets, overtime and payroll preparation", "Procurement and approvals",
          "Stock across stores and sites", "Dashboards for owners and site managers"],
   band=("Industries around eMalahleni we build for", "Where it pays off", [
     ("Mining supply & industrial services", "Delivery notes, weighbridge tickets and site paperwork reconcile themselves. Quotes become orders become invoices without retyping.", "mining-construction"),
     ("Logistics & transport", "Orders arrive on WhatsApp or email and get priced, dispatched and invoiced from one screen. Proof of delivery captured in the field.", "logistics-distribution"),
     ("Engineering & workshops", "Job costing, tool custody, consumables and plant hours tracked as they happen, not reconstructed at month-end.", "manufacturing")]),
   steps=None,
   faq=[("Do you work with businesses in Witbank?", "Yes. TruNrth Intelligence is based in Middelburg, next door to Witbank and eMalahleni, and builds software for mining supply, industrial, logistics and professional businesses across the area. We come on site for discovery and go-live."),
        ("What kind of software do you build for mining supply companies?", "Systems that remove the paperwork: delivery note and weighbridge reconciliation, job cards and site registers, quoting and invoicing, timesheets, tool and stock control, and dashboards for owners and site managers."),
        ("Can you integrate with the software we already use?", "Yes. We connect to Sage, Pastel, Xero and other accounting packages, payroll systems, spreadsheets and WhatsApp, so data is captured once and flows everywhere it is needed."),
        ("How quickly can we see a result?", "We get one process live first — usually the one costing the most hours — and expand from there once it is paying for itself.")]),
 "software-company-secunda": dict(
   crumb="Software company in Secunda",
   title="Software Company in Secunda, Mpumalanga | TruNrth Intelligence",
   desc="Custom software and automation for businesses in Secunda, Evander, Trichardt and Bethal: contractors, industrial suppliers, farms and practices. From Middelburg, Mpumalanga.",
   service="Custom software development",
   eyebrow="Software development · Secunda",
   h1="Software development for Secunda businesses",
   lead="We build custom business software and automation for contractors, industrial suppliers, farms and professional practices in Secunda, Evander, Trichardt and Bethal — from our base in Middelburg, Mpumalanga.",
   h2="Built for contractors, suppliers and farms on the Highveld",
   body="Secunda's businesses serve one of the biggest industrial sites in the country and the farms and towns around it. That means contracts with exacting paperwork — job cards, safety files, timesheets, progress claims — alongside the ordinary admin of quoting, invoicing and stock. We build systems that capture this once and carry it through, for contractors, industrial suppliers, transport companies, maize and cattle farms and the accounting and medical practices that serve them. We are based in Middelburg and come on site for discovery and rollout.",
   items=["Job cards, timesheets and progress claims", "Quoting, orders and invoicing", "Procurement and approvals",
          "Stock, stores and tool control", "Farm planning, herd and land records", "Practice management for accountants and advisers",
          "Document and invoice data extraction", "Reporting for owners and managers"],
   band=("Who we build for around Secunda", "Where it pays off", [
     ("Contractors & industrial suppliers", "Job cards, timesheets and claims captured once; quotes become invoices without retyping; approvals on a phone.", "mining-construction"),
     ("Farms", "AgriPlan for crop planning on the map; Oubaas for the mixed farm — tasks, herd, costs and SARS diesel logbooks.", "agriculture"),
     ("Professional practices", "Accounting and adviser practices with SARS correspondence, deadlines, FICA dates and client records handled by the system.", "accounting-practices")]),
   steps=None,
   faq=[("Do you work with businesses in Secunda?", "Yes. TruNrth Intelligence builds software for businesses in Secunda, Evander, Trichardt, Bethal and the surrounding Highveld from Middelburg, Mpumalanga, with on-site discovery and go-live."),
        ("What do you build for contractors?", "Job cards, timesheets and overtime, progress claims, quoting and invoicing, procurement and approvals, and tool and stock control — captured once and carried through to the accounts."),
        ("Do you build farm software?", "Yes. AgriPlan plans crops land by land on the map; Oubaas runs a mixed cattle and crop farm, including both SARS diesel logbooks. Both work in Afrikaans and English."),
        ("How does pricing work?", "Per project against the process it replaces, with an estimate after discovery, plus hosting and support.")]),
 "software-company-nelspruit-mbombela": dict(
   crumb="Software company in Nelspruit",
   title="Software Company in Nelspruit (Mbombela) | TruNrth Intelligence",
   desc="Custom software and automation for businesses in Nelspruit, Mbombela and the Lowveld: agriculture, hospitality, logistics, retail and practices. Built in Mpumalanga.",
   service="Custom software development",
   eyebrow="Software development · Nelspruit / Mbombela",
   h1="Software development for Nelspruit and the Lowveld",
   lead="We build custom business software and automation for farms, packhouses, lodges, distributors, retailers and professional practices in Nelspruit, Mbombela, White River and the Lowveld — a Mpumalanga company serving Mpumalanga businesses.",
   h2="Software for the Lowveld's farms, lodges and distributors",
   body="The Lowveld's businesses are seasonal, spread out and run on the phone: citrus and macadamia farms, packhouses, lodges and restaurants, fuel and food distributors, retailers, and the accountants and doctors who serve them. The admin follows the same pattern everywhere — orders on WhatsApp, stock in a notebook, bookings in a diary, costs in a shoebox. We build systems that capture it once, in Afrikaans or English, from the field, the kitchen or the front desk. We are based in Middelburg and travel to Nelspruit for discovery and rollout; the rest is remote.",
   items=["Crop planning and farm management", "Order capture from WhatsApp and email", "Stock, deliveries and proof of delivery",
          "Bookings, confirmations and reminders", "Quoting, invoicing and costing", "Practice management for accountants and advisers",
          "Document and invoice data extraction", "Dashboards and reporting"],
   band=("Who we build for in the Lowveld", "Where it pays off", [
     ("Agriculture & packhouses", "Every land on the map with its crop, inputs and programme; stock checked against the plan; printed packs per farm manager.", "agriculture"),
     ("Hospitality", "Bookings, confirmations, reminders, stock and supplier orders handled by the system so the front desk looks after guests.", "hospitality"),
     ("Distribution & retail", "Orders from WhatsApp priced, invoiced and dispatched; stock and reorder points that trigger themselves.", "logistics-distribution")]),
   steps=None,
   faq=[("Do you work with businesses in Nelspruit?", "Yes. TruNrth Intelligence builds software for businesses in Nelspruit, Mbombela, White River and the Lowveld from Middelburg, Mpumalanga. We travel for discovery and go-live and support remotely."),
        ("Do you build software for farms and packhouses?", "Yes. AgriPlan plans crops land by land on the map with seed, fertiliser and chemical programmes and checks the store against the plan. We also build order, stock and dispatch systems for packhouses and distributors."),
        ("Can you automate bookings for a lodge or restaurant?", "Yes. Booking confirmations, reminders, deposits, stock and supplier orders can all be handled by the system, connected to the channels and accounting you already use."),
        ("Is the software available in Afrikaans?", "Yes. Our systems switch between Afrikaans and English, including printed reports and WhatsApp capture.")]),
}

def local_page(slug):
    d = LOCAL[slug]; path = "/" + slug; trail = [("Home", "/"), (d["crumb"], path)]
    items = "".join(f'<li>{esc(x)}</li>' for x in d["items"])
    eb, bh2, pts = d["band"]
    pl = "".join(f'<li class="reveal{DELAYS[i % 3]}"><h3>{esc(a)}</h3><p>{esc(b)}</p>' + (f'<a class="link-arrow" href="/industries/{ln}">Software for this industry</a>' if ln else "") + '</li>' for i, (a, b, ln) in enumerate(pts))
    steps = ""
    if d["steps"]:
        st, sl = d["steps"]
        sli = "".join(f'<li class="reveal{DELAYS[i % 3]}"><span class="p-num">{i + 1:02d}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(sl))
        steps = f"""
<section class="band" id="how" aria-labelledby="how-title">
  <p class="eyebrow reveal">{esc(st)}</p>
  <h2 class="h2 reveal d1" id="how-title">{esc(st)}</h2>
  <ol class="problems five">{sli}</ol>
  <p class="band-more reveal"><a class="link-arrow" href="/how-it-works">How we work, stage by stage</a></p>
</section>
"""
    schema = [ORG_NODE,
              {"@type": ["ProfessionalService", "LocalBusiness"], "@id": LB, "name": "TruNrth Intelligence", "url": SITE + "/",
               "telephone": "+27823030857", "email": "admin@trunrth.co.za", "address": ORG_NODE["address"],
               "geo": {"@type": "GeoCoordinates", "latitude": -25.7751, "longitude": 29.4645},
               "areaServed": [{"@type": "City", "name": a} for a in AREAS] + [{"@type": "State", "name": "Mpumalanga"}, {"@type": "State", "name": "Gauteng"}, {"@type": "Country", "name": "South Africa"}],
               "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "17:00"}],
               "parentOrganization": {"@id": ORG}},
              {"@type": "Service", "@id": SITE + path + "#service", "name": d["h1"], "serviceType": d["service"], "description": d["lead"], "provider": {"@id": LB},
               "areaServed": [{"@type": "State", "name": "Mpumalanga"}, {"@type": "Country", "name": "South Africa"}], "url": SITE + path},
              {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": d["title"], "isPartOf": {"@id": SITE + "/#website"},
               "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "inLanguage": "en-ZA", "dateModified": UPDATED[0]},
              crumbs_schema(path, trail), faq_schema(d["faq"], path)]
    areas = "".join(f"<li>{esc(a)}</li>" for a in AREAS)
    body = f"""{nav("")}
<main id="main">
<section class="subhero ind" data-nav="dark">
  <div class="subhero-text">
    {crumbs_html(trail)}
    <p class="eyebrow">{esc(d["eyebrow"])}</p>
    <h1 class="h1 sub-h1">{esc(d["h1"])}</h1>
    <p class="subhero-lead answer">{esc(d["lead"])}</p>
    <div class="hero-actions"><a class="btn btn-light" href="/contact" data-open-modal>Start a conversation</a><a class="text-link" href="tel:+27823030857">082 303 0857 →</a></div>
  </div>
</section>

<section class="band" aria-labelledby="what-title">
  <div class="split">
    <div><h2 class="h2 reveal" id="what-title">{esc(d["h2"])}</h2></div>
    <div class="reveal d1">
      <div class="prose"><p>{esc(d["body"])}</p></div>
      <ul class="checklist">{items}</ul>
      <p class="band-more"><a class="link-arrow" href="/systems/">See the systems we've built</a></p>
    </div>
  </div>
</section>

<section class="band dark" data-nav="dark" aria-labelledby="band-title">
  <p class="eyebrow reveal">{esc(eb)}</p>
  <h2 class="h2 reveal d1" id="band-title">{esc(bh2)}</h2>
  <ul class="local three">{pl}</ul>
</section>
{steps}
<section class="band alt" aria-labelledby="where-title">
  <div class="split">
    <div><h2 class="h2 reveal" id="where-title">Where we work</h2></div>
    <div class="reveal d1"><div class="prose"><p>{esc(WHERE_WE_WORK)}</p></div><ul class="areas">{areas}<li>Gauteng</li></ul></div>
  </div>
</section>

{faq_block(d["faq"], 'Common questions', "", updated_line()).replace('class="band alt" id="faq"', 'class="band" id="faq"')}

<section class="band alt" id="contact" aria-labelledby="contact-title">
  <div class="contact-inner">
    <div>
      <h2 class="h2 reveal" id="contact-title">Talk to someone who will tell you straight</h2>
      <p class="lead reveal d1">Tell us what is costing you time. We'll tell you honestly whether it can be fixed, and roughly what it would take.</p>
      <a class="btn btn-dark reveal d2" href="/contact" data-open-modal>Let's Talk</a>
    </div>
    <div class="reveal d2"><p class="contact-h">Email</p><p class="contact-l"><a href="mailto:admin@trunrth.co.za">admin@trunrth.co.za</a></p></div>
    <div class="reveal d3"><p class="contact-h">Phone</p><p class="contact-l"><a href="tel:+27823030857">082 303 0857</a></p><p class="contact-note">Mon–Fri, 09:00–17:00</p></div>
  </div>
</section>
</main>
"""
    return head(d["title"], d["desc"], path, schema, geo=True, og_title=d["h1"] + " | TruNrth Intelligence") + body + tail()

# ───────────────────────── demo link rewriting ─────────────────────────
LIVE_ONLY = ("/blog/", "/privacy", "/paia", "/legal")
def to_demo(page_html, depth):
    up = "../" * depth
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if url.startswith(LIVE_ONLY):
            return f'{attr}="#" data-soon="{url.strip("/")}"'
        if url == "/": return f'{attr}="{up}index.html"'
        if url.startswith("/#"): return f'{attr}="{up}index.html{url[1:]}"'
        if url.endswith("/"): return f'{attr}="{up}{url[1:]}index.html"'
        if re.match(r"^/[a-z/-]+$", url): return f'{attr}="{up}{url[1:]}.html"'
        if url.startswith("/assets/"): return f'{attr}="{up}{url[1:]}"'
        if url.startswith("/") and not url.startswith("//"): return f'{attr}="{up}{url[1:]}"'
        return m.group(0)
    out = re.sub(r'\b(href|src|poster)="(/[^"]*)"', fix, page_html)
    out = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + m.group(1).replace("/assets/", up + "assets/") + '"', out)
    out = out.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">')
    toast = '''<div id="soon" role="status" style="position:fixed;left:50%;bottom:2rem;transform:translate(-50%,20px);z-index:9999;background:#17130F;color:#F0EDE6;font:300 .9rem Outfit,sans-serif;padding:1rem 1.4rem;border-radius:100px;box-shadow:0 20px 50px rgba(0,0,0,.3);opacity:0;pointer-events:none;transition:opacity .3s,transform .3s;max-width:90vw;text-align:center"></div>
<script>(function(){var t=document.getElementById('soon'),h;document.addEventListener('click',function(e){var a=e.target.closest('[data-soon]');if(!a)return;e.preventDefault();t.innerHTML='Demo: <b style="font-weight:500">/'+a.getAttribute('data-soon')+'</b> is on the live site and carries over unchanged.';t.style.opacity=1;t.style.transform='translate(-50%,0)';clearTimeout(h);h=setTimeout(function(){t.style.opacity=0;t.style.transform='translate(-50%,20px)';},3200);});})();</script>
</body>'''
    return out.replace("</body>", toast, 1)

# ───────────────────────── build ─────────────────────────
pages = {"index.html": home_page()}
for k in SYS_ORDER: pages[f"systems/{k}.html"] = system_page(k)
for k in IND_ORDER: pages[f"industries/{k}.html"] = industry_page(k)
pages["systems/index.html"] = index_systems()
pages["industries/index.html"] = index_industries()
pages["how-it-works.html"] = how_page()
pages["about.html"] = about_page()
pages["contact.html"] = contact_page()
for slug in LOCAL: pages[slug + ".html"] = local_page(slug)

for flavour in ("site", "demo"):
    root = os.path.join(OUT, flavour)
    if os.path.isdir(os.path.join(root, "assets")): shutil.rmtree(os.path.join(root, "assets"))
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(root, "assets"), ignore=shutil.ignore_patterns("video"))  # no videos on the site: screenshots + copy load fast on phones
    for rel, h in pages.items():
        p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(h if flavour == "site" else to_demo(h, rel.count("/")))

urls = ["/", "/systems/", "/industries/", "/how-it-works", "/about", "/contact", "/software-development-middelburg", "/business-automation-mpumalanga"] + [f"/systems/{k}" for k in SYS_ORDER] + [f"/industries/{k}" for k in IND_ORDER]
print("pages:", len(pages))
open(os.path.join(OUT, "new-urls.txt"), "w").write("\n".join(SITE + u for u in urls) + "\n")
