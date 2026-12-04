# TruNrth Intelligence — Website v2 Handover

**For:** whoever builds the next version of www.trunrth.co.za
**From:** Daniel Griesel (owner) · brief compiled 26 Nov 2026
**Status of current site:** live, September 2026 build, single file (`TN_Website_Cinematic.html`, ~900 KB) deployed on Netlify by drag-and-drop

Read this whole document before touching anything. Sections 1–3 are the why; sections 4–9 are the exact spec; section 10 is the checklist you deliver against.

---

## 1 · What the business is, in one paragraph

TruNrth Intelligence, Middelburg, Mpumalanga, South Africa. Builds bespoke business software and automation systems for SA companies — depots and distribution, accounting practices, construction and mining, project finance, procurement, workforce/payroll, meetings, and now agriculture. Positioning: *we remove the admin so the owner's people spend their hours where it counts.* Tagline: **Intelligence for the Visionary.** AI is used where it fits and is never the hero. The brand must never read as an "AI agency".

Contact details (identical everywhere, including schema):
`TruNrth Intelligence · Middelburg, Mpumalanga, South Africa · admin@trunrth.co.za · 082 303 0857 (+27 82 303 0857) · https://www.trunrth.co.za · LinkedIn: linkedin.com/company/trunrth-intelligence`

## 2 · The problem with the current site (audit, 26 Nov 2026)

What works: the look and feel (keep it), the portal intro, the hero, the "What changes" band, the five-step "How it works" flow, the FAQ, the clean footer, legal pages, schema, sitemap.

What doesn't:

| Problem | Evidence | Consequence |
|---|---|---|
| **Systems are hidden** | The 7 systems live on a 4th "page" inside the single file, behind the "Our Work" nav link, inside a sticky "cinema" stage with full interactive mock-ups | A visitor who doesn't click twice never sees a single system. On a phone the demos are cramped. |
| **One page tries to rank for everything** | One URL, one H1 | Can't rank for "depot management system" *and* "farm management software" *and* "accounting practice software" |
| **Too heavy** | 898 KB single file: 229 KB inline JS, 117 KB CSS, 194 KB base64 images, + GSAP + three.js from CDN | Slow first paint on mobile; intro can't start until the whole file arrives |
| **Four footers / four hero blocks** | The file contains 4 "pages" each with its own footer | Maintenance mess; confusing to edit |
| **Hero says nothing searchable** | "Intelligence for the Visionary" + abstract subline | Google has no idea this is a software company |
| **Industries are mentioned but not structured** | Words appear in copy; there is no industries section or page | No local/industry SEO; agriculture barely present |
| **A rounded top corner on the page** | Reported by the owner; not located in CSS in the audit | Fix it first; ask for a screenshot if it isn't obvious — it's the kind of thing that makes a site look amateur |

## 3 · The decision: a multi-page site, systems first

Agreed with the owner on 26 Nov 2026:

