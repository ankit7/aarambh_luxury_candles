#!/usr/bin/env python3
"""
Aarambh Luxury Candles — static site generator.

Outputs plain HTML into the repo root. No dependencies, no build tooling required
to view the result: `python3 build.py` then open index.html (or serve the folder).

To add a product: edit data/products.json, drop images into assets/img/products/
as <slug>.webp (1200px) and <slug>-600.webp, then re-run this script.
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))

# --- Site configuration ------------------------------------------------------
SITE = {
    "name": "Aarambh Luxury Candles",
    "short": "Aarambh",
    "url": "https://www.aarambhluxurycandles.com",
    "lang": "en-IN",
    "city": "Mumbai",
    "region": "Maharashtra",
    "country": "IN",
    "email": "hello@aarambhluxurycandles.com",
    "phone": "+917758999518",
    "phone_display": "+91 77589 99518",
    "whatsapp": "917758999518",
    "instagram": "https://www.instagram.com/aarambhluxurycandle",
    "instagram_handle": "@aarambhluxurycandle",
    "wax": "soy &amp; apricot kernel wax",
    "founded": "2023",
}

CATEGORIES = {
    "floral": "Floral",
    "fruity": "Fruity",
    "earthy": "Earthy",
    "novelty": "Novelty",
    "gift-sets": "Gift Sets",
}

NAV = [
    ("/collection.html", "Collection"),
    ("/#story", "Our Story"),
    ("/#craft", "Craft"),
    ("/faq-care.html", "FAQ &amp; Care"),
    ("/contact.html", "Contact"),
]


# --- Helpers -----------------------------------------------------------------
def e(s):
    return html.escape(str(s), quote=True)


def wa_link(text):
    from urllib.parse import quote
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(text)}"


def price_numbers(price):
    """'₹599 (pack of two)' -> [599];  '₹59–99' -> [59, 99]."""
    nums = [int(n.replace(",", "")) for n in re.findall(r"[\d,]+", price)]
    return [n for n in nums if n >= 10][:2]


def icon(name):
    paths = {
        "whatsapp": '<path fill="currentColor" d="M12.04 2a9.9 9.9 0 0 0-8.5 14.95L2 22l5.2-1.5A9.9 9.9 0 1 0 12.04 2m0 1.8a8.1 8.1 0 1 1-4.1 15.1l-.3-.18-3.1.9.9-3-.2-.3A8.1 8.1 0 0 1 12.04 3.8m-3.2 4c-.16 0-.42.06-.64.3s-.85.83-.85 2 .87 2.32 1 2.48c.12.16 1.7 2.7 4.2 3.68 2.08.82 2.5.66 2.95.62.45-.04 1.45-.6 1.66-1.17.2-.58.2-1.07.14-1.18-.06-.1-.22-.16-.46-.28s-1.45-.72-1.67-.8c-.22-.08-.38-.12-.55.12s-.63.8-.77.96c-.14.16-.28.18-.52.06a6.7 6.7 0 0 1-1.97-1.22 7.4 7.4 0 0 1-1.36-1.7c-.14-.24-.01-.37.11-.49.11-.11.24-.28.36-.42.12-.14.16-.24.24-.4.08-.16.04-.3-.02-.42s-.55-1.33-.76-1.82c-.2-.47-.4-.4-.55-.41z"/>',
        "instagram": '<path fill="currentColor" d="M12 2.16c3.2 0 3.58.01 4.85.07 1.17.05 1.8.25 2.23.41.56.22.96.48 1.38.9.42.42.68.82.9 1.38.16.42.36 1.06.41 2.23.06 1.27.07 1.65.07 4.85s-.01 3.58-.07 4.85c-.05 1.17-.25 1.8-.41 2.23-.22.56-.48.96-.9 1.38-.42.42-.82.68-1.38.9-.42.16-1.06.36-2.23.41-1.27.06-1.65.07-4.85.07s-3.58-.01-4.85-.07c-1.17-.05-1.8-.25-2.23-.41-.56-.22-.96-.48-1.38-.9-.42-.42-.68-.82-.9-1.38-.16-.42-.36-1.06-.41-2.23C2.17 15.58 2.16 15.2 2.16 12s.01-3.58.07-4.85c.05-1.17.25-1.8.41-2.23.22-.56.48-.96.9-1.38.42-.42.82-.68 1.38-.9.42-.16 1.06-.36 2.23-.41C8.42 2.17 8.8 2.16 12 2.16m0 1.8c-3.15 0-3.5.01-4.74.07-1.14.05-1.76.24-2.17.4-.55.21-.94.47-1.35.88-.41.41-.67.8-.88 1.35-.16.41-.35 1.03-.4 2.17C2.4 8.5 2.39 8.85 2.39 12s.01 3.5.07 4.74c.05 1.14.24 1.76.4 2.17.21.55.47.94.88 1.35.41.41.8.67 1.35.88.41.16 1.03.35 2.17.4 1.24.06 1.59.07 4.74.07s3.5-.01 4.74-.07c1.14-.05 1.76-.24 2.17-.4.55-.21.94-.47 1.35-.88.41-.41.67-.8.88-1.35.16-.41.35-1.03.4-2.17.06-1.24.07-1.59.07-4.74s-.01-3.5-.07-4.74c-.05-1.14-.24-1.76-.4-2.17a3.6 3.6 0 0 0-.88-1.35 3.6 3.6 0 0 0-1.35-.88c-.41-.16-1.03-.35-2.17-.4-1.24-.06-1.59-.07-4.74-.07m0 3.06a4.98 4.98 0 1 1 0 9.96 4.98 4.98 0 0 1 0-9.96m0 8.2a3.22 3.22 0 1 0 0-6.44 3.22 3.22 0 0 0 0 6.44m6.34-8.4a1.16 1.16 0 1 1-2.32 0 1.16 1.16 0 0 1 2.32 0"/>',
        "leaf": '<path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" d="M4 20c0-8 5-14 16-15 0 10-5 15-12 15H4zm2-2c3-4 6-6 10-8"/>',
        "hand": '<path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" d="M12 3c3 3.6 4.5 6.2 4.5 8.2A4.5 4.5 0 0 1 12 15.7a4.5 4.5 0 0 1-4.5-4.5C7.5 9.2 9 6.6 12 3z"/><path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" d="M5 20h14"/>',
        "gift": '<path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" d="M3 9h18v3H3zM4.5 12h15v8h-15zM12 9v11M12 9S9.5 4 7.5 5.5 9.5 9 12 9m0 0s2.5-5 4.5-3.5S14.5 9 12 9"/>',
        "truck": '<path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" d="M2 6h12v10H2zM14 9h4l3 3v4h-7z"/><circle cx="6" cy="18" r="1.8" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="17" cy="18" r="1.8" fill="none" stroke="currentColor" stroke-width="1.6"/>',
        "check": '<path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="m4 12 5 5L20 6"/>',
    }
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{paths[name]}</svg>'


# --- Shared chrome -----------------------------------------------------------
def head(title, description, path, image=None, extra_ld=None, robots=None):
    url = SITE["url"] + path
    img = SITE["url"] + (image or "/assets/og-image.jpg")
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Organization",
            "@id": SITE["url"] + "/#organization",
            "name": SITE["name"],
            "url": SITE["url"],
            "logo": SITE["url"] + "/assets/logo.webp",
            "image": img,
            "email": SITE["email"],
            "telephone": SITE["phone"],
            "foundingDate": SITE["founded"],
            "address": {
                "@type": "PostalAddress",
                "addressLocality": SITE["city"],
                "addressRegion": SITE["region"],
                "addressCountry": SITE["country"],
            },
            "sameAs": [SITE["instagram"]],
        },
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "@id": SITE["url"] + "/#website",
            "url": SITE["url"],
            "name": SITE["name"],
            "publisher": {"@id": SITE["url"] + "/#organization"},
        },
    ]
    if extra_ld:
        ld.extend(extra_ld)
    ld_json = "\n".join(
        f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>'
        for x in ld
    )
    robots_tag = f'\n<meta name="robots" content="{robots}">' if robots else ""
    return f"""<!doctype html>
