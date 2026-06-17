"""
Pulls structured fields out of the messy free-text listing title + description.

Listings don't come with clean columns for groupset or frame material, you
have to read it out of the title, which is usually a mix of Chinese and
English. This module turns each listing into the features the price model
needs.
"""

import re

GROUPSET_KEYS = ["Dura-Ace", "Ultegra", "105", "Tiagra", "Sora", "Claris",
                 "Force", "Rival"]

# carbon shows up a few different ways, alu too
CARBON_WORDS = ["carbon", "碳纖", "全碳", "碳"]
ALU_WORDS = ["aluminium", "aluminum", "alu", "鋁", "鋁合金"]

BRANDS = ["Giant", "Merida", "Liv", "Trek", "Specialized", "Cannondale",
          "Bianchi", "LOOK", "Pinarello", "Wheeler"]

COND_WORDS = {
    "like new": ["like new", "近全新", "九成五新", "保存良好"],
    "good": ["good", "九成新", "良好"],
    "worn": ["worn", "需保養", "有使用痕跡", "五成新"],
}


def find_groupset(text):
    for g in GROUPSET_KEYS:
        # "105" needs word-ish boundaries so it doesn't match a random number
        if g == "105":
            if re.search(r"(?<!\d)105(?!\d)", text):
                return "105"
        elif g.lower() in text.lower():
            return g
    return "unknown"


def find_frame(text):
    low = text.lower()
    for w in CARBON_WORDS:
        if w.lower() in low:
            return "carbon"
    for w in ALU_WORDS:
        if w.lower() in low:
            return "aluminium"
    return "unknown"


def find_brand(text):
    for b in BRANDS:
        if b.lower() in text.lower():
            return b
    return "unknown"


def find_year(text):
    # grab a plausible model year, 2010-2026
    years = re.findall(r"20(?:1[0-9]|2[0-6])", text)
    if years:
        # take the most recent looking one
        return max(int(y) for y in years)
    return None


def find_condition(text, fallback="used"):
    low = text.lower()
    for label, words in COND_WORDS.items():
        for w in words:
            if w.lower() in low:
                return label
    return fallback


def parse_listing(row):
    text = f"{row.get('title','')} {row.get('description','')}"
    return {
        "listing_id": row.get("listing_id"),
        "source": row.get("source"),
        "price_twd": int(row.get("price_twd", 0)),
        "posted_date": row.get("posted_date"),
        "brand": find_brand(text),
        "frame": find_frame(text),
        "groupset": find_groupset(text),
        "model_year": find_year(text),
        "condition": find_condition(text),
    }


if __name__ == "__main__":
    sample = {
        "listing_id": "L1",
        "source": "ruten",
        "title": "出售 Merida 2021 碳纖 105 54 公路車",
        "price_twd": "32000",
        "posted_date": "2026-05-10",
        "description": "Merida carbon frame, 105, size 54, good condition.",
    }
    print(parse_listing(sample))
