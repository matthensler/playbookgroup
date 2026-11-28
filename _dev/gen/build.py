#!/usr/bin/env python3
"""Static site generator for playbookgroup.net. Usage: python3 build.py [--staging] [--out DIR]"""
import json, os, sys, shutil, datetime, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from services import SERVICES
from industries import INDUSTRIES
from cases import CASES, CASE_BY_ID, FILTERS
from tools_content import TOOLS, TOOL_BY_SLUG
from insights import INSIGHTS

BASE = 'https://playbookgroup.net'
STAGING = '--staging' in sys.argv
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')  # repo root (GitHub Pages serves it)
TODAY = datetime.date.today().isoformat()
EMAIL = 'hello@playbookgroup.net'
LINKEDIN = None  # Set to the Playbook company LinkedIn URL when confirmed.
SVC = {s['slug']: s for s in SERVICES}
IND = {i['slug']: i for i in INDUSTRIES}
INS = {i['slug']: i for i in INSIGHTS}
PAGES = []  # (path, priority) for sitemap
INDEXNOW_KEY = 'd05d1e11785cf33908005fbac6f2763a'  # IndexNow key; file /<key>.txt is generated at the site root
ASSET_V = '3'

def e(s): return html.escape(s, quote=True)
def h1(parts, cls=''):
    a, b = parts
    return f'<h1{" class=" + chr(34) + cls + chr(34) if cls else ""}>{a} <span class="pink">{b}</span></h1>'

ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": BASE + "/#org", "name": "Playbook Group", "alternateName": "Playbook",
       "url": BASE + "/", "logo": BASE + "/assets/images/playbook-logo.png", "email": EMAIL,
       "description": "Strategic marketing consulting firm providing marketing strategy, fractional CMO services, marketing planning and audits for CEOs, founders and growing companies.",
       "areaServed": {"@type": "Country", "name": "United States"},
       "knowsAbout": ["Marketing strategy", "Fractional CMO", "Marketing planning", "Marketing audit", "Brand strategy", "Go-to-market strategy", "Demand generation"]}

def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": html.unescape(n), "item": BASE + p} for i, (n, p) in enumerate(items)]}

def faq_ld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

NAV = [('Services', '/services/'), ('Industries', '/industries/'), ('Tools', '/tools/'), ('Results', '/results/'), ('About', '/about/')]