1. **One clean home page** — overview only. Every system and every industry gets a card that links to its own page.
2. **A page per system** (`/systems/<slug>`) — the depth: problem, flow with screenshots, results, under the hood, trailer video, related industries.
3. **A page per industry** (`/industries/<slug>`) — the problems in that industry, the systems that apply, an industry FAQ. This is the local-SEO engine.
4. **Screenshots, not videos, on the home page.** Cards show one strong screenshot in a dark frame. Hover = subtle lift + "See the system →". No hover-cycling galleries (phones don't hover; cycling images blur into flicker). Extra screenshots live on the system page with captions. Trailers embed on the system page only.
5. **Keep the brand.** Same palette, type, gold rules, dark/cream rhythm, portal intro, footer.

Roughly 7 system pages + 8 industry pages + home + legal = ~20 URLs, one shared design system.

## 4 · Site map and URL scheme

```
/                                   Home
/systems/                           Systems index (optional; home can serve this)
/systems/rasie                      Distribution Intelligence (RASIE)
/systems/matty                      Meeting Intelligence (MATTY)
/systems/aria                       Accounting Intelligence (ARIA)
/systems/ora                        Construction Operations (ORA)
/systems/cobi                       Project Finance Intelligence (COBI)
/systems/signet                     Procurement Intelligence (Signet)
/systems/rick                       Workforce Intelligence (RICK)
/systems/<new>                      any new systems Daniel supplies (see §6)
/industries/agriculture             ← priority
/industries/logistics-distribution
/industries/mining-construction
/industries/accounting-practices
/industries/medical-practices
/industries/manufacturing
/industries/retail-wholesale
/industries/hospitality
/software-development-middelburg    keep (exists, local SEO)
/business-automation-mpumalanga     keep (exists, local SEO)
/blog/ + 22 posts                   keep
/privacy  /paia  /legal             keep (11 yellow placeholders still to be filled by Daniel)
```

Clean URLs (no `.html`). Netlify handles this with `index.html` in folders or a `_redirects`/pretty-URL setting. Keep `www.` as the primary; bare domain redirects to it.

## 5 · Page specs

### 5.1 Home

Sections in order. Keep sections marked **keep** verbatim from the current build unless noted.

1. **Portal intro** — keep. (three.js; plays every visit, ~3.9 s desktop / 3.35 s mobile, tap to skip, 6.5 s failsafe, reduced-motion bypass.) It must *not* block first paint: load three.js async and show the page beneath if it fails.
2. **Hero** — rewrite the subline so it is searchable. Keep the visual. Suggested:
   H1: *Intelligence for the Visionary* (brand line stays the H1 for recognition)
   Sub: *Bespoke business software and automation systems, built in Middelburg for South African companies — from depots and farms to practices and sites.*
   CTA: *See the systems* (anchors to §3 below) · *Start a conversation*
3. **Systems** — NEW, the heart of the page. Eyebrow *What we've built*. H2: *Systems that run the work.* A responsive grid of cards (3-up desktop, 2-up tablet, 1-up mobile). Card = screenshot in dark rounded frame with the system's accent as a thin edge → codename + name → industry tag → one sentence → three bullets → "See the system →". Whole card is the link. Hover: translateY(-4px), shadow deepens, screenshot scales 1.02. Nothing else.
4. **Industries** — NEW. Eyebrow *Who we build for*. H2: *Different industries. Same pattern: the admin was eating the day.* 8 cards, 4-up/2-up/1-up: industry name, the one-line problem, "Systems for this →". Agriculture first.
5. **What changes** — keep ("Hours back. Errors gone. Leadership back on the business." + 8 outcomes).
6. **How it works** — keep (Discover → Model → Engineer → Integrate → Operate flow with In/Out lines).
7. **FAQ** — keep the 7, add 4 industry-flavoured ones (see §8).
8. **CTA band + footer** — keep the September footer: logo + tagline / nav row (legal links dimmed) / Let's Talk pill / one bottom line with © 2026, location, email, phone. **One footer only.**

Delete: the 4-page SPA mechanism, the corridor, the proc-stage, the cinema stage, the sys-index, the three extra footers.

### 5.2 System page template (`/systems/<slug>`)

1. Breadcrumb: Home › Systems › RASIE
2. Hero: eyebrow = industry · H1 = *RASIE — Depot & Distribution Intelligence* · one sentence · accent-coloured tagline line (e.g. *Orders · Stock · Dispatch · Invoicing · One screen*) · hero screenshot large
3. **The problem** — 3–4 sentences, physical and specific ("orders arrived by WhatsApp, someone retyped each one…")
4. **How it works** — one block per flow step: number, label, screenshot with caption, two-line explanation. 4–6 steps.
5. **The result** — three big lines (serif) each with a small gold sub-line (the "No paperwork / No manual tracking / Just a review here and there" pattern)
6. **Under the hood** — three short lines: built with · AI used for · AI *not* used for (the last one is the trust line; always include it)
7. **Watch it work** — the trailer, `<video>` with poster, `preload="none"`, muted autoplay off; MP4 hosted on Netlify (large files) or an unlisted YouTube embed with lazy-load
8. **Built for** — the industries this applies to, as links to industry pages
9. FAQ (3–5 questions specific to this system) + CTA + footer

### 5.3 Industry page template (`/industries/<slug>`)

1. Breadcrumb · H1 = *Software and automation for agriculture* (pattern: "Software and automation for <industry>")
2. Intro paragraph that names the place: Mpumalanga, Middelburg, South Africa
3. **The problems we keep seeing** — 4–6 short items, specific to the industry
4. **Systems for this industry** — the system cards that apply (reuse the home card)
5. **Why local matters** — on-site discovery, same time zone, Afrikaans/English, SA realities (SARS, VAT, load shedding, WhatsApp)
6. Industry FAQ (4–6) + CTA + footer
7. LocalBusiness + FAQPage + BreadcrumbList schema (see §8)

## 6 · The systems — data for the cards and pages

All seven exist today as interactive mock-ups in the current file (`id="panel-0"` … `panel-6`). The accurate copy, pulled from the current build on 26 Nov 2026:

| # | Codename | Name | Industry | One-liner (from current site) |
|---|---|---|---|---|
| 01 | **RASIE** | Distribution Intelligence | Distribution & dispatch | Depot and fleet system for a national logistics operation: WhatsApp intake → dispatch → delivery, with automated reconciliation, stock and live financial reporting |
| 02 | **MATTY** | Meeting Intelligence | AI meeting agent | Records, transcribes with speaker diarization (Afrikaans + English), extracts actions and decisions, emails minutes within 60 s, keeps a task board |
| 03 | **ARIA** | Accounting Intelligence | Practice management | Multi-branch accounting practice: SARS correspondence inbox with deadline tracking, client register, invoicing with Sage One, CIPC secretarial workflows, AI letters on letterhead |
| 04 | **ORA** | Construction Operations | Construction operations | Quarry and bulk transport: AI reads handwritten delivery notes from phone photos, order tracking per material, truck recon, diesel log, timesheets, forecasting |
| 05 | **COBI** | Project Finance Intelligence | Project finance & costing | Engineering/construction group: executive cash/profit dashboard, AP engine matching supplier invoices to POs, auto-allocation to project cost sheets, cost recovery, QuickBooks |
| 06 | **Signet** | Procurement Intelligence | Procurement & documents | Requisition → multi-step approval → PO raised automatically → vendor e-signature with verified identity → invoice checked against PO; every step sealed in an audit log |
| 07 | **RICK** | Workforce Intelligence | Workforce & payroll | Scans attendance registers and client-signed job cards, matches every card to its day, applies overtime rules per pay code, flags own-pocket hours, files the timesheet |

**Accent colours**: RASIE `#25D366` (WhatsApp green on `#0A1A0F`); RICK red `#C0272D`-ish (see screenshots); others — take from each panel's CSS in the current file.

**Feature bullets** for each: the `features` arrays in `const PROJECTS = [...]` in the current file are good and already in the right voice — use them.

**Screenshots**: none exist as image files yet. Two routes, per system:
- **Preferred**: screenshot the real systems with demo data (PNG, 1600 px+ wide, 100% browser zoom, no personal tabs).
- **Fallback**: build demo screens from the existing mock-up panels (they are full HTML — render them headless at 1920×1200 and screenshot). For RASIE, five finished demo screens already exist in the trailer kit repo (`reference/shots_rasie/`).

**Trailers**: RASIE's trailer exists (`trunrth-system-rasie-portrait.mp4`, 54 s, 1080×1350). Others will be produced weekly with the trailer kit; the system page should have a slot that shows "Trailer coming" cleanly until the file exists.

**New systems** — capture each with this template (one per system):
```
Name / codename:
Industry:
Accent colour:
One sentence (non-technical):
3–5 bullets, in the order work happens:
Screenshots (2–3, demo data) or "none — build from description":
Trailer / demo URL (optional):
```

## 7 · Industries — content to write

Agriculture is the priority. For each industry write: a one-line problem for the card, a 4–6 item "problems we keep seeing" list, which systems apply, and 4–6 FAQs. Keep every page tied to place (Mpumalanga, Middelburg, Highveld, Lowveld) — "Middelburg" alone is dominated by the Dutch city in search.

| Industry | Card line (draft) | Systems that apply |
|---|---|---|
| **Agriculture** | Orders, stock, deliveries and co-op paperwork — run from WhatsApp, not the filing cabinet | RASIE, ORA, RICK |
| Logistics & distribution | Orders captured while you sleep; dispatch and invoicing without retyping | RASIE |
| Mining & construction | Delivery notes, loads, diesel and timesheets reconciled to the cent | ORA, COBI, RICK, Signet |
| Accounting practices | SARS correspondence, deadlines and billing that never slip | ARIA, MATTY |
| Medical practices | Bookings, reminders and billing handled so reception can look after patients | (new system — to be confirmed) |
| Manufacturing | Job cards, materials and production status without the whiteboard | ORA, Signet, RICK |
| Retail & wholesale | Stock, orders, suppliers and invoices in one place | RASIE, Signet |
| Hospitality | Booked, confirmed, reminded — automatically | (new system — to be confirmed) |

Agriculture page specifics to include: WhatsApp ordering in Afrikaans, seasonal orders, agent/depot networks, co-op reconciliation, input stock (kunsmis, kalk, kelp), delivery to farm gate, weighbridge tickets, seasonal labour timesheets.

## 8 · SEO / AEO requirements

- **One H1 per page**, containing the page's subject in plain words ("Software and automation for agriculture").
- **Titles** ≤ 60 chars, **meta descriptions** 140–160 chars, unique per page, each naming the subject and "South Africa"/"Mpumalanga" where natural.
- **Canonical** on every page; `www.` form.
- **Schema (JSON-LD)**:
  - Home: `Organization` (@id `#organization`), `WebSite`, `ProfessionalService`+`LocalBusiness` with geo `-25.7751, 29.4645`, `areaServed` (Middelburg, eMalahleni/Witbank, Secunda, Belfast, Hendrina, Bethal, Ermelo, Standerton, Lydenburg, Mbombela/Nelspruit, Mpumalanga, Gauteng, South Africa), `GeoCircle` 250 km, opening hours Mon–Fri 09:00–17:00, `sameAs` LinkedIn, `FAQPage`.
  - System pages: `SoftwareApplication` (name, applicationCategory "BusinessApplication", description, provider → `#organization`) + `BreadcrumbList` + `FAQPage` + `VideoObject` where a trailer exists.
  - Industry pages: `Service` (serviceType, areaServed, provider) + `BreadcrumbList` + `FAQPage`.
  - **FAQ schema must match visible on-page FAQ text exactly** (Google manual-action risk otherwise).
- **AEO** (answer engines quote direct answers): every FAQ answer is a self-contained 2–4 sentence answer that names the subject; honest tone ("there is no flat price…"). Keep `robots.txt` allowing GPTBot, PerplexityBot, ClaudeBot, Google-Extended (it already does).
- **Internal linking**: home → every system and industry; each system → its industries; each industry → its systems; footer nav includes Systems and Industries.
- **Sitemap**: regenerate with every URL and `lastmod`; resubmit in Search Console after deploy; request indexing for home, each system page, each industry page.
- **Performance**: target < 200 KB HTML per page, images as WebP ≤ 200 KB each with `width/height` set and `loading="lazy"` below the fold, trailers `preload="none"`, three.js only on home and loaded async. Lighthouse mobile ≥ 85 performance, ≥ 95 SEO/accessibility.
- **Geo meta** on home and industry pages: `geo.region ZA-MP`, `geo.placename Middelburg, Mpumalanga`, `geo.position -25.7751;29.4645`.

## 9 · Design system (do not deviate)

- **Palette**: cream `#F6F3EC` (page), `#EDE8DE` (alt band), ink `#17130F` (text + dark chapters — warm charcoal, never pure black on the site), golds `#9C7E4E` / `#B4915C` / `#6B5636` (ink-on-cream gold), muted `#7C7567`, border `rgba(20,16,10,.12)`.
- **Type**: Cormorant Garamond 300 for display (italic for the emphasised phrase in gold), Outfit 300/400/500 for body and UI, JetBrains Mono for small letterspaced eyebrows (`.56rem`, `.3em` tracking, uppercase). Google Fonts, `display=swap`.
- **Rhythm**: cream → warm-charcoal → cream chapters; thin gold rules; generous whitespace; 1240 px max measure; `max(5vw, calc((100% - 1240px)/2))` side padding.
- **Cards**: 16 px radius on *cards only*; the page body, sections and footer are square-cornered (this is where the "round corner" bug lives — check `body`, `.page`, `nav`, first section, footer for any `border-radius`/`overflow` + `border-radius` combo and remove it).
- **Motion**: fade-up reveals on scroll, 12 px rise, smoothstep; hover lifts 4 px; nothing bounces; respect `prefers-reduced-motion`.
- **Nav**: logo left, 4–5 links centre (Home · Systems · Industries · How it works · Insights), Let's Talk pill right; mobile: hamburger with a full-screen cream menu.
- **Voice**: plain, specific, no hype words (revolutionary, seamless, unlock, harness, empower, game-changing). "AI" at most once per page and only where literally true. Numbers beat adjectives. Afrikaans where the real system is in Afrikaans.

## 10 · Delivery checklist

- [ ] Rounded top corner located and removed
- [ ] Home rebuilt to §5.1; four-page SPA, corridor, proc-stage, cinema stage, extra footers removed
- [ ] 7 system pages to §5.2 with real copy from §6; screenshots from the live systems or rendered from `assets/system-mockups/`
- [ ] 8 industry pages to §5.3; agriculture written first and reviewed by Daniel
- [ ] New systems added with the §6 template
- [ ] Nav + footer updated with Systems and Industries; one footer
- [ ] Schema per §8 validated at search.google.com/test/rich-results (Organization, LocalBusiness, FAQPage, SoftwareApplication, Service, BreadcrumbList all green)
- [ ] Titles/descriptions/canonicals unique on every page; one H1 each
- [ ] Sitemap regenerated with all URLs + lastmod; robots.txt unchanged
- [ ] Lighthouse mobile ≥ 85 perf, ≥ 95 SEO & a11y on home, one system page, one industry page
- [ ] Intro: plays, skips, fails safe; page usable if three.js fails
- [ ] Mobile walk-through on a real phone: every card tappable, no horizontal scroll, trailers don't autoload
- [ ] Legal pages and `google[...].html` verification file carried over into the deploy folder (**the drag-and-drop deploy replaces the whole site — if the Google file is missing, Search Console un-verifies**)
- [ ] Deploy to Netlify → check `/`, `/systems/rasie`, `/industries/agriculture`, `/privacy`, `/favicon.ico` → resubmit sitemap → request indexing on home + new pages → rich-results test on three page types
- [ ] Deliver: the deploy folder and a list of every URL; flag any legal placeholders still unfilled

## 11 · Assets and references you'll be given

- `TN_Website_Cinematic.html` — the current live site (source of truth for copy, palette, schema, the 7 mock-up panels, the FAQ, the flow diagram, the footer)
- `trunrth-site.zip` — current deploy folder (blog, legal pages, favicons, og-image, robots, sitemap, the two local-SEO pages)
- `trunrth-trailers-repo.zip` — trailer kit + the RASIE trailer source + five RASIE demo screens
- `trunrth-system-rasie-portrait.mp4` — the RASIE trailer
- `docs/local-search-action-plan.md` — GBP categories, NAP block (copy it into schema verbatim), directory list
- Logo files: `logo.png` (dark), light logo embedded in the current file as base64 (extract to `logo-light.png`)

## 12 · Open items

- Locate and fix the rounded top corner (get a screenshot of it from Daniel if it isn't obvious)
- Screenshots or screen recordings per system with demo data — from the live systems where access exists, otherwise rendered from the mock-ups in `assets/system-mockups/`
- The new systems (medical/booking, hospitality, agriculture-specific) in the §6 template — confirm the list with Daniel
- A line per industry on the problem actually seen in that industry, so the copy isn't generic — confirm with Daniel, agriculture first
- The 11 yellow legal placeholders (registered name, reg number, addresses, Information Officer, VAT number, retention period) on `/privacy`, `/paia`, `/legal`; Information Officer registration at eservices.inforegulator.org.za
- Google Business Profile: primary category *Software company*, 12 services, reviews — see `docs/local-search-action-plan.md`