<html lang="{SITE['lang']}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(url)}">{robots_tag}
<meta name="theme-color" content="#223023">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{e(img)}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/css/style.css">
<script>document.documentElement.className=document.documentElement.className.replace('no-js','js')</script>
{ld_json}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
{header()}
<main id="main">
"""


def header():
    links = "\n".join(f'  <a href="{href}">{label}</a>' for href, label in NAV)
    return f"""<header class="header">
<div class="wrap header__inner">
  <a class="brand" href="/" aria-label="{e(SITE['name'])} — home">
    <img src="/assets/favicon.svg" width="34" height="34" alt="">
    <span><span class="brand__name">Aarambh</span><span class="brand__sub">Luxury Candles</span></span>
  </a>
  <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><span></span></button>
  <nav class="nav" id="site-nav" aria-label="Primary">
{links}
    <a class="btn btn--primary" href="{wa_link('Hello Aarambh! I would like to order a candle.')}" target="_blank" rel="noopener">{icon('whatsapp')} Order on WhatsApp</a>
  </nav>
</div>
</header>
"""


def footer():
    cats = "\n".join(
        f'    <li><a href="/collection.html?scent={slug}">{label}</a></li>'
        for slug, label in CATEGORIES.items()
    )
    return f"""</main>
<footer class="footer">
<div class="wrap">
  <div class="footer__grid">
    <div class="footer__brand">
      <img src="/assets/favicon.svg" width="56" height="56" alt="">
      <p class="muted">Hand-poured {SITE['wax']} candles and gift hampers, made in small batches in {SITE['city']}.</p>
      <div class="social">
        <a href="{SITE['instagram']}" target="_blank" rel="noopener" aria-label="Aarambh on Instagram">{icon('instagram')}</a>
        <a href="{wa_link('Hello Aarambh!')}" target="_blank" rel="noopener" aria-label="Message Aarambh on WhatsApp">{icon('whatsapp')}</a>
      </div>
    </div>
    <div>
      <h2>Shop</h2>
      <ul>
        <li><a href="/collection.html">All candles</a></li>
{cats}
      </ul>
    </div>
    <div>
      <h2>Help</h2>
      <ul>
        <li><a href="/contact.html">Contact us</a></li>
        <li><a href="/faq-care.html">FAQ &amp; candle care</a></li>
        <li><a href="/shipping.html">Shipping</a></li>
        <li><a href="/returns.html">Returns &amp; refunds</a></li>
      </ul>
    </div>
    <div>
      <h2>Studio</h2>
      <ul>
        <li><a href="/#story">Our story</a></li>
        <li><a href="/#craft">How we make them</a></li>
        <li><a href="/contact.html#bulk">Bulk &amp; corporate</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        <li><a href="tel:{SITE['phone']}">{SITE['phone_display']}</a></li>
      </ul>
    </div>
  </div>
  <div class="footer__bottom">
    <p>&copy; 2026 {e(SITE['name'])}. All rights reserved.</p>
    <p><a href="/privacy.html">Privacy</a> &nbsp;&middot;&nbsp; <a href="/terms.html">Terms</a></p>
  </div>
