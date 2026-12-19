#!/usr/bin/env python3
"""Static site generator for saivenkateshtalks.com.
Run from the repo root:  python3 tools/build.py
Edit SITE below (email, social links), then rebuild.
Add chapters:  python3 tools/import_manuscript.py manuscript.txt  &&  python3 tools/build.py
"""
import json, html, os, re, datetime

# ------------------------------------------------------------------ settings
SITE = {
    'url': 'https://saivenkateshtalks.com',   # where this site is published
    'blog': 'https://saivenkateshtalks.com',          # the existing WordPress site
    'contact_url': '/contact.html',
    'legal': [('Privacy', '/privacy.html'), ('Terms', '/terms.html'), ('Disclaimer', '/disclaimer.html')],
    'name': 'Sai Venkatesh Pichuka',
    'brand': 'Sai Venkatesh Talks',
    'email': os.environ.get('SITE_EMAIL', ''),            # set SITE_EMAIL when building to show a contact address in footer + About
    'social': {                       # fill any you use; empty ones are hidden
        'Instagram': '',
        'YouTube': 'https://www.youtube.com/@SaiVenkateshTalks',
        'Facebook': '',
        'X': '',
    },
    'year': 2026,
}
BOOK = {
    'slug': 'varshamlo-modalaina-prema',
    'te': 'వర్షంలో మొదలైన ప్రేమ',
    'te_a': 'వర్షంలో మొదలైన ',   # title split so the last word can be gold
    'te_b': 'ప్రేమ',
    'en': 'Love Begins in the Rain',
    'quote': 'ఒంటరితనం అనే భారాన్ని మోయడం, ఏ పర్వతాన్ని ఎక్కడం కన్నా కష్టమని.',
    'tagline': 'ప్రేమను జీవితంగా మార్చుకోవాలనే తపన',
    'syn_te': [
        'ముప్పై ఏళ్ల జీవితం. ఆకలి కోసం, ఆశల కోసం, బాధ్యతల కోసం పరిగెత్తుతూనే గడిచిపోయింది. ఒక రోజు అతనికి అర్థమవుతుంది: ఒంటరితనం అనే భారాన్ని మోయడం, ఏ పర్వతాన్ని ఎక్కడం కన్నా కష్టం.',
        'ప్రేమించిన అమ్మాయిని ఒప్పించాలి. ఆమె కుటుంబాన్ని ఒప్పించాలి. అన్నిటికంటే ముందుగా, తన ప్రపంచమైన అమ్మా నాన్నల మనసును గెలుచుకోవాలి. ఆ ప్రయాణం ఒక వర్షపు రోజున మొదలవుతుంది.',
    ],
    'syn_en': [
        'At thirty, he has spent his whole life running: for hunger, for hope, for duty. Then one day he understands that carrying loneliness is harder than climbing any mountain.',
        'To make love his life, he must win the heart of the woman he loves, then her family, and before anyone else, the parents who are his entire world. His journey begins on a rainy day, at a roadside bus shelter, with three unanswered messages from Navya.',
        'A tender, honest love story about promises, family, faith and fear, told in the quiet, confiding voice of a man who is still living it.',
    ],
}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DATA = json.load(open('content/chapters.json', encoding='utf-8'))
PLANNED = DATA['planned']
CH = {int(k): v for k, v in DATA['chapters'].items()}
AVAIL = sorted(CH)
E = lambda s: html.escape(s, quote=False)
EA = lambda s: html.escape(s, quote=True)

