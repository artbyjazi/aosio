#!/usr/bin/env python3
"""Audit a live site for what search engines and AI answer engines need to find and cite it.

Checks robots.txt (AI crawlers allowed, sitemap listed), sitemap.xml, llms.txt, and for
each page: status, title, meta description, canonical, lang, one H1, JSON-LD (parses,
which @types), FAQ markup, hreflang, Open Graph image, visible date, text size, and
whether the main content is in the HTML at all (AI crawlers mostly don't run JavaScript).

Usage:
  check_site.py https://example.com                 # pages from the sitemap (first 50)
  check_site.py https://example.com --pages /,/faq  # specific paths
  check_site.py https://example.com --entity "My App"   # also check the name is used consistently
Exit code 1 when any page has a FAIL.
"""
import argparse, html, json, re, sys, urllib.parse, urllib.request

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Googlebot", "Bingbot",
           "Applebot", "Applebot-Extended", "DuckAssistBot", "CCBot", "meta-externalagent"]
UA = "Mozilla/5.0 (compatible; site-aeo-check/1.0)"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, "", {}
    except Exception as exc:
        return 0, str(exc), {}


def robots_groups(txt):
    """Return {agent_lower: [(directive, path), ...]} from robots.txt."""
    groups, agents, last_was_agent = {}, [], False
    for raw in txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            agents = agents + [v.lower()] if last_was_agent else [v.lower()]
            for ag in agents:
                groups.setdefault(ag, [])
            last_was_agent = True
        elif k in ("allow", "disallow"):
            for ag in agents:
                groups.setdefault(ag, []).append((k, v))
            last_was_agent = False
    return groups


def blocked_root(rules):
    dis = [p for d, p in rules if d == "disallow" and p == "/"]
    allow = [p for d, p in rules if d == "allow" and p == "/"]
    return bool(dis) and not allow


def ld_types(obj, out):
    if isinstance(obj, list):
        for o in obj:
            ld_types(o, out)
    elif isinstance(obj, dict):
        t = obj.get("@type")
        if t:
            out.extend(t if isinstance(t, list) else [t])
        for k in ("@graph", "mainEntity", "itemListElement"):
            if k in obj:
                ld_types(obj[k], out)


