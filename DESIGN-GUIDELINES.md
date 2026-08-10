# Aarambh Luxury Candles — Design Guidelines

**Version 1.0** · Derived from the existing logo, catalogue and brand copy.

---

## 1. Positioning — read this before designing anything

The old site was styled like a €90 European niche house (Aesop / Cire Trudon). The actual
catalogue is **₹199–₹1,999**, and it is built around *gifting*: return gifts, hampers,
combos, wedding favours, corporate orders.

That gap is the single biggest design problem. Ultra-minimal "luxury whisper" design makes a
₹249 candle look mispriced and hides the thing customers actually want to see — **what it
looks like, what it costs, how to order it.**

**The target is "considered gifting", not "austere luxury".**

| Do | Don't |
| --- | --- |
| Warm, generous, tactile | Cold, sparse, gallery-white |
| Price visible on every product | Price hidden behind "Enquire" |
| Photography large and central | Photography cropped to slivers |
| One clear action per screen | Scroll-cinema with no exit |
| Festive/gifting language | Perfumery jargon |

**Brand words:** warm · handmade · generous · calm · Indian-modern
**Not:** austere · clinical · exclusive · cold

---

## 2. Colour

Sampled directly from the brand logo. Every pairing below is contrast-tested (WCAG 2.1).

| Token | Hex | Role |
| --- | --- | --- |
| `--forest` | `#223023` | Primary brand. Headers, footer, buttons, dark sections |
| `--forest-deep` | `#16201A` | Footer base, image overlays |
| `--gold` | `#D5AA65` | Accent — **only on dark**. Rules, icons, small caps |
| `--gold-deep` | `#835E30` | Accent for text **on light** backgrounds |
| `--ivory` | `#FBF8F3` | Page background |
| `--sand` | `#F1EADF` | Alternate section background, cards |
| `--ink` | `#1A1C1A` | Body text |
| `--muted` | `#5A6459` | Secondary text, captions, meta |

### Verified contrast (do not improvise new pairings)

| Pair | Ratio | Verdict |
| --- | --- | --- |
| ink on ivory | 16.2 | AA / AAA |
| forest on ivory | 13.1 | AA / AAA |
| muted on ivory | 5.8 | AA |
| **gold-deep on ivory** | 5.5 | AA |
| ivory on forest | 13.1 | AA / AAA |
| **gold on forest** | 6.5 | AA |
| gold-deep on sand | 4.9 | AA |
| ~~gold on ivory~~ | 2.0 | **FAILS — never use** |

> The one rule people break: `--gold` (`#D5AA65`) is a *decorative* gold. On a light
> background it is invisible to a large share of readers. Use `--gold-deep` there.
>
> `--gold-deep` is set dark enough to clear AA on **sand** as well as ivory, because the
> small-caps labels are 11px and sand is the harder background of the two.

### Proportion

Roughly **70% ivory/sand · 20% forest · 10% gold**. Gold is a seasoning — hairline rules,
a small-caps label, an icon, a focus ring. It is never a fill for a large area and never a
gradient.

---

## 3. Typography

**Zero font downloads.** The old site shipped 20 MB of assets; the rebuild spends nothing on
webfonts and still reads as a luxury brand, because the system serif stack on Apple and
Windows devices is genuinely good (Iowan Old Style / Palatino / Georgia).

```css
--font-display: ui-serif, "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
--font-body:    ui-sans-serif, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
```

*If you later want the logo's exact serif,* self-host **Cormorant Garamond** — `woff2`,
weights 400 + 600 only, `font-display: swap`, subset to `latin`. Budget: ≤ 45 KB total. Never
link Google Fonts directly (third-party request + a render-blocking round trip).

### Scale — fluid, no media queries needed

| Token | Size | Use |
| --- | --- | --- |
| `--fs-display` | `clamp(2.6rem, 7vw, 4.6rem)` | Hero `<h1>` only |
| `--fs-h2` | `clamp(1.9rem, 4vw, 2.9rem)` | Section headings |
| `--fs-h3` | `clamp(1.15rem, 2vw, 1.4rem)` | Product names, card titles |
| `--fs-body` | `clamp(1rem, 1.6vw, 1.0625rem)` | Paragraphs |
| `--fs-small` | `0.875rem` | Meta, captions, footer |
| `--fs-label` | `0.6875rem` | Small-caps labels, `0.18em` tracking |

**Rules**
- Serif for headings and prices. Sans for body, UI and navigation.
- Body line-height `1.7`; headings `1.15`. Measure capped at **68 characters** (`max-width: 68ch`).
- Small-caps labels: uppercase, `letter-spacing: .18em`, `--gold-deep` on light / `--gold` on dark.
- Never letterspace lowercase body text. Never centre a paragraph longer than two lines.

---

## 4. Layout & spacing

8px base scale — `4 · 8 · 16 · 24 · 32 · 48 · 64 · 96 · 128`, exposed as `--s1`…`--s9`.

```css
--maxw: 1200px;        /* content container */
--maxw-prose: 68ch;    /* reading column   */
--gutter: clamp(1.25rem, 5vw, 4rem);
```

- **Section rhythm:** `clamp(4.5rem, 10vw, 8rem)` vertical padding. Consistent everywhere —
  rhythm is what makes a simple page feel designed.
- **Product grid:** `repeat(auto-fill, minmax(260px, 1fr))` — 4 up on desktop, 2 up on mobile.
  **Two across on mobile, not one.** A gifting catalogue needs to be scannable; one giant card
  per screen buries 23 products.
