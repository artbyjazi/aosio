# App Store fields: limits and how they're used

| Field | Limit | Indexed for search? | Notes |
|---|---|---|---|
| App name | 30 chars | Yes, strongest | Changes only with a new version submission |
| Subtitle | 30 chars | Yes | Changes only with a new version |
| Keywords | 100 characters | Yes | Hidden; comma-separated, no spaces. Apple counts characters, so Arabic/CJK aren't penalized |
| Promotional text | 170 chars | No | Editable any time without review; good for seasonal hooks |
| Description | 4000 chars | Not for iOS search ranking | Read by people, Google and AI engines |
| What's New | 4000 chars | No | Shown on the listing |
| In-app events / custom product pages | various | Events are searchable; custom product pages can be assigned keywords | No version submission needed |
| Screenshot captions | — | Reportedly OCR-indexed since mid-2025 | Keep captions literal and keyword-bearing |
| Developer name | — | Unclear (sources disagree) | Don't rely on it |

Combination: Apple matches queries made of words from any of name + subtitle + keywords, so
"salah" in the name plus "lock" in keywords can rank for "salah lock". Put the single most
important phrase in the name as an exact phrase when it fits.

Storefront localization pairs (each storefront also indexes the second locale):
- United States: English (US) plus, reportedly, Spanish (Mexico), Arabic, French, Chinese
  (Simplified/Traditional), Korean, Portuguese (Brazil), Russian and Vietnamese
- Canada: English (Canada) + French (Canada)
- Many non-English storefronts also index English (UK) or (US)
Check Apple's current "App Store localizations" table; it changes.

Don't:
- use competitor or celebrity names (rejection, guideline 2.3.7)
- use "app", "free", "best", or the category name as keywords
- claim features the app doesn't have — App Review checks, and AI engines repeat it to users
- stuff the name with keywords that read unnaturally; Review can reject "keyword spam" names