# ------------------------------------------------------------------ svg bits
ORN = '<div class="orn" aria-hidden="true"><span></span><svg viewBox="0 0 34 20" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M17 3l4 7-4 7-4-7z" fill="currentColor"/><path d="M13 10H4M21 10h9"/><circle cx="2.4" cy="10" r="1.5" fill="currentColor"/><circle cx="31.6" cy="10" r="1.5" fill="currentColor"/></svg><span></span></div>'
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICON = {
    'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    'list': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M8 6h12M8 12h12M8 18h12M3.5 6h.01M3.5 12h.01M3.5 18h.01"/></svg>',
    'aa': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 19L8 6l5 13M5 14h6M15 19l3.5-9 3.5 9M16.2 16h4.6"/></svg>',
    'back': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>',
    'heart': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z"/></svg>',
    'home': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-6h4v6"/></svg>',
    'drop': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3s6 6.3 6 10.5a6 6 0 01-12 0C6 9.300 12 3 12 3z"/><path d="M9.500 14a2.500 2.500 0 002.500 2.500"/></svg>',
    'compass': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M15.500 8.500l-2 5-5 2 2-5z"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.500 7l8.500 6 8.500-6"/></svg>',
    'whatsapp': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 00-8.600 15.100L2 22l5-1.300A10 10 0 1012 2zm0 18.200a8.200 8.200 0 01-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1112 20.200zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8s-.4-.1-.6.100-.6.800-.8 1-.3.200-.6.100a6.700 6.700 0 01-3.300-2.900c-.2-.4.200-.4.700-1.300a.5.500 0 000-.5l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 00-.7.300 3 3 0 00-.9 2.200 5.200 5.200 0 001.100 2.800 11.900 11.900 0 004.600 4c1.700.7 2.400.8 3.200.7a2.700 2.700 0 001.800-1.300 2.200 2.200 0 00.2-1.300c-.1-.1-.3-.2-.6-.3z"/></svg>',
    'facebook': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.500 21v-7.500h2.600l.4-3h-3V8.600c0-.9.300-1.500 1.600-1.500h1.600V4.400a21 21 0 00-2.300-.1c-2.300 0-3.900 1.400-3.900 4v2.200H7.900v3h2.600V21z"/></svg>',
    'x': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.800 3h3l-6.500 7.500L22 21h-6l-4.700-6.100L5.900 21h-3l7-8L2.500 3h6.200l4.300 5.600zm-1 16.200h1.700L7.700 4.700H5.900z"/></svg>',
    'instagram': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><rect x="3.500" y="3.500" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.200" cy="6.800" r="1" fill="currentColor" stroke="none"/></svg>',
    'youtube': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.600 7.200a2.500 2.500 0 00-1.800-1.800C18.200 5 12 5 12 5s-6.200 0-7.800.4A2.500 2.500 0 002.400 7.200C2 8.800 2 12 2 12s0 3.200.4 4.800a2.500 2.500 0 001.800 1.800C5.800 19 12 19 12 19s6.200 0 7.800-.4a2.500 2.500 0 001.800-1.800C22 15.200 22 12 22 12s0-3.200-.4-4.800zM10 15V9l5.200 3z"/></svg>',
}
LOGO = '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" fill="#0B1316" stroke="#E9A23B" stroke-width="1.4"/><circle cx="24" cy="24" r="18.500" fill="none" stroke="#E9A23B" stroke-width=".6" opacity=".55"/><text x="24" y="29.500" text-anchor="middle" font-family="Playfair Display,Georgia,serif" font-size="15" font-weight="700" fill="#E9A23B">SVP</text></svg>'
SEAL = '<svg viewBox="0 0 200 200" role="img" aria-label="Sai Venkatesh Pichuka, author and storyteller"><defs><path id="sc" d="M100,100 m-80,0 a80,80 0 1,1 160,0 a80,80 0 1,1 -160,0"/></defs><g class="ring"><text font-family="Playfair Display,Georgia,serif" font-size="12.500" fill="#E9A23B" textLength="496" lengthAdjust="spacing"><textPath href="#sc">SAI VENKATESH PICHUKA \u2022 AUTHOR \u2022 STORYTELLER \u2022 </textPath></text></g><circle cx="100" cy="100" r="64" fill="none" stroke="#E9A23B" stroke-width="1.200"/><circle cx="100" cy="100" r="59" fill="none" stroke="#E9A23B" stroke-width=".6" opacity=".5"/><text x="100" y="118" text-anchor="middle" font-family="Playfair Display,Georgia,serif" font-size="52" font-weight="700" fill="#E9A23B">SVP</text></svg>'

# ------------------------------------------------------------------ helpers
def mins(n):
    words = 0
    for b in CH[n]['blocks']:
        words += len(' '.join(b.get('lines', [])).split()) if b['t'] == 'verse' else len(b.get('x', '').split())
    return max(1, round(words / 120))

def render_blocks(blocks):
    out = []
    for b in blocks:
        t = b['t']
        if t == 'p': out.append(f'<p>{E(b["x"])}</p>')
        elif t == 'say': out.append(f'<p class="say"><b>{E(b["who"])}</b> {E(b["x"])}</p>')
        elif t == 'verse': out.append('<div class="verse">' + ''.join(f'<span>{E(x)}</span>' for x in b['lines']) + '</div>')
        elif t == 'break': out.append(ORN)
    return '\n'.join(out)

def excerpt(n, maxlen=175):
    for b in CH[n]['blocks']:
        if b['t'] == 'p' and len(b['x']) > 110:
            s = b['x']
            if len(s) <= maxlen: return s
            cut = s[:maxlen].rsplit(' ', 1)[0]
            return cut.rstrip(',.;:') + '\u2026'
    return ''

def head(title, desc, path, img='/assets/img/og.jpg', extra='', reader=False, itype='website'):
    full = f'{SITE["url"]}{path}'
    t = title if title.startswith(SITE['name']) else f'{title} | {SITE["name"]}'
    pre = ''.join(f'<link rel="preload" href="/assets/fonts/{f}" as="font" type="font/woff2" crossorigin>' for f in
                  ['playfair-display-latin-700-normal.woff2', 'noto-serif-telugu-telugu-700-normal.woff2'])
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{EA(t)}</title>
<meta name="description" content="{EA(desc)}">
<link rel="canonical" href="{full}">
<meta name="theme-color" content="#0B1316">
<meta property="og:type" content="{itype}"><meta property="og:site_name" content="{SITE['brand']}"><meta property="og:title" content="{EA(t)}"><meta property="og:description" content="{EA(desc)}"><meta property="og:url" content="{full}"><meta property="og:image" content="{SITE['url']}{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{pre}
<link rel="stylesheet" href="/assets/css/fonts.css"><link rel="stylesheet" href="/assets/css/style.css">
<noscript><style>.rv{{opacity:1!important;transform:none!important}}</style></noscript>
{extra}
</head>
'''

NAV = [('/', 'Home', 'home'), ('/books.html', 'Books', 'books'), ('/about.html', 'About the Author', 'about')]
def header(active):
    links = ''.join(f'<a href="{h}"{" aria-current=page" if k == active else ""}>{t}</a>' for h, t, k in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap in">
<a class="logo" href="/" aria-label="Sai Venkatesh Pichuka, home">{LOGO}<span><b>Sai Venkatesh Pichuka</b><small>Author &amp; Storyteller</small></span></a>
<nav class="nav" id="nav" aria-label="Main">{links}<a class="btn btn-gold" href="/read/1.html" data-resume><span data-label>Start reading</span></a></nav>
<button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="nav">{ICON['menu']}</button>
</div></header>'''