</div>
</footer>
<a class="fab" href="{wa_link('Hello Aarambh! I have a question about your candles.')}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{icon('whatsapp')}</a>
<script src="/js/main.js" defer></script>
</body>
</html>
"""


# --- Product helpers ---------------------------------------------------------
def alt_for(p, i=0):
    base = f"{p['name']} — hand-poured {p['fragrance'].lower()} candle by Aarambh"
    return base if i == 0 else f"{p['name']} candle, view {i + 1}"


def card(p, imgs, eager=False):
    slug = imgs[p["id"]][0]
    loading = "eager" if eager else "lazy"
    prio = ' fetchpriority="high"' if eager else ""
    return f"""<article class="card reveal" data-category="{p['category']}">
  <div class="card__media">
    <img src="/assets/img/products/{slug}-600.webp"
         srcset="/assets/img/products/{slug}-600.webp 600w, /assets/img/products/{slug}.webp 1200w"
         sizes="(max-width: 640px) 46vw, (max-width: 1000px) 30vw, 260px"
         width="600" height="600" loading="{loading}"{prio} alt="{e(alt_for(p))}">
    <span class="card__cat">{CATEGORIES[p['category']]}</span>
  </div>
  <div class="card__body">
    <h3 class="card__title"><a href="/candles/{p['id']}.html">{e(p['name'])}</a></h3>
    <p class="card__tag">{e(p['tagline'])}</p>
    <div class="card__foot">
      <span class="card__price">{e(p['price'].split(' (')[0])}</span>
      <span class="card__scent">{e(p['fragrance'])}</span>
    </div>
  </div>
</article>"""


def product_ld(p, imgs):
    nums = price_numbers(p["price"])
    images = [f"{SITE['url']}/assets/img/products/{s}.webp" for s in imgs[p["id"]]]
    offer = {
        "@type": "Offer",
        "price": str(nums[0]) if nums else "0",
        "priceCurrency": "INR",
        "availability": "https://schema.org/InStock",
        "url": f"{SITE['url']}/candles/{p['id']}.html",
        "seller": {"@id": SITE["url"] + "/#organization"},
    }
    if len(nums) == 2:
        offer = {
            "@type": "AggregateOffer",
            "lowPrice": str(nums[0]),
            "highPrice": str(nums[1]),
            "priceCurrency": "INR",
            "offerCount": 2,
            "availability": "https://schema.org/InStock",
            "url": f"{SITE['url']}/candles/{p['id']}.html",
        }
    return {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p["name"],
        "description": p["tagline"],
        "image": images,
        "sku": p["id"],
        "category": CATEGORIES[p["category"]],
        "material": p["waxType"],
        "brand": {"@type": "Brand", "name": SITE["name"]},
        "offers": offer,
    }


def breadcrumb_ld(trail):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE["url"] + u}
            for i, (n, u) in enumerate(trail)
        ],
    }


def write(path, content):
    full = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return len(content)


def img_tag(slug, alt, sizes, w=600, h=750, eager=False, cls=""):
    loading = "eager" if eager else "lazy"
    prio = ' fetchpriority="high"' if eager else ""
    c = f' class="{cls}"' if cls else ""
    return (
        f'<img{c} src="/assets/img/products/{slug}-600.webp" '
        f'srcset="/assets/img/products/{slug}-600.webp 600w, /assets/img/products/{slug}.webp 1200w" '
        f'sizes="{sizes}" width="{w}" height="{h}" loading="{loading}"{prio} alt="{e(alt)}">'
    )


def legal_page(spec, path):
    body = ""
    for heading, paras in spec["sections"]:
        body += f"<h2>{heading}</h2>\n"
        if len(paras) > 1 and all(len(x) < 130 for x in paras):
            body += "<ul>" + "".join(f"<li>{x}</li>" for x in paras) + "</ul>\n"
        else:
            body += "".join(f"<p>{x}</p>\n" for x in paras)
    title = re.sub("&amp;", "&", spec["title"])
    return (
        head(
            f"{title} | {SITE['name']}",
            spec["description"],
            path,
            extra_ld=[breadcrumb_ld([("Home", "/"), (title, path)])],
        )
        + f"""<div class="wrap crumbs"><nav aria-label="Breadcrumb"><ol>
