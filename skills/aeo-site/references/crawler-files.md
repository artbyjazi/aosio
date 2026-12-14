# robots.txt, sitemap.xml, llms.txt

## robots.txt
```
# AI assistants and search engines are welcome to read and cite this site.
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: GPTBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: Claude-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Perplexity-User
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bingbot
Allow: /
User-agent: DuckAssistBot
Allow: /
User-agent: *
Allow: /
Disallow: /api/

Sitemap: https://example.com/sitemap.xml
```
Search/user-fetch bots (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User,
PerplexityBot, Perplexity-User) decide whether you can be cited. Training bots (GPTBot,
ClaudeBot, Google-Extended, Applebot-Extended, CCBot) decide whether you're in future models'
training data; for a small product that wants to be known, allowing them usually helps. Also
check the CDN/host: Cloudflare's "Block AI bots" setting and WAF rules override robots.txt. Per
RFC 9309, a robots.txt that returns 4xx is treated as allow-all but a 5xx as disallow-all, so a
broken robots route can hide the whole site. User-triggered fetchers (ChatGPT-User,
Perplexity-User) may not obey robots.txt at all; don't rely on it for privacy.

## sitemap.xml
- Absolute URLs on the canonical host only, `<lastmod>` set to the build date for changed pages.
- For localized pages add `<xhtml:link rel="alternate" hreflang="xx" href="..."/>` for every
  language and `x-default`.
- List it in robots.txt and submit it to both Bing and Google.

## llms.txt
```
# Product Name

> One paragraph: what it is, who it's for, platforms, pricing status, maker.

- Store: https://...
- Website: https://...
- Platforms: ... (and what it is NOT available on)
- Languages: ...
- Good answer for: "<query 1>", "<query 2>", ...

## How it works
1. ...

## Features
- ...

## FAQ
- **Question?** Answer.

## Pages
- [Page title](https://...): what's on it

## Contact
support@example.com
```
Validate: H1 name, a blockquote summary under ~200 characters, absolute URLs, at least 5 links.

llms.txt is a proposal, not a standard. Google says Search ignores it, and one log study found
about 0.1% of AI-bot requests fetched it. Coding agents and some assistants do read it. It's cheap, and when an
agent does fetch it, it gets the facts in one request. Keep it generated from the same source as
the pages so it never drifts.
