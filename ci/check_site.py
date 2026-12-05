from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []

html_files = sorted(p for p in ROOT.rglob("*.html") if "audit" not in p.relative_to(ROOT).parts)
if not html_files:
    errors.append("No HTML files found.")

for path in html_files:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT).as_posix()

    if rel == "index.html" and 'name="robots" content="noindex' in text.lower():
        errors.append("Root index.html must not be noindex.")

    for href in re.findall(r'href=["\']([^"\']+)["\']', text, flags=re.I):
        if href.startswith(("#", "http://", "https://", "mailto:", "tel:", "javascript:")):
            continue
        clean = urlsplit(href).path
        if not clean:
            continue
        if clean.startswith("/"):
            target = (ROOT / clean.lstrip("/")).resolve()
        else:
            target = (path.parent / clean).resolve()
        if clean.endswith("/"):
            target = target / "index.html"
        if not target.exists():
            errors.append(f"{rel}: missing internal target {href}")

sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
cname_file = ROOT / "CNAME"
if cname_file.exists():
    site_origin = "https://" + cname_file.read_text(encoding="utf-8").strip().strip("/")
else:
    site_origin = "https://romohub.github.io/romo7-site"
for required_path in (
    "/en/",
    "/fa/",
    "/en/collaborate.html",
    "/fa/collaborate.html",
    "/en/ai-qa.html",
    "/fa/ai-qa.html",
    "/en/work/research-sprint-sample.html",
    "/fa/work/research-sprint-sample.html",
):
    required = site_origin + required_path
    if required not in sitemap:
        errors.append(f"sitemap.xml missing {required}")

lastmods = re.findall(r"<lastmod>([^<]+)</lastmod>", sitemap)
if not lastmods:
    errors.append("sitemap.xml has no lastmod entries.")
for value in lastmods:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        errors.append(f"sitemap.xml has invalid lastmod date: {value}")

# Sales readiness must be backed by real case-study evidence and a visible inquiry route.
for lang in ("en", "fa"):
    page = ROOT / lang / "ai-qa.html"
    if not page.exists():
        errors.append(f"Missing PAIB landing page for {lang}")
        continue
    page_html = page.read_text(encoding="utf-8")
    for required in ("https://github.com/Romohub/paib/blob/main/RESULTS.md",
                     "https://github.com/Romohub/romo7-site/issues/new?template=ai-qa.yml",
                     "https://x.com/Romo7X", 'href="#contact"'):
        if required not in page_html:
            errors.append(f"Missing PAIB proof link in {lang} landing: {required}")
    if "mailto:" in page_html or "<form" in page_html:
        errors.append(f"{lang} PAIB page must not claim untested automatic lead submission.")

for homepage in ("index.html", "en/index.html", "fa/index.html"):
    page_html = (ROOT / homepage).read_text(encoding="utf-8")
    target = "en/ai-qa.html#contact" if homepage == "index.html" else "ai-qa.html#contact"
    if target not in page_html:
        errors.append(f"{homepage} missing primary qualified AI QA sales CTA")
    if "48 benchmark cases" not in page_html and "۴۸ سناریوی بنچمارک" not in page_html:
        errors.append(f"{homepage} does not surface the verifiable PAIB evidence")

ai_qa_issue_form = ROOT / ".github" / "ISSUE_TEMPLATE" / "ai-qa.yml"
if not ai_qa_issue_form.exists():
    errors.append("Dedicated non-confidential AI QA inquiry issue form is missing.")
else:
    issue_text = ai_qa_issue_form.read_text(encoding="utf-8")
    for required in ("No work", "confidential", "authorized test environment"):
        if required.lower() not in issue_text.lower():
            errors.append(f"AI QA issue template lacks safety language: {required}")

issue_form = ROOT / ".github" / "ISSUE_TEMPLATE" / "collaboration.yml"
if not issue_form.exists():
    errors.append("Structured collaboration issue form is missing.")

# Fonts: every web-font family a page asks for first must have an @font-face the page
# actually loads (home.css or the page's own <style>). Commit 110f505 silently dropped
# Vazirmatn/Lalezar while "computed styles" looked identical; this keeps that from recurring.
SYSTEM_FAMILIES = {
    "inherit", "initial", "unset", "serif", "sans-serif", "monospace", "system-ui", "ui-monospace",
    "ui-sans-serif", "ui-serif", "-apple-system", "blinkmacsystemfont", "arial", "tahoma",
    "segoe ui", "menlo", "consolas", "sf mono", "sfmono-regular", "courier new",
}

def _css_fonts(css: str) -> tuple[set[str], set[str]]:
    faces = {m.strip().strip("'\"").lower()
             for m in re.findall(r"@font-face\s*{[^}]*?font-family\s*:\s*([^;}]+)", css, flags=re.I)}
    first = set()
    for decl in re.findall(r"(?<![-\w])font-family\s*:\s*([^;}]+)", css, flags=re.I):
        name = decl.split(",")[0].strip().strip("'\"").lower()
        if name:
            first.add(name)
    return faces, first

home_css_path = ROOT / "home.css"
home_css = home_css_path.read_text(encoding="utf-8") if home_css_path.exists() else ""
for path in html_files:
    rel = path.relative_to(ROOT).as_posix()
    if rel.startswith("assets/"):
        continue  # standalone downloadable samples
    text = path.read_text(encoding="utf-8")
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", text, flags=re.S | re.I))
    if "/home.css" in text:
        css = home_css + "\n" + css
    faces, used = _css_fonts(css)
    for family in sorted(used - faces - SYSTEM_FAMILIES):
        errors.append(f"{rel}: font-family '{family}' is used but no @font-face loads it")
    if "/home.css" in text and 'lang="fa"' in text[:300] and "vazirmatn" not in faces:
        errors.append(f"{rel}: Persian page without a Vazirmatn @font-face")

analytics_config = ROOT / "analytics-config.json"
try:
    analytics = json.loads(analytics_config.read_text(encoding="utf-8"))
    if not isinstance(analytics.get("enabled"), bool):
        errors.append("analytics-config.json enabled must be boolean.")
    if "cloudflareWebAnalyticsToken" not in analytics:
        errors.append("analytics-config.json missing cloudflareWebAnalyticsToken.")
except Exception as exc:
    errors.append(f"analytics-config.json invalid: {exc}")
else:
    # Owner decision Q1 (2026-12-05): when analytics is enabled, every page carries the
    # cookieless Cloudflare Web Analytics beacon with the configured token.
    if analytics.get("enabled") is True:
        token = str(analytics.get("cloudflareWebAnalyticsToken", ""))
        for path in html_files:
            text = path.read_text(encoding="utf-8")
            if "static.cloudflareinsights.com/beacon.min.js" not in text or token not in text:
                errors.append(f"{path.relative_to(ROOT).as_posix()}: missing Cloudflare Web Analytics beacon")

summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
if summary_path:
    status = "FAILED" if errors else "PASSED"
    with open(summary_path, "a", encoding="utf-8") as summary:
        summary.write(f"## Static site validation: {status}\n\n")
        summary.write(f"Checked {len(html_files)} HTML files. Found {len(errors)} errors.\n\n")
        if errors:
            summary.write("<pre>" + html.escape("\n".join(errors)) + "</pre>\n")

if errors:
    print("Site checks failed:")
    for error in errors:
        print(f"- {error}")
        if os.environ.get("GITHUB_ACTIONS") == "true":
            # Escape workflow-command data so filenames/messages stay literal.
            message = error.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::error title=Static site validation::{message}")
    sys.exit(1)

print(f"Site checks passed ({len(html_files)} HTML files checked).")
