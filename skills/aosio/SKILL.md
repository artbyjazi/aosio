---
name: aosio
description: >-
  End-to-end playbook for getting an app or small product found and recommended: AI answer
  engines (ChatGPT, Gemini, Perplexity, Claude, Copilot), Google/Bing search, and App Store
  search, in the right order and with the owner's guardrails. Use when someone says "we need more
  reach", "grow downloads", "AEO and SEO for my app", "get ChatGPT to recommend us", "do
  everything you can for visibility", or hands over a product and asks for a growth/visibility
  plan, or mentions AOSio. Routes to ai-visibility-audit, aeo-site, aso-keywords and launch-outreach.
---

# AOSio — App AEO-SEO playbook

Four skills do the work; this one decides the order and keeps the owner in control.

| Step | Skill | Output |
|---|---|---|
| 1. Baseline | `ai-visibility-audit` + `aso-keywords` (rank, ratings) | audit table, rank table, ratings per storefront |
| 2. Be findable | `aeo-site` (indexing, entity, crawler files) | site in Bing, Google and Brave; clean `check_site.py` |
| 3. Be the answer | `aeo-site` (pages) + `aso-keywords` (listing) | FAQ, guides, comparison, localized pages; linted listing proposal |
| 4. Be corroborated | `launch-outreach` | directories, pitches, Product Hunt kit, ratings plan |
| 5. Re-measure | `ai-visibility-audit` in ~4 weeks | before/after share of voice |

Why this order: content no engine has indexed can't win, and outreach that sends people to a
confusing listing wastes the mention. But don't serialize everything — directory submissions and
ratings take weeks, so start them as soon as the entity name is settled.

## Start by getting the owner's decisions

Ask once, write them down (a `rules.json` for the listing linter and a short decisions note),
and apply them everywhere:
- **Exact product name** and whether a rename is on the table.
- **Pricing language.** What may be said about price ("no subscription required", "currently
  free") and what may not ("free forever") if pricing might change.
- **Features that don't exist** (so no page or listing claims them).
- **Which accounts to act from**, which email may be used with outside services, and what can
  be posted publicly under their name. Default: directory listings yes after a go-ahead; social
  posts, Reddit and emails are drafts for them to send.
- **Spend.** Default zero. Domains, fast-tracks, featured slots and tools need explicit approval.

## What to tell the owner up front
- Indexing takes 1–3 weeks; AI answers lag behind that. Schedule the re-run, don't promise a date.
- Rating volume per storefront is the single most visible thing an engine quotes, and only real
  users can supply it.
- A generic one-word name loses to the category; a "Brand: Category" name fixes search and entity
  confusion at once, but it's their call and ships with a version update.
- A custom domain isn't required for AEO, but some directories reject free subdomains.

## Things only the owner can do (collect them in one checklist)
Sign-ins (Search Console, Bing Webmaster, App Store Connect, Product Hunt), CAPTCHAs, payments,
sending emails from their account, public posts, approving renames, asking real users for ratings.

## Report format
Lead with what changed and what's live, then what's blocked and why, then the owner's decisions
needed (numbered, each answerable in a word), then the re-measure date. Keep the numbers:
mention rate, share of voice, store ranks per term and storefront, ratings per storefront.

`references/case-study.md` is a worked example (an indie iOS app, December 2026) with the
actual numbers and what each step found.