- Cards: `--sand` background, `12px` radius, no drop shadows. Depth comes from the background
  step, not from shadow.
- Images: fixed `aspect-ratio: 1/1`, `object-fit: cover`. Never let the grid reflow on load.
  Square is chosen deliberately: most of the existing photography is square Instagram
  creatives with text baked in, and a portrait crop slices those headlines mid-word. Move to
  `4/5` once the shoot in §6 replaces them.

---

## 5. Motion

The old site tied reveal animations to raw scroll position, so any anchor jump or restored
scroll landed on a blank white screen. **That is the bug to design out.**

```css
/* Reveals: IntersectionObserver only. Never scroll-position math. */
.reveal { opacity: 0; transform: translateY(14px); }
.reveal.is-in { opacity: 1; transform: none; transition: opacity .6s ease, transform .6s ease; }
```

**Non-negotiables**
1. Content is **visible by default**; JS *adds* the hidden state (`.js` class on `<html>`).
   No JS, or JS fails → the page is fully readable.
2. `@media (prefers-reduced-motion: reduce)` → all transitions `0.01ms`, everything visible.
3. Durations `200–600ms`, easing `cubic-bezier(.22,.61,.36,1)`. Nothing longer than 600ms.
4. Hover: `transform: translateY(-2px)` and a slight image scale (`1.03`). That's the whole
   vocabulary.
5. **No scroll-jacking, no frame sequences, no parallax.**

---

## 6. Imagery

- Real product photography only. Every image ships as **WebP at two widths** (600 / 1200)
  with `srcset`, explicit `width`/`height`, and `loading="lazy"` on everything below the fold.
- Hero image is `fetchpriority="high"` and **not** lazy-loaded. Exactly one such image per page.
- Budget: **≤ 60 KB per card image, ≤ 500 KB total per page view.**
- `alt` text describes the product and scent — "Matcha Mist candle in a frosted glass tumbler
  with cream wax topping" — not "candle".
- Backgrounds behind text need a `--forest-deep` scrim at 55–70% opacity, or the text moves off
  the image. Cream text on a busy photo was unreadable on the old build.

---

## 7. Components

**Buttons** — 3 variants, nothing more.

| Variant | Style | Use |
| --- | --- | --- |
| Primary | forest fill, ivory text | "Order on WhatsApp" — one per view |
| Secondary | 1px forest border, transparent | "View collection" |
| Quiet | text + gold-deep underline | inline links |

Min height **48px**, horizontal padding `--s4`. Focus: `outline: 2px solid var(--gold-deep);
outline-offset: 3px` — visible on every interactive element, never removed.

**Product card:** image → name → scent label → **price** → WhatsApp action. Price is serif and
never hidden. Every card's action deep-links to WhatsApp with the product name pre-filled.

**Section header:** small-caps gold label → serif `h2` → optional one-line intro, `--muted`.
This one pattern repeats down the whole page and does most of the design work.

---

## 8. Accessibility floor

- One `<h1>` per page, heading levels never skipped.
- All text meets AA (see §2). Never communicate with colour alone.
- Visible focus everywhere; skip-to-content link first in tab order.
- Touch targets ≥ 44×44px.
- Decorative images `alt=""`; icons that carry meaning get accessible names.
- Forms: real `<label>`s, `aria-live` on validation messages, errors in text not just colour.

---

## 9. SEO baseline (build-time, not an afterthought)

Every page ships with: unique `<title>` (≤60 chars) and `<meta name="description">` (≤155),
canonical, Open Graph + Twitter card with a 1200×630 image, `<html lang="en-IN">`, one `<h1>`,
and JSON-LD. `Organization` + `WebSite` sitewide; `Product` with `offers`/`priceCurrency: INR`
on the collection; `BreadcrumbList` on subpages; `FAQPage` on the FAQ. Plus `robots.txt`,
`sitemap.xml`, and a real **404 that returns 404** — the old SPA rewrite returned 200 for every
mistyped URL, which lets Google index infinite phantom pages.

---

## 10. Performance budget

| Metric | Budget |
| --- | --- |
| HTML (gzipped) | ≤ 25 KB |
| CSS | ≤ 15 KB, one file, no framework |
| JS | ≤ 8 KB, vanilla, deferred |
| Images per view | ≤ 500 KB |
| **Total first load** | **≤ 600 KB** |
| LCP on 4G | < 2.0 s |

For reference, the previous build was **21 MB**, 19.9 MB of it a 192-frame WebP scroll
sequence. The rule that prevents a repeat: **no decorative asset may exceed 100 KB.**

---

## 11. Voice

Warm and specific. Short sentences. Concrete nouns.

> "Hand-poured in small batches in Pune. Soy and apricot kernel wax, cotton wick, 40-hour burn."

Not: *"true luxury whispers—it does not shout."*

**Claims discipline.** The old copy told three different wax stories on one page — "coconut and
soy", "organic beeswax with natural coconut wax", and (in the product data) "100% natural soy &
apricot kernel blend". Beeswax also isn't vegan, so those claims contradict each other.
**Pick one wax story and use it in every single place.** This rebuild standardises on the
product data — *soy & apricot kernel* — pending your confirmation.

Drop "100% organic" and "zero synthetic additives" unless you hold certification; both are
regulated-adjacent claims. "Formulated in Grasse, France" sitting beside them invites exactly
the scrutiny you don't want.
