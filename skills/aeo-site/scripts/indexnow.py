#!/usr/bin/env python3
"""Tell Bing (and so ChatGPT search and Copilot), Yandex, Naver, Seznam and Yep that pages changed.

IndexNow needs a key file at https://<host>/<key>.txt whose body is the key. This script
checks that file first, then submits every URL in the sitemap (or the URLs you pass).

Usage:
  indexnow.py --host example.com --key <32-hex-key> --sitemap https://example.com/sitemap.xml
  indexnow.py --host example.com --key <key> --urls https://example.com/,https://example.com/faq
  indexnow.py --new-key      # print a fresh key to save as /<key>.txt
"""
import argparse, json, re, secrets, sys, urllib.request


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "indexnow-submit/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read().decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host")
    ap.add_argument("--key")
    ap.add_argument("--sitemap")
    ap.add_argument("--urls", default="")
    ap.add_argument("--new-key", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.new_key:
        print(secrets.token_hex(16))
        return
    if not (a.host and a.key):
        ap.error("--host and --key are required")

    key_url = f"https://{a.host}/{a.key}.txt"
    try:
        status, body = fetch(key_url)
        if status != 200 or body.strip() != a.key:
            sys.exit(f"Key file {key_url} must return 200 with the key as its only content (got {status}).")
    except Exception as exc:
        sys.exit(f"Key file {key_url} is not reachable: {exc}. Deploy it first.")

    urls = [u.strip() for u in a.urls.split(",") if u.strip()]
    if a.sitemap:
        _, xml = fetch(a.sitemap)
        urls += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)
    urls = list(dict.fromkeys(u for u in urls if a.host in u))
    if not urls:
        sys.exit("No URLs on this host to submit.")
    print(f"{len(urls)} URL(s) to submit")
    if a.dry_run:
        print("\n".join(urls))
        return

    payload = json.dumps({"host": a.host, "key": a.key, "keyLocation": key_url, "urlList": urls[:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: HTTP {r.status} (200 or 202 means accepted)")
    except urllib.error.HTTPError as exc:
        hints = {400: "bad request", 403: "key not valid for this host", 422: "URLs don't match the host or key",
                 429: "too many requests; wait and retry"}
        sys.exit(f"IndexNow: HTTP {exc.code} ({hints.get(exc.code, exc.reason)})")


if __name__ == "__main__":
    main()