<li><a href="/">Home</a></li><li aria-current="page">{spec['h1']}</li>
</ol></nav></div>
<section class="section">
  <div class="wrap prose">
    <h1>{spec['h1']}</h1>
    <p class="lede">Last updated 10 August 2026.</p>
    {body}
    <h2>Questions</h2>
    <p>Message us on <a href="{wa_link('Hello Aarambh! I have a question.')}">WhatsApp</a>
       or email <a href="mailto:{SITE['email']}">{SITE['email']}</a>.</p>
  </div>
</section>
"""
        + footer()
    )



# --- Pages -------------------------------------------------------------------
def build_index(products, imgs, C):
    h = C.HERO
    featured = [p for p in products if p["id"] in (
        "luxe-collection", "matcha-mist", "peony-whisper", "black-velvet",
        "tiny-treasure", "classic-ace", "royal-urli-combo", "luminous-hamper")]
    cards = "\n".join(card(p, imgs, eager=(i < 4)) for i, p in enumerate(featured))
    meta = "\n".join(f'<li>{icon(k)} {v}</li>' for k, v in h["meta"])
    pillars = "\n".join(
        f'<div class="pillar reveal"><h3>{t}</h3><p class="muted">{b}</p></div>'
        for t, b in C.CRAFT["pillars"])
    quotes = "\n".join(
        f'''<figure class="quote reveal"><div class="stars" aria-hidden="true">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
<span class="visually-hidden">Rated 5 out of 5.</span><blockquote>&ldquo;{q}&rdquo;</blockquote>
<figcaption>{n} &middot; {c}</figcaption></figure>'''
        for q, n, c in C.TESTIMONIALS)
    story_body = "\n".join(f"<p class=\"muted\">{x}</p>" for x in C.STORY["body"])
    gift_points = "".join(f"<li>{icon('check')} {x}</li>" for x in C.GIFTING["points"])
    ig = "\n".join(
        f'<a href="{SITE["instagram"]}" target="_blank" rel="noopener" aria-label="View on Instagram">'
        + img_tag(s, f"Aarambh candles on Instagram — {s.replace('-', ' ')}", "(max-width:860px) 32vw, 190px", 600, 600)
        + "</a>"
        for s in ["bouquet", "matcha", "red-bouquet", "pink-hamper", "royal-urli", "coca-cola"])

    ld = [{
        "@context": "https://schema.org", "@type": "ItemList",
        "name": "Featured candles",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": p["name"],
             "url": f"{SITE['url']}/candles/{p['id']}.html"}
            for i, p in enumerate(featured)],
    }]
    return head(
        "Aarambh | Hand-Poured Soy Candles & Gift Hampers, India",
        "Hand-poured soy candles and gift hampers from Mumbai. Floral, fruity and earthy "
        "scents, return gifts from ₹199. Order on WhatsApp, delivered across India.",
        "/", extra_ld=ld) + f"""
<section class="hero">
  <div class="hero__media">
    {img_tag(h['image'], 'Strawberry-topped layered soy candle in a heavy glass tumbler, styled on a marble tray', '100vw', 1200, 800, eager=True)}
  </div>
  <div class="wrap hero__inner">
    <span class="label">{h['label']}</span>
    <h1>{h['h1']}</h1>
    <p>{h['lede']}</p>
    <div class="hero__actions">
      <a class="btn btn--gold" href="/collection.html">Shop the collection</a>
      <a class="btn btn--secondary" href="{wa_link('Hello Aarambh! I would like to order a candle.')}" target="_blank" rel="noopener">{icon('whatsapp')} Order on WhatsApp</a>
    </div>
    <ul class="hero__meta">{meta}</ul>
  </div>
</section>

<section class="section" id="collection">
  <div class="wrap">
    <div class="section-head reveal">
      <span class="label">The collection</span>
      <h2>Candles people actually buy twice.</h2>
      <p class="muted">Twenty-three designs across floral, fruity, earthy and novelty scents &mdash;
      from &#8377;199 mini jars to full gift hampers.</p>
    </div>
    <div class="grid">
{cards}
    </div>
    <p style="margin-top:var(--s6)"><a class="btn btn--secondary" href="/collection.html">View all 23 candles</a></p>
  </div>
