# Playbook Group website — developer handoff

Static HTML site built from **Concept B (“The Diagnosis”)** and the *SEO / AEO / GEO Strategy* brief. No framework, no build step required to deploy: GitHub Pages serves the repo root. Build tooling lives in `_dev/` (underscore folders are not published by GitHub Pages).

## What's included (launch scope = strategy Months 1–2)

| Section | Pages |
|---|---|
| Core | `/`, `/about/`, `/our-approach/`, `/our-network/`, `/results/`, `/contact/`, `/tools/`, `/insights/` |
| Services | `/services/` hub + 16 service pages |
| Industries | `/industries/` hub + 12 industry pages |
| Tools | 5 flagship tools (budget, Playbook Score, fractional CMO, growth, Playbook builder), each with methodology, assumptions, worked example and FAQs in HTML |
| Insights | 2 articles: `marketing-budget-by-revenue`, `what-is-a-fractional-cmo` |
| Legal/tech | `/privacy/`, `/terms/`, `404.html`, `robots.txt`, `sitemap.xml`, `_redirects`, `_headers` |

47 indexable pages. Not yet built (per the six-month rollout): 30 location pages, 10 remaining tools, 18 more insight articles.

## Deploy

Recommended per the brief: **Cloudflare Pages or Netlify** connected to the GitHub repo (both read `_redirects` and `_headers`). Output directory: repo root. No build command.

GitHub Pages also works (folder `index.html` URLs + `404.html`), but it ignores `_redirects`/`_headers` and its terms restrict commercial use — the brief advises against it.

All asset paths are root-relative (`/assets/...`), so the site must be served from the domain root, not a subfolder.

## Before launch — checklist

1. **Lead endpoint** — deploy `apps-script/Code.gs` (instructions at the top of the file) and paste the `/exec` URL into `site/assets/js/config.js → leadEndpoint`. Until then, forms fall back to opening an email to hello@playbookgroup.net.
2. **Domain** — canonicals/sitemap use `https://playbookgroup.net` (matches `CNAME`). If www becomes primary, change `BASE` in `gen/build.py` and rebuild; 301 the other host at the DNS/host level.
3. **LinkedIn** — set `LINKEDIN` in `gen/build.py` to show it in the footer.
4. **Network links** — Home Services Marketing Firm and Med Marketing are listed without links until their live URLs are confirmed (edit the `net` list in `build_core()` and the `network` tuple in `gen/industries.py`).
5. **Author credentials** — insights are bylined “Playbook strategy team”. Add a named author bio for stronger E-E-A-T when ready.
6. **Search Console + Bing Webmaster Tools** — verify, submit `/sitemap.xml`.
7. **GA4** (`G-YHTV9GQLTP`) loads only on playbookgroup.net hosts. Events sent: `tool_start`, `tool_complete`, `generate_lead` (tool ID only — no names, emails or financial inputs).

## Editing content

Content lives in Python data files in `_dev/gen/`; templates in `_dev/gen/build.py`.

```
python3 _dev/gen/build.py              # production build into the repo root
python3 _dev/gen/build.py --staging    # adds noindex to every page + Disallow: / in robots.txt
```

After changing CSS/JS, bump `ASSET_V` in `build.py` for cache-busting (assets are cached for a year via `_headers`).

Old URLs (`/case-studies/`, `/how-it-works/`, `/the-playbook/`, `/project-playbooks/`, `/execution/`, `/why-now/`) are kept as instant-redirect stubs. `/operator/` is untouched and stays disallowed in robots.txt.

Colors are hardcoded hex (no CSS variables). Fonts (Plus Jakarta Sans, DM Sans) are self-hosted in `site/assets/fonts/`.

## Acceptance criteria covered

Unique title, H1, meta description and absolute self-canonical per page · main copy in HTML, navigation works without JS (CSS-only mobile menu) · keyboard-accessible tabs, labels, visible focus, clear calculation errors · Organization, WebSite, Service, Article, BreadcrumbList, WebApplication and FAQPage JSON-LD · consistent trailing slashes · results shown before any contact request; separate optional marketing consent · honeypot, rate limit, dedupe, formula-injection guard and retention purge in the Apps Script.
