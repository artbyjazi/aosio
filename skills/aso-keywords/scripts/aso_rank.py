#!/usr/bin/env python3
"""Where does an app rank in App Store search, per term and storefront?

Uses Apple's public iTunes Search API (no key). Results approximate the App Store
search order closely enough to track movement, but they are not identical to what
a signed-in device sees, so compare runs over time rather than trusting one number.

Usage:
  aso_rank.py --app-id 6822989315 --terms "salah app blocker,prayer lock" --countries us,ca,gb
  aso_rank.py --app-id 123 --terms-file terms.txt --countries us --top 3 --json
"""
import argparse, json, sys, time, urllib.parse, urllib.request


def search(term, country, limit):
    q = urllib.parse.urlencode({"term": term, "country": country, "entity": "software", "limit": limit})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(f"https://itunes.apple.com/search?{q}", timeout=20) as r:
                return json.load(r).get("results", [])
        except Exception as exc:  # Apple rate-limits bursts (403/429); back off and retry
            if attempt == 2:
                print(f"  ! {country} '{term}': {exc}", file=sys.stderr)
                return []
            time.sleep(3 * (attempt + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app-id", required=True, help="numeric App Store id (the digits after id in the URL)")
    ap.add_argument("--terms", default="", help="comma-separated search terms")
    ap.add_argument("--terms-file", help="one search term per line")
    ap.add_argument("--countries", default="us", help="comma-separated storefront codes, e.g. us,ca,gb,au,sa,ae")
    ap.add_argument("--limit", type=int, default=200, help="results to scan per search (max 200)")
    ap.add_argument("--top", type=int, default=3, help="also list the top N apps for each search")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    a = ap.parse_args()

    terms = [t.strip() for t in a.terms.split(",") if t.strip()]
    if a.terms_file:
        terms += [l.strip() for l in open(a.terms_file, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not terms:
        ap.error("give --terms or --terms-file")
    countries = [c.strip().lower() for c in a.countries.split(",") if c.strip()]
    app_id = int(a.app_id)

    rows = []
    for term in terms:
        for c in countries:
            results = search(term, c, a.limit)
            ids = [r.get("trackId") for r in results]
            rank = ids.index(app_id) + 1 if app_id in ids else None
            top = [f"{r.get('trackName')} ({r.get('userRatingCount', 0)})" for r in results[: a.top]]
            rows.append({"term": term, "country": c, "rank": rank, "scanned": len(results), "top": top})
            time.sleep(0.6)  # stay well under Apple's ~20 requests/minute guidance

    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    width = max(len(t) for t in terms)
    print(f"{'term':{width}}  " + "  ".join(f"{c.upper():>5}" for c in countries))
    for term in terms:
        cells = []
        for c in countries:
            r = next(x for x in rows if x["term"] == term and x["country"] == c)
            cells.append(f"{('#' + str(r['rank'])) if r['rank'] else '>' + str(r['scanned']):>5}")
        print(f"{term:{width}}  " + "  ".join(cells))
    if a.top:
        print("\nTop results (rating count in brackets):")
        for r in rows:
            print(f"  {r['country'].upper()} '{r['term']}': " + "; ".join(r["top"]))


if __name__ == "__main__":
    main()
