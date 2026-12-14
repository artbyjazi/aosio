---
name: aso-keywords
description: >-
  App Store Optimization for iOS apps: write and lint the name, subtitle, keyword field,
  promotional text and description for every locale; check where the app ranks for each search
  term in each storefront; pull competitor ratings, prices and listing facts. Use for "ASO",
  "App Store keywords", "rank higher in App Store search", "rename my app", "subtitle ideas",
  "keyword field", "localize my listing", "who are my competitors on the App Store", "how many
  ratings do competitors have", or before pasting metadata into App Store Connect.
---

# App Store keywords and listing

App Store search and AI answer engines both lean on the listing: Apple indexes the name,
subtitle and keyword field; ChatGPT and others cite the store page, its rating count and the
plain claims in its description. One listing pass serves both.

## 1. Measure first

```
python3 scripts/aso_rank.py --app-id <ID> --terms-file terms.txt --countries us,ca,gb,au --top 3
python3 scripts/app_lookup.py --term "<category phrase>" --countries us --limit 15   # who's there
python3 scripts/app_lookup.py --ids <ID>,<competitor IDs> --countries us,ca,gb,sa,ae
```
`terms.txt` holds the phrases from the AI-visibility prompt set plus the obvious short forms
("salah blocker", "prayer lock"). Rank comes from Apple's public Search API: close to what
devices see, not identical, so track the trend. Ratings are per storefront; note them per
country, because an engine reading the Canadian store sees Canadian ratings.

## 2. Know how Apple indexes (the rules the linter enforces)

Read `references/apple-fields.md` once. The essentials:
- **Name (30)** carries the most weight, then **subtitle (30)**, then **keywords (100 characters)**.
  Promotional text is not indexed; the description isn't used for search ranking on iOS (but
  engines and humans read it).
- Words in name, subtitle and keywords combine across fields, so never repeat a word: each
  repeat wastes bytes. Singular and plural are matched; skip one of them.
- Keywords: commas, no spaces, no "app", no competitor trademarks (App Review guideline 2.3.7),
  no category names you're already in. Fill all 100 characters.
- Storefronts index more than one localization. Canada reads en-CA + fr-CA; the US storefront
  reportedly also indexes es-MX and several other locales (ar, fr, zh, ko, pt-BR, ru, vi).
  Putting *different* English keywords in those extra locales multiplies the keyword field for
  US search. Words from different locales don't combine into one phrase, and nothing should
  repeat across them. Verify against Apple's current localization table before relying on it.
- Apple has been reported (since mid-2025) to read screenshot caption text for search. Write
  literal captions that use the target phrases ("Block apps at prayer times"), not slogans.
- Custom product pages can carry their own keywords and don't need a version submission; use
  them for secondary intents (a seasonal or audience-specific page).
- A generic word as the whole name ("Prayer") loses to the category. A "Brand: Category Word"
  name ("Prayer: Salah App Blocker") wins the category search and disambiguates the entity for
  AI engines at the same time.

## 3. Write, then lint every locale

Keep the listing in one JSON file (`{"en-US": {"name", "subtitle", "keywords",
"promotionalText", "description", "whatsNew"}, ...}`) so it can be reviewed, diffed and linted:
```
python3 scripts/validate_listing.py listing.json --rules rules.json
```
`rules.json` encodes the owner's decisions: exact names, the brand token, competitor names to
keep out of keywords, regexes for features the app does not have (so nobody adds "adhan alarm"
to an app without one), words banned from titles (e.g. "free" if pricing may change), required
strings (support email). Write it with the owner once; it keeps every future edit honest.

Description shape that works for both search users and answer engines:
1. First line: "<Name> is a <category> for <audience> that <does the job>." Engines quote it.
2. How it works in 3–4 short lines.
3. Features as plain sentences, with the specifics (methods, languages, platforms, limits).
4. A plain statement of the constraints people ask about (account? ads? offline? requirements?).
5. Support contact.

## 4. Present a proposal, not a change

Renames and subtitle changes are business decisions and ride along with an app version
submission. Deliver: current vs proposed per locale, the rank data that motivates it, the
validator output, and a ship checklist (which version, what else must change the same day —
site name, schema, directory listings). Don't push metadata to App Store Connect without the
owner's go-ahead.

## Ratings (the other half of store ranking)
- Use `SKStoreReviewController.requestReview()` / `AppStore.requestReview` after a success
  moment (Apple caps it at 3 prompts a year), plus a permanent "Rate on the App Store" row in
  Settings linking to `https://apps.apple.com/app/id<ID>?action=write-review`.
- Never offer rewards for ratings, never ask only happy users via a pre-filter that hides the
  store, never write reviews yourself. It breaks App Review guideline 5.6.3 and can pull the app.
- Ask users in the storefronts that matter for AI answers, not just the US. Ratings don't travel
  between countries; a new market starts at zero.
- Reply to negative reviews; when the user updates their review, the new rating replaces the old.
- Don't reset the rating summary on a release unless the old ratings reflect a fixed disaster.
- Use phased release for updates, so a bad build doesn't collect a wave of 1-star reviews.
