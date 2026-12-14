# Which index feeds which engine, and how to get in

Verified as of late 2026; engines change their search partners, so re-check if results look off.

| Engine | Retrieval it relies on | What to do |
|---|---|---|
| ChatGPT search | Bing index plus OpenAI's own crawler (OAI-SearchBot), plus direct fetches (ChatGPT-User) | Bing Webmaster Tools + IndexNow; allow OAI-SearchBot and ChatGPT-User |
| Microsoft Copilot | Bing | Same as above; Bing Webmaster Tools has an AI performance report for Copilot citations |
| Google Gemini, AI Overviews, AI Mode | Google index | Search Console; Google-Extended controls training use only, not AI Overview inclusion |
| Perplexity | Its own index (PerplexityBot), live fetches (Perplexity-User), plus Google results | Allow both bots; self-contained paragraphs and public PDFs get lifted; Reddit, reviews and directories are favoured sources |
| Claude (web search) | Brave Search's index, plus Claude-SearchBot / Claude-User fetches | Brave has no webmaster console: request a crawl at search.brave.com/submit-url and check `site:` on search.brave.com |
| DuckDuckGo / DuckAssist | Bing plus DuckAssistBot | Covered by Bing |
| Apple (Siri, Spotlight suggestions) | Applebot | Allow Applebot; App Store listing quality matters more for apps |

## Bing Webmaster Tools (ChatGPT + Copilot)
1. bing.com/webmasters → Add site → verify (meta tag `msvalidate.01`, or import from Search Console).
2. Sitemaps → submit `/sitemap.xml`.
3. URL Submission → paste new URLs (daily quota, often 100).
4. IndexNow: put a key file at `/<key>.txt`, then run `scripts/indexnow.py` on every deploy.

## Google Search Console (Gemini + AI Overviews)
1. Add property (URL-prefix works on subdomains you don't own DNS for) → verify with the HTML meta tag.
2. Sitemaps → submit. Status should be "Success" with the discovered URL count.
3. URL Inspection → Request indexing for the top new pages. When it says quota exceeded, stop and retry tomorrow.

## Brave (Claude)
1. search.brave.com/submit-url → submit the home page and the key new pages.
2. Check `site:example.com` on search.brave.com a week later. Sites that only ever submitted to
   Google are often missing from Bing and Brave; check all three before any content work.

## Signs it's working
- `site:example.com` returns pages on Bing and Google.
- Bing Webmaster → AI Performance shows Copilot citations and the "grounding queries" (Bing's rewrite of what users asked; use them as new FAQ and guide topics).
- Server logs or analytics show visits from OAI-SearchBot, PerplexityBot, Claude-SearchBot, and referrals from chatgpt.com, perplexity.ai, gemini.google.com, copilot.microsoft.com.
- For apps: App Store Connect → Analytics → Sources shows web referrers; tag store links with campaign tokens (`?pt=<provider>&ct=<channel>&mt=8`) so each channel is countable.