def footer():
    s = SITE
    soc = ''
    for name, url in s['social'].items():
        if url: soc += f'<a href="{EA(url)}" target="_blank" rel="noopener" aria-label="{name}">{ICON[name.lower()]}</a>'
    share_url = f'{s["url"]}/'
    msg = EA(f'{BOOK["te"]} by Sai Venkatesh Pichuka: read free online')
    import urllib.parse as up
    q = up.quote
    share = (f'<a href="https://wa.me/?text={q(BOOK["te"] + " by Sai Venkatesh Pichuka. Read free: " + share_url)}" target="_blank" rel="noopener" aria-label="Share on WhatsApp">{ICON["whatsapp"]}</a>'
             f'<a href="https://www.facebook.com/sharer/sharer.php?u={q(share_url)}" target="_blank" rel="noopener" aria-label="Share on Facebook">{ICON["facebook"]}</a>'
             f'<a href="https://twitter.com/intent/tweet?url={q(share_url)}&text={q(BOOK["te"] + " by Sai Venkatesh Pichuka")}" target="_blank" rel="noopener" aria-label="Share on X">{ICON["x"]}</a>')
    contact = (f'<li><a href="mailto:{EA(s["email"])}">{E(s["email"])}</a></li>' if s['email']
               else f'<li><a href="{EA(s["contact_url"])}">Contact page</a></li>')
    follow = f'<div class="soc" style="margin-bottom:22px">{soc}</div>' if soc else ''
    return f'''<footer class="ftr"><div class="wrap">
<div class="fgrid">
<div class="brand"><a class="logo" href="/">{LOGO}<span><b>Sai Venkatesh Pichuka</b><small>Author &amp; Storyteller</small></span></a>
<p lang="te">{BOOK['tagline']}</p></div>
<div><h4>Explore</h4><ul><li><a href="/">Home</a></li><li><a href="/books.html">Books</a></li><li><a href="/about.html">About the Author</a></li><li><a href="/read/1.html" data-resume><span data-label>Start reading</span></a></li><li><a href="/contact.html">Contact</a></li></ul></div>
<div><h4>The Book</h4><ul><li><a href="/books/{BOOK['slug']}.html" lang="te">{BOOK['te']}</a></li><li><a href="/books/{BOOK['slug']}.html#chapters">All chapters</a></li><li><a href="/books/{BOOK['slug']}.html#excerpt">Read an excerpt</a></li></ul></div>
<div><h4>Connect</h4><ul>{contact}</ul>{follow}<div class="soc" aria-label="Share this site">{share}</div><p class="fnote">Share the story with someone you love.</p></div>
</div>
<div class="fbot"><span>\u00a9 <span data-year>{s['year']}</span> Sai Venkatesh Pichuka. All rights reserved.</span><span>{' \u00b7 '.join(f'<a href="{EA(u)}">{t}</a>' for t, u in s['legal'])}</span></div>
</div></footer>
<script src="/assets/js/site.js" defer></script>'''

def page(path, title, desc, active, body, extra='', img='/assets/img/og.jpg', itype='website'):
    out = head(title, desc, '/' + path if path != 'index.html' else '/', img, extra, itype=itype)
    out += f'<body>\n{header(active)}\n<main id="main">\n{body}\n</main>\n{footer()}\n</body>\n</html>\n'
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    open(path, 'w', encoding='utf-8').write(out)

def title_html(tag='h1', cls=''):
    return f'<{tag} class="te {cls}" lang="te">{BOOK["te_a"]}<em>{BOOK["te_b"]}</em></{tag}>'

def cover(cls='cover3d', sizes='380px', small=False):
    src = '/assets/img/cover-sm.jpg' if small else '/assets/img/cover.jpg'
    return f'<div class="{cls}"><img src="{src}" width="900" height="1350" alt="Book cover: {BOOK["te"]}, a love story by Sai Venkatesh Pichuka" decoding="async"></div>'

BOOK_URL = f'/books/{BOOK["slug"]}.html'
N_AV = len(AVAIL)
pages = ['/', '/books.html', '/about.html', BOOK_URL] + [f'/read/{n}.html' for n in AVAIL]

