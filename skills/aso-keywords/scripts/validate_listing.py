#!/usr/bin/env python3
"""Lint App Store listing text (every locale) before you paste it into App Store Connect.

Listing file (JSON): {"en-US": {"name": "...", "subtitle": "...", "keywords": "a,b,c",
                     "promotionalText": "...", "description": "...", "whatsNew": "..."}, ...}
Only name, subtitle and keywords are required; other fields are checked when present.

Optional rules file (JSON), every key optional:
{
  "names": {"en-US": "Exact App Name"},          # exact name per locale
  "brand": "Prayer",                              # must appear in every name and the first description line
  "competitors": ["Opal", "SalahMode"],           # trademarked names: never in keywords (guideline 2.3.7)
  "forbidden": ["adhan", "quran"],                # regexes for features you don't have, checked in every field
  "forbidden_in_title": ["free"],                 # regexes banned in name, subtitle, keywords, promotional text
  "required_in_description": ["support@x.com"],   # literal strings every description must contain
  "shared_storefronts": {"Canada": ["en-CA", "fr-CA"]}   # locales indexed together: no shared keyword words
}

Usage: validate_listing.py listing.json [--rules rules.json]
Exit code 1 on any FAIL. WARNs are advice.
"""
import argparse, json, re, sys, unicodedata

LIMITS = {"name": 30, "subtitle": 30, "promotionalText": 170, "description": 4000, "whatsNew": 4000}
KEYWORD_CHARS = 100  # Apple counts characters (multi-byte scripts are not penalized)
# Words Apple already matches or that waste keyword bytes.
WASTED = {"app", "apps", "iphone", "ipad", "ios", "application"}
STOPWORDS = {"&", "and", "de", "des", "la", "le", "et", "d", "ve", "dan", "و", "the", "for", "your", "a", "an", "of", "to", "with"}


def fold(w):
    w = unicodedata.normalize("NFKD", w.casefold())
    return "".join(c for c in w if not unicodedata.combining(c)).replace("ı", "i")


def arabic_stem(w):
    for p in ("وال", "بال", "لل", "ال", "و"):
        if w.startswith(p) and len(w) - len(p) >= 2:
            return w[len(p):]
    return w


def words(text, locale):
    toks = [fold(t) for t in re.split(r"[^\w]+", text) if t]
    toks = [t for t in toks if t not in STOPWORDS and not t.isdigit()]
    return [arabic_stem(t) for t in toks] if locale.startswith("ar") else toks


def related(a, b):
    forms = lambda w: {w, w + "s", w + "es", w + "ler", w + "lar"}
    return a == b or a in forms(b) or b in forms(a)


