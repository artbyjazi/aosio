---
name: aeo-site
description: >-
  Build or fix a product website so Google, Bing and AI answer engines (ChatGPT search, Gemini,
  AI Overviews, Perplexity, Claude, Copilot) can find it, understand exactly what the product is,
  and cite it: crawlable answer-first pages, FAQ and comparison pages, JSON-LD entity schema,
  llms.txt, robots.txt for AI crawlers, sitemaps, hreflang, and getting pages indexed fast with
  IndexNow, Bing Webmaster Tools and Search Console. Use for "SEO", "AEO", "GEO", "get cited by
  ChatGPT", "schema markup", "llms.txt", "why isn't my site indexed", landing pages for an app,
  or any request to make a site show up in search or AI answers.
---

# AEO site

The goal is narrow: when an engine searches for a question your product answers, your page is
in its index, it states the answer in plain crawlable text, and it leaves no doubt which entity
it describes. Everything below serves one of those three.

## 0. Audit what's there

```
python3 scripts/check_site.py https://example.com --entity "Exact Product Name"
```
It checks robots.txt (AI crawlers allowed, sitemap listed), sitemap, llms.txt, and per page:
title, description, canonical, lang, one H1, JSON-LD types, FAQ, hreflang, og:image, a date,
and whether the text is in the HTML. Fix every FAIL first. A page that renders its content with
JavaScript is close to invisible: most AI crawlers don't run scripts, so pre-render or SSG it.

## 1. Get into the indexes the engines use

Engines answer from a search index, not from your site directly. Read `references/engines.md`
for which index feeds which engine and the exact submission steps. In short:
- **Bing** feeds ChatGPT search and Copilot (and helps others). Verify in Bing Webmaster Tools,
  submit the sitemap, use URL Submission, and ping IndexNow on every deploy:
  `python3 scripts/indexnow.py --host example.com --key <key> --sitemap https://example.com/sitemap.xml`
  (`--new-key` makes a key; deploy it at `/<key>.txt` first).
- **Google** feeds Gemini and AI Overviews. Verify in Search Console, submit the sitemap, request
  indexing for the most important new URLs (there's a small daily quota; when it says "quota
  exceeded", resubmit the sitemap and try again the next day).
- Ownership verification by meta tag is the least invasive; keep the tags in the template so a
  rebuild never drops them.
- **Brave** feeds Claude's web search. There's no console: request a crawl at
  search.brave.com/submit-url.
- Expect 1–3 weeks before new pages show up in answers. Say so up front.

## 2. Make the entity unambiguous

If the product's name is a common word, engines will merge it with other things. Fix that in
three places at once — they reinforce each other:
1. **Title and H1** carry the category and audience: "Name – <category> for <audience/platform>".
2. **JSON-LD** (`references/schema.md`): one `@graph` with Organization, WebSite and the product
   (`SoftwareApplication` / `MobileApplication`), stable `@id`s, `sameAs` to the store listing
   and profiles, `alternateName` for every way people write it (including other scripts),
   `about` pointing at the Wikipedia/Wikidata concept, `audience`, `offers`, and
   `aggregateRating` pulled live from the store (never typed by hand).
3. **The same exact name everywhere**: site, store listing, directories, social bios, press.
   Inconsistent names split the signal. Keep an off-site entity table (platform | URL | links
   to the canonical site? | exact name? | facts match?) and fix profiles that link to an old
   domain or a link-in-bio page instead of the site, and add them to `sameAs` both ways.

**Fact consistency.** Before writing pages, list the 10–20 facts that change a decision (price
status, platforms, requirements, languages, limits) with one source of truth each, and make
the site, schema, llms.txt, store listing and directory profiles say them identically. An
engine that finds two prices trusts neither.

## 3. Write pages that answer questions

See `references/page-types.md` for templates. The set that worked for an indie iOS app:
- **Home**: first paragraph answers "what is it, who is it for, what does it cost, which
  platforms" in one breath. Then how it works, then a visible FAQ marked up as FAQPage.
- **One guide per real query** from the audit ("how to block apps during salah on iPhone"):
  steps first, then caveats, a dated "Updated" line, Article + BreadcrumbList + FAQPage schema.
- **Comparison page** naming every competitor the engines mention, with verified facts in a
  table, a "which should you choose" section that is genuinely fair, the source and date of the
  facts, and the competitor names in the title. Engines lift these tables almost verbatim.
- **"X alternative" page** for the best-known adjacent product.
- **Localized pages** for each language the users speak, with hreflang. In smaller languages
  there is less competition and an official site can win outright.
- **llms.txt** at the root: `# Name`, a `> one-paragraph summary`, key facts as bullets, FAQ, and
  links to every page (`references/crawler-files.md`).

Writing rules that matter for citation: put a definition ("X is a … that …") in the first
paragraph and lead every section with the direct answer; phrase H2s the way people ask; one idea
per paragraph; use the user's words; state specifics (numbers, platforms, prices, limits) as
plain sentences; keep answer passages self-contained (around 40–80 words is a common heuristic,
not a measured optimum) so they can be lifted whole. In the GEO study by Aggarwal et al.
(Princeton, 2024), adding statistics, quotations and cited sources raised visibility in
generative answers, and keyword stuffing lowered it. Put a real date on every page and change
`dateModified` only after a substantive edit; bumping it on every build is a false freshness
signal.

**Cited is not the same as recommended.** The ladder is retrieved → cited → mentioned →
recommended. Your own site can get you cited; getting recommended takes other sites agreeing
(see `launch-outreach`). A self-serving "best X" list that ranks you first tends to get cited
in answers that recommend competitors, so keep comparison pages fair.

## 4. Crawler files

`references/crawler-files.md` has the robots.txt: a default `User-agent: *` allow plus named
groups (an allowlist of only named bots silently shuts out agents you didn't list), the sitemap rules (absolute URLs, `<lastmod>`, hreflang alternates), and the
llms.txt template. Allowing a training crawler (GPTBot, Google-Extended, CCBot) is a separate
business decision from allowing search/user bots (OAI-SearchBot, ChatGPT-User, PerplexityBot,
Claude-SearchBot); ask the owner if they care, and default to allowing search bots.

## 5. Ship and verify

After each deploy: re-run `check_site.py`, confirm every sitemap URL returns 200, ping
IndexNow, and spot-check one new URL in Bing's and Google's URL inspection. Then hand off to
`ai-visibility-audit` for a re-run in ~4 weeks.

## Guardrails
- Every claim must be true today, and comparison facts must come from the competitor's own
  listing or site, dated, with "check the listing for current pricing". An inaccurate competitor
  claim is a legal and credibility risk.
- Pricing language is the owner's call. "No subscription required" and "currently free" are
  safer than "free forever" if pricing might change; ask before writing price claims.
- Google retired FAQ rich results (fully, in 2026) and HowTo rich results (2023). Keep FAQPage
  only where it truthfully describes visible Q&A; don't promise rich snippets from it.
- FAQ/Review schema must match visible text. No fake reviews, no invented ratings, no hidden text.
- Ask before buying a domain or any paid tool. Note that some directories refuse free subdomains
  (e.g. `*.vercel.app`), which is a reason to suggest a custom domain, not to buy one unasked.