# ------------------------------------------------------------------ HOME
def home():
    cards = ''
    for i, n in enumerate([1, 2, 8]):
        cards += f'''<a class="pcard rv d{i}" href="/read/{n}.html"><div class="no">{n:02d}</div><div class="ct" lang="te">{E(CH[n]['title'])}</div><p lang="te">{E(excerpt(n))}</p><span class="more">Read this chapter \u2192</span></a>'''
    pct = round(100 * N_AV / PLANNED)
    body = f'''
<section class="hero" style="--bg:url('/assets/img/cover.jpg')" aria-labelledby="h1">
<div class="bgimg"></div><div class="rain" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="wrap"><div class="hero-grid">
<div>
<div class="eyebrow">A love story \u00b7 a novel in Telugu</div>
<h1 id="h1" class="te" lang="te">{BOOK['te_a']}<em>{BOOK['te_b']}</em></h1>
<div class="sub">{BOOK['en']}</div>
<div class="by">a novel by <b>Sai Venkatesh Pichuka</b></div>
<blockquote lang="te">\u201c{BOOK['quote']}\u201d</blockquote>
<div class="cta"><a class="btn btn-gold" href="/read/1.html" data-resume><span data-label>Start reading</span> {ARROW}</a><a class="btn btn-line" href="{BOOK_URL}">About the book</a></div>
<div class="meta"><span>{N_AV} chapters to read now</span><span>Free, online</span><span>Made for phone and paper-feel reading</span></div>
</div>
<div class="coverwrap">{cover()}</div>
</div></div>
<div class="scrollcue" aria-hidden="true">Scroll</div>
</section>

<section class="paper quote" aria-label="A line from the book"><div class="deckle top" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div>
<div class="wrap rv">{ORN}<q lang="te">{E(BOOK['quote'])}</q><cite>From Chapter 1, \u201c{E(CH[1]['title'])}\u201d</cite>{ORN}</div></section>

<section class="sec" id="book"><div class="wrap"><div class="feature">
<div class="bookimg rv">{cover('bk', small=True).replace('<div class="bk">','<div>')}</div>
<div class="rv d1">
<div class="eyebrow">The book</div>
<h2 lang="te">{BOOK['te']}</h2><div class="en">{BOOK['en']}</div>
<p class="lead" lang="te" style="font-family:var(--te);line-height:2">{BOOK['syn_te'][0]}</p>
<p class="lead">{BOOK['syn_en'][1]}</p>
<div class="stats"><div class="stat"><b>{N_AV}</b><span>chapters online</span></div><div class="stat"><b>{PLANNED}</b><span>chapters planned</span></div><div class="stat"><b>Telugu</b><span>original language</span></div><div class="stat"><b>Free</b><span>to read</span></div></div>
<div class="cta" style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn btn-gold" href="{BOOK_URL}">Explore the book</a><a class="btn btn-line" href="{BOOK_URL}#chapters">See all chapters</a></div>
<div class="prog"><div class="bar" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100" aria-label="Chapters published"><i style="width:{pct}%"></i></div><div class="lab"><span>{N_AV} of {PLANNED} chapters published</span><span>New chapters arriving</span></div></div>
</div></div></div></section>

<section class="sec" style="background:var(--ink2);border-block:1px solid var(--line)"><div class="wrap">
<div class="center rv"><div class="eyebrow center">A taste of the story</div><h2 class="sec-title">Begin anywhere. It will find you.</h2><p class="lead">Three doors into the book: the loneliness that starts it, the rain that changes it, and the mother who listens.</p></div>
<div class="cards">{cards}</div></div></section>

<section class="sec"><div class="wrap"><div class="way">
<div class="rv"><div class="eyebrow">Made for reading</div><h2 class="sec-title">A page that feels like a book, on any screen</h2>
<p class="lead">Every chapter opens in a calm reading view. Choose the paper that suits your eyes, make the Telugu text as large as you like, and the site remembers exactly where you stopped.</p>
<ul class="ticks"><li>Paper, Sepia, Night and Black themes</li><li>Adjustable text size, line spacing and font</li><li>Remembers your place in every chapter</li><li>Quiet design: no ads, no clutter, just the story</li></ul></div>
<div class="themes rv d1" aria-hidden="true">
<div class="tcard t-paper"><div class="t" lang="te">ఆకాశం తన హృదయాన్ని వర్షంగా కురిపిస్తోంది.</div><small>Paper</small></div>
<div class="tcard t-sepia"><div class="t" lang="te">ఉరుములు తమ గర్జనతో నా భయాలను ప్రతిధ్వనింపజేస్తున్నాయి.</div><small>Sepia</small></div>
<div class="tcard t-night"><div class="t" lang="te">మెరుపులు నా ఆశల్ని వెలిగిస్తున్నాయి.</div><small>Night</small></div>
</div></div></div></section>

<section class="paper sec" style="padding-block:clamp(70px,9vw,120px)"><div class="deckle top" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div><div class="wrap"><div class="split">
<div class="seal rv">{SEAL.replace('#E9A23B','#7a3b1d')}</div>
<div class="rv d1"><div class="eyebrow">The author</div><h2 class="sec-title">Sai Venkatesh Pichuka</h2>
<p class="lead" style="color:#3d2f22">He writes in Telugu about the quiet moments that decide a life: a phone call that cannot wait, a promise made at a bus stop, a mother\u2019s silence that says everything.</p>
<p style="color:#3d2f22;font-size:18px">After years of telling stories on this site as a blog, he is now writing them as books, one chapter at a time.</p>
<a class="btn btn-dark" href="/about.html">Meet the author {ARROW}</a></div>
</div></div><div class="deckle bot" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div></section>

<section class="band"><div class="wrap rv"><div class="eyebrow center nol">Chapter one is waiting</div><h2 class="te" lang="te">{E(CH[1]['title'])}</h2><p class="lead" style="margin:0 auto 28px">Put on the rain. Open the first page.</p><a class="btn btn-gold" href="/read/1.html" data-resume><span data-label>Start reading</span> {ARROW}</a></div></section>
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE['brand'], "url": SITE['url'], "author": {"@type": "Person", "name": SITE['name']}}) + '</script>'
    page('index.html', SITE['name'] + ': Author & Storyteller', f'Read \u201c{BOOK["te"]}\u201d ({BOOK["en"]}), a Telugu love story by Sai Venkatesh Pichuka. Free to read online, chapter by chapter.', 'home', body, ld)

# ------------------------------------------------------------------ BOOKS
def books():
    body = f'''
