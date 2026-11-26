#!/usr/bin/env python3
"""Adhoc Gramedia promo sweep. Run: python3 refresh.py [--min-discount 70]

Search endpoint has no promo filter; promo-products endpoint caps at 100 items.
Workaround: search accepts SQL LIKE wildcards (keyword=%a% = substring match),
so sweep letters a-z and keep rows with discount >= threshold.
"""
import argparse
import csv
import json
import string
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api-service.gramedia.com/api/v2/public/search-result-product"
HEADERS = {
    "accept": "application/vnd.gramedia.v3+json,  */*;",
    "content-type": "application/json",
    "origin": "https://www.gramedia.com",
    "referer": "https://www.gramedia.com/",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36",
    "x-grmd-device-type": "cfCQpmeiQwV6nUU63BtIi8Sj8obtjJLj",
    "x-grmd-time-zone": "Asia/Jakarta",
}


def search(keyword: str, page: int, size: int = 100) -> dict:
    params = {"is_available_only": "true", "keyword": keyword, "page": page, "size": size}
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.load(resp)
        except Exception as exc:  # rate limit / transient
            time.sleep(2 * (attempt + 1))
            last = exc
    print(f"  fail {keyword} p{page}: {last}")
    return {}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-discount", type=int, default=70)
    ap.add_argument("--letters", default=string.ascii_lowercase, help="sweep chars, e.g. abc")
    ap.add_argument("--max-pages", type=int, default=10, help="per letter; API caps ~1000 results")
    ap.add_argument("--out", default="data/promo-70.csv")
    args = ap.parse_args()

    found: dict[str, dict] = {}
    for ch in args.letters:
        for page in range(1, args.max_pages + 1):
            data = search(f"%{ch}%", page).get("data") or []
            if not data:
                break
            for row in data:
                if row.get("discount", 0) >= args.min_discount:
                    found[row["slug"]] = row
            time.sleep(0.25)
        print(ch, len(found), flush=True)

    rows = sorted(found.values(), key=lambda x: x["title"].lower())
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig so Excel/Numbers reads non-ASCII titles correctly
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["title", "author", "price", "was", "discount", "promo", "url"])
        for x in rows:
            w.writerow([
                x["title"],
                (x.get("author") or "").strip(),
                x["final_price"],
                x["slice_price"],
                f"{x['discount']}%",
                x.get("applied_promo_slug", ""),
                f"https://www.gramedia.com/products/{x['slug']}",
            ])
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
