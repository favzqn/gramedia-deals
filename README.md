# gramedia-deals

Adhoc list of deep-discounted books on [gramedia.com](https://www.gramedia.com), scraped from their public search API. Current file: [`data/promo-70.csv`](data/promo-70.csv) (70%+ off).

No cron — refresh when you want.

## Refresh

Local:

```sh
python3 refresh.py                 # 70%+, full sweep (~5 min, ~250 reqs)
python3 refresh.py --min-discount 50
python3 refresh.py --letters abc --max-pages 2   # quick test
```

Or on GitHub: **Actions > refresh > Run workflow** (commits updated CSV).

## How it works

- `promo-products/<slug>` endpoint caps at 100 mixed items and ignores filters.
- Search endpoint has no promo filter, but accepts SQL LIKE wildcards — `keyword=%a%` = substring match.
- So: sweep `a`–`z` × up to 10 pages, keep rows with `discount >= 70`.

## Limits

- Each letter query caps at ~1000 results; titles buried past that can be missed.
- Prices/stock vary per warehouse; CSV is a snapshot, check the URL before buying.
- Be nice to the API: keep the sleep, don't run in a loop.