<section class="phead"><div class="wrap rv"><div class="eyebrow center nol">The library</div><h1>Books</h1>{ORN}<p class="lead">Stories written in Telugu, published here chapter by chapter. Every book is free to read.</p></div></section>
<section class="sec" style="padding-top:20px"><div class="wrap">
<article class="paper frame shelf-item rv" style="border-radius:8px;box-shadow:0 30px 70px rgba(0,0,0,.45)">
<a class="bookimg" href="{BOOK_URL}" aria-label="Open the book page">{cover('bk', small=True).replace('<div class="bk">','<div>')}</a>
<div><div class="eyebrow">Novel \u00b7 Love story</div>
<h2 lang="te">{BOOK['te']}</h2><div style="font-family:var(--display);font-style:italic;font-size:21px;color:var(--pmut);margin-bottom:14px">{BOOK['en']}</div>
<div class="tags"><span>Telugu</span><span>Romance</span><span>Family</span><span>In progress</span></div>
<p lang="te" style="font-family:var(--te);font-size:19px;line-height:2.05">{BOOK['syn_te'][1]}</p>
<p style="color:#3d2f22">{N_AV} of {PLANNED} chapters are online. New chapters are added as they are finished.</p>
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:22px"><a class="btn btn-dark" href="/read/1.html" data-resume><span data-label>Start reading</span> {ARROW}</a><a class="btn" style="border-color:var(--rust);color:var(--rust)" href="{BOOK_URL}">Book details</a></div></div>
</article>
<div class="soon rv"><div>{ICON['heart'].replace('<svg','<svg style="width:40px;height:40px;color:var(--gold)"')}<h3>Next on the shelf</h3><p style="margin:0">Another story is already taking shape. It will appear here when its first chapter is ready.</p></div></div>
</div></section>'''
    page('books.html', 'Books', f'The books of Sai Venkatesh Pichuka: {BOOK["te"]} and more Telugu stories, free to read online.', 'books', body)

# ------------------------------------------------------------------ BOOK PAGE
def bookpage():
    toc = ''
    for n in range(1, PLANNED + 1):
        if n in CH: toc += f'<li><a href="/read/{n}.html"><span class="n">{n:02d}</span><span class="t" lang="te">{E(CH[n]["title"])}</span><span class="m">{mins(n)} min</span></a></li>'
        else: toc += f'<li><div class="off"><span class="n">{n:02d}</span><span class="t" lang="te">త్వరలో</span><span class="m">Coming soon</span></div></li>'
    ex = render_blocks(CH[1]['blocks'][:11])
    facts = f'<div><small>Language</small><b>Telugu</b></div><div><small>Chapters</small><b>{N_AV} / {PLANNED}</b></div><div><small>Genre</small><b>Love story</b></div><div><small>Price</small><b>Free</b></div>'
    body = f'''
<section class="bhero" style="--bg:url('/assets/img/cover.jpg')"><div class="bgimg"></div><div class="wrap">
<div class="crumbs"><a href="/">Home</a> / <a href="/books.html">Books</a> / <span lang="te">{BOOK['te']}</span></div>
<div class="bgrid"><div class="coverwrap">{cover()}</div>
<div><div class="eyebrow">A novel in Telugu</div>{title_html()}<div style="font-family:var(--display);font-style:italic;font-size:26px;color:#CFC8B8;margin-bottom:6px">{BOOK['en']}</div><div style="font-family:var(--display);color:var(--mut);margin-bottom:26px">by <b style="color:var(--tx)">Sai Venkatesh Pichuka</b></div>
<div class="cta" style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn btn-gold" href="/read/1.html" data-resume><span data-label>Start reading</span> {ARROW}</a><a class="btn btn-line" href="#chapters">Chapters</a></div>
<div class="facts">{facts}</div></div></div></div></section>

<section class="paper sec"><div class="deckle top" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div><div class="wrap"><div class="center rv"><div class="eyebrow center">About the story</div><h2 class="sec-title">Two languages, one heartbeat</h2>{ORN}</div>
<div class="syn rv"><div class="te-p" lang="te">{''.join(f"<p>{E(x)}</p>" for x in BOOK['syn_te'])}</div><div class="en-p">{''.join(f"<p>{E(x)}</p>" for x in BOOK['syn_en'])}</div></div></div></section>

<section class="sec"><div class="wrap"><div class="center rv"><div class="eyebrow center">Scenes</div><h2 class="sec-title">Faces in the rain</h2><p class="lead">The cover art and the pictures that will open each chapter.</p></div>
<div class="scenes rv"><figure><img src="/assets/img/scene-man.jpg" alt="A man leaning against a wall, looking up at the rain" loading="lazy" width="375" height="720"><figcaption>He, looking up at the rain</figcaption></figure>
<figure><img src="/assets/img/scene-woman.jpg" alt="A young woman in a floral dress smiling up at him" loading="lazy" width="600" height="750"><figcaption>She, smiling back</figcaption></figure></div></div></section>

<section class="paper sec" id="chapters"><div class="deckle top" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div><div class="wrap"><div class="center rv"><div class="eyebrow center">Contents</div><h2 class="sec-title">Chapters</h2><p class="lead" style="color:#3d2f22">{N_AV} of {PLANNED} chapters are ready. The rest are being written.</p></div>
<ol class="toc rv" style="list-style:none">{toc}</ol></div><div class="deckle bot" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div></section>

