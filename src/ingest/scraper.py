"""
Listing scraper (skeleton).

This is the real ingestion path. In the demo we DON'T run it, because the
marketplaces we'd pull from (Ruten, Shopee, Facebook groups) have terms of
service that restrict bulk scraping, and we don't want the grader to get
blocked or to ship anything against ToS. Instead the demo runs on
src/ingest/sample_data.py.

The structure below is what a polite scraper looks like: check robots.txt,
rate limit, and only keep the fields we actually need. For a production
version you would replace the placeholder fetch with an official API or a
data partnership where one exists.
"""

import time
import urllib.robotparser
from dataclasses import dataclass, asdict


@dataclass
class Listing:
    listing_id: str
    source: str
    title: str
    price_twd: int
    posted_date: str
    description: str


def robots_allows(base_url, path, user_agent="bikeval-bot"):
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(base_url.rstrip("/") + "/robots.txt")
    try:
        rp.read()
    except Exception:
        # if we can't read robots, assume not allowed and bail
        return False
    return rp.can_fetch(user_agent, base_url.rstrip("/") + path)


def fetch_listings(base_url, query, max_pages=1, delay=2.0):
    """
    Placeholder. A real implementation would page through search results,
    pull each listing, and map the html into Listing objects.

    We keep a delay between requests and stop if robots.txt says no.
    """
    if not robots_allows(base_url, "/search"):
        print(f"robots.txt disallows scraping {base_url}, skipping")
        return []

    results = []
    for page in range(max_pages):
        # ... fetch + parse would go here ...
        time.sleep(delay)
        print(f"[stub] would fetch {base_url} '{query}' page {page+1}")
    return results


if __name__ == "__main__":
    # example call, does nothing real on purpose
    out = fetch_listings("https://example-marketplace.tw", "公路車", max_pages=1)
    print(f"got {len(out)} listings")
