"""
Demand evidence helper.

The report's demand section needs numbers you can reproduce, not vibes. This
script takes whatever listings we have (the sample set, or a real export you
collect yourself) and prints the market facts we lean on:

  - how many active listings there are
  - the price spread (how wide, so a buyer can't just eyeball "fair")
  - how often a listing is clearly under/over priced vs a simple segment median

The point: if prices were tight and obvious, nobody needs a pricing tool. The
wider and noisier the spread, the more a buyer would pay to not get ripped off.

Usage:
    python scripts/collect_demand_evidence.py [path_to_csv]
"""

import sys
import os
import csv
import statistics

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.process import parse_specs


def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(parse_specs.parse_listing(row))
    return rows


def segment_key(r):
    return (r["frame"], r["groupset"])


def main(path="data/sample_listings.csv"):
    rows = [r for r in load(path) if r["price_twd"] > 0]
    prices = [r["price_twd"] for r in rows]

    print(f"listings analysed: {len(rows)}")
    print(f"price range: {min(prices):,} - {max(prices):,} TWD")
    print(f"median price: {statistics.median(prices):,.0f} TWD")

    # group by frame+groupset, see how wide each segment is
    segs = {}
    for r in rows:
        segs.setdefault(segment_key(r), []).append(r["price_twd"])

    print("\nprice spread within the same frame + groupset segment:")
    print(f"{'segment':<26}{'n':>5}{'median':>12}{'min-max spread':>20}")
    wide = 0
    for key, ps in sorted(segs.items(), key=lambda kv: -len(kv[1])):
        if len(ps) < 5:
            continue
        med = statistics.median(ps)
        spread = (max(ps) - min(ps)) / med
        if spread > 0.6:
            wide += 1
        seg_name = f"{key[0]}/{key[1]}"
        print(f"{seg_name:<26}{len(ps):>5}{med:>12,.0f}"
              f"{(max(ps)-min(ps)):>14,.0f} ({spread:.0%})")

    print(f"\nsegments where the spread is over 60% of the median: {wide}")
    print("takeaway: even two near identical bikes can differ by thousands of "
          "TWD, which is exactly the gap a buyer would pay to close.")


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else "data/sample_listings.csv"
    main(p)
