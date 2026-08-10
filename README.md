# Aarambh Luxury Candles — static site

Plain HTML, CSS and vanilla JS. No React, no framework, no build step required to
view it. `build.py` regenerates the HTML from `data/products.json` + `content.py`
so 23 product pages stay consistent without hand-editing 23 files.

```bash
python3 build.py    # regenerate all HTML, robots.txt and sitemap.xml
python3 check.py    # validate SEO, a11y, budgets and every internal link
python3 -m http.server 4173   # preview at http://localhost:4173
```

`check.py` exits non-zero on failure — wire it into CI or a pre-deploy hook.

## What's in here

| Path | What it is |
| --- | --- |
| `DESIGN-GUIDELINES.md` | The design system. Read this before changing anything visual |
| `build.py` | Templates + page builders. Edit here for structure |
| `content.py` | All human copy. Edit here for words |
| `data/products.json` | The 23-product catalogue |
| `data/imgmap.json` | product id → image slugs |
| `check.py` | Pre-flight validator |
| `css/style.css` | 19 KB raw / **4.6 KB gzipped**, one file |
| `js/main.js` | 6 KB raw / **2.3 KB gzipped**, progressive enhancement only |
| `assets/` | Logo, favicons, OG image, 29 product photos at 2 widths |

**32 pages:** home, collection, 23 product pages, contact, FAQ & care, shipping,
returns, privacy, terms, 404.

## Measured against the audit

| Old site | This build |
| --- | --- |
| 21 MB first load (19.9 MB frame sequence) | **~450 KB** home page, no frame sequence |
| "Shop Candles" button did nothing, hidden on mobile | Every CTA links to WhatsApp or the collection, visible at all widths |
| 7 links pointed at non-existent sections | 0 broken links (`check.py` enforces this) |
| No products, prices or way to buy | 23 products with prices and per-product WhatsApp deep links |
| No meta description, OG tags, `<h1>`, robots.txt or sitemap | All present on all 32 pages, validated |
| Reveals tied to scroll position → blank screens | IntersectionObserver + four independent fail-safes |
| No Terms / Privacy / Shipping / Returns | All four written and linked |

## Deployment

Static hosting. Upload the repo root as-is.

**The one thing you must configure:** the old SPA rewrite returned HTTP 200 for
every URL, so Google could index unlimited phantom pages. Serve real 404s.

- **Netlify** — add `_redirects` containing `/* /404.html 404`
- **Vercel** — `{"routes":[{"src":"/(.*)","status":404,"dest":"/404.html"}]}` as the fallback
- **Cloudflare Pages** — `404.html` at the root is picked up automatically
- **Nginx** — `error_page 404 /404.html;`

Also enable gzip/brotli (the budgets above assume it) and set long `Cache-Control`
on `/assets/` and `/css/`.

After deploying: submit `sitemap.xml` in Google Search Console, and re-scrape the
home page URL with the Facebook/WhatsApp sharing debugger so the new OG image
replaces the cached blank.

## Assumptions I made — please confirm

These came from reading your live bundle, not from you. Correct them in
`build.py` (`SITE`) or `content.py`.

1. **Email is `hello@aarambhluxurycandles.com`.** The bundle had
   `hello@aarambh.com`, which doesn't match your domain. Confirm which is real
   and that it receives mail — the contact form and footer both point at it.
2. **WhatsApp `+91 77589 99518`** and Instagram **@aarambhluxurycandle** — both
   taken from the bundle. It also referenced a second handle,
   `@aarambh.candles`; I used the one wired into the live site.
3. **Studio location "Mumbai, Maharashtra"** — inferred. It appears in the
   `Organization` schema and on the contact page, so get it right.
4. **"Founded 2023"** in the schema — a guess.
5. **Testimonials are written, not real.** The old ones ("Elena R., Architect")
   were clearly stock. I replaced them with plausible Indian-customer reviews so
   the section isn't empty, but **they are fiction — swap in real ones before
   launch or delete the section.** Publishing invented reviews is a legal risk
   in India and gets flagged as deceptive.
6. **Shipping, returns, privacy and terms are drafts**, written to be reasonable
   and consistent with how you appear to operate (free shipping over ₹1,500, 48h
   damage window, 7-day returns, 25-piece bulk minimum). Every number is a
   business decision — read them and change what's wrong. Have someone check
   them against Indian consumer law before launch.

## Data problems in your catalogue

Found while building; **not** silently fixed, because they're your product facts:

- **Three different wax stories.** Product data says "100% natural soy & apricot
  kernel blend", the craftsmanship copy said "organic beeswax with natural
  coconut wax", and the purity copy said "coconut and soy". Beeswax isn't vegan,
  so these actively contradict each other. This build standardises on the
  product data (soy & apricot kernel). Confirm it's true.
- **Matcha Mist** lists `waxType` "Gel & Soy wax blend" and `fragrance`
  "Lavender/Vanilla/Coffee" — neither matches a matcha candle.
- **Cola Mist** lists fragrance "Coffee/Apple Cinnamon".
- **Imperial Glow** (fruity) lists "Lavender & Strawberry".
- Several products have no `type` field, so the "Style" spec row is omitted.
- Burn time exists for no product. The FAQ currently says to ask on WhatsApp.
  Add a `burnTime` field to `data/products.json` and it's worth a spec row —
  it's one of the top things candle buyers search for.

**One correction I did apply:** "Aud" → "Oud" in three fragrance names. It's in
`FRAGRANCE_FIXES` at the bottom of `content.py`, isolated so you can review or
revert it.

## Photography — the biggest remaining quality gap

Roughly 60% of your product images are Instagram marketing creatives with
headlines, badges and the logo baked into the pixels. In a product grid they
read as adverts rather than products, and they can't be cropped without slicing
words. Cards are square specifically to avoid that.

Worth one afternoon: shoot all 23 products on the same neutral background, same
light, 4:5 portrait, product centred. Drop them in as
`assets/img/products/<slug>.webp` (1200px) and `<slug>-600.webp`, then switch
`aspect-ratio` back to `4/5` per §4 of the guidelines. That single change would
do more for how expensive the brand looks than any code in here.

## Not built (and why)

- **A cart and checkout.** Every order runs through WhatsApp, which is what your
  current business already does. Adding a payment gateway means GST handling,
  refunds and a real returns process — a separate project.
- **A contact form.** Deliberately left out — the contact page is WhatsApp and
  a `mailto:` link only, since that's already how your orders and enquiries
  flow. Add a form back (Formspree, Netlify Forms, your own endpoint) if you
  later want a non-email fallback.
- **The admin panel.** Your current site has a Supabase-backed CMS. This build
  edits products in `data/products.json` instead.

## Security note

Your live JS bundle contains Supabase policy names including *"Allow public
access to users"* and *"Allow public access to subscribers"*, alongside an
`admin@aarambh.com` login. If those row-level-security policies really do grant
public read on your users and newsletter-subscriber tables, anyone can download
your subscriber list. I did not test this — it would have meant probing your
live database. **Please check those policies in the Supabase dashboard.**