def header(path):
    links = ''.join(f'<li><a href="{u}"{" aria-current=page" if path.startswith(u) else ""}>{n}</a></li>' for n, u in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap nav">
<a class="logo" href="/" aria-label="Playbook home"><img src="/assets/images/playbook-logo.png" alt="Playbook" width="170" height="34"></a>
<input type="checkbox" id="nav-toggle" class="nav-toggle" aria-hidden="true" tabindex="-1">
<label for="nav-toggle" class="nav-burger" aria-label="Menu"><span></span></label>
<ul class="nav-links">{links}<li><a class="btn btn-white" href="/contact/">Talk to Us</a></li></ul>
</div></header>'''

def footer():
    svc = ''.join(f'<li><a href="/services/{s}/">{SVC[s]["short"]}</a></li>' for s in ['marketing-strategy', 'fractional-cmo', 'marketing-audit', 'marketing-planning', 'brand-strategy', 'go-to-market-strategy'])
    ind = ''.join(f'<li><a href="/industries/{s}/">{IND[s]["name"]}</a></li>' for s in ['b2b', 'growth-stage', 'mid-market', 'food-beverage', 'legal', 'technology'])
    tls = ''.join(f'<li><a href="/tools/{t["slug"]}/">{t["short"]}</a></li>' for t in TOOLS)
    li = f'<li><a href="{LINKEDIN}" rel="noopener">LinkedIn</a></li>' if LINKEDIN else ''
    return f'''<footer class="site-footer"><div class="wrap">
<div class="foot">
<div><img src="/assets/images/playbook-logo.png" alt="Playbook" width="150" height="30" loading="lazy" style="height:30px;width:auto"><p class="tag">Strategic marketing leadership for CEOs, founders and growing companies.</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h4>Services</h4><ul>{svc}<li><a href="/services/">All services →</a></li></ul></div>
<div><h4>Industries</h4><ul>{ind}<li><a href="/industries/">All industries →</a></li></ul></div>
<div><h4>Free tools</h4><ul>{tls}<li><a href="/tools/">All tools →</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="/about/">About</a></li><li><a href="/our-approach/">Our approach</a></li><li><a href="/results/">Results</a></li><li><a href="/insights/">Insights</a></li><li><a href="/our-network/">Our network</a></li><li><a href="/contact/">Contact</a></li>{li}</ul></div>
</div>
<div class="foot-base"><span>© {datetime.date.today().year} Playbook Group. All rights reserved.</span><span><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></span></div>
</div></footer>'''

def cta(h=('Thirty minutes.', 'A clearer next move.')):
    return f'''<section class="dark cta"><div class="wrap"><h2>{h[0]} <span class="pink">{h[1]}</span></h2>
<div class="btn-row"><a class="btn btn-pink" href="/contact/">Book a Strategy Call →</a><span class="note">No pitch. Just an honest conversation.</span></div></div></section>'''

def crumbs(items):
    lis = ''.join(f'<li><a href="{p}">{n}</a></li>' if i < len(items) - 1 else f'<li aria-current="page">{n}</li>' for i, (n, p) in enumerate(items))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'

def page(path, title, meta, body, schema=(), priority='0.7', noindex=False, extra_js='', og_type='website', index=True):
    canonical = BASE + path
    robots = 'noindex, nofollow' if (STAGING or noindex) else 'index, follow, max-image-preview:large'
    schemas = ''.join(ld(s) for s in schema)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<!-- Google Tag Manager -->
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());
(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-TVL929JX');</script>
<!-- End Google Tag Manager -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="msvalidate.01" content="0191849F8B23D84BB5452E1415843B6C">
<title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Playbook Group"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(meta)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}/assets/images/og-default.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0D0D0D">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/dm-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_V}">
{schemas}
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-TVL929JX" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
{header(path)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/js/config.js?v={ASSET_V}" defer></script>
<script src="/assets/js/site.js?v={ASSET_V}" defer></script>
{extra_js}
</body>
</html>
'''
    dest = os.path.join(OUT, path.strip('/'), 'index.html') if path != '/404.html' else os.path.join(OUT, '404.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'w') as f:
        f.write(doc)
    if index and not noindex:
        PAGES.append((path, priority))

def hero(items, eyebrow, h, lede, buttons='', cls='h1-md'):
    return f'''<section class="dark page-hero"><div class="wrap">{crumbs(items) if items else ""}<p class="eyebrow">{eyebrow}</p>{h1(h, cls)}<p class="lede">{lede}</p>{('<div class="btn-row" style="margin-top:34px">' + buttons + '</div>') if buttons else ''}</div></section>'''

STEPS = [('Discovery', 'We learn your business, your goals and what’s been tried before.'), ('Research', 'Market, competitor and audience research to ground every decision.'),
         ('Strategy Build', 'We write the Playbook: positioning, initiatives, plan and KPIs.'), ('Activation', 'We walk your team through it and set up the first moves.')]
CHAPTERS = [('Goals &amp; Positioning', 'Where you are, where you want to be, and the position you can own in your market.', ['Business and marketing goals', 'Audience and persona definition', 'Positioning and core messaging']),
            ('Strategic Initiatives', 'The handful of big bets that move the goals — prioritized, so the team knows what comes first.', ['Prioritized initiatives', 'Channel roles and mix', 'Resourcing and budget guidance']),
            ('Tactical Execution Plan', 'What happens week by week. Owners, timing and deliverables your team can pick up on day one.', ['Quarter-by-quarter roadmap', 'Campaign and content plan', 'Owners for every task']),
            ('KPIs &amp; Measurement', 'The numbers that tell you it’s working, and the cadence for checking them.', ['KPI framework', 'Reporting dashboard spec', 'Review rhythm'])]
PATHS = [('Execution Retainer', 'We run the plan alongside you.', 'Our team executes the Playbook with you, month to month, against the KPIs we set together.', ['Dedicated strategist and specialists', 'Monthly reporting against Playbook KPIs', 'Quarterly plan refresh']),
         ('Team Handoff', 'Your team runs it. We make sure they can.', 'We train your in-house team on the Playbook so they can run it confidently without us.', ['Working sessions with your team', 'Templates and briefs for every initiative', 'Thirty days of follow-up support']),
         ('Advisory Retainer', 'A senior partner on call.', 'Ongoing strategic counsel for leaders who want a second brain on big decisions.', ['Monthly strategy sessions', 'On-demand review of plans and work', 'Annual Playbook update'])]
DIAG = [('We’re busy, but it’s scattered.', 'Plenty of activity.', 'No direction.', 'Marketing Playbook', 'A full strategic document — positioning, initiatives, a tactical plan and KPIs — so every effort points the same way.', '/services/marketing-strategy/', 'See the Playbook'),
        ('One channel just isn’t working.', 'One channel.', 'Zero traction.', 'Project Playbook', 'A focused Playbook for a single channel: persona, messaging, search, social, PR or influencer. Fast, specific, actionable.', '/our-approach/#project-playbooks', 'See Project Playbooks'),
        ('We have a plan. We need hands.', 'The plan exists.', 'Execution doesn’t.', 'Execution Retainer', 'We pressure-test the plan you have, then run it alongside your team with clear owners and monthly reporting.', '/our-approach/#after-the-playbook', 'See Execution')]

def steps_html(dark=False):
    return '<ol class="steps">' + ''.join(f'<li><span class="num">0{i+1}</span><div><h3>{t}</h3><p>{b}</p></div></li>' for i, (t, b) in enumerate(STEPS)) + '</ol>'

def chapters_html():
    return '<div class="chapters">' + ''.join(f'<div class="chapter"><div class="cn">0{i+1}</div><div><h3>{t}</h3><p>{b}</p></div><ul class="ticks">{"".join(f"<li>{x}</li>" for x in items)}</ul></div>' for i, (t, b, items) in enumerate(CHAPTERS)) + '</div>'

def paths_html():
    return '<div class="grid g3">' + ''.join(f'<div class="card white"><span class="k">0{i+1}</span><h3>{n}</h3><p style="font-weight:400;color:#0D0D0D;margin-bottom:10px">{s}</p><p>{b}</p><ul class="ticks" style="margin-top:16px">{"".join(f"<li>{x}</li>" for x in items)}</ul></div>' for i, (n, s, b, items) in enumerate(PATHS)) + '</div>'

def svc_card(slug, cls='card'):
    s = SVC[slug]
    return f'<a class="{cls}" href="/services/{slug}/"><h3>{s["name"]}</h3><p>{s["intro"].split(". ")[0].rstrip(".")}.</p></a>'

def tool_card(slug, dark=False):
    t = TOOL_BY_SLUG[slug]
    return f'<a class="card" href="/tools/{slug}/"><span class="k">Free tool</span><h3>{t["name"]}</h3><p>{t["intro"].split(". ")[0].rstrip(".")}.</p></a>'

def case_card(cid):
    c = CASE_BY_ID[cid]
    v, l = c['stats'][0]
    return f'<a class="card" href="/results/#{cid}"><span class="k">{c["client"]}</span><div style="font-family:Plus Jakarta Sans,sans-serif;font-weight:800;font-size:44px;letter-spacing:-.04em;color:#FF2D78;line-height:1;margin-bottom:8px">{v}</div><p>{l} · {c["product"]}</p></a>'

def faq_html(faqs):
    return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs) + '</div>'

def ticks(items): return '<ul class="ticks">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'

# ---------------------------------------------------------------- HOME
def build_home():
    tabs = ''.join(f'<button class="diag-tab" role="tab" id="diag-tab-{i}" aria-controls="diag-panel-{i}" aria-selected="{"true" if i == 0 else "false"}"><span class="n">0{i+1}</span><span class="t">{d[0]}</span></button>' for i, d in enumerate(DIAG))
    panels = ''.join(f'''<div class="diag-panel" role="tabpanel" id="diag-panel-{i}" aria-labelledby="diag-tab-{i}"{" hidden" if i else ""}>
<div><p class="read">Our read</p><h2>{d[1]}<br><span class="pink">{d[2]}</span></h2></div>
<div><p class="start">We’d start with</p><h3>{d[3]}</h3><p>{d[4]}</p><div class="btn-row"><a class="btn btn-pink" href="/contact/">Book a Strategy Call →</a><a class="btn btn-outline" href="{d[5]}">{d[6]}</a></div></div></div>''' for i, d in enumerate(DIAG))
    stats = [('12x', 'Employee advocacy ROI', 'Global B2B Tech Brand', 'global-b2b-tech-brand'), ('+50%', 'Client intake', 'Regional Law Firm', 'regional-law-firm'), ('1.3B', 'Impressions (+24% YOY)', 'National Media &amp; Entertainment Brand', 'national-media-entertainment-brand')]
    stats_html = ''.join(f'<div class="stat"><div class="v">{v}</div><div class="l">{l}</div><div class="c">{c}</div></div>' for v, l, c, _ in stats)
    services = ''.join(svc_card(s) for s in ['marketing-strategy', 'fractional-cmo', 'marketing-audit', 'marketing-planning', 'brand-strategy', 'go-to-market-strategy'])
    body = f'''<section class="dark hero"><div class="wrap">
<p class="eyebrow">Start with a diagnosis</p>
<h1>Where’s your marketing <span class="pink">right now?</span></h1>
<p class="lede">Playbook is a strategic marketing consulting firm for CEOs, founders and growing companies. We diagnose what’s really going on, write the Marketing Playbook your team works from, then help you run it.</p>
<div data-diag><div class="diag-tabs" role="tablist" aria-label="Where is your marketing right now?">{tabs}</div>{panels}</div>
</div></section>

<section><div class="wrap split">
<div><p class="eyebrow">Why it works</p><h2>We ask before <span class="pink">we answer.</span></h2><p class="lede">Every engagement starts with listening. Four steps take you from scattered effort to a plan your whole team can follow.</p><p><a class="textlink" href="/our-approach/">See our approach →</a></p></div>
<div>{steps_html()}</div></div></section>

<section class="cream sec-tight"><div class="wrap"><div class="stats">{stats_html}</div><p style="margin:30px 0 0 28px"><a class="textlink" href="/results/">See all results →</a></p></div></section>

<section><div class="wrap">
<div class="section-head"><div><p class="eyebrow">What’s in a Playbook</p><h2>Most marketing has a to-do list. <span class="pink">Yours gets a Playbook.</span></h2></div></div>
{chapters_html()}</div></section>

<section class="dark"><div class="wrap">
<div class="section-head"><div><p class="eyebrow">Free tools</p><h2>Score your marketing <span class="pink">in five minutes.</span></h2></div><a class="btn btn-pink" href="/tools/marketing-maturity-assessment/">Get your Playbook Score →</a></div>
<div class="grid g4">{"".join(tool_card(t["slug"]) for t in TOOLS if t["slug"] != "marketing-maturity-assessment")}</div>
<p style="margin-top:28px"><a class="textlink" href="/tools/">All free tools →</a></p></div></section>

<section><div class="wrap">
<div class="section-head"><div><p class="eyebrow">Services</p><h2>Senior marketing leadership, <span class="pink">where you need it.</span></h2></div><a class="textlink" href="/services/">All 16 services →</a></div>
<div class="grid g3">{services}</div></div></section>

<section class="cream" id="after-the-playbook"><div class="wrap">
<div class="section-head"><div><p class="eyebrow">After the Playbook</p><h2>A plan is only as good as <span class="pink">who runs it.</span></h2></div></div>
{paths_html()}</div></section>
{cta()}'''
    website = {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "Playbook Group", "publisher": {"@id": BASE + "/#org"}}
    page('/', 'Marketing Strategy Consulting & Fractional CMO Services | Playbook',
         'Playbook is a strategic marketing consulting firm for CEOs and founders: marketing strategy, fractional CMO services, audits and planning — written into a Playbook your team can run.',
         body, schema=[ORG, website], priority='1.0')

# ---------------------------------------------------------------- SERVICES
def build_services():
    groups = [('Strategy &amp; leadership', ['marketing-strategy', 'fractional-cmo', 'outsourced-marketing', 'marketing-audit', 'marketing-planning']),
              ('Brand &amp; growth', ['brand-strategy', 'go-to-market-strategy', 'growth-marketing', 'demand-generation', 'experiential-marketing']),
              ('Operations &amp; team', ['marketing-operations', 'marketing-technology', 'ai-marketing', 'marketing-analytics', 'marketing-team-development', 'agency-management'])]
    secs = ''.join(f'<h2 style="font-size:clamp(26px,2.6vw,36px);margin:{"0" if i == 0 else "64px"} 0 24px">{g}</h2><div class="grid g3">{"".join(svc_card(s) for s in sl)}</div>' for i, (g, sl) in enumerate(groups))
    items = [('Home', '/'), ('Services', '/services/')]
    body = hero(items, 'Services', ('Marketing consulting services', 'built around one Playbook.'),
                'Strategy first, then the leadership, planning and operations to make it real. Every service connects to the same plan, so nothing runs in isolation.',
                '<a class="btn btn-pink" href="/contact/">Book a Strategy Call →</a><a class="btn btn-outline" href="/tools/marketing-maturity-assessment/">Score your marketing</a>') + \
        f'<section><div class="wrap">{secs}</div></section>' + cta()
    page('/services/', 'Marketing Consulting Services | Strategy, Fractional CMO & More | Playbook',
         'Marketing consulting services from Playbook: strategy, fractional CMO, audits, planning, brand, go-to-market, demand generation, operations and analytics.',
         body, schema=[crumbs_ld(items)], priority='0.9')
    for s in SERVICES:
        items = [('Home', '/'), ('Services', '/services/'), (s['short'], f'/services/{s["slug"]}/')]
        t = TOOL_BY_SLUG.get(s['tool'])
        cs = [c for c in CASES if any(x in s['related'] + [s['slug']] for x in [])]
        aside = ''
        if t:
            aside += f'<a class="card" href="/tools/{t["slug"]}/" style="background:#FF2D78;color:#FFFFFF"><span class="k" style="color:#FFFFFF">Free tool</span><h3>{t["name"]}</h3><p style="color:#FFFFFF">{t["intro"].split(". ")[0]}.</p></a>'
        aside += '<div class="card"><span class="k">Related services</span>' + ''.join(f'<p style="margin:8px 0"><a class="textlink" href="/services/{r}/">{SVC[r]["name"]} →</a></p>' for r in s['related']) + '</div>'
        aside += '<div class="card"><span class="k">Talk to us</span><h3>Thirty minutes, no pitch.</h3><p style="margin-bottom:16px">Tell us where marketing stands and we’ll tell you honestly what we’d do first.</p><a class="btn btn-black" href="/contact/">Book a Strategy Call →</a></div>'
        body = hero(items, s['name'], s['h1'], s['intro'],
                    '<a class="btn btn-pink" href="/contact/">Book a Strategy Call →</a>' + (f'<a class="btn btn-outline" href="/tools/{t["slug"]}/">Try the {t["short"]}</a>' if t else '')) + f'''
<section><div class="wrap layout-aside"><div class="prose">
<h2 style="margin-top:0">What it is</h2>{s["what"]}
<h2>Signs you need it</h2>{ticks(s["signs"])}
<h2>What you get</h2>{ticks(s["gets"])}
<h2>How we work</h2>{steps_html()}
<h2>Frequently asked questions</h2>{faq_html(s["faqs"])}
</div><aside class="aside" aria-label="Related">{aside}</aside></div></section>
<section class="cream sec-tight"><div class="wrap"><div class="section-head"><div><p class="eyebrow">Proof</p><h2 style="font-size:clamp(30px,3.4vw,46px)">Results from <span class="pink">real Playbooks.</span></h2></div><a class="textlink" href="/results/">All results →</a></div>
<div class="grid g3">{"".join(case_card(c) for c in ['global-food-brand', 'regional-law-firm', 'global-b2b-tech-brand'])}</div></div></section>
{cta()}'''
        svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": s['name'], "serviceType": s['name'], "url": f'{BASE}/services/{s["slug"]}/',
                  "description": s['meta'], "provider": {"@id": BASE + "/#org"}, "areaServed": {"@type": "Country", "name": "United States"}}
        page(f'/services/{s["slug"]}/', s['title'], s['meta'], body, schema=[ORG, svc_ld, crumbs_ld(items), faq_ld(s['faqs'])], priority='0.9')