</section>

<section class="section section--sand" id="story">
  <div class="wrap split">
    <div class="reveal">
      <span class="label">{C.STORY['label']}</span>
      <h2 style="margin:var(--s3) 0 var(--s4)">{C.STORY['h2']}</h2>
      {story_body}
    </div>
    <div class="reveal">{img_tag(C.STORY['image'], C.STORY['image_alt'], '(max-width:860px) 92vw, 520px', 1200, 900)}</div>
  </div>
</section>

<section class="section section--dark" id="craft">
  <div class="wrap">
    <div class="section-head reveal">
      <span class="label">{C.CRAFT['label']}</span>
      <h2>{C.CRAFT['h2']}</h2>
      <p class="muted">{C.CRAFT['intro']}</p>
    </div>
    <div class="pillars">
{pillars}
    </div>
  </div>
</section>

<section class="section" id="reviews">
  <div class="wrap">
    <div class="section-head reveal">
      <span class="label">From our customers</span>
      <h2>Sent, gifted, lit again.</h2>
    </div>
    <div class="quotes">
{quotes}
    </div>
  </div>
</section>

<section class="section section--sand" id="bulk">
  <div class="wrap split split--flip">
    <div class="reveal">{img_tag('pink-hamper', 'Pink gift hamper of assorted Aarambh candles packed in a presentation box', '(max-width:860px) 92vw, 520px', 1200, 900)}</div>
    <div class="reveal">
      <span class="label">{C.GIFTING['label']}</span>
      <h2 style="margin:var(--s3) 0 var(--s4)">{C.GIFTING['h2']}</h2>
      <p class="muted">{C.GIFTING['body']}</p>
      <ul class="trust" style="flex-direction:column;gap:var(--s2);align-items:flex-start">{gift_points}</ul>
      <p style="margin-top:var(--s5)">
        <a class="btn btn--primary" href="{wa_link('Hello Aarambh! I would like a quote for a bulk order.')}" target="_blank" rel="noopener">{icon('whatsapp')} Get a bulk quote</a>
      </p>
    </div>
  </div>
</section>

<section class="section" id="instagram">
  <div class="wrap">
    <div class="section-head reveal">
      <span class="label">{SITE['instagram_handle']}</span>
      <h2>From the studio.</h2>
    </div>
    <div class="ig-grid reveal">
{ig}
    </div>
    <p style="margin-top:var(--s5)"><a class="link-quiet" href="{SITE['instagram']}" target="_blank" rel="noopener">Follow us on Instagram</a></p>
  </div>
</section>
""" + footer()


def build_collection(products, imgs, C):
    cards = "\n".join(card(p, imgs, eager=(i < 4)) for i, p in enumerate(products))
    btns = '<button type="button" data-filter="all" aria-pressed="true">All candles</button>\n'
    btns += "\n".join(
        f'<button type="button" data-filter="{s}" aria-pressed="false">{l}</button>'
        for s, l in CATEGORIES.items())
    ld = [{
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": "The Aarambh candle collection",
        "url": SITE["url"] + "/collection.html",
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(products),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f"{SITE['url']}/candles/{p['id']}.html", "name": p["name"]}
                for i, p in enumerate(products)],
        },
    }, breadcrumb_ld([("Home", "/"), ("Collection", "/collection.html")])]
    return head(
        "Shop All Candles & Gift Hampers | Aarambh",
        "All 23 Aarambh candles — floral, fruity, earthy and novelty scents, hampers and "
        "return gifts from ₹199. Hand-poured soy wax, shipped across India.",
        "/collection.html", extra_ld=ld) + f"""
<div class="wrap crumbs"><nav aria-label="Breadcrumb"><ol>
<li><a href="/">Home</a></li><li aria-current="page">Collection</li></ol></nav></div>
<section class="section">
  <div class="wrap">
    <div class="section-head">
      <span class="label">The collection</span>
      <h1>All candles</h1>
      <p class="muted">Hand-poured in Mumbai in small batches. Every candle ships across India,
      and every order goes through WhatsApp so you can ask us anything before you buy.</p>
      <p class="muted" style="margin-top:var(--s3)"><strong data-count>{len(products)} candles</strong></p>
    </div>
    <h2 class="visually-hidden">Filter by scent family</h2>
    <div class="filters" data-filters role="group" aria-label="Filter by scent family">
{btns}
    </div>
    <div class="grid">
{cards}
    </div>
  </div>
</section>
<section class="section section--dark">
  <div class="wrap" style="text-align:center">
    <span class="label">Not sure which one?</span>
    <h2 style="margin:var(--s3) auto var(--s4)">Tell us the occasion &mdash; we'll suggest three.</h2>
    <p class="muted" style="margin-inline:auto">Birthday, housewarming, a hundred wedding favours, or something for your own shelf.</p>
    <p style="margin-top:var(--s5)">
      <a class="btn btn--gold" href="{wa_link('Hello Aarambh! Can you help me choose a candle?')}" target="_blank" rel="noopener">{icon('whatsapp')} Ask on WhatsApp</a>
    </p>
  </div>
