# Page templates

## Home
- `<title>`: "Name – <category> for <platform/audience>" (≤ 60 chars where possible).
- H1: the promise in the user's words.
- Lead paragraph (the one engines quote): what it is, who it's for, how it works in one clause,
  platforms, price status in owner-approved words.
- How it works: 3–4 numbered steps.
- Features as full sentences.
- FAQ (8–15 Qs), each answer self-contained and 40–80 words. Include the questions from the
  audit verbatim: "Is there a <category> without a subscription?", "Does it work offline?",
  "Is there an Android version?" Answer "no" honestly; engines reward clear limits.
- Visible "Updated <date>".

## Guide (one per query)
- Title = the query ("How to block apps during salah on iPhone (2026)").
- First 2 sentences answer it; then numbered steps; then "If you'd rather not use an app"
  alternatives (built-in OS features) — fairness is what makes it citable.
- 3–5 FAQs, breadcrumb, Article schema, "Updated" date, one CTA at the end.

## Comparison ("X apps compared")
- Title lists the main competitors by name (people and engines search names).
- Table: App | How it works (the key mechanic) | What happens in the edge case | Pricing as the
  store shows it. Bold your row, don't rig the columns.
- "Which one should you choose?": bullets of "If you want <need>: <app>", including competitors
  where they're genuinely better.
- Source line: "Details from each app's App Store listing and website on <date>; may have changed."
- Re-verify quarterly with `aso-keywords/scripts/app_lookup.py` and the listings.

## Alternative-to ("<Big product> alternative for <audience>")
- Explain what the big product does well, the gap for this audience, and the options, including yours.

## Localized
- Translate the home, the FAQ and the comparison page natively (not word-for-word); use the
  terms people in that language actually search. Add hreflang both ways and x-default.
