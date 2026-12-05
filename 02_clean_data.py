"""Clean the raw Inside Airbnb files for Sicily and Bologna.

Reads  data/raw/<city>/{listings,calendar,reviews}.csv.gz
Writes data/clean/listings_clean.csv     one row per active short-term listing, both cities
       data/clean/calendar_clean.csv.gz  daily availability for those listings
       data/clean/reviews_monthly.csv    reviews per listing per month (demand proxy)
       cleaning_log.md                   every rule with the rows it affected

Usage:  python 02_clean_data.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CITIES = {"sicily": "Sicily", "bologna": "Bologna"}

# Inside Airbnb occupancy model: half of stays leave a review, an average stay is
# 3 nights (or the minimum stay if longer), and occupancy is capped at 70% of the year.
REVIEW_RATE = 0.5
AVG_STAY = 3
MAX_NIGHTS = 255  # 70% of 365, Inside Airbnb's cap
MAX_MIN_NIGHTS = 30  # longer minimum stays are mid/long-term rentals, not short-term

# ISTAT province codes used in Italian CIN licence numbers (IT + code + ...)
SICILY_PROVINCES = {
    "081": "Trapani", "082": "Palermo", "083": "Messina", "084": "Agrigento",
    "085": "Caltanissetta", "086": "Enna", "087": "Catania", "088": "Ragusa",
    "089": "Siracusa",
}

# Inside Airbnb drops the final accented letter of some Sicilian municipality names
NAME_FIXES = {
    "Cefal": "Cefalù", "Cefal Diana": "Cefalà Diana", "Al": "Alì", "Al Terme": "Alì Terme",
    "Basic": "Basicò", "Cesar": "Cesarò", "Condr": "Condrò", "Forza d'Agr": "Forza d'Agrò",
    "Frazzan": "Frazzanò", "Gualtieri Sicamin": "Gualtieri Sicaminò",
    "Mazzarr Sant'Andrea": "Mazzarrà Sant'Andrea", "Mer": "Merì", "Rod Milici": "Rodì Milici",
    "Canicatt": "Canicattì", "Patern": "Paternò",
}

AMENITIES = {
    "has_air_conditioning": r"air conditioning|central air",
    "has_pool": r"\bpool\b(?! view| table)",  # not "pool view" or "pool table"
    "has_free_parking": r"free parking|free street parking",
    "has_wifi": r"\bwifi\b",
    "has_kitchen": r"(?<!outdoor )\bkitchen\b",  # not "outdoor kitchen"
    "has_washer": r"\bwasher\b",
    "has_sea_view": r"sea view|ocean view|beach view|beach access|waterfront",
    "has_self_checkin": r"self check-in|lockbox|smart lock|keypad",
    "has_workspace": r"dedicated workspace",
    "has_outdoor_space": r"patio|balcony|terrace|garden(?! view)|backyard",  # not "garden view"
}

LISTING_COLS = [
    "id", "host_id", "host_name", "host_is_superhost", "neighbourhood_cleansed",
    "latitude", "longitude", "property_type", "room_type", "accommodates", "bedrooms",
    "beds", "amenities", "price", "minimum_nights", "availability_365",
    "number_of_reviews", "number_of_reviews_ltm", "review_scores_rating", "license",
    "instant_bookable", "calculated_host_listings_count",
]

log = []  # (section, rule, why, rows before, rows removed / changed, rows after)


def keep(df, mask, section, rule, why):
    """Filter rows and log how many were removed."""
    log.append((section, rule, why, len(df), int((~mask).sum()), int(mask.sum())))
    return df[mask]


def note(df, section, rule, why, changed):
    """Log a rule that changes values but keeps every row."""
    log.append((section, rule, why, len(df), int(changed), len(df)))


def count_items(text: str) -> int:
    """Length of a JSON list stored as text; 0 if it is malformed (one bad row shouldn't stop the run)."""
    try:
        return len(json.loads(text))
    except ValueError:
        return 0


def sicily_provinces(df: pd.DataFrame) -> pd.Series:
    """Map each municipality to a province using the most common licence code there.

    Municipalities with no usable licence take the province of the nearest mapped
    municipality (by centroid).
    """
    code = df["license"].astype(str).str.extract(r"^IT(08[1-9])")[0]
    by_muni = (pd.DataFrame({"muni": df["neighbourhood_cleansed"], "code": code})
               .dropna().groupby("muni")["code"].agg(lambda s: s.mode().iloc[0]))
    centroids = df.groupby("neighbourhood_cleansed")[["latitude", "longitude"]].mean()
    mapped = centroids.loc[centroids.index.isin(by_muni.index)]
    if mapped.empty:
        raise ValueError("no Sicilian licence codes found; cannot assign provinces")
    lookup = by_muni.to_dict()
    for muni, (lat, lon) in centroids.loc[~centroids.index.isin(by_muni.index)].iterrows():
        nearest = ((mapped["latitude"] - lat) ** 2 + (mapped["longitude"] - lon) ** 2).idxmin()
        lookup[muni] = by_muni[nearest]
    return df["neighbourhood_cleansed"].map(lookup).map(SICILY_PROVINCES)


def clean_listings(city: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / city / "listings.csv.gz", usecols=LISTING_COLS, low_memory=False)

    df = keep(df, ~df["id"].duplicated(), city, "Drop duplicate listing ids", "One row per listing")

    df["price"] = pd.to_numeric(df["price"].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
    note(df, city, "Convert `price` from text (\"$1,234.00\") to a number (EUR)",
         "Can't aggregate text", df["price"].notna().sum())

    df = keep(df, df["price"] > 0, city, "Drop listings with no price", "Can't estimate revenue without a price")
    df = keep(df, df["number_of_reviews_ltm"] > 0, city,
              "Drop listings with no reviews in the last 12 months", "Likely inactive")
    df = keep(df, df["room_type"].isin(["Entire home/apt", "Private room"]), city,
              "Keep only entire homes and private rooms", "Hotel and shared rooms are <1% and not the business model")
    df = keep(df, df["minimum_nights"].fillna(1) <= MAX_MIN_NIGHTS, city,
              f"Drop listings with minimum stay > {MAX_MIN_NIGHTS} nights", "Mid/long-term rentals, not short-term")

    cap = df["price"].quantile(0.99)
    note(df, city, f"Cap prices above the 99th percentile (€{cap:,.0f})",
         "Extreme outliers distort averages", (df["price"] > cap).sum())
    df["price_raw"] = df["price"]
    df["price"] = df["price"].clip(upper=cap)

    # amenities: '["Wifi", "Kitchen", ...]' -> boolean flags
    am = df["amenities"].fillna("").str.lower()
    for col, pattern in AMENITIES.items():
        df[col] = am.str.contains(pattern, regex=True)
    df["amenities_count"] = df["amenities"].fillna("[]").map(count_items)
    df = df.drop(columns="amenities")
    note(df, city, "Unpack `amenities` into 10 flags (pool, A/C, parking, ...)", "Usable as filters / drivers", len(df))

    # geography: a comparable 'area' level for both cities
    df["city"] = CITIES[city]
    if city == "sicily":
        note(df, city, "Restore accents cut from 15 municipality names (Cefal → Cefalù, Patern → Paternò, ...)",
             "Readable labels; names match official comuni", df["neighbourhood_cleansed"].isin(NAME_FIXES).sum())
        df["neighbourhood_cleansed"] = df["neighbourhood_cleansed"].replace(NAME_FIXES)
        df["area"] = sicily_provinces(df)
        df["municipality"] = df["neighbourhood_cleansed"]
        note(df, city, "Assign province from licence (CIN) codes, nearest municipality if missing",
             "376 municipalities are too fine to compare; provinces are", len(df))
    else:
        df["area"] = df["neighbourhood_cleansed"]
        df["municipality"] = "Bologna"
    df = df.rename(columns={"neighbourhood_cleansed": "neighbourhood"})

    # derived KPIs
    stay = np.maximum(df["minimum_nights"].fillna(AVG_STAY), AVG_STAY)
    nights = df["number_of_reviews_ltm"] / REVIEW_RATE * stay
    df["est_occupied_nights"] = nights.clip(upper=MAX_NIGHTS).round()
    df["est_occupancy_rate"] = (df["est_occupied_nights"] / 365).round(4)
    df["est_annual_revenue"] = (df["price"] * df["est_occupied_nights"]).round(2)

    hl = df["calculated_host_listings_count"]
    df["host_type"] = np.select([hl >= 10, hl >= 2], ["Professional (10+)", "Multi (2-9)"], "Single (1)")
    df["is_multi_host"] = hl >= 2
    df["rating_band"] = pd.cut(df["review_scores_rating"], [0, 4.5, 4.7, 4.85, 4.95, np.inf],
                               labels=["<4.5", "4.5-4.7", "4.7-4.85", "4.85-4.95", "4.95-5"],
                               right=False).astype("string").fillna("No rating")
    df["host_is_superhost"] = df["host_is_superhost"].eq("t")
    df["instant_bookable"] = df["instant_bookable"].eq("t")
    df["has_license"] = df["license"].astype(str).str.match(r"^IT\d{3}")
    note(df, city, "Add estimated occupancy, revenue, host type and rating band", "KPIs for SQL and Power BI", len(df))
    return df.rename(columns={"id": "listing_id"})


def clean_calendar(city: str, ids: set) -> pd.DataFrame:
    cal = pd.read_csv(RAW / city / "calendar.csv.gz", usecols=["listing_id", "date", "available"])
    cal = keep(cal, cal["listing_id"].isin(ids), f"{city} calendar",
               "Keep calendar days for cleaned listings only", "Match listings table")
    cal["available"] = cal["available"].eq("t").astype("int8")
    cal["city"] = CITIES[city]
    return cal


def reviews_monthly(city: str, ids: set) -> pd.DataFrame:
    parts = []
    for chunk in pd.read_csv(RAW / city / "reviews.csv.gz", usecols=["listing_id", "date"], chunksize=500_000):
        chunk = chunk[chunk["listing_id"].isin(ids)]
        chunk["month"] = chunk["date"].str[:7]
        parts.append(chunk.groupby(["listing_id", "month"]).size())
    out = pd.concat(parts).groupby(level=[0, 1]).sum().rename("reviews").reset_index()
    out["city"] = CITIES[city]
    return out


def write_log() -> None:
    lines = ["# Cleaning log", "",
             "Generated by `02_clean_data.py`. Every rule applied to the raw data, in order, "
             "with the rows it affected.", ""]
    for section in [*CITIES, *(f"{c} calendar" for c in CITIES)]:
        rows = [r for r in log if r[0] == section]
        lines += [f"## {section.title()}", "",
                  f"**Starting rows:** {rows[0][3]:,} · **Final rows:** {rows[-1][5]:,}", "",
                  "| # | Rule | Why | Rows before | Rows removed / changed | Rows after |",
                  "|---|------|-----|------------:|-----------------------:|-----------:|"]
        for i, (_, rule, why, before, changed, after) in enumerate(rows, 1):
            lines.append(f"| {i} | {rule} | {why} | {before:,} | {changed:,} | {after:,} |")
        lines.append("")
    lines += [
        "## Data-quality problems found during exploration",
        "See `notebooks/01_explore.ipynb`.", "",
        "1. `price` is text with `$` and thousands separators (values are EUR despite the `$`); ~10% of listings have no price.",
        "2. Extreme prices: the max is tens of thousands per night, far above the 99th percentile (~€1,000).",
        "3. Many listings are dormant: ~46% in Sicily and ~24% in Bologna had no review in the last 12 months.",
        "4. Some listings require stays over 30 nights, so they are mid/long-term rentals, not short-term.",
        "5. `neighbourhood_group_cleansed` is empty; Sicily's 376 'neighbourhoods' are municipalities, so provinces are derived from licence codes.",
        "6. The calendar has no prices in this snapshot, so weekend and seasonal analysis use availability and review dates.",
        "7. `amenities` is a list stored as text.",
        "8. 15 Sicilian municipality names lost their final accented letter in the source (\"Cefal\", \"Patern\").",
        "",
        "## Estimation model",
        f"Occupied nights per year = reviews in last 12 months ÷ {REVIEW_RATE} review rate × "
        f"max(minimum nights, {AVG_STAY}), capped at {MAX_NIGHTS} nights (70% of 365). "
        "Estimated annual revenue = capped price × occupied nights.",
        "",
    ]
    (ROOT / "cleaning_log.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    listings, calendars, reviews = [], [], []
    for city in CITIES:
        print(f"{city}: listings")
        df = clean_listings(city)
        listings.append(df)
        ids = set(df["listing_id"])
        print(f"{city}: calendar")
        calendars.append(clean_calendar(city, ids))
        print(f"{city}: reviews")
        reviews.append(reviews_monthly(city, ids))

    listings = pd.concat(listings, ignore_index=True)
    front = ["listing_id", "city", "area", "municipality", "neighbourhood"]
    listings = listings[front + [c for c in listings.columns if c not in front]]
    listings.to_csv(CLEAN / "listings_clean.csv", index=False)
    pd.concat(calendars).to_csv(CLEAN / "calendar_clean.csv.gz", index=False)
    pd.concat(reviews).to_csv(CLEAN / "reviews_monthly.csv", index=False)
    write_log()
    print(listings.groupby("city").size().to_string())
    print("wrote data/clean/ and cleaning_log.md")


if __name__ == "__main__":
    main()