# ---------------------------------------------------------------- INDUSTRIES
def build_industries():
    items = [('Home', '/'), ('Industries', '/industries/')]
    cards = ''.join(f'<a class="card" href="/industries/{i["slug"]}/"><h3>{i["name"]}</h3><p>{i["intro"].split(". ")[0]}.</p></a>' for i in INDUSTRIES)
    body = hero(items, 'Industries', ('Senior marketing strategy', 'for the business you’re in.'),
                'We work across B2B, consumer and professional services. The method is the same — diagnosis first, then a Playbook — but every plan is built around how your buyers actually decide.') + \
        f'<section><div class="wrap"><div class="grid g3">{cards}</div></div></section>' + cta()
    page('/industries/', 'Industries We Serve | Marketing Strategy by Industry | Playbook',
         'Marketing strategy and fractional CMO services for B2B, growth-stage, mid-market, food and beverage, legal, home services, healthcare, hospitality and technology companies.',
         body, schema=[crumbs_ld(items)], priority='0.8')
    for i in INDUSTRIES:
        items = [('Home', '/'), ('Industries', '/industries/'), (i['name'], f'/industries/{i["slug"]}/')]
        net = ''
        if i.get('network'):
            n, url, txt = i['network']
            link = f' <a href="{url}" rel="noopener">Visit {n} →</a>' if url else ''
            net = f'<div class="callout" style="margin-top:40px"><p><strong>Need execution, too?</strong> {txt}{link} <a href="/our-network/">About our network</a>.</p></div>'
        cases_sec = ''
        if i['cases']:
            cases_sec = f'<section class="cream sec-tight"><div class="wrap"><div class="section-head"><div><p class="eyebrow">Proof</p><h2 style="font-size:clamp(30px,3.4vw,46px)">Relevant <span class="pink">results.</span></h2></div><a class="textlink" href="/results/">All results →</a></div><div class="grid g3">{"".join(case_card(c) for c in i["cases"])}</div></div></section>'
        body = hero(items, i['name'], i['h1'], i['intro'], '<a class="btn btn-pink" href="/contact/">Book a Strategy Call →</a><a class="btn btn-outline" href="/tools/marketing-maturity-assessment/">Get your Playbook Score</a>') + f'''
<section><div class="wrap"><div class="split">
<div><p class="eyebrow">What we see</p><h2 style="font-size:clamp(30px,3.4vw,46px)">Common challenges</h2>{ticks(i["challenges"])}</div>
<div><p class="eyebrow">How we help</p><h2 style="font-size:clamp(30px,3.4vw,46px)">Where we start</h2>{ticks(i["helps"])}</div></div>{net}</div></section>
<section class="sec-tight" style="padding-top:0"><div class="wrap"><div class="section-head"><div><p class="eyebrow">Services</p><h2 style="font-size:clamp(30px,3.4vw,46px)">Most relevant <span class="pink">services.</span></h2></div></div>
<div class="grid g4">{"".join(svc_card(s) for s in i["services"])}</div></div></section>
{cases_sec}{cta()}'''
        page(f'/industries/{i["slug"]}/', i['title'], i['meta'], body, schema=[crumbs_ld(items)], priority='0.8')