<section class="sec" id="excerpt"><div class="wrap"><div class="center rv"><div class="eyebrow center">Excerpt</div><h2 class="sec-title">The first page</h2></div>
<div class="excerpt rv" lang="te"><div class="te" style="text-align:center;font-weight:700;color:#7a3b1d;font-size:17px">అధ్యాయం 1</div><h3 class="te" style="text-align:center;font-size:30px;margin:6px 0 20px;line-height:1.5">{E(CH[1]['title'])}</h3>{ex}<div class="fade"></div></div>
<div class="center" style="margin-top:-6px;position:relative;z-index:2"><a class="btn btn-gold" href="/read/1.html" data-resume><span data-label>Continue reading</span> {ARROW}</a></div></div></section>
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "Book", "name": BOOK['te'], "alternateName": BOOK['en'], "inLanguage": "te", "genre": "Romance", "image": SITE['url'] + '/assets/img/cover.jpg', "url": SITE['url'] + BOOK_URL, "author": {"@type": "Person", "name": SITE['name']}, "isAccessibleForFree": True}, ensure_ascii=False) + '</script>'
    page(f'books/{BOOK["slug"]}.html', f'{BOOK["te"]}: {BOOK["en"]}', f'{BOOK["te"]} ({BOOK["en"]}), a Telugu love story by Sai Venkatesh Pichuka. Read {N_AV} chapters free online.', 'books', body, ld, img='/assets/img/og.jpg', itype='book')

# ------------------------------------------------------------------ ABOUT
def about():
    portrait = '<img src="/assets/img/author.jpg" alt="Portrait of Sai Venkatesh Pichuka">' if os.path.exists('assets/img/author.jpg') else SEAL
    contact = (f'<a class="btn btn-gold" href="mailto:{EA(SITE["email"])}">{ICON["mail"].replace("<svg","<svg ")} Write to the author</a>' if SITE['email'] else f'<a class="btn btn-gold" href="{EA(SITE["contact_url"])}">Open the contact page {ARROW}</a>')
    body = f'''
<section class="ahead"><div class="wrap"><div class="agrid">
<div class="portrait rv"><div>{portrait}</div></div>
<div class="rv d1"><div class="eyebrow">About the author</div><h1>Sai Venkatesh Pichuka</h1><div class="role">Author \u00b7 Storyteller</div>
<p class="lead">He writes in Telugu about the small, quiet moments that decide a life: a call that will not wait, a promise made at a bus stop, a mother\u2019s silence that says everything.</p>
<p style="color:#C9D0CC;font-size:18px;max-width:60ch">His stories begin where most people stop looking: in the rain, on the road, in the pause before a hard conversation. They are written to be read slowly, and felt for a long time after.</p>
<div class="sig" aria-hidden="true">Sai Venkatesh Pichuka</div></div>
</div></div></section>

<section class="paper sec"><div class="deckle top" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div><div class="wrap"><div class="center rv"><div class="eyebrow center">The voice</div><h2 class="sec-title">How he writes</h2>{ORN}</div>
<div class="style2 rv"><div class="te-p" lang="te" style="color:#2e2218"><p>\u201c{BOOK['quote']}\u201d</p><p style="font-size:17px;color:var(--pmut)">A line from <em>{BOOK['te']}</em>, Chapter 1.</p></div>
<div style="font-size:18px;color:#3d2f22"><p><b>Intimate and confiding.</b> The story is told in the first person, as if the narrator were speaking quietly to one reader, never performing, always honest.</p><p><b>Short lines, like breaths.</b> Thoughts arrive in pauses and half-sentences. White space does as much work as words.</p><p><b>Real conversations.</b> Dialogue and text messages carry the story, so scenes feel overheard rather than written.</p><p style="margin:0"><b>The weather as a character.</b> Rain, thunder and lightning mirror what the heart cannot say out loud.</p></div></div></div></section>

<section class="sec"><div class="wrap"><div class="center rv"><div class="eyebrow center">What he returns to</div><h2 class="sec-title">Four themes, one world</h2></div>
<div class="pillars"><div class="pillar rv">{ICON['heart']}<h3>Love</h3><p>Not fireworks, but the slow courage of choosing one person and staying.</p></div>
<div class="pillar rv d1">{ICON['home']}<h3>Family</h3><p>Parents are never in the background. They are the world a decision must pass through.</p></div>
<div class="pillar rv d2">{ICON['compass']}<h3>Courage</h3><p>The journey from loneliness to a promise, and the fear that walks beside it.</p></div>
<div class="pillar rv d3">{ICON['drop']}<h3>Rain</h3><p>Where beginnings happen, and where things are quietly washed clean.</p></div></div></div></section>

<section class="paper sec"><div class="deckle top" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div><div class="wrap"><div class="center rv"><div class="eyebrow center">The journey</div><h2 class="sec-title">From blog to books</h2></div>
<ol class="timeline rv"><li><small>The beginning</small><h3>Sai Venkatesh Talks</h3><p>The site began as a blog and a YouTube channel about the issues around us and the culture that connects us.</p></li>
<li><small>The turn</small><h3>From posts to stories</h3><p>The writing kept growing longer and more personal until it needed room to become a novel.</p></li>
<li><small>Now</small><h3>{BOOK['te']}</h3><p>His first novel, published here chapter by chapter while it is still being written. {N_AV} of {PLANNED} chapters are online.</p></li>
<li><small>Next</small><h3>More books</h3><p>New chapters, then new stories, all free to read on this site.</p></li></ol></div><div class="deckle bot" style="background-image:radial-gradient(circle at 8px 0,#0B1316 7px,transparent 8px)"></div></section>

<section class="sec"><div class="wrap"><div class="vision rv"><div class="eyebrow center">Creative vision</div>{ORN}
<blockquote>To make Telugu stories feel as <em>beautiful on a phone</em> as they do on paper, and to put them in the hands of anyone who is willing to listen to the rain.</blockquote></div></div></section>

<section class="band" id="contact"><div class="wrap rv"><div class="eyebrow center nol">Say hello</div><h2>Write to the author</h2><p class="lead" style="margin:0 auto 26px">Tell him which chapter stayed with you. Every reader\u2019s note helps the next one get written.</p>{contact}</div></section>
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "Person", "name": SITE['name'], "jobTitle": "Author", "url": SITE['url'] + '/about.html', "knowsLanguage": "te", "sameAs": [u for u in SITE['social'].values() if u]}) + '</script>'
    page('about.html', 'About the Author', 'Sai Venkatesh Pichuka is a Telugu author and storyteller. Meet the writer behind \u201c' + BOOK['te'] + '\u201d, his voice, themes and creative vision.', 'about', body, ld)

# ------------------------------------------------------------------ CHAPTERS
def chapter(n):
    c = CH[n]
    prev = max([x for x in AVAIL if x < n], default=None)
    nxt = min([x for x in AVAIL if x > n], default=None)
    toc = ''
    for k in range(1, PLANNED + 1):
        if k in CH: toc += f'<li><a href="/read/{k}.html"{" aria-current=page" if k == n else ""}><span class="n">{k:02d}</span><span>{E(CH[k]["title"])}</span></a></li>'
        else: toc += f'<li><div class="off"><span class="n">{k:02d}</span><span>త్వరలో</span></div></li>'
    gap = ''
    if nxt and nxt != n + 1:
        a, b = n + 1, nxt - 1
        gap = f'<p class="gapnote">{"Chapter " + str(a) if a == b else f"Chapters {a} to {b}"} {"is" if a == b else "are"} still being written. The story continues at chapter {nxt}.</p>'
    elif not nxt and n < PLANNED:
        gap = f'<p class="gapnote">The next chapters are still being written.</p>'
    pc = (f'<a href="/read/{prev}.html"><small>\u2190 Previous</small><b lang="te">{E(CH[prev]["title"])}</b></a>' if prev else f'<a href="{BOOK_URL}"><small>\u2190 The book</small><b lang="te">{BOOK["te"]}</b></a>')
    nc = (f'<a class="nx" href="/read/{nxt}.html"><small>Next \u2192</small><b lang="te">{E(CH[nxt]["title"])}</b></a>' if nxt else f'<div class="nx soon2"><small>The story goes on</small><b>More chapters are on the way</b></div>')
    prevattr = f' data-prev="/read/{prev}.html"' if prev else ''
    nextattr = f' data-next="/read/{nxt}.html"' if nxt else ''
    desc = excerpt(n, 150) or BOOK['te']
    pre = '<script>try{var p=JSON.parse(localStorage.getItem("svt:prefs")||"{}");document.documentElement.dataset.theme=p.theme||"paper"}catch(e){}</script>'
    h = head(f'{c["title"]}: Chapter {n}, {BOOK["te"]}', desc, f'/read/{n}.html', '/assets/img/og.jpg', pre)
    h = h.replace('<meta name="theme-color" content="#0B1316">', '<meta name="theme-color" content="#F4ECDB">')
    out = h + f'''<body class="reader" data-ch="{n}"{prevattr}{nextattr}>
