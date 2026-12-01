# SEO + GEO Audit — romo7.tech — 2026-12-02

**Base:** commit `0a5dc01` ("Add AI Clipping + Prompt Pack; swap Nabu sample
for stop-motion; fix receipt wording"), local clone in sync with
`origin/main`. **Method:** full metadata extraction of all 24 HTML files in
the repo (title / description / canonical / hreflang / OG / Twitter / JSON-LD
/ h1 / images), internal-link resolution check, `sitemap.xml` + `robots.txt`
review, live status-code checks (`curl -I`), live-content cross-check
(`curl` byte-size match + marker grep; `browser.open` crawler cache is stale
— 17:16 UTC, pre-push — and is **not** used as evidence of the live state).
**Scope:** audit + fix-list only. Nothing applied, nothing pushed.

**Live deployment verified:** live `fa/` serves the new content —
`curl` finds "کلیپینگ" (1 hit) and "۵۸۸" (1 hit); live byte sizes match the
local files exactly (`fa/index.html` 13580, `en/index.html` 8766,
`index.html` 8759, `fa/collaborate.html` 20033).

## Passes (evidence)
- `robots.txt` (64 B): `Allow: /` for all agents + sitemap link. **No AI
  crawler is blocked** — good for GEO.
- `sitemap.xml`: valid, 17 URLs, hreflang alternates correct on listed pages.
- **0 broken internal links** across the 11 main pages (resolved every
  `href` against the repo).
- Hreflang clusters complete and reciprocal on all main pages
  (`en` / `fa` / `x-default` → `en`).
- Canonicals self-referential and correct on all indexable pages.
- Redirect stubs done right: `collaborate.html`, `notes.html`,
  `projects.html` (root), `en|fa/research-sprint.html` — meta-refresh 0 +
  JS `location.replace` + `noindex,follow` + canonical to target.
- One `<h1>` per main page; titles + descriptions present and unique on all
  main pages; HTML weight small (5–15 KB per page).
- Prices and proof are plain on-page text (quotable): clipping $100/$300/$600,
  Prompt Pack $12, stop-motion 588 TikTok views.

## Findings

### P0 — blocks findability / citation

**F1 — No `llms.txt` (GEO).**
Evidence: no `llms.txt` or `llms-full.txt` in the repo (grep: 0 hits);
live `https://romo7.tech/llms.txt` returns **404** (verified 2026-12-02).
Fix: add `llms.txt` at repo root per llmstxt.org — `# Romo7` title,
`>` summary, `##` sections (Services, Products, Research, Contact) with
markdown links to `fa/`+`en/` pages; add `llms-full.txt` with full key-page
content. Content must use only real on-site facts (clipping $100/$300/$600;
Prompt Pack $12 until 15 Dec 2026, then $19; stop-motion 588 TikTok views;
contact X @Romo7X / Telegram @Romo7_base / GitHub Romohub).

**F2 — Duplicate English homepage: `/` vs `/en/`.**
Evidence: `index.html` and `en/index.html` are byte-identical except
canonical (`https://romo7.tech/` vs `https://romo7.tech/en/`), `og:url`,
and nav link paths (`diff index.html en/index.html`). Both return 200,
both self-canonical — two URLs compete for the same English homepage.
Fix (needs a decision — see Top 3): either (a) differentiate root into a
short language-gateway page (distinct content, links to `/en/` + `/fa/`),
or (b) make `/` the canonical English home: `en/index.html` canonical →
`https://romo7.tech/`, sitemap + hreflang updated (`en` → `/`,
`x-default` → `/`). **Not** (c) turning root into a redirect stub — the
repo's own CI forbids it (`ci/check_site.py`: "Root index.html must not be
noindex", and redirect stubs carry `noindex,follow`); option (c) requires
changing that CI rule first.

**F3 — No structured data for the money pages; English homepage has no
JSON-LD at all.**
Evidence: `fa/index.html:24` has `ProfessionalService` JSON-LD;
`en/index.html` and `index.html` have **none**. No `Product`/`Offer`
(JSON-LD) for the Prompt Pack anywhere; no `Service`/`Offer` for clipping
or any other service; no `FAQPage`/`HowTo` anywhere (grep across the 11
main pages: 0 hits). Prices exist only as visible text — AI engines and
rich results cannot parse them as data.
Fix: (1) add `ProfessionalService` (+ `sameAs`) to `en/index.html` and
`index.html`, mirroring `fa/index.html:24`; (2) add `Product` + `Offer`
(Prompt Pack: `price: 12`, `priceCurrency: USD`,
`priceValidUntil: 2026-12-15`, then $19) on `fa/en/index.html` products
section and `fa/en/collaborate.html`; (3) add `Service` + `Offer` for the
clipping service (Pilot $100 / Pack $300 / Retainer $600/mo) on the same
pages; (4) add `FAQPage` schema to `fa/en/collaborate.html` once FAQ copy
exists (see F5). Validate all blocks with Google Rich Results Test.

**F4 — Sitemap `lastmod` stale; root URL missing.**
Evidence: `sitemap.xml` — 14 of 17 URLs carry `<lastmod>2026-11-20</lastmod>`
(`grep -o lastmod`: 14× 2026-11-20, 1× 2026-11-05, 1× 2026-10-21), but
content changed 2026-12-01/02 (clipping, Prompt Pack, stop-motion).
`https://romo7.tech/` (root) is not listed at all.
Fix: in `sitemap.xml`, set `lastmod` to `2026-12-02` for the 6 changed
files' URLs (`fa|en/index.html`, `fa|en/collaborate.html`,
`index.html` — once its URL question in F2 is settled, list or omit root
accordingly); refresh `lastmod` for every URL on every future release.