</section>
""" + footer()


def build_product(p, products, imgs, C):
    slugs = imgs[p["id"]]
    main = slugs[0]
    thumbs = ""
    if len(slugs) > 1:
        thumbs = '<div class="pdp__thumbs" data-thumbs>' + "".join(
            f'<button type="button" data-full="/assets/img/products/{s}.webp" '
            f'data-alt="{e(alt_for(p, i))}" aria-current="{str(i == 0).lower()}" '
            f'aria-label="View image {i + 1}">'
            f'<img src="/assets/img/products/{s}-600.webp" width="150" height="150" loading="lazy" alt="">'
            f'</button>' for i, s in enumerate(slugs)) + "</div>"
    related = [x for x in products if x["category"] == p["category"] and x["id"] != p["id"]][:4]
    rel = "\n".join(card(x, imgs) for x in related)
    order = wa_link(f"Hello Aarambh! I'd like to order the {p['name']} ({p['price']}).")
    # Deliberately does not restate the wax — that varies per product and is in
    # the spec table above. Repeating it here contradicted products with a
    # different blend.
    trust = "".join(f"<li>{icon(k)} {v}</li>" for k, v in [
        ("hand", "Poured by hand in small batches"),
        ("gift", "Free gift wrap &amp; note"),
        ("truck", "Ships across India"),
    ])
    rows = [("Scent", p["fragrance"]), ("Wax", p["waxType"])]
    if p.get("type"):
        rows.append(("Style", p["type"]))
    rows += [
        ("Wick", "Unbleached cotton, hand-centred"),
        ("Made in", "Mumbai, India — poured by hand"),
    ]
    spec_rows = "\n".join(
        f"        <div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows)
    tail = f"{p['price'].split(' (')[0]}, hand-poured soy wax, shipped across India."
    desc = f"{p['name']} — {p['tagline']} {tail}"
    if len(desc) > 155:  # trim the tagline, never the price or the shipping promise
        room = 155 - len(f"{p['name']} — … {tail}")
        desc = f"{p['name']} — {p['tagline'][:room].rsplit(' ', 1)[0]}… {tail}"
    ld = [product_ld(p, imgs), breadcrumb_ld([
        ("Home", "/"), ("Collection", "/collection.html"),
        (p["name"], f"/candles/{p['id']}.html")])]
    return head(
        f"{p['name']} — {p['price'].split(' (')[0]} | Aarambh",
        desc, f"/candles/{p['id']}.html",
        image=f"/assets/img/products/{main}.webp", extra_ld=ld) + f"""
<div class="wrap crumbs"><nav aria-label="Breadcrumb"><ol>
<li><a href="/">Home</a></li><li><a href="/collection.html">Collection</a></li>
<li><a href="/collection.html?scent={p['category']}">{CATEGORIES[p['category']]}</a></li>
<li aria-current="page">{e(p['name'])}</li></ol></nav></div>

<section class="section" style="padding-top:var(--s6)">
  <div class="wrap pdp">
    <div class="pdp__gallery">
      <div class="pdp__main">
        <img data-main-image src="/assets/img/products/{main}-600.webp"
             srcset="/assets/img/products/{main}-600.webp 600w, /assets/img/products/{main}.webp 1200w"
             sizes="(max-width:900px) 92vw, 560px" width="600" height="600"
             fetchpriority="high" alt="{e(alt_for(p))}">
      </div>
      {thumbs}
    </div>
    <div>
      <span class="label">{CATEGORIES[p['category']]}</span>
      <h1>{e(p['name'])}</h1>
      <p class="pdp__price">{e(p['price'])}</p>
      <p class="lede">{e(p['tagline'])}</p>
      <dl class="spec">
{spec_rows}
      </dl>
      <div class="pdp__actions">
        <a class="btn btn--primary" href="{order}" target="_blank" rel="noopener">{icon('whatsapp')} Order on WhatsApp</a>
        <a class="btn btn--secondary" href="/contact.html#bulk">Order in bulk</a>
      </div>
      <ul class="trust">{trust}</ul>
      <p class="form-note" style="margin-top:var(--s4)">Because each candle is hand-poured, colour and
      finish vary slightly from the photographs. Care instructions ship in the box and are
      <a class="link-quiet" href="/faq-care.html">published here</a>.</p>
    </div>
  </div>
</section>

<section class="section section--sand">
  <div class="wrap">
    <div class="section-head"><span class="label">You might also like</span>
      <h2>More {CATEGORIES[p['category']].lower()} candles</h2></div>
    <div class="grid">
{rel}
    </div>
  </div>