def check_page(url, entity):
    res = {"url": url, "fail": [], "warn": [], "info": []}
    status, body, headers = fetch(url)
    if status != 200:
        res["fail"].append(f"HTTP {status}")
        return res
    low = body.lower()
    title = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    title = html.unescape(title.group(1).strip()) if title else ""
    if not title:
        res["fail"].append("no <title>")
    elif len(title) > 65:
        res["warn"].append(f"title is {len(title)} chars (Google shows ~60)")
    desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', body, re.I)
    if not desc:
        res["fail"].append("no meta description")
    elif not 70 <= len(desc.group(1)) <= 170:
        res["warn"].append(f"meta description is {len(desc.group(1))} chars (aim for 120-160)")
    if 'rel="canonical"' not in low and "rel='canonical'" not in low:
        res["warn"].append("no canonical link")
    if not re.search(r"<html[^>]+lang=", body, re.I):
        res["warn"].append("<html> has no lang attribute")
    h1 = len(re.findall(r"<h1[\s>]", body, re.I))
    if h1 != 1:
        res["warn"].append(f"{h1} <h1> elements (want exactly 1)")
    if 'property="og:image"' not in low and "property='og:image'" not in low:
        res["warn"].append("no og:image (link previews and some engines use it)")
    if "noindex" in low and re.search(r'<meta[^>]+robots[^>]+noindex', body, re.I):
        res["fail"].append("meta robots noindex")
    if "noindex" in headers.get("X-Robots-Tag", "").lower():
        res["fail"].append("X-Robots-Tag noindex header")

    types, bad = [], 0
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', body, re.S | re.I):
        try:
            ld_types(json.loads(block), types)
        except Exception:
            bad += 1
    if bad:
        res["fail"].append(f"{bad} JSON-LD block(s) don't parse")
    if not types:
        res["warn"].append("no JSON-LD structured data")
    else:
        res["info"].append("JSON-LD: " + ", ".join(sorted(set(types))))
    if "FAQPage" in types and "<details" not in low and "faq" not in low:
        res["warn"].append("FAQPage markup but no visible FAQ (markup must match visible text)")

    text = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    words = len(text.split())
    if words < 150:
        res["fail" if words < 50 else "warn"].append(
            f"only {words} words of text in the HTML; if content loads with JavaScript, most AI crawlers won't see it")
    res["info"].append(f"{words} words")
    if 'apple-itunes-app' not in low and "apps.apple.com" in low:
        res["info"].append("links to the App Store but has no Smart App Banner (meta apple-itunes-app)")
    if not re.search(r"(20\d\d-\d\d-\d\d|datePublished|dateModified|updated|last updated)", body, re.I):
        res["warn"].append("no visible or structured date (freshness signals help answer engines)")
    if entity and entity.lower() not in low:
        res["warn"].append(f"entity name '{entity}' not on the page")
    if 'hreflang=' in low:
        res["info"].append("hreflang present")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--pages", help="comma-separated paths; default: from sitemap")
    ap.add_argument("--max", type=int, default=50)
    ap.add_argument("--entity", help="product/brand name that should appear on every page")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    host = urllib.parse.urlparse(base).netloc
    site = {"fail": [], "warn": [], "info": []}

    status, robots, _ = fetch(base + "/robots.txt")
    sitemaps = []
    if status >= 500 or status == 0:
        site["fail"].append(f"robots.txt: HTTP {status}; crawlers treat a 5xx robots.txt as 'disallow everything'")
    elif status != 200:
        site["warn"].append(f"robots.txt: HTTP {status} (treated as allow-all, but no Sitemap line)")
    else:
        groups = robots_groups(robots)
        star = groups.get("*", [])
        for bot in AI_BOTS:
            rules = groups.get(bot.lower(), star)
            if blocked_root(rules):
                site["fail" if bot in ("OAI-SearchBot", "Bingbot", "Googlebot", "PerplexityBot", "Claude-SearchBot") else "warn"].append(
                    f"robots.txt blocks {bot}")
        sitemaps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots)
        if not sitemaps:
            site["warn"].append("robots.txt has no Sitemap: line")
    sm_url = sitemaps[0] if sitemaps else base + "/sitemap.xml"
    status, sm, _ = fetch(sm_url)
    sm_urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm) if status == 200 else []
    if status != 200:
        site["fail"].append(f"sitemap {sm_url}: HTTP {status}")
    else:
        site["info"].append(f"sitemap: {len(sm_urls)} URLs")
        off = [u for u in sm_urls if urllib.parse.urlparse(u).netloc != host]
        if off:
            site["warn"].append(f"{len(off)} sitemap URL(s) on another host, e.g. {off[0]}")
        if "<lastmod>" not in sm:
            site["warn"].append("sitemap has no <lastmod> dates")
    status, llms, _ = fetch(base + "/llms.txt")
    if status != 200:
        site["warn"].append("no /llms.txt (cheap to add; a few AI tools read it)")
    elif not llms.lstrip().startswith("# "):
        site["warn"].append("llms.txt should start with '# Name' then a '> summary' line")
    else:
        site["info"].append(f"llms.txt: {len(llms)} bytes")

    if a.pages:
        urls = [base + (p if p.startswith("/") else "/" + p) for p in a.pages.split(",")]
    else:
        urls = sm_urls[: a.max] or [base + "/"]
    pages = [check_page(u, a.entity) for u in urls]

    if a.json:
        print(json.dumps({"site": site, "pages": pages}, indent=2, ensure_ascii=False))
    else:
        print(f"== {base}")
        for k in ("fail", "warn", "info"):
            for m in site[k]:
                print(f"  {k.upper():4} {m}")
        for p in pages:
            mark = "FAIL" if p["fail"] else ("warn" if p["warn"] else "ok")
            print(f"\n[{mark}] {p['url']}")
            for k in ("fail", "warn", "info"):
                for m in p[k]:
                    print(f"  {k.upper():4} {m}")
        nf = len(site["fail"]) + sum(bool(p["fail"]) for p in pages)
        print(f"\n{len(pages)} page(s) checked, {nf} with failures")
    sys.exit(1 if site["fail"] or any(p["fail"] for p in pages) else 0)


if __name__ == "__main__":
    main()