**F5 — No FAQ content or schema (GEO).**
Evidence: `faq` appears 0 times across the 11 main pages; no `FAQPage`
schema. The collaborate pages answer pricing/payment/turnaround questions
only implicitly in prose.
Fix: add a short FAQ section to `fa/en/collaborate.html` (5–6 questions:
What does the $100 pilot include? How do I pay? How fast is delivery?
What do you need from me? Do I need permission to clip someone's live?
What happens with the Prompt Pack after I pay?) with matching `FAQPage`
JSON-LD (schema text = visible text, verbatim). Keep answers factual:
payment USDC/USDT on Base/Polygon/Solana, manual delivery, receipt by DM
on X/Telegram.

### P1 — hurts ranking / sharing

**F6 — OG image + Twitter cards inconsistent across languages.**
Evidence: `fa/index.html:17` has `og:image` (og-card.png) and full Twitter
tags; `en/index.html` and `index.html` have `og:title` but **no
`og:image`** and **no Twitter tags**; `en/ai-qa.html` has no Twitter tags
while `fa/ai-qa.html:20-23` has the full set. Same for the research
articles (`en/uniswap-fees-research-2026.html`,
`en/work/research-sprint-sample.html`, `fa/` twins: OG yes, Twitter no).
Fix: copy the `fa/` OG/Twitter block to `en/index.html`, `index.html`,
`en/ai-qa.html`, and both research-article pairs (adjusting `og:url` /
`twitter:title` per page), so every indexable page carries
`og:image` + `twitter:card: summary_large_image`.

**F7 — OG image is 2.2 MB.**
Evidence: `assets/og-card.png` — 1200×630 (correct dimensions) but
**2.2 MB**. Fix: recompress to < 300 KB (e.g. PNGquant / Squoosh, quality
~80, same 1200×630) and replace the file; keep the URL so no markup changes.

**F8 — Research articles have no `Article` schema and no date/author
metadata.**
Evidence: `grep -iE "datePublished|author|datetime|<time"` on
`en/research/persistent-ai-memory-lighthouse.html`,
`en/uniswap-fees-research-2026.html`,
`en/work/research-sprint-sample.html` (and `fa/` twins): **0 hits**.
Sitemap gives `lastmod` only.
Fix: add `Article` JSON-LD to each research page (`author: Romo7`,
`datePublished`/`dateModified` from the sitemap `lastmod`, `inLanguage`
`en`/`fa`) and a visible `<time datetime="…">` + author line in the
article header.

