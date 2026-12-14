#!/usr/bin/env python3
"""Score an AI-visibility audit: how often each engine names you, and who it names instead.

Input is a CSV you fill in while running the prompt set (one row per prompt x engine):
  date,engine,prompt,mentioned,position,apps_named,cited_urls,notes
  2026-12-09,chatgpt,best salah app blocker,no,,SalahMode;FocusDeen;PrayLock,apps.apple.com/...;salahmode.app,
- mentioned: yes / no
- position: 1 if you were the first product named, 2 if second, ... (blank if not named)
- apps_named / cited_urls: semicolon-separated, in the order the answer gave them

Usage:
  share_of_voice.py audit.csv --brand "Prayer: App Blocker|Prayer"   # latest date in the file
  share_of_voice.py audit.csv --brand "Prayer: App Blocker" --compare 2026-12-09   # change since an earlier run
"""
import argparse, collections, csv, sys
from urllib.parse import urlparse


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def split(v):
    return [x.strip() for x in v.split(";") if x.strip()]


def summarize(rows, brand):
    by_engine = collections.defaultdict(lambda: [0, 0, []])
    names, domains = collections.Counter(), collections.Counter()
    for r in rows:
        e = by_engine[r["engine"].lower()]
        e[1] += 1
        hit = r.get("mentioned", "").lower() in ("yes", "y", "true", "1")
        if hit:
            e[0] += 1
            if r.get("position", "").isdigit():
                e[2].append(int(r["position"]))
        for n in split(r.get("apps_named", "")):
            names[n] += 1
        for u in split(r.get("cited_urls", "")):
            host = urlparse(u if "//" in u else "//" + u).netloc.lower().removeprefix("www.")
            if host:
                domains[host] += 1
    total_answers = len(rows)
    aliases = {b.strip().lower() for b in brand.split("|") if b.strip()}
    brand_named = sum(c for n, c in names.items() if n.lower() in aliases)
    all_named = sum(names.values()) or 1
    return by_engine, names, domains, total_answers, brand_named / all_named


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--brand", required=True, help="your product's names exactly as written in apps_named, separated by | "
                    "(exact match, so 'Prayer' won't count a competitor called 'Prayer Lock')")
    ap.add_argument("--date", help="audit date to score (default: latest in file)")
    ap.add_argument("--compare", help="earlier audit date to compare against")
    a = ap.parse_args()
    rows = load(a.csv)
    if not rows:
        sys.exit("empty CSV")
    dates = sorted({r["date"] for r in rows})
    date = a.date or dates[-1]
    cur = [r for r in rows if r["date"] == date]
    engines, names, domains, n, sov = summarize(cur, a.brand)

    print(f"AI visibility audit {date}: {n} answers, {len({r['prompt'] for r in cur})} prompts\n")
    print(f"{'engine':12} {'mentioned':>10} {'rate':>6} {'avg pos':>8}")
    for eng, (hit, tot, pos) in sorted(engines.items()):
        avg = f"{sum(pos)/len(pos):.1f}" if pos else "-"
        print(f"{eng:12} {hit:>4} / {tot:<3} {hit/tot:>6.0%} {avg:>8}")
    total_hit = sum(v[0] for v in engines.values())
    print(f"{'all':12} {total_hit:>4} / {n:<3} {total_hit/n:>6.0%}")
    print(f"\nShare of voice (your mentions / all product mentions): {sov:.0%}")
    print("\nMost-named products:")
    for name, c in names.most_common(12):
        print(f"  {c:>3}  {name}")
    print("\nMost-cited domains (get listed or mentioned on these):")
    for d, c in domains.most_common(12):
        print(f"  {c:>3}  {d}")

    if a.compare:
        old = [r for r in rows if r["date"] == a.compare]
        if not old:
            sys.exit(f"\nno rows dated {a.compare}")
        oe, _, _, on, osov = summarize(old, a.brand)
        old_hit = sum(v[0] for v in oe.values())
        print(f"\nSince {a.compare}: mention rate {old_hit/on:.0%} -> {total_hit/n:.0%}, share of voice {osov:.0%} -> {sov:.0%}")


if __name__ == "__main__":
    main()