# ---------------------------------------------------------------- TOOLS
def lead_box():
    return '''<div class="leadbox" hidden><p class="lbl" style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.6);font-weight:500">Optional</p>
<h3 style="color:#FFFFFF;margin:4px 0 6px">Email me this report</h3><p>We’ll send your results and, if you’d like, a short note on what we’d do next.</p>
<form novalidate><div class="field"><label for="lb-name">Name</label><input id="lb-name" name="name" type="text" autocomplete="name"></div>
<div class="field"><label for="lb-email">Business email</label><input id="lb-email" name="email" type="email" autocomplete="email"></div>
<div class="field"><label for="lb-company">Company</label><input id="lb-company" name="company" type="text" autocomplete="organization"></div>
<div class="hp" aria-hidden="true"><label>Leave blank<input name="company_website_hp" tabindex="-1" autocomplete="off"></label></div>
<label class="consent"><input type="checkbox" name="consent_contact" value="yes"> Email me this report and contact me about it. See our <a href="/privacy/" style="color:#FF6FA3">privacy notice</a>.</label>
<label class="consent"><input type="checkbox" name="consent_marketing" value="yes"> Also send me occasional Playbook insights (optional).</label>
<button type="submit" class="btn btn-pink" style="margin-top:8px">Send my report →</button><p class="formmsg" role="status" aria-live="polite"></p></form></div>'''

