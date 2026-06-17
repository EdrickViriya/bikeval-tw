"""
Generates a realistic set of used road bike listings.

We use this for the demo so the whole pipeline runs end to end without
hitting any live marketplace. The numbers below are rough but follow how
the real second hand market in Taiwan actually prices bikes: frame material
and groupset move the price the most, then model year and condition.

Output: data/sample_listings.csv
"""

import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)  # keep runs reproducible

BRANDS = {
    # brand -> rough premium multiplier
    "Giant": 1.0,
    "Merida": 1.0,
    "Liv": 0.95,
    "Trek": 1.15,
    "Specialized": 1.2,
    "Cannondale": 1.1,
    "Bianchi": 1.25,
    "LOOK": 1.35,
    "Pinarello": 1.5,
    "Wheeler": 0.8,
}

# Shimano / SRAM groupset tiers -> base value added (TWD)
GROUPSETS = {
    "Claris": 4000,
    "Sora": 6000,
    "Tiagra": 9000,
    "105": 16000,
    "Ultegra": 30000,
    "Dura-Ace": 60000,
    "Rival": 18000,
    "Force": 35000,
}

FRAMES = {
    # material -> base frame value (TWD)
    "aluminium": 8000,
    "carbon": 28000,
}

SIZES = ["XS", "S", "47", "49", "51", "52", "54", "M", "L"]
SOURCES = ["ruten", "fb_group", "ptt_bike", "shopee", "carousell"]
CONDITIONS = ["like new", "good", "used", "worn"]
COND_FACTOR = {"like new": 1.0, "good": 0.85, "used": 0.72, "worn": 0.55}


def make_title(brand, model_year, frame, groupset, size):
    # titles in the wild are messy and mix chinese + english, so we copy that
    bits = []
    if random.random() < 0.5:
        bits.append("出售")
    bits.append(brand)
    if random.random() < 0.7:
        bits.append(str(model_year))
    if frame == "carbon" and random.random() < 0.6:
        bits.append(random.choice(["碳纖", "carbon", "全碳"]))
    bits.append(groupset)
    if random.random() < 0.5:
        bits.append(size)
    if random.random() < 0.3:
        bits.append(random.choice(["新手車", "公路車", "二手", "面交"]))
    return " ".join(bits)


def fair_price(brand, model_year, frame, groupset, condition):
    base = FRAMES[frame] + GROUPSETS[groupset]
    base *= BRANDS[brand]
    # depreciation: about 8% a year off the current year
    age = max(0, 2026 - model_year)
    base *= (0.92 ** age)
    base *= COND_FACTOR[condition]
    return base


def generate(n=850, out_path="data/sample_listings.csv"):
    rows = []
    today = datetime(2026, 6, 1)
    for i in range(n):
        brand = random.choice(list(BRANDS))
        frame = random.choices(["aluminium", "carbon"], weights=[0.55, 0.45])[0]
        # cheaper frames tend to carry cheaper groupsets, so bias the draw
        if frame == "aluminium":
            groupset = random.choices(
                list(GROUPSETS), weights=[3, 4, 4, 3, 1, 0.3, 1, 0.3]
            )[0]
        else:
            groupset = random.choices(
                list(GROUPSETS), weights=[0.5, 1, 2, 4, 4, 2, 2, 2]
            )[0]
        model_year = random.randint(2014, 2025)
        size = random.choice(SIZES)
        condition = random.choice(CONDITIONS)

        fair = fair_price(brand, model_year, frame, groupset, condition)
        # sellers don't price perfectly. most are a bit high, a few are real deals
        noise = random.gauss(1.0, 0.18)
        asking = fair * noise

        # inject a handful of obvious underpriced listings (quick flips)
        if random.random() < 0.07:
            asking = fair * random.uniform(0.55, 0.7)

        asking = int(round(asking / 100.0)) * 100  # round to nearest 100
        posted = today - timedelta(days=random.randint(0, 60))

        rows.append({
            "listing_id": f"L{i:05d}",
            "source": random.choice(SOURCES),
            "title": make_title(brand, model_year, frame, groupset, size),
            "price_twd": asking,
            "posted_date": posted.strftime("%Y-%m-%d"),
            # description repeats some info, sometimes adds the size again
            "description": f"{brand} {frame} frame, {groupset}, size {size}, "
                           f"{condition} condition.",
        })

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} listings to {out_path}")


if __name__ == "__main__":
    generate()