**F9 — English homepage h1 + title carry no keywords.**
Evidence: `en/index.html:25` `<h1>ROMO7.</h1>`; title "Romo7 — Curious by
nature. Useful on purpose." Compare `fa/index.html:49` h1 (a value
statement) and its keyword-rich title ("تبلیغ با هوش مصنوعی، پژوهش مستند
و ارزیابی ایجنت فارسی"). Fix: change the `en/` + root h1 to a descriptive
line, e.g. "Independent studio for Persian AI testing, evidence-led
research, and short video." and the title to "Romo7 — Persian AI Testing,
Evidence-Led Research & Short Video" (keep ≤ 60 chars).

**F10 — `atlas/index.html`: no canonical, no OG, no JSON-LD.**
Evidence: metadata scan — canonical MISSING, hreflang NONE, OG NO, JSON-LD
NONE (description present, 127 chars; the bilingual `data-fa`/`data-en`
h1 is fine). Fix: add canonical `https://romo7.tech/atlas/`, the standard
OG/Twitter block (`og:image` og-card.png), and a `CreativeWork` JSON-LD
block. It is in the sitemap (lastmod 2026-10-21), so it is meant to be
found — give it the same head treatment as the other pages.

**F11 — `app/confirmed/index.html`: indexable utility page, 2× h1, no meta.**
Evidence: two `<h1>` (`:23` "ایمیل شما تأیید شد", `:29` "این لینک دیگر
معتبر نیست"), no description/canonical/OG/JSON-LD. It is a Supabase
email-confirmation landing page that returns 200.
Fix: add `<meta name="robots" content="noindex,follow">` + canonical to
`https://romo7.tech/` (or the Daftar project page), and reduce to one h1
(the second state becomes an `<h2>` or a `<p>`).

### P2 — polish

**F12 — No `404.html`.**
Evidence: `ls 404.html` → no such file; live
`https://romo7.tech/nonexistent-page-xyz.html` returns GitHub's default
404 page (9379 B, unbranded). Fix: add a branded `404.html` (Romo7 header,
"page not found" in en + fa, links to `/en/` and `/fa/`).

**F13 — No RSS/Atom feed.**
Evidence: no `rss.xml`/`atom.xml`/`feed.xml` in the repo. Fix (optional):
add a small hand-maintained `feed.xml` (research notes + projects) and link
it from the notes pages; helps discovery and GEO freshness signals.

**F14 — Oversized / single-use assets.**
Evidence: `styles.css` is **164 KB** and is loaded by exactly one page
(`en/research/persistent-ai-memory-lighthouse.html`); `home.css` is 36 KB.
`assets/romo-avatar.png` is 480×480 / **224 KB** displayed at 52×52 (`fa/`)
and 88×88 (`en/`). Fix: minify `styles.css` (or inline the used rules into
the article); serve the avatar at ~144×144 (≈20–30 KB). Keep `alt`
consistent: `en/index.html:24` has `alt="Romo7 pixel avatar"`,
`fa/index.html:48` has `alt=""` — use the same descriptive alt in both.

**F15 — English meta description is short.**
Evidence: `en/index.html` description is 104 chars vs `fa/` 158 chars.
Fix: extend the `en/` + root description to ~150 chars, e.g. "Romo7 is an
independent studio for Persian AI testing, evidence-led research, and
short-form video — tested picks, real prices, no hype."

**F16 — No Search Console / Webmaster Tools (measurement gap).**
Evidence: Google Search Console and Bing Webmaster Tools are not connected
(user-confirmed). Consequence: **no** indexation, coverage, query, or Core
Web Vitals data exists for this audit — everything above is from on-site
evidence only. Fix: connect GSC (free; needs the user's Google account) and
Bing Webmaster Tools; verify `romo7.tech`; re-run the monthly check with
real indexation data. This is a process gap, not a code fix.

## Top 3 fixes to approve first
1. **F1 — Add `llms.txt` (+ `llms-full.txt`).** Cheapest GEO win available:
   one new file, no design change, makes the whole site legible to AI
   answer engines.
2. **F3 — Structured data for the money pages** (`Product`/`Offer` for the
   Prompt Pack, `Service`/`Offer` for clipping, `ProfessionalService` on the
   English homepages). Turns prices that only exist as text into data AI
   engines and rich results can quote.
3. **F2 — Decide the `/` vs `/en/` duplicate homepage.** Needs the user's
   call: (a) differentiate root into a language-gateway page, or (b) make
   `/` the canonical English home. Do not pick the redirect-stub route
   without also changing the `ci/check_site.py` noindex rule.

Quick wins to fold into the same batch: F4 (sitemap lastmod refresh),
F6 (OG/Twitter parity), F7 (compress og-card.png to < 300 KB).
