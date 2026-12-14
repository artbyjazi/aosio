# AOSio — App AEO-SEO

Agent skills for getting an app or small product **found and recommended** by AI answer engines
(ChatGPT, Gemini, Perplexity, Claude, Copilot), Google and Bing, and App Store search. They come
from a real launch of an indie iOS app, and they're merged with the best public SEO, GEO and ASO
skills.

| Skill | What it does | Scripts (Python 3, standard library only) |
|---|---|---|
| `aosio` | The playbook: puts the steps in order, collects the owner's decisions and guardrails, and sets the report format | — |
| `ai-visibility-audit` | Builds a versioned set of test prompts, runs it on each engine and scores share of voice, then sorts every lost prompt by why it was lost | `share_of_voice.py` |
| `aeo-site` | Gets the site indexed by Bing, Google and Brave, makes clear which product it describes, adds schema and crawler files (robots.txt, llms.txt), and writes citable pages | `check_site.py`, `indexnow.py` |
| `aso-keywords` | Ranks per search term and storefront, looks up competitor ratings, and lints the listing in every locale | `aso_rank.py`, `app_lookup.py`, `validate_listing.py` |
| `launch-outreach` | Covers directories, pitches, the Product Hunt kit, tagged campaign links and an honest ratings plan | — |

## Install

**Claude Code (plugin):**
```
/plugin marketplace add artbyjazi/aosio
/plugin install aosio@aosio
```
**Claude Code (skills only):** clone the repo and copy `skills/*` into `~/.claude/skills/` or `.claude/skills/`.
**Claude.ai / Claude app:** zip a skill folder (or use the `.skill` files in `dist/`) and upload
it under Settings → Capabilities → Skills.
**Other agents** (Codex, Cursor and others that read SKILL.md): point them at `skills/<name>/SKILL.md`.

## Quick start
```
python3 skills/aeo-site/scripts/check_site.py https://example.com --entity "My App"
python3 skills/aso-keywords/scripts/aso_rank.py --app-id 123456789 --terms "habit tracker,streak app" --countries us,gb
python3 skills/aso-keywords/scripts/validate_listing.py listing.json --rules rules.json
python3 skills/ai-visibility-audit/scripts/share_of_voice.py audit.csv --brand "My App"
```

## Principles built in
- **No fabricated reviews, mentions, votes or engine answers.** No review gating.
- **The owner decides** on pricing claims, renames, spending, and anything posted under their name.
- **True claims only.** A linter rule list keeps features the product doesn't have out of the copy.
- **Measure before and after.** Indexing takes 1–3 weeks; re-run the audit about 4 weeks later.

## Credits
These skills are written fresh. Several ideas came from these MIT-licensed projects, which are
well worth reading:
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills): which index each engine uses, the cited-versus-recommended distinction, fact consistency, the prompt portfolio (itself adapted from Profound's MIT skills), and directory safety gates.
- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo): evidence on llms.txt, retired schema types, and a table for checking that the product's off-site profiles match.
- [rshankras/claude-code-apple-skills](https://github.com/rshankras/claude-code-apple-skills): extra locales a storefront indexes, screenshot captions read by text recognition, and how ratings work.
- [Eronred/aso-skills](https://github.com/Eronred/aso-skills): featuring nominations and the press kit.

Facts about engines and stores change. Each reference file says when it was last checked.

## Tested
Each skill comes with test cases under `skills/<name>/evals/`, in the format `claude plugin eval` reads. In the first round (3 cases, each run with and without the skills, all checks scripted), the skills passed 100% of checks and the runs without them passed 84%. The biggest gap was the visibility audit: without the skill there were no control prompts and no multi-turn buying-journey test.