<a class="skip" href="#main">Skip to the chapter</a>
<header class="rbar"><div class="in">
<a class="ibtn" href="{BOOK_URL}" aria-label="Back to the book page">{ICON['back']}<span>Book</span></a>
<button class="ibtn" id="btnToc" aria-expanded="false" aria-controls="toc" aria-label="Chapter list">{ICON['list']}<span>Chapters</span></button>
<div class="ttl" lang="te"><b>{n}.</b> {E(c['title'])}</div>
<button class="ibtn" id="btnSettings" aria-expanded="false" aria-controls="settings" aria-label="Reading settings">{ICON['aa']}<span>Aa</span></button>
</div></header>
<div class="rprog" aria-hidden="true"><i></i></div>
<div class="scrim"></div>
<aside class="rpanel" id="toc" aria-label="Chapters"><h3>{E(BOOK['te'])}</h3><ol>{toc}</ol></aside>
<div class="rpanel" id="settings" role="dialog" aria-label="Reading settings">
<div class="row"><h3>Theme</h3><div class="sw"><button class="s-paper" data-theme-btn="paper" aria-label="Paper theme" aria-pressed="false">\u0c05</button><button class="s-sepia" data-theme-btn="sepia" aria-label="Sepia theme" aria-pressed="false">\u0c05</button><button class="s-night" data-theme-btn="night" aria-label="Night theme" aria-pressed="false">\u0c05</button><button class="s-black" data-theme-btn="black" aria-label="Black theme" aria-pressed="false">\u0c05</button></div></div>
<div class="row"><h3>Text size</h3><div class="stepper"><button data-size="-1" aria-label="Smaller text">\u0c05</button><output id="sizeOut" aria-live="polite">21 px</output><button data-size="1" aria-label="Larger text" style="font-size:26px">\u0c05</button></div></div>
<div class="row"><h3>Line spacing</h3><div class="seg"><button data-lh="1.8" aria-pressed="false">Tight</button><button data-lh="2.05" aria-pressed="false">Easy</button><button data-lh="2.35" aria-pressed="false">Airy</button></div></div>
<div class="row"><h3>Font</h3><div class="seg"><button data-font="serif" aria-pressed="false" style="font-family:var(--te)">Serif</button><button data-font="sans" aria-pressed="false">Sans</button></div></div>
</div>
<main id="main"><article class="chapter" lang="te">
<header class="chead"><div class="ce">అధ్యాయం {n}</div><h1>{E(c['title'])}</h1><div class="cm">{mins(n)} minute read</div>{ORN}</header>
<div class="text">
{render_blocks(c['blocks'])}
</div>
<div class="cend">{ORN}<p>అధ్యాయం {n} ముగింపు</p></div>
</article>
{gap}
<nav class="cnav" aria-label="Chapter navigation">{pc}{nc}</nav></main>
<footer class="rfoot"><a href="/">Home</a> \u00b7 <a href="{BOOK_URL}">{BOOK['te']}</a> \u00b7 \u00a9 {SITE['year']} Sai Venkatesh Pichuka</footer>
<div class="toast" role="status"><span></span><button type="button"></button></div>
<script src="/assets/js/reader.js" defer></script>
</body></html>
'''
    os.makedirs('read', exist_ok=True)
    open(f'read/{n}.html', 'w', encoding='utf-8').write(out)

# ------------------------------------------------------------------ 404 + files

def simple(path, title, desc, eyebrow, inner):
    body = f'''<section class="phead"><div class="wrap"><div class="eyebrow center nol">{eyebrow}</div><h1>{title}</h1>{ORN}</div></section>