</section>
""" + footer()


def build_faq(C):
    care = "\n".join(
        f'<details class="faq"><summary>{t}</summary><div class="faq__body"><p class="muted">{b}</p></div></details>'
        for t, b in C.CARE)
    faqs = "\n".join(
        f'<details class="faq"><summary>{q}</summary><div class="faq__body"><p class="muted">{a}</p></div></details>'
        for q, a in C.FAQ)
    safety = "".join(f"<li>{x}</li>" for x in C.SAFETY)
    ld = [{
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a).replace("&nbsp;", " ")}}
            for q, a in C.FAQ],
    }, breadcrumb_ld([("Home", "/"), ("FAQ & Care", "/faq-care.html")])]
    return head(
        "Candle Care & FAQ | How to Burn a Soy Candle | Aarambh",
        "How to burn a soy candle, why candles tunnel, wick trimming, storage and safety — "
        "plus answers on ordering, delivery and bulk gifting.",
        "/faq-care.html", extra_ld=ld) + f"""
<div class="wrap crumbs"><nav aria-label="Breadcrumb"><ol>
<li><a href="/">Home</a></li><li aria-current="page">FAQ &amp; Care</li></ol></nav></div>
<section class="section">
  <div class="wrap prose">
    <span class="label">Care &amp; questions</span>
    <h1 style="margin:var(--s3) 0 var(--s4)">Get every hour out of it.</h1>
    <p class="lede">A soy candle rewards a little attention. Six habits will roughly double
    how long yours lasts and how well it throws scent.</p>
  </div>
  <div class="wrap prose" style="margin-top:var(--s6)">
{care}
  </div>
</section>

<section class="section section--dark">
  <div class="wrap prose">
    <span class="label">Safety</span>
    <h2 style="margin:var(--s3) 0 var(--s4);color:var(--ivory)">Five rules, no exceptions.</h2>
    <ul class="muted">{safety}</ul>
  </div>
</section>

<section class="section">
  <div class="wrap prose">
    <span class="label">Questions</span>
    <h2 id="faq" style="margin:var(--s3) 0 var(--s4)">Frequently asked</h2>
{faqs}
    <p style="margin-top:var(--s6)">Still unsure?
      <a class="link-quiet" href="{wa_link('Hello Aarambh! I have a question about candle care.')}">Ask us on WhatsApp</a>.</p>
  </div>
</section>
""" + footer()


def build_contact(C):
    ld = [breadcrumb_ld([("Home", "/"), ("Contact", "/contact.html")]), {
        "@context": "https://schema.org", "@type": "ContactPage",
        "url": SITE["url"] + "/contact.html",
        "mainEntity": {"@id": SITE["url"] + "/#organization"},
    }]
    return head(
        "Contact Us | Bulk & Wedding Orders | Aarambh",
        "Talk to the Aarambh studio in Mumbai. WhatsApp us for orders, bulk pricing, "
        "wedding favours, corporate hampers or a custom scent.",
        "/contact.html", extra_ld=ld) + f"""
<div class="wrap crumbs"><nav aria-label="Breadcrumb"><ol>
<li><a href="/">Home</a></li><li aria-current="page">Contact</li></ol></nav></div>
<section class="section">
  <div class="wrap split">
    <div>
      <span class="label">Contact</span>
      <h1 style="margin:var(--s3) 0 var(--s4)">Talk to the studio.</h1>
      <p class="lede">WhatsApp is the fastest way to reach us &mdash; that's where orders,
      photographs and delivery updates all happen. We usually reply within a few hours.</p>
      <div class="pdp__actions">
        <a class="btn btn--primary" href="{wa_link('Hello Aarambh!')}" target="_blank" rel="noopener">{icon('whatsapp')} {SITE['phone_display']}</a>
        <a class="btn btn--secondary" href="mailto:{SITE['email']}">Email us</a>
      </div>
      <dl class="spec">
        <div><dt>WhatsApp &amp; phone</dt><dd><a class="link-quiet" href="tel:{SITE['phone']}">{SITE['phone_display']}</a></dd></div>
        <div><dt>Email</dt><dd><a class="link-quiet" href="mailto:{SITE['email']}">{SITE['email']}</a></dd></div>
        <div><dt>Instagram</dt><dd><a class="link-quiet" href="{SITE['instagram']}" target="_blank" rel="noopener">{SITE['instagram_handle']}</a></dd></div>
        <div><dt>Studio</dt><dd>{SITE['city']}, {SITE['region']}, India<br><span class="muted">By appointment only</span></dd></div>
        <div><dt>Hours</dt><dd>Monday to Saturday, 10am &ndash; 7pm IST</dd></div>
      </dl>
    </div>
    <div>
      <form class="reveal" data-handoff="mailto:{SITE['email']}" data-subject="Website enquiry"
            style="background:var(--sand);padding:var(--s5);border-radius:var(--radius)">
        <h2 style="font-size:1.5rem;margin-bottom:var(--s4)">Send us a message</h2>
        <div class="field">
          <label for="name">Your name</label>
          <input id="name" name="name" type="text" autocomplete="name" required>
        </div>
        <div class="field">
          <label for="email">Email address</label>
          <input id="email" name="email" type="email" autocomplete="email" required>
        </div>
        <div class="field">
          <label for="subject">What's this about?</label>
          <select id="subject" name="topic">
            <option>An order I've placed</option>
            <option>Bulk / corporate order</option>
            <option>Wedding favours or return gifts</option>
            <option>A custom scent</option>
            <option>Something else</option>
          </select>
        </div>
        <div class="field">
          <label for="message">Message</label>
          <textarea id="message" name="message" required
            placeholder="Occasion, quantity and the date you need them by."></textarea>
        </div>
        <button class="btn btn--primary btn--block" type="submit">Send message</button>
        <p class="form-status" role="status" aria-live="polite"></p>
        <p class="form-note" style="margin-top:var(--s3)">This form opens your email app. For an
        instant reply, message us on WhatsApp instead.</p>
      </form>
    </div>
  </div>
