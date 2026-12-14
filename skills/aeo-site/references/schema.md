# JSON-LD templates

Put one `<script type="application/ld+json">` per page with a single `@graph`. Reuse the same
`@id`s across pages so engines join them into one entity. Validate with validator.schema.org and
Google's Rich Results Test.

## Home page (app)
```json
{"@context": "https://schema.org", "@graph": [
  {"@type": "Organization", "@id": "https://example.com/#org", "name": "Maker Inc.",
   "url": "https://example.com/", "logo": "https://example.com/icon.png", "email": "support@example.com",
   "sameAs": ["https://x.com/maker", "https://www.linkedin.com/company/maker"]},
  {"@type": "WebSite", "@id": "https://example.com/#site", "url": "https://example.com/", "name": "Product Name",
   "publisher": {"@id": "https://example.com/#org"}, "inLanguage": "en"},
  {"@type": "MobileApplication", "@id": "https://example.com/#app",
   "name": "Product Name: Category Word",
   "alternateName": ["Product Name", "Product Name Category", "<name in another script>"],
   "description": "<the same first paragraph as the page>",
   "keywords": "<the 6-10 phrases people search, comma separated>",
   "audience": {"@type": "PeopleAudience", "audienceType": "<who it's for, in plain words>"},
   "about": [{"@type": "Thing", "name": "<core concept>", "sameAs": "https://en.wikipedia.org/wiki/<Concept>"}],
   "url": "https://example.com/", "sameAs": ["https://apps.apple.com/app/id<ID>"],
   "downloadUrl": "https://apps.apple.com/app/id<ID>", "installUrl": "https://apps.apple.com/app/id<ID>",
   "operatingSystem": "iOS 17 or later", "applicationCategory": "LifestyleApplication",
   "inLanguage": ["en", "ar"], "screenshot": ["https://example.com/img/1.jpg"], "image": "https://example.com/img/og.png",
   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "description": "<pricing in owner-approved words>"},
   "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.8", "ratingCount": "120", "bestRating": "5"},
   "featureList": ["<feature as a full sentence>", "..."],
   "publisher": {"@id": "https://example.com/#org"}, "author": {"@id": "https://example.com/#org"}},
  {"@type": "FAQPage", "@id": "https://example.com/#faq", "mainEntity": [
    {"@type": "Question", "name": "<question as users phrase it>",
     "acceptedAnswer": {"@type": "Answer", "text": "<plain-text answer identical to the visible one>"}}]}
]}
```
- Use `SoftwareApplication` (or `WebApplication`) for non-mobile products.
- Generate `aggregateRating` at build time from the store API (iTunes lookup:
  `https://itunes.apple.com/lookup?id=<ID>&country=us`) and omit it when there are no ratings.
  Never hard-code it.
- Google fully retired FAQ rich results in 2026; any benefit for AI engines is unconfirmed.
  Keep FAQPage only for Q&A that is visible on the page, and use `QAPage` for genuine
  user-submitted Q&A.
- For entity linking: if the product is notable enough for Wikidata, its item should carry
  instance of (P31), official website (P856) and developer (P178), and the site's `sameAs`
  should point back. Don't create or edit Wikipedia articles about yourself.

## Guide / comparison page
```json
{"@context": "https://schema.org", "@graph": [
  {"@type": "Article", "@id": "https://example.com/guides/x#article", "headline": "<H1>",
   "description": "<meta description>", "url": "https://example.com/guides/x",
   "datePublished": "2026-12-08", "dateModified": "<date of the last substantive edit>", "inLanguage": "en",
   "author": {"@id": "https://example.com/#org"}, "publisher": {"@id": "https://example.com/#org"},
   "about": {"@id": "https://example.com/#app"}, "image": "https://example.com/img/og.png"},
  {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://example.com/"},
    {"@type": "ListItem", "position": 2, "name": "<H1>", "item": "https://example.com/guides/x"}]},
  {"@type": "FAQPage", "mainEntity": ["..."]}
]}
```
Add `HowTo`-style numbered steps as visible `<ol>` text; Google retired HowTo rich results, so
the value is in the visible steps, not the markup.
