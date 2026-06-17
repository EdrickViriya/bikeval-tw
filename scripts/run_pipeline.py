"""
Run the whole pipeline end to end:

    raw listings (csv) -> parse specs -> train price model -> score every
    listing -> write to sqlite for the web app to serve.

Usage:
    python scripts/run_pipeline.py
"""

import sys
import os
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from src.ingest import sample_data
from src.process import parse_specs, build_model, store

RAW_CSV = "data/sample_listings.csv"


def main():
    # 1. make sure we have raw data
    if not os.path.exists(RAW_CSV):
        print("no raw data, generating sample listings...")
        sample_data.generate(out_path=RAW_CSV)

    # 2. parse the messy text into structured rows
    parsed = []
    with open(RAW_CSV, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            parsed.append(parse_specs.parse_listing(row))
    df = pd.DataFrame(parsed)
    print(f"parsed {len(df)} listings")

    # 3. train the price model
    bundle = build_model.train(df)

    # 4. score every listing
    scored = build_model.predict_df(df, bundle)

    # 5. store for serving
    conn = store.get_conn()
    rows = scored.to_dict(orient="records")
    # sqlite wants plain python types, model_year can be float after fillna
    for r in rows:
        r["model_year"] = int(r["model_year"]) if pd.notna(r["model_year"]) else None
    store.upsert_listings(conn, rows)
    deals = store.top_deals(conn)
    print(f"stored {len(rows)} listings, found {len(deals)} clear deals")
    conn.close()


if __name__ == "__main__":
    main()
