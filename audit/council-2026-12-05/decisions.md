# Romo7 web team — council decisions (2026-12-05)

Members: inbound marketer · graphic designer · web designer. Chair: Claude (main session).
All three independently found the same P0: Persian fonts stopped loading after commit 110f505.

## Apply now (consensus; no owner-only decisions needed)
Owner — WEB DESIGNER (HTML/CSS/JS):
 W1  Restore @font-face for Vazirmatn + Lalezar in home.css (+ preload Vazirmatn on fa pages), bump ?v= on every page; add a font check to ci/check_site.py.
 W2  Fix .github/workflows/sales-live-smoke.yml: strings it asserts must exist on the pages.
 W3  Nav: add a primary "شروع همکاری / Start a project" link to collaborate.html#service-request on fa+en (home + inner pages); make EN inner nav consistent with home; aria-current on the current page.
 W4  Mobile: [id]{scroll-margin-top} so anchors aren't hidden; one-row header at ≤720px; tap targets ≥44px (footer links, EN/فا switch, service title links).
 W5  Brief form (services.js + collaborate fa/en): auto-copy the brief when X or Telegram is clicked and say so; GitHub becomes a small secondary link for every service; one primary button; accept Persian/Arabic digits (normalise; inputmode="numeric" instead of type=number); inline Persian/English validation messages; RTL-safe generated text (bidi isolation / fa-IR formatting for dates and amounts); currency label toman instead of IRR on fa.
 W6  Homepage service rows link to collaborate.html?service=<id>#service-request and the form preselects that service.
 W7  collaborate.html (fa+en): form moves up right after services; revenue-share / "simple example" + prompt-pack-crypto sections move below the form (separate page = owner decision); remove duplicate h2; only one loud primary button per block.
 W8  Accessibility: focus ring = 2px dark outline + yellow halo (≥3:1); projects .case-cols one column on mobile.
 W9  Film tags: one shared .tag--film class (dark tag, small red dot) replacing inline #E63946/#7C3AED on fa+en home.
 W10 Gateway "/": aligned language choices, RTL-correct arrow, Persian line in its own dir="rtl" block, bilingual h1.
 W11 Atlas: shared topbar/footer + r7 mark, link to it from projects (fa+en), fix "داستانیتنها" spacing, brand yellow instead of gold accent.
 W12 Branded 404.html (bilingual) ; theme-color = page background.
 W13 Wire the icon set on every page: <link rel=icon href="/favicon.svg">, apple-touch-icon, manifest (files made by GD).
Owner — GRAPHIC DESIGNER (new files only):
 G1  Redraw /favicon.svg as a clear "r7" in brand yellow #FFD43B on ink; export /assets/icons/apple-touch-icon.png (180), icon-192.png, icon-512.png, maskable; /site.webmanifest. Delete the old neon /assets/favicon.svg only after W13 wires the new one.
 G2  WebP versions of film stills at display size (≤720w) for srcset (web designer wires them).

## Needs Ramin's decision first
 Q1 Install analytics (Cloudflare token already in analytics-config.json) and update the privacy line?
 Q2 Hero headline: keep the slogan or a sales headline (team proposal: short headline ≤6 words + offer line)?
 Q3 Split markets: FA leads with AI ad + Persian chatbot QA; EN with AI clipping + Persian AI QA, no toman on EN?
 Q4 Work email? Response-time promise (24h reply)?
 Q5 Numeric ID of @Romo7X (pre-filled DM) / a Telegram bot or form service that actually sends briefs (breaks "nothing is sent")?
 Q6 Sample work: one sample AI ad + 3 before/after clips; Beton Machine case study allowed?
 Q7 Prompt Pack after 15 Dec: price, checkout platform?
 Q8 Atlas: official sub-brand or noindex? Revenue-share section → separate partners page?
 Q9 Instagram/TikTok handles to link; separate fa/en OG share images after headline decision?
 Q10 Paid test budget (estimates in marketer report) — only after Q1/Q5/Q6.

## Hiring (unanimous after council)
 One new part-time, agent-first role: "Content Production & Distribution" (~8–10 h/week):
 fills the graphic designer's templates (posts, stories, thumbnails, share images), repurposes the
 daily Romo7AI shorts with UTM links, runs the Telegram list, drafts outreach for Ramin, weekly funnel report.
 QA/release = automated CI checks owned by the web designer (not a hire). No sales hire until ~5 briefs/week.
