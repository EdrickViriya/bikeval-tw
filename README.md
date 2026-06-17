# BikeVal TW

A fair-price tool for the used road bike market in Taiwan. You give it a bike's
specs (brand, frame, groupset, year, condition) and it estimates what the bike
should sell for, then flags listings that are priced well below that.

Built for the Big Data Systems final project, NTU, Spring 2026.

## What it does

The used road bike market here is noisy. The same frame and groupset can be
listed thousands of TWD apart depending on who is selling and how patient they
are. New buyers (and shops taking trade-ins) have no quick way to tell a fair
price from a bad one. BikeVal closes that gap: it learns prices from listings
across the market and gives an instant fair-price estimate plus a feed of the
best current deals.

## How it works (pipeline)

```
sources -> ingestion -> raw store -> processing -> serving DB -> delivery
```

1. **Ingestion** — listings come from marketplaces (Ruten, FB groups, PTT BIKE,
   Shopee, Carousell). For the demo we generate a realistic sample set instead
   of scraping live, so nothing here touches a site against its terms of service.
2. **Processing** — listing titles are messy free text, often mixed Chinese and
   English. The spec parser pulls out brand / frame / groupset / year /
   condition, then a random forest model learns the price from those features.
3. **Serving** — every listing is scored and written to SQLite. A small Flask
   app serves the estimate and the deals feed.

![architecture](docs/architecture.png)

## Run it locally

```bash
pip install -r requirements.txt

# 1. build the data + train the model + score every listing
python scripts/run_pipeline.py

# 2. start the web app
python src/api/app.py
# open http://localhost:5000
```

## Reproduce the demand evidence

The market-size and price-spread numbers used in the report come from:

```bash
python scripts/collect_demand_evidence.py
```

Point it at your own collected CSV to rerun on real data:

```bash
python scripts/collect_demand_evidence.py path/to/listings.csv
```

## Layout

```
src/ingest/      sample_data.py (demo data), scraper.py (real path, skeleton)
src/process/     parse_specs.py, build_model.py, store.py
src/api/         app.py + templates/index.html
scripts/         run_pipeline.py, collect_demand_evidence.py, make_diagram.py
data/            sample_listings.csv (generated)
models/          trained model + sqlite db (generated)
```

## Notes / limits

- The demo runs on synthetic listings so it's reproducible and ToS-safe. The
  shape of the data (price by frame/groupset/year/condition) matches the real
  market, but the model should be retrained on real listings before trusting it.
- About a third of real listings omit the model year, which hurts accuracy. The
  model fills the gap with the segment median; on the sample set it lands around
  NT$4,900 mean absolute error (~26% MAPE), which is already tighter than most
  buyers can guess by eye.
- `scraper.py` is a skeleton on purpose. The legal/ToS issues around scraping
  these sources are discussed in the report.