def bounded(pattern):
    return re.compile(r"(?<![^\W_])(?:" + pattern + r")(?![^\W_])", re.IGNORECASE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("listing")
    ap.add_argument("--rules")
    a = ap.parse_args()
    data = json.load(open(a.listing, encoding="utf-8"))
    rules = json.load(open(a.rules, encoding="utf-8")) if a.rules else {}
    fails, warns, passes = [], [], 0

    def check(ok, msg, level="fail"):
        nonlocal passes
        if ok:
            passes += 1
        else:
            (fails if level == "fail" else warns).append(msg)

    forbidden = [bounded(p) for p in rules.get("forbidden", [])]
    forbidden_title = [bounded(p) for p in rules.get("forbidden_in_title", [])]
    competitors = [fold(c) for c in rules.get("competitors", [])]
    kw_words = {}

    for loc, e in data.items():
        if not isinstance(e, dict):
            continue
        for f in ("name", "subtitle", "keywords"):
            check(isinstance(e.get(f), str) and e[f].strip(), f"{loc}: {f} missing")
        if not all(isinstance(e.get(f), str) for f in ("name", "subtitle", "keywords")):
            continue
        for f, lim in LIMITS.items():
            if isinstance(e.get(f), str):
                check(len(e[f]) <= lim, f"{loc}: {f} is {len(e[f])} chars (limit {lim})")
        kw = e["keywords"]
        kc = len(kw)
        check(kc <= KEYWORD_CHARS, f"{loc}: keywords are {kc} characters (limit {KEYWORD_CHARS})")
        check(kc >= KEYWORD_CHARS - 10, f"{loc}: keywords use {kc}/100 characters; fill the rest", "warn")
        check(len(e["name"]) >= 20, f"{loc}: name uses {len(e['name'])}/30 chars; the name is the heaviest-weighted field", "warn")
        check(len(e["subtitle"]) >= 22, f"{loc}: subtitle uses {len(e['subtitle'])}/30 chars", "warn")

        if loc in rules.get("names", {}):
            check(e["name"] == rules["names"][loc], f"{loc}: name must be exactly '{rules['names'][loc]}'")
        if rules.get("brand"):
            check(rules["brand"].lower() in e["name"].lower(), f"{loc}: name lost the brand '{rules['brand']}'")
            if isinstance(e.get("description"), str):
                first = e["description"].strip().split("\n", 1)[0]
                check(rules["brand"].lower() in first.lower(), f"{loc}: first description line should name the app", "warn")

        check(", " not in kw and " ," not in kw and kw == kw.strip(), f"{loc}: spaces around commas waste bytes")
        items = kw.split(",")
        check(all(i.strip() for i in items), f"{loc}: empty keyword entry")
        check(len(items) == len({fold(i.strip()) for i in items}), f"{loc}: duplicate keyword entries")

        title = set(words(e["name"] + " " + e["subtitle"], loc))
        kws = words(kw, loc)
        kw_words[loc] = set(kws)
        seen = []
        for w in kws:
            check(w not in WASTED, f"{loc}: keyword '{w}' is wasted (Apple matches it anyway or nobody searches it)")
            clash = [t for t in title if related(w, t)]
            check(not clash, f"{loc}: keyword '{w}' repeats a name/subtitle word; it's already indexed")
            dup = [s for s in seen if related(w, s)]
            check(not dup, f"{loc}: keyword word '{w}' repeats '{dup[0] if dup else ''}' (Apple combines words, and plurals match)")
            seen.append(w)
            check(not any(w == c or w in c.split() for c in competitors),
                  f"{loc}: keyword '{w}' is a competitor's name (App Review guideline 2.3.7 rejects this)")

        for f in ("name", "subtitle", "keywords", "promotionalText"):
            if isinstance(e.get(f), str):
                for rx in forbidden_title:
                    hit = rx.search(e[f])
                    check(not hit, f"{loc}: {f} contains '{hit.group(0) if hit else ''}' (forbidden_in_title)")
        for f, v in e.items():
            if isinstance(v, str):
                for rx in forbidden:
                    hit = rx.search(v)
                    check(not hit, f"{loc}: {f} mentions '{hit.group(0) if hit else ''}' (not a real feature)")
        if isinstance(e.get("description"), str):
            for s in rules.get("required_in_description", []):
                check(s in e["description"], f"{loc}: description missing '{s}'")

    for store, locs in rules.get("shared_storefronts", {}).items():
        for i, x in enumerate(locs):
            for y in locs[i + 1:]:
                if x in data and y in data:
                    ov = sorted(w for w in kw_words.get(x, ()) if any(related(w, o) for o in kw_words.get(y, ())))
                    check(not ov, f"{store}: {x} and {y} are indexed together but share keyword words {ov}")

    print(f"{'locale':7} {'name':>4} {'sub':>4} {'kw':>4}")
    for loc, e in data.items():
        if isinstance(e, dict) and all(isinstance(e.get(f), str) for f in ("name", "subtitle", "keywords")):
            print(f"{loc:7} {len(e['name']):>4} {len(e['subtitle']):>4} {len(e['keywords']):>4}")
    print(f"limits  {30:>4} {30:>4} {100:>4}\n")
    for w in warns:
        print("  WARN", w)
    if fails:
        print(f"\nFAIL: {len(fails)} problem(s), {passes} checks passed")
        for f in fails:
            print("  -", f)
        sys.exit(1)
    print(f"\nPASS: {passes} checks passed, {len(warns)} warning(s)")


if __name__ == "__main__":
    main()
