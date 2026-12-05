"""Load the cleaned data into SQLite and run every analysis in sql/.

Reads  data/clean/{listings_clean.csv, calendar_clean.csv.gz, reviews_monthly.csv}
Writes data/italy_str.db              tables: listings, calendar, reviews_monthly
       sql/results/<query>.csv        the result of each sql/NN_*.sql file

Usage:  python 03_load_sqlite.py            # rebuild the database, then run the queries
        python 03_load_sqlite.py --queries  # only re-run the queries
"""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "data" / "italy_str.db"
SQL_DIR = ROOT / "sql"
RESULTS = SQL_DIR / "results"

INDEXES = [
    "CREATE INDEX idx_listings_city_area ON listings(city, area)",
    "CREATE INDEX idx_listings_host ON listings(city, host_id)",
    "CREATE INDEX idx_calendar_listing ON calendar(listing_id, date)",
    "CREATE INDEX idx_reviews_listing ON reviews_monthly(listing_id, month)",
]


def build() -> None:
    # Build into a temp file and swap it in at the end, so a failed build never
    # leaves a half-written database for a later --queries run.
    tmp = DB.with_suffix(".db.tmp")
    tmp.unlink(missing_ok=True)
    with closing(sqlite3.connect(tmp)) as con, con:
        listings = pd.read_csv(CLEAN / "listings_clean.csv")
        listings.to_sql("listings", con, index=False)
        print(f"  listings         {len(listings):>12,} rows")

        n = 0
        for chunk in pd.read_csv(CLEAN / "calendar_clean.csv.gz", chunksize=1_000_000):
            chunk.to_sql("calendar", con, index=False, if_exists="append")
            n += len(chunk)
        print(f"  calendar         {n:>12,} rows")

        reviews = pd.read_csv(CLEAN / "reviews_monthly.csv")
        reviews.to_sql("reviews_monthly", con, index=False)
        print(f"  reviews_monthly  {len(reviews):>12,} rows")

        for sql in INDEXES:
            con.execute(sql)
    tmp.replace(DB)


def run_queries() -> None:
    RESULTS.mkdir(exist_ok=True)
    for old in RESULTS.glob("*.csv"):  # drop results whose SQL file was renamed or deleted
        if not (SQL_DIR / f"{old.stem}.sql").exists():
            old.unlink()
            print(f"  removed stale {old.name}")
    with closing(sqlite3.connect(DB)) as con:
        for path in sorted(SQL_DIR.glob("[0-9][0-9]_*.sql")):
            df = pd.read_sql_query(path.read_text(encoding="utf-8"), con)
            df.to_csv(RESULTS / f"{path.stem}.csv", index=False)
            print(f"  {path.name:38s} {len(df):>5} rows")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries", action="store_true", help="skip rebuilding the database")
    args = parser.parse_args()
    if not args.queries:
        print(f"building {DB.relative_to(ROOT)}")
        build()
    print("running sql/")
    run_queries()


if __name__ == "__main__":
    main()
