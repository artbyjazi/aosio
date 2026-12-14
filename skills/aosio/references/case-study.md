# Worked example: an indie iOS app blocker for Muslim prayer times (Dec 2026)

Product: "Prayer: App Blocker" (iOS), a few weeks after launch, ~5 ratings per storefront.
ChatGPT was already a meaningful referral source, so AEO mattered.

## Baseline
- ChatGPT (web search, temporary chat), 5 prompts across category, constraint ("without a
  subscription"), alternative-to ("Opal alternative for Muslims") and Arabic: **0/5 mentions**.
- Engines cited App Store pages and quoted rating counts (competitors 40–700+ vs our 5). ChatGPT
  often read the **Canadian** storefront.
- The winner of the "no subscription" prompt stated "free forever" outright. In Arabic, a
  competitor won "according to its official website" — an own-language site was enough.
- App Store rank: #1 for "prayer app blocker", but #7–#11 for "salah app blocker" and >50 for
  "salah lock". Searching the exact name returned ~18 Christian prayer apps: entity confusion.

## What was done
1. Static site generated from one Python file (home, 3 guides, 2 comparison pages, 6 localized
   homes, an Arabic comparison page, llms.txt, robots.txt allowing AI bots, sitemap with
   hreflang). JSON-LD graph: Organization + WebSite + MobileApplication (`alternateName` incl.
   Arabic, `about` → Wikipedia "Salah", `audience`, live `aggregateRating`) + FAQPage + Article.
2. Indexing: Bing Webmaster (sitemap + URL Submission of all 15 URLs), IndexNow on each deploy,
   Search Console (sitemap; request-indexing hit its daily quota — retry next day).
3. Comparison page expanded to every competitor the engines named (14 apps), each fact taken
   from the listing that day, with a dated source line and a fair "which should you choose".
4. Listing proposal: rename to "Prayer: Salah App Blocker", per-locale subtitles and keywords,
   linted; held for the owner's approval and the next version.
5. In-app "Rate on the App Store" row (write-review deep link), localized.
6. Directories: AlternativeTo (free queue), Product Hunt kit (owner signs in), SaaSHub refused
   the `vercel.app` subdomain. Press: 10 tailored pitches to outlets that publish Ramadan app
   roundups, sent by the owner ~8 weeks before the season.

## Lessons
- Check Bing first; ChatGPT's search couldn't see the site until Bing had it.
- The owner's pricing caution ("don't say free, it may change") cost the most explicit claim;
  "No subscription required" was the honest maximum. Respect that trade-off, don't argue it.
- The linter caught an "adhan" keyword for an app with no adhan feature, and wasted keyword
  space from duplicates and plural repeats — worth automating.
- Re-run the audit ~4 weeks after the site goes live, not the next day.
