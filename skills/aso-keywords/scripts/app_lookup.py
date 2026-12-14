#!/usr/bin/env python3
"""Ratings, price and listing facts for apps, per storefront.

AI assistants quote App Store rating counts and often read a storefront other than
the US one (for example Canada), so check every market you care about.

Usage:
  app_lookup.py --ids 6822989315,1234567 --countries us,ca,gb,sa,ae
  app_lookup.py --term "salah app blocker" --countries us --limit 15   # find competitors
"""
import argparse, json, sys, time, urllib.parse, urllib.request


def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return json.load(r).get("results", [])
        except Exception as exc:
            if attempt == 2:
                print(f"  ! {url}: {exc}", file=sys.stderr)
                return []
            time.sleep(3 * (attempt + 1))


def row(r, country):
    return {
        "country": country, "id": r.get("trackId"), "name": r.get("trackName"),
        "seller": r.get("sellerName"), "rating": round(r.get("averageUserRating") or 0, 2),
        "ratings": r.get("userRatingCount", 0), "price": r.get("formattedPrice"),
        "version": r.get("version"), "updated": (r.get("currentVersionReleaseDate") or "")[:10],
        "genre": r.get("primaryGenreName"), "url": (r.get("trackViewUrl") or "").split("?")[0],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", help="comma-separated App Store ids")
    ap.add_argument("--term", help="search term, to discover competitors")
    ap.add_argument("--countries", default="us")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not (a.ids or a.term):
        ap.error("give --ids or --term")

    rows = []
    for c in [x.strip().lower() for x in a.countries.split(",") if x.strip()]:
        if a.ids:
            url = "https://itunes.apple.com/lookup?" + urllib.parse.urlencode({"id": a.ids, "country": c})
        else:
            url = "https://itunes.apple.com/search?" + urllib.parse.urlencode(
                {"term": a.term, "country": c, "entity": "software", "limit": a.limit})
        rows += [row(r, c) for r in get(url)]
        time.sleep(0.6)

    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    print(f"{'cc':3} {'ratings':>7} {'avg':>4} {'price':>8}  {'updated':10}  name — seller")
    for r in rows:
        print(f"{r['country']:3} {r['ratings']:>7} {r['rating']:>4} {str(r['price']):>8}  {r['updated']:10}  "
              f"{r['name']} — {r['seller']}  [{r['id']}]")
    print("\nPricing text in a listing (\"no subscription\", \"lifetime\") is not in this API: read the listing page itself.")


if __name__ == "__main__":
    main()