<section class="paper sec"><div class="wrap" style="max-width:760px;font-size:18px;line-height:1.8">{inner}</div></section>'''
    page(path, title, desc, '', body)

def legal():
    addr = SITE['email']
    em = f'<a href="mailto:{EA(addr)}">{E(addr)}</a>' if addr else 'the YouTube channel linked below'
    yt = SITE['social'].get('YouTube', '')
    simple('contact.html', 'Contact', 'Get in touch with Sai Venkatesh Pichuka.', 'Get in touch',
      f'<p>For questions about the books, permissions, press or collaboration, reach out via <b>{em}</b>.</p><p>You can also find videos and updates on <a href="{EA(yt)}" target="_blank" rel="noopener">YouTube</a>.</p>')
    simple('privacy.html', 'Privacy Policy', 'How this website handles your information.', 'Your privacy',
      f'''<p><i>Last updated: December 2026.</i></p>
<p>This website publishes books by Sai Venkatesh Pichuka for free reading. It has no accounts, no comments and no advertising.</p>
<h3>What stays on your device</h3><p>To remember where you stopped reading and your reading preferences (theme, text size, font), the site stores small settings in your browser\u2019s local storage. This information never leaves your device and you can clear it in your browser settings at any time.</p>
<h3>What we collect</h3><p>We do not ask for your name or email to read. If you write to the author, your message and address are used only to reply. Our web host may keep standard server logs (such as IP address and pages requested) for security and reliability.</p>
<h3>Third parties</h3><p>Links to YouTube, WhatsApp, Facebook or X lead to services with their own privacy policies.</p>
<h3>Children</h3><p>The site does not knowingly collect personal data from children.</p>
<h3>Contact</h3><p>Questions about this policy: {em}.</p>''')
    simple('terms.html', 'Terms of Use', 'Terms for reading and sharing the books on this site.', 'Terms',
      f'''<p><i>Last updated: December 2026.</i></p>
<p>The books, text, images and design on this site belong to Sai Venkatesh Pichuka. You are welcome to read them free online and to share a link to the site.</p>
<ul><li>Please do not copy, republish, translate, sell or record the books or their illustrations without written permission.</li>
<li>Short quotations with credit to the author and a link back are welcome.</li>
<li>Do not attempt to disrupt or misuse the website.</li>
<li>The site is provided as it is, and chapters may be added or revised at any time.</li></ul>
<p>For permissions, write to {em}.</p>''')
    simple('disclaimer.html', 'Disclaimer', 'About the stories published on this site.', 'Disclaimer',
      '''<p>The books published here are works of fiction. Characters, events and places are imaginary or used imaginatively, and any resemblance to real persons or events is coincidental.</p><p>Nothing on this site is legal, medical or professional advice.</p>''')

def notfound():
    body = f'''<section class="phead" style="min-height:70vh;display:grid;place-items:center"><div class="wrap"><div class="eyebrow center nol">Lost in the rain</div><h1>Page not found</h1>{ORN}<p class="lead">The page you were looking for has gone somewhere drier.</p><p style="margin-top:28px"><a class="btn btn-gold" href="/">Back to the home page</a></p></div></section>'''
    page('404.html', 'Page not found', 'This page could not be found.', '', body)

def files():
    today = datetime.date.today().isoformat()
    urls = ''.join(f'<url><loc>{SITE["url"]}{p}</loc><lastmod>{today}</lastmod></url>' for p in pages)
    open('sitemap.xml', 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE["url"]}/sitemap.xml\n')
    open('.nojekyll', 'w').write('')

home(); books(); bookpage(); about(); legal(); notfound()
for n in AVAIL: chapter(n)
files()
print('built', len(pages) + 1, 'pages;', N_AV, 'chapters')