</section>

<section class="section section--sand" id="bulk">
  <div class="wrap">
    <div class="section-head">
      <span class="label">{C.GIFTING['label']}</span>
      <h2>{C.GIFTING['h2']}</h2>
      <p class="muted">{C.GIFTING['body']}</p>
    </div>
    <ul class="trust" style="gap:var(--s4) var(--s6)">
      {''.join(f"<li>{icon('check')} {x}</li>" for x in C.GIFTING['points'])}
    </ul>
    <p style="margin-top:var(--s6)">
      <a class="btn btn--primary" href="{wa_link('Hello Aarambh! I would like a quote for a bulk order. Occasion: , Quantity: , Date needed: ')}" target="_blank" rel="noopener">{icon('whatsapp')} Get a bulk quote</a>
    </p>
  </div>
</section>
""" + footer()


def build_404():
    return head("Page not found | Aarambh Luxury Candles",
                "That page doesn't exist. Browse the Aarambh candle collection instead.",
                "/404.html", robots="noindex, follow") + f"""
<section class="section" style="text-align:center;padding-block:clamp(5rem,14vw,9rem)">
  <div class="wrap">
    <span class="label">404</span>
    <h1 style="margin:var(--s4) 0">This page has burnt out.</h1>
    <p class="muted" style="margin-inline:auto">The link may be old, or we may have moved it.
    The whole collection is one click away.</p>
    <p style="margin-top:var(--s6);display:flex;gap:var(--s3);justify-content:center;flex-wrap:wrap">
      <a class="btn btn--primary" href="/collection.html">Shop the collection</a>
      <a class="btn btn--secondary" href="/">Back to home</a>
    </p>
  </div>
</section>
""" + footer()


# --- Entry point -------------------------------------------------------------
def main():
    import content as C
    products = json.load(open(os.path.join(ROOT, "data/products.json"), encoding="utf-8"))
    for p in products:
        p["fragrance"] = C.FRAGRANCE_FIXES.get(p["fragrance"], p["fragrance"])
    imgs = json.load(open(os.path.join(ROOT, "data/imgmap.json"), encoding="utf-8"))

    pages = {
        "/index.html": build_index(products, imgs, C),
        "/collection.html": build_collection(products, imgs, C),
        "/faq-care.html": build_faq(C),
        "/contact.html": build_contact(C),
        "/shipping.html": legal_page(C.SHIPPING, "/shipping.html"),
        "/returns.html": legal_page(C.RETURNS, "/returns.html"),
        "/privacy.html": legal_page(C.PRIVACY, "/privacy.html"),
        "/terms.html": legal_page(C.TERMS, "/terms.html"),
        "/404.html": build_404(),
    }
    for p in products:
        pages[f"/candles/{p['id']}.html"] = build_product(p, products, imgs, C)

    total = 0
    for path, content in pages.items():
        total += write(path, content)

    # robots.txt + sitemap.xml
    write("/robots.txt", f"""User-agent: *
Allow: /
Disallow: /assets/img/products/_sheet.html

Sitemap: {SITE['url']}/sitemap.xml
""")
    urls = ["/", "/collection.html", "/faq-care.html", "/contact.html",
            "/shipping.html", "/returns.html", "/privacy.html", "/terms.html"]
    urls += [f"/candles/{p['id']}.html" for p in products]
    entries = "\n".join(
        f"  <url><loc>{SITE['url']}{u}</loc>"
        f"<changefreq>{'weekly' if u in ('/', '/collection.html') else 'monthly'}</changefreq>"
        f"<priority>{'1.0' if u == '/' else ('0.9' if u == '/collection.html' else '0.7')}</priority></url>"
        for u in urls)
    write("/sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
""")
    print(f"Built {len(pages)} pages + robots.txt + sitemap.xml ({total // 1024} KB of HTML)")
    for path in sorted(pages):
        print(f"  {path}")


if __name__ == "__main__":
    main()