def build_tools():
    items = [('Home', '/'), ('Tools', '/tools/')]
    cards = ''.join(f'<a class="card" href="/tools/{t["slug"]}/"><span class="k">Free tool</span><h3>{t["name"]}</h3><p>{t["intro"].split(". ")[0]}.</p></a>' for t in TOOLS)
    body = hero(items, 'Free tools', ('Free marketing tools', 'for CEOs and founders.'),
                'Calculators and assessments that show their working. Get results instantly — no email required — with the methodology published on every page.',
                '<a class="btn btn-pink" href="/tools/marketing-maturity-assessment/">Get your Playbook Score →</a>') + \
        f'<section><div class="wrap"><div class="grid g3">{cards}</div><p class="muted" style="margin-top:36px">More planning tools — ROI, customer acquisition cost, lifetime value, team cost and more — are in development.</p></div></section>' + cta()
    page('/tools/', 'Free Marketing Tools & Calculators | Playbook',
         'Free marketing calculators and assessments: marketing budget calculator, Marketing Playbook Score, fractional CMO cost calculator, growth calculator and 90-day Playbook builder.',
         body, schema=[crumbs_ld(items)], priority='0.9')
    for t in TOOLS:
        items = [('Home', '/'), ('Tools', '/tools/'), (t['short'], f'/tools/{t["slug"]}/')]
        ex = '<button type="button" class="btn btn-outline" data-example>Load example</button>' if t['example_btn'] else ''
        rel_svc = ''.join(f'<p style="margin:8px 0"><a class="textlink" href="/services/{s}/">{SVC[s]["name"]} →</a></p>' for s in t['services'])
        rel_ins = f'<p style="margin:8px 0"><a class="textlink" href="/insights/{t["insight"]}/">{INS[t["insight"]]["h1"]} →</a></p>' if t.get('insight') else ''
        wide = t['slug'] in ('marketing-maturity-assessment', 'marketing-playbook-builder')
        grid_style = ' style="grid-template-columns:1fr"' if wide else ''
        body = hero(items, 'Free tool', t['h1'], t['intro']) + f'''
<section class="sec-tight"><div class="wrap">
<div class="tool" data-tool="{t["slug"]}"><div class="tool-grid"{grid_style}>
<form class="tool-form" novalidate>{t["form"]}<p class="err" role="alert" aria-live="assertive"></p><div class="btn-row"><button type="submit" class="btn btn-pink">{t["cta_label"]} →</button>{ex}</div>
<noscript><p class="noscript-note" style="margin-top:16px">This calculator needs JavaScript. The full method and a worked example are below so you can run the numbers yourself.</p></noscript></form>
<div class="result" aria-live="polite"><div class="result-body"><div class="lbl">Your results</div><p class="empty" style="margin-top:10px">Fill in the form and your results will appear here instantly. No email required.</p></div>{lead_box()}</div>
</div></div></div></section>
<section style="padding-top:40px"><div class="wrap layout-aside"><div class="prose">{t["method"]}<h2>Frequently asked questions</h2>{faq_html(t["faqs"])}</div>
<aside class="aside"><div class="card"><span class="k">Related services</span>{rel_svc}{rel_ins}</div>
<div class="card"><span class="k">More free tools</span>{"".join(f'<p style="margin:8px 0"><a class="textlink" href="/tools/{x}/">{TOOL_BY_SLUG[x]["name"]} →</a></p>' for x in t["tools"])}</div>
<div class="card"><span class="k">Want a second opinion?</span><h3>Talk it through with us.</h3><p style="margin-bottom:16px">Thirty minutes on your numbers, no pitch.</p><a class="btn btn-black" href="/contact/">Book a Strategy Call →</a></div></aside></div></section>
{cta()}'''
        app = {"@context": "https://schema.org", "@type": "WebApplication", "name": t['name'], "url": f'{BASE}/tools/{t["slug"]}/', "applicationCategory": "BusinessApplication",
               "operatingSystem": "Any (web browser)", "description": t['meta'], "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "provider": {"@id": BASE + "/#org"}}
        page(f'/tools/{t["slug"]}/', t['title'], t['meta'], body, schema=[ORG, app, crumbs_ld(items), faq_ld(t['faqs'])], priority='0.9',
             extra_js=f'<script src="/assets/js/tools.js?v={ASSET_V}" defer></script>')

# ---------------------------------------------------------------- RESULTS
def build_results():
    items = [('Home', '/'), ('Results', '/results/')]
    fl = ''.join(f'<button type="button" class="filter" data-filter="{i}" aria-pressed="{"true" if i == 0 else "false"}"><span class="n">{len(CASES) if i == 0 else sum(1 for c in CASES if i in c["k"])} stories</span><span class="t">{f}</span></button>' for i, f in enumerate(FILTERS))
    cs = ''
    for c in CASES:
        cs += f'''<article class="case" id="{c["id"]}" data-k="{" ".join(map(str, c["k"]))}">
<div><p class="client">{c["client"]}</p><h2>{c["a"]} <span class="pink">{c["b"]}</span></h2><p class="product">{c["product"]}</p><p>{c["body"]}</p>{ticks(c["bullets"])}</div>
<div><div class="statgrid">{"".join(f'<div><div class="v">{v}</div><div class="l">{l}</div></div>' for v, l in c["stats"])}</div></div></article>'''
    body = f'''<section class="dark page-hero"><div class="wrap">{crumbs(items)}<p class="eyebrow">Case studies</p>
<h1>Same problems as yours. <span class="pink">Different endings.</span></h1>
<p class="lede">From global food brands to law firms to billion-dollar B2B tech — we’ve built Playbooks across industries. Client names are withheld to protect confidentiality.</p>
<p style="margin-top:46px;font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:500">Find the one that sounds like you</p>
<div class="filters" role="group" aria-label="Filter case studies">{fl}</div><p id="filter-status" class="hp" role="status" aria-live="polite"></p></div></section>
<section><div class="wrap">{cs}</div></section>
{cta(("Your story starts", "with one call."))}'''
    page('/results/', 'Marketing Case Studies & Results | Playbook',
         'Marketing strategy case studies: how Playbook helped a global food brand, a regional law firm, a B2B tech company and national consumer and media brands grow.',
         body, schema=[crumbs_ld(items)], priority='0.8')

# ---------------------------------------------------------------- INSIGHTS
def build_insights():
    items = [('Home', '/'), ('Insights', '/insights/')]
    cards = ''.join(f'<a class="card" href="/insights/{i["slug"]}/"><span class="k">{i["read"]}</span><h3>{i["h1"]}</h3><p>{i["dek"]}</p></a>' for i in INSIGHTS)
    body = hero(items, 'Insights', ('Straight answers', 'to marketing leadership questions.'),
                'Practical guides for CEOs and founders on budgets, leadership, planning and measurement — with the method shown, not just the conclusion.') + \
        f'<section><div class="wrap"><div class="grid g3">{cards}</div></div></section>' + cta()
    page('/insights/', 'Marketing Strategy Insights for CEOs & Founders | Playbook',
         'Practical marketing leadership guides: marketing budgets, fractional CMOs, planning, audits and measurement, from the strategists at Playbook.',
         body, schema=[crumbs_ld(items)], priority='0.7')
    for a in INSIGHTS:
        items = [('Home', '/'), ('Insights', '/insights/'), (a['h1'], f'/insights/{a["slug"]}/')]
        t = TOOL_BY_SLUG[a['tool']]
        body = f'''<section class="dark page-hero"><div class="wrap narrow" style="max-width:1100px">{crumbs(items)}<p class="eyebrow">Insights</p><h1 class="h1-md">{a["h1"]}</h1><p class="lede">{a["dek"]}</p>
<p class="byline">By the Playbook strategy team · Published <time datetime="{a["published"]}">{fmt_date(a["published"])}</time> · Reviewed <time datetime="{a["reviewed"]}">{fmt_date(a["reviewed"])}</time> · {a["read"]}</p></div></section>
<section style="padding-top:72px"><div class="wrap layout-aside"><article class="prose">
<div class="callout"><p><strong>Short answer:</strong> {a["answer"]}</p></div>{a["body"]}
<h2>Frequently asked questions</h2>{faq_html(a["faqs"])}</article>
<aside class="aside"><a class="card" href="/tools/{t["slug"]}/" style="background:#FF2D78;color:#FFFFFF"><span class="k" style="color:#FFFFFF">Free tool</span><h3>{t["name"]}</h3><p style="color:#FFFFFF">{t["intro"].split(". ")[0]}.</p></a>
<div class="card"><span class="k">Related services</span>{"".join(f'<p style="margin:8px 0"><a class="textlink" href="/services/{s}/">{SVC[s]["name"]} →</a></p>' for s in a["services"])}</div></aside></div></section>
{cta()}'''
        art = {"@context": "https://schema.org", "@type": "Article", "headline": a['h1'], "description": a['meta'], "datePublished": a['published'], "dateModified": a['reviewed'],
               "author": {"@type": "Organization", "name": "Playbook Group", "url": BASE + "/"}, "publisher": {"@id": BASE + "/#org"},
               "mainEntityOfPage": f'{BASE}/insights/{a["slug"]}/', "image": BASE + "/assets/images/og-default.png"}
        page(f'/insights/{a["slug"]}/', a['title'], a['meta'], body, schema=[ORG, art, crumbs_ld(items), faq_ld(a['faqs'])], priority='0.7', og_type='article')

def fmt_date(d):
    return datetime.date.fromisoformat(d).strftime('%B %-d, %Y')

# ---------------------------------------------------------------- CORE
def build_core():
    # About
    items = [('Home', '/'), ('About', '/about/')]
    principles = [('Diagnosis before prescription', 'We don’t recommend anything until we understand the business, the buyers and what has already been tried.'),
                  ('Strategy you can use', 'A Playbook is written for the people who run it: clear priorities, named owners and numbers that show whether it’s working.'),
                  ('Senior people, plainly spoken', 'You work with experienced strategists who tell you what they think, including when the answer is to do less.'),
                  ('Stay for the hard part', 'Plans fail in execution. We stay on to run it, train your team or advise, depending on what you need.')]
    body = hero(items, 'About Playbook', ('Your marketing', 'strategy partner.'),
                'Playbook is a strategic marketing consulting firm. We work with CEOs, founders and leadership teams at growth-stage, mid-market, PE-backed and established companies that need senior marketing leadership — and a plan their team can actually run.') + f'''
<section><div class="wrap split"><div><p class="eyebrow">What we do</p><h2>Strategy first. <span class="pink">Then everything else.</span></h2></div>
<div class="prose"><p>Most companies we meet aren’t short of marketing activity. They’re short of direction: a shared view of who they’re for, what matters most this year, and how they’ll know it’s working.</p>
<p>We fix that by writing a <a href="/our-approach/">Marketing Playbook</a> — positioning, strategic initiatives, a tactical plan and KPIs — and then helping you run it, whether through <a href="/services/fractional-cmo/">fractional CMO leadership</a>, an execution retainer or training your team to take it from there.</p>
<p>Our work spans <a href="/services/">sixteen services</a> across strategy, brand, growth and operations, for companies in <a href="/industries/">B2B, consumer and professional services</a> across the United States.</p></div></div></section>
<section class="cream"><div class="wrap"><p class="eyebrow">What we believe</p><h2 style="margin-bottom:44px">Four things that <span class="pink">shape every engagement.</span></h2>
<div class="grid g4">{"".join(f'<div class="card white"><span class="k">0{i+1}</span><h3>{t}</h3><p>{b}</p></div>' for i, (t, b) in enumerate(principles))}</div></div></section>
<section><div class="wrap split"><div><p class="eyebrow">Our network</p><h2>Specialists when <span class="pink">you need depth.</span></h2></div>
<div><p class="lede">Playbook leads the strategy. For specialist execution in law firm marketing, home services lead generation, medical marketing and experiential events, we work with related firms in our network.</p><p><a class="textlink" href="/our-network/">Meet our network →</a></p></div></div></section>
{cta()}'''
    page('/about/', 'About Playbook | Strategic Marketing Consulting Firm', 'Playbook is a strategic marketing consulting firm for CEOs, founders and growing companies, providing marketing strategy, fractional CMO leadership and planning.',
         body, schema=[ORG, crumbs_ld(items)], priority='0.8')

    # Approach
    items = [('Home', '/'), ('Our approach', '/our-approach/')]
    projects = [('Persona Playbook', 'Who you sell to, how they decide and what they need to hear.'), ('Messaging Playbook', 'Positioning, value propositions and proof points by audience.'),
                ('Search Playbook', 'SEO, paid search and visibility in AI-driven search.'), ('Social Playbook', 'Voice, content pillars, cadence and platform strategy.'),
                ('PR Playbook', 'Story angles, media targets and a PR program.'), ('Influencer Playbook', 'Tier strategy, vetting, briefs, contracting and measurement.')]
    body = hero(items, 'Our approach', ('Diagnosis first.', 'Prescription second.'),
                'Every engagement follows the same discipline: understand the business before recommending anything, write it down so the team can run it, then stay to make it work.') + f'''
<section><div class="wrap split"><div><p class="eyebrow">How we write it</p><h2>Four steps from <span class="pink">scattered to aligned.</span></h2><p class="lede">A Marketing Playbook typically takes six to ten weeks, depending on research depth and the number of stakeholders.</p></div><div>{steps_html()}</div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="section-head"><div><p class="eyebrow">The Marketing Playbook</p><h2>Four chapters. <span class="pink">One plan.</span></h2></div></div>{chapters_html()}</div></section>
<section class="dark" id="project-playbooks"><div class="wrap"><div class="section-head"><div><p class="eyebrow">Project Playbooks</p><h2>When one channel <span class="pink">needs fixing.</span></h2></div><p class="lede" style="max-width:460px">Focused Playbooks for a single channel or problem — fast, specific and actionable.</p></div>
<div class="grid g3">{"".join(f'<div class="card"><h3>{t}</h3><p>{b}</p></div>' for t, b in projects)}</div></div></section>
<section class="cream" id="after-the-playbook"><div class="wrap"><div class="section-head"><div><p class="eyebrow">After the Playbook</p><h2>Three ways to <span class="pink">put it to work.</span></h2></div></div>{paths_html()}</div></section>
{cta()}'''
    page('/our-approach/', 'Our Approach: How We Build Your Marketing Playbook | Playbook',
         'How Playbook works: discovery, research, strategy build and activation — a four-chapter Marketing Playbook, focused Project Playbooks and three ways to execute.',
         body, schema=[crumbs_ld(items)], priority='0.8')

    # Network
    items = [('Home', '/'), ('Our network', '/our-network/')]
    net = [('Legal Marketing Firm', 'https://legalmarketingfirm.net/', 'Law firm marketing execution: search, paid media, content and intake-focused campaigns for law firms.', '/industries/legal/'),
           ('Home Services Marketing Firm', None, 'Lead generation and campaign execution for home services companies and contractors.', '/industries/home-services/'),
           ('Med Marketing', None, 'Medical and wellness marketing for practices and healthcare organizations.', '/industries/healthcare/'),
           ('Hop To It Events', 'https://hoptoit.events/', 'Experiential marketing, live events and brand activations across U.S. markets.', '/services/experiential-marketing/')]
    cards = ''.join(f'''<div class="card white"><h3>{n}</h3><p style="margin-bottom:18px">{d}</p>{f'<p style="margin:6px 0"><a class="textlink" href="{u}" rel="noopener">Visit {n} →</a></p>' if u else '<p style="margin:6px 0;font-size:14px;color:#777">Website coming soon</p>'}<p style="margin:6px 0"><a class="textlink" href="{r}">How Playbook helps →</a></p></div>''' for n, u, d, r in net)
    body = hero(items, 'Our network', ('Strategy from Playbook.', 'Specialists when you need them.'),
                'Playbook leads senior strategy. For deep, day-to-day execution in specific sectors, we work with related firms that share our standards.') + f'''
<section><div class="wrap"><div class="grid g2">{cards}</div>
<div class="callout" style="margin-top:48px;max-width:860px"><p><strong>How the relationship works.</strong> Playbook and the firms above are related businesses. We recommend a network firm only where it fits your needs, and we never pass your details to another firm without telling you and getting your permission first. You are always free to choose any partner.</p></div></div></section>
{cta()}'''
    page('/our-network/', 'Our Network: Specialist Marketing Partners | Playbook',
         'Playbook’s network of related specialist firms: law firm marketing, home services lead generation, medical marketing and experiential events.',
         body, schema=[crumbs_ld(items)], priority='0.6')

    # Contact
    items = [('Home', '/'), ('Contact', '/contact/')]
    opt = lambda xs: ''.join(f'<option>{x}</option>' for x in xs)
    body = hero(items, 'Contact', ('Thirty minutes.', 'A clearer next move.'),
                'Tell us where your marketing stands. We’ll reply within one business day to set up a strategy call — no pitch, just an honest conversation about what we’d do first.') + f'''
<section><div class="wrap layout-aside"><form id="contact-form" class="tool" novalidate style="margin:0">
<div class="grid g2" style="gap:0 20px">
<div class="field"><label for="c-name">Name *</label><input id="c-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label for="c-email">Business email *</label><input id="c-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="c-title">Title</label><input id="c-title" name="title" type="text" autocomplete="organization-title"></div>
<div class="field"><label for="c-phone">Phone (optional)</label><input id="c-phone" name="phone" type="tel" autocomplete="tel"></div>
<div class="field"><label for="c-company">Company</label><input id="c-company" name="company" type="text" autocomplete="organization"></div>
<div class="field"><label for="c-website">Website</label><input id="c-website" name="website" type="text" inputmode="url" placeholder="example.com"></div>
<div class="field"><label for="c-industry">Industry</label><select id="c-industry" name="industry"><option value="">Choose…</option>{opt([i["name"] for i in INDUSTRIES] + ["Other"])}</select></div>
<div class="field"><label for="c-revenue">Annual revenue</label><select id="c-revenue" name="revenue_range"><option value="">Choose…</option>{opt(["Under $1M", "$1M–$5M", "$5M–$20M", "$20M–$100M", "$100M+", "Prefer not to say"])}</select></div>
</div>
<div class="field"><label for="c-objective">What would you like help with?</label><textarea id="c-objective" name="objective" placeholder="Where is your marketing right now, and what needs to change?"></textarea></div>
<div class="hp" aria-hidden="true"><label>Leave blank<input name="company_website_hp" tabindex="-1" autocomplete="off"></label></div>
<label class="consent"><input type="checkbox" name="consent_contact" value="yes"> Contact me about this enquiry. See our <a href="/privacy/">privacy notice</a>. *</label>
<label class="consent"><input type="checkbox" name="consent_marketing" value="yes"> Also send me occasional Playbook insights (optional).</label>
<button type="submit" class="btn btn-pink" style="margin-top:12px">Request a strategy call →</button><p class="formmsg" role="status" aria-live="polite"></p>
<noscript><p class="noscript-note">This form needs JavaScript. Email us at <a href="mailto:{EMAIL}">{EMAIL}</a> instead.</p></noscript>
</form>
<aside class="aside"><div class="card"><span class="k">Email</span><p><a class="textlink" href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div class="card"><span class="k">Before we talk</span><h3>Get your Playbook Score</h3><p style="margin-bottom:14px">Five minutes, eighteen questions. Bring your results to the call.</p><a class="btn btn-black" href="/tools/marketing-maturity-assessment/">Start the assessment →</a></div>
<div class="card"><span class="k">What happens next</span>{ticks(["We reply within one business day", "A 30-minute call with a senior strategist", "An honest view of what we’d do first"])}</div></aside></div></section>'''
    page('/contact/', 'Contact Playbook | Book a Strategy Call', 'Book a 30-minute strategy call with Playbook. Tell us where your marketing stands and get an honest view of what to do first.',
         body, schema=[crumbs_ld(items)], priority='0.8')

    # Privacy & Terms
    items = [('Home', '/'), ('Privacy', '/privacy/')]
    priv = f'''<section style="padding-top:72px"><div class="wrap"><div class="prose">
<p class="byline">Last updated <time datetime="{TODAY}">{fmt_date(TODAY)}</time></p>
<p>This notice explains what information Playbook Group (“Playbook”, “we”) collects through this website, how we use it and the choices you have.</p>
<h2>Information you give us</h2><p>When you submit the contact form or request a tool report, we collect the details you enter — such as your name, business email, phone number, title, company, website, industry, revenue range and message — plus, for tool reports, the inputs and results of the tool you used. We also record the page you submitted from, campaign (UTM) parameters, the time of submission and your consent choices.</p>
<p>Tool results are calculated in your browser. Nothing you type into a tool is sent to us unless you choose to request an emailed report.</p>
<h2>How we use it</h2><ul><li>To reply to your enquiry and send any report you requested.</li><li>To follow up about your enquiry, if you agreed to that.</li><li>To send occasional insights, only if you opted in separately. You can unsubscribe at any time.</li><li>To understand which pages and tools are useful, using aggregated analytics.</li></ul>
<h2>Sharing with our network</h2><p>Playbook is related to other specialist firms listed on our <a href="/our-network/">network page</a>. We will not share your details with any of them unless we tell you first and you agree.</p>
<h2>Analytics and cookies</h2><p>We use Google Analytics 4 to measure site usage, including whether tools are started and completed. We do not send names, email addresses or the financial figures you enter into tools to analytics. You can block analytics cookies through your browser settings or with Google’s opt-out add-on.</p>
<h2>Where data is stored and for how long</h2><p>Form submissions are stored in access-restricted Google Workspace systems. We keep enquiry data for as long as needed to respond and follow up, and review and delete inactive records periodically.</p>
<h2>Your choices and rights</h2><p>You can ask us to access, correct or delete your information, or to stop contacting you, by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>. Depending on where you live — for example, California — you may have additional rights under applicable law. We do not sell personal information.</p>
<h2>Contact</h2><p>Questions about this notice: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div></div></section>'''
    page('/privacy/', 'Privacy Notice | Playbook', 'How Playbook Group collects, uses and protects information submitted through playbookgroup.net.',
         hero(items, 'Legal', ('Privacy', 'notice.'), 'What we collect, why, and the choices you have.') + priv, schema=[crumbs_ld(items)], priority='0.3')
    items = [('Home', '/'), ('Terms', '/terms/')]
    terms = f'''<section style="padding-top:72px"><div class="wrap"><div class="prose">
<p class="byline">Last updated <time datetime="{TODAY}">{fmt_date(TODAY)}</time></p>
<h2>Use of this website</h2><p>This website is provided by Playbook Group for general information about our services. By using it you agree to these terms.</p>
<h2>Tools and content are for information only</h2><p>Our calculators, assessments and articles provide illustrative estimates and general guidance based on the inputs you provide and the published assumptions on each page. They are not financial, legal or professional advice, and results are not guarantees of performance. Make decisions based on your own circumstances and, where appropriate, professional advice.</p>
<h2>Case studies</h2><p>Client results describe specific past engagements. Results vary and past performance does not guarantee future outcomes. Client names are withheld for confidentiality.</p>
<h2>Intellectual property</h2><p>The content, design and tools on this site belong to Playbook Group. You may use tool outputs for your own business planning. Please don’t copy or republish site content without permission.</p>
<h2>Links</h2><p>We link to other websites, including firms in our network, for convenience. We are not responsible for their content or practices.</p>
<h2>Liability</h2><p>To the extent permitted by law, Playbook Group is not liable for losses arising from use of this website or reliance on its tools or content.</p>
<h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div></div></section>'''
    page('/terms/', 'Terms of Use | Playbook', 'Terms of use for playbookgroup.net, including how to use our free marketing tools and content.',
         hero(items, 'Legal', ('Terms', 'of use.'), 'The ground rules for using this website and our free tools.') + terms, schema=[crumbs_ld(items)], priority='0.3')

    # 404
    body = f'''<section class="dark hero"><div class="wrap"><p class="eyebrow">404 · Page not found</p><h1>That page isn’t <span class="pink">in the Playbook.</span></h1>
<p class="lede">The link may be out of date or mistyped. Here are some good places to go next.</p>
<div class="btn-row" style="margin-top:34px"><a class="btn btn-pink" href="/">Home</a><a class="btn btn-outline" href="/services/">Services</a><a class="btn btn-outline" href="/tools/">Free tools</a><a class="btn btn-outline" href="/contact/">Contact</a></div></div></section>'''
    page('/404.html', 'Page Not Found | Playbook', 'The page you were looking for could not be found.', body, noindex=True, index=False)

def build_meta():
    urls = ''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n' for p, pr in PAGES)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    ai = ''.join(f'\nUser-agent: {b}\nAllow: /\nDisallow: /operator/\n' for b in ['GPTBot', 'ChatGPT-User', 'OAI-SearchBot', 'PerplexityBot', 'ClaudeBot', 'Claude-SearchBot', 'Google-Extended'])
    robots = 'User-agent: *\nDisallow: /\n' if STAGING else f'User-agent: *\nAllow: /\nDisallow: /operator/\n{ai}\nSitemap: {BASE}/sitemap.xml\n'
    open(os.path.join(OUT, 'robots.txt'), 'w').write(robots)
    open(os.path.join(OUT, INDEXNOW_KEY + '.txt'), 'w').write(INDEXNOW_KEY)
    # Cloudflare Pages / Netlify: redirects and headers
    open(os.path.join(OUT, '_redirects'), 'w').write(
        '# Permanent redirects (Cloudflare Pages / Netlify syntax)\n'
        '/index.html          /            301\n'
        '/home                /            301\n'
        '/case-studies        /results/    301\n'
        '/case-studies/       /results/    301\n'
        '/services/fractional-cmo-services   /services/fractional-cmo/   301\n')
    open(os.path.join(OUT, '_headers'), 'w').write(
        '/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n'
        + ('  X-Robots-Tag: noindex\n' if STAGING else '') +
        '/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n')

LEGACY = {'case-studies': '/results/', 'execution': '/our-approach/#after-the-playbook', 'how-it-works': '/our-approach/',
          'project-playbooks': '/our-approach/#project-playbooks', 'the-playbook': '/our-approach/', 'why-now': '/about/'}
def build_legacy():
    for old, new in LEGACY.items():
        d = os.path.join(OUT, old); os.makedirs(d, exist_ok=True)
        canon = BASE + new.split('#')[0]
        open(os.path.join(d, 'index.html'), 'w').write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved | Playbook</title>'
            f'<link rel="canonical" href="{canon}"><meta name="robots" content="noindex, follow"><meta http-equiv="refresh" content="0; url={new}">'
            f'<script>location.replace("{new}")</script></head><body><p>This page has moved to <a href="{new}">{canon}</a>.</p></body></html>')

if __name__ == '__main__':
    for d in ['services', 'industries', 'tools', 'insights', 'results', 'about', 'our-approach', 'our-network', 'contact', 'privacy', 'terms']:
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    build_home(); build_services(); build_industries(); build_tools(); build_results(); build_insights(); build_core(); build_legacy(); build_meta()
    print(f'Built {len(PAGES)} indexable pages into {os.path.abspath(OUT)}' + (' [STAGING: noindex]' if STAGING else ''))
