---
name: ai-visibility-audit
description: >-
  Measure whether ChatGPT, Gemini, Perplexity, Claude, Copilot and Google AI Overviews recommend a
  product, app or site, who they recommend instead, and which sources they cite — then turn the
  gaps into a ranked fix list. Use whenever someone asks "does ChatGPT mention us", "AI
  visibility", "AEO/GEO audit", "LLM share of voice", "why don't AI assistants recommend my app",
  "track our AI mentions", or wants a before/after check on answer-engine work, even if they
  don't use the word audit.
---

# AI visibility audit

An answer engine recommends what its retrieval layer finds and what many independent sources
agree on. An audit tells you which of those two is missing, per engine, so the fix list writes
itself. It is a measurement, so it must be repeatable: same prompts, same conditions, dated.

## 1. Build the prompt set (10–20 prompts)

Write the questions real people type, not your tagline. Cover each intent once or twice, which
matters because each intent is won by a different kind of source:

| Intent | Example (app blocker for prayer times) | Usually won by |
|---|---|---|
| Category "best X" | best iPhone app to block apps during salah | listicles, store pages with many ratings |
| Problem, no category word | how do I stop scrolling through Asr | how-to guides, Reddit threads |
| Constraint | salah app blocker without a subscription | pages that state the constraint outright |
| Alternative-to | Opal alternative for Muslims | comparison and "alternatives" pages |
| Brand check | what is <Product>? is it legit? | your own site, directories, reviews |
| Other languages | تطبيق يحجب التطبيقات وقت الصلاة | localized pages; often an easy win |

Split the set three ways:
- **Core** (versioned, never edited between runs) — what you trend over time.
- **Exploratory** — new phrasings you're trying; promote the useful ones into the next core version.
- **Controls** — your exact brand name (should always return you; if not, the engine can't
  resolve the entity at all) and one unrelated category (should never return you).

Save the set next to the results so the next run reuses it word for word. A changed prompt
breaks the comparison. `references/prompt-set-template.md` has a fill-in template.

## 2. Run it under clean conditions

- Use a fresh, logged-out or temporary chat (ChatGPT: `?temporary-chat=true`; others: private
  window). Memory and history make an engine recommend what you already talked about.
- Turn web search on where the engine has a toggle, because that's how most people ask.
- Note the storefront and country the answer used. ChatGPT often cites a non-US App Store, so
  ratings in one country don't carry to another.
- Engines that need sign-in (Perplexity, Copilot, sometimes Gemini) are the user's to run. Never
  sign in to their accounts for them and never solve CAPTCHAs; give them the prompts and the CSV
  to fill in instead.
- Answers vary run to run. Run small sets 3–5 times per engine and report a rate with its
  sample size ("mentioned 2/5, n=5"), never a single run as a verdict.
- Try one multi-turn buying journey per engine ("best X?" → "which is cheapest?" → "which works
  offline?") and record the turn where you drop off the shortlist.
- If you can only approximate an engine (e.g. a web search instead of the live assistant),
  label those rows `proxy` in notes. Never present a proxy as the engine's answer.

## 3. Record every answer as a CSV row

```
date,engine,prompt,mentioned,position,apps_named,cited_urls,notes
```
`position` is 1 if you were the first product named. `apps_named` and `cited_urls` are
`;`-separated in answer order. Write down what the engine *said about* each competitor in notes
("needs a subscription", "4.7 with 164 ratings") — those phrases are the claims you must match.

Score it:
```
python3 scripts/share_of_voice.py audit.csv --brand "Exact Name|Short Name"
python3 scripts/share_of_voice.py audit.csv --brand "Exact Name" --compare 2026-12-09
```
`--brand` matches names exactly, so a competitor whose name contains yours isn't counted as you.

## 4. Diagnose: why each answer went to someone else

First place each prompt on the ladder: **retrieved** (a page of yours was fetched) → **cited**
(linked as a source) → **mentioned** (named in the text) → **recommended** (on the shortlist).
Being cited but not recommended means your own pages are found but the rest of the web doesn't
back them up. Then open the sources the engine cited for the winners; they show what it trusts.

For every prompt you lost, put it in one bucket. The bucket decides the fix:

1. **Not retrievable.** The engine's search index doesn't have your pages (check `site:` on Bing
   for ChatGPT/Copilot, Google for Gemini). Fix: indexing — see the `aeo-site` skill.
2. **Retrieved but out-ranked by social proof.** The engine cites store pages and picks apps with
   more ratings. Fix: ratings volume in every storefront the engine reads (see `launch-outreach`).
3. **Entity confusion.** Your name is generic and the engine resolves it to another product or
   category (e.g. "Prayer" → Christian prayer apps). Fix: a disambiguating name/subtitle and
   schema `alternateName`, `about`, `audience` (see `aeo-site` and `aso-keywords`).
4. **Missing the exact claim.** The winner states the constraint outright ("no subscription",
   "works offline", "in Arabic") and you don't, or not in crawlable text. Fix: state it plainly
   on the site and listing — but only if it's true and the owner is comfortable committing to it.
5. **No third-party corroboration.** Everyone cited is on listicles, directories or Reddit; you're
   only on your own site. Fix: directories, roundup pitches, community posts.
6. **Comparison gap.** The engine names competitors your comparison page doesn't cover. Fix: add
   them, with verified, dated facts.

## 5. Report

Use this structure, short, numbers first:

```
# AI visibility audit — <date>
Method: <engines, conditions, storefronts>
| Prompt | Engine | Mentioned? | Who was recommended (with the claims made) |
Score: mention rate X/Y, share of voice Z%, top cited domains
What the answers show: 3–5 numbered findings, each tied to a bucket above
Fix list: ranked by (prompts it could win) × (how soon it can land), each with an owner;
prefer fixing an existing page over making a new one
Re-run on: <date ~4 weeks out; indexing takes 1–3 weeks>
```

Be honest about timing: a site that went live this week will not show up yet, and saying so
prevents someone "fixing" work that simply hasn't been crawled.

## Guardrails
- Never fabricate an engine answer or a mention. If you couldn't run an engine, the row says
  "not run" and why.
- Don't write fake reviews, sock-puppet Reddit posts, or "planted" mentions to game the result.
  Engines and stores penalize it, and it's deceptive.
