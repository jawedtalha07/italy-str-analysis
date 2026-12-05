"""Export compact, Power BI-ready tables from the SQLite database.

Reads  data/italy_str.db
Writes data/powerbi/fact_listings.csv        one row per listing (all KPI columns)
       data/powerbi/fact_calendar_daily.csv  booked nights per city / area / day
       data/powerbi/fact_reviews_monthly.csv reviews per city / area / month
       data/powerbi/dim_area.csv             city / area lookup with listing counts

The 11.7M-row daily calendar is pre-aggregated so the Power BI model stays small and fast.
Use is_full_month = 1 in monthly visuals: the first and last months are partial.
Every table has area_key ("City | Area") to relate the facts to dim_area.
Usage:  python 04_export_powerbi.py
"""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "italy_str.db"
OUT = ROOT / "data" / "powerbi"

QUERIES = {
    "fact_listings": """
        SELECT listing_id, city, area, city || ' | ' || area AS area_key, municipality, neighbourhood, host_id, host_name,
               host_type, is_multi_host, host_is_superhost, latitude, longitude,
               property_type, room_type, accommodates, bedrooms, beds, price, price_raw,
               minimum_nights, availability_365, number_of_reviews, number_of_reviews_ltm,
               review_scores_rating, rating_band, est_occupied_nights, est_occupancy_rate,
               est_annual_revenue, instant_bookable, has_license, amenities_count,
               has_air_conditioning, has_pool, has_free_parking, has_wifi, has_kitchen,
               has_washer, has_sea_view, has_self_checkin, has_workspace, has_outdoor_space
        FROM listings""",
    "fact_calendar_daily": """
        WITH daily AS (SELECT city, date, COUNT(*) AS n FROM calendar GROUP BY city, date),
        -- days that at least 99% of the city's listings cover (same window as sql/08)
        city_listings AS (SELECT city, COUNT(DISTINCT listing_id) AS listings
                          FROM calendar GROUP BY city),
        window_ AS (SELECT d.city, MIN(d.date) AS first_day, MAX(d.date) AS last_day
                    FROM daily d JOIN city_listings cl USING (city)
                    WHERE d.n >= 0.99 * cl.listings
                    GROUP BY d.city)
        SELECT l.city, l.area, l.city || ' | ' || l.area AS area_key, c.date,
               COUNT(*)             AS listing_nights,
               SUM(1 - c.available) AS booked_nights,
               CASE WHEN strftime('%w', c.date) IN ('5', '6') THEN 'Weekend' ELSE 'Weekday' END AS day_type,
               -- 1 if the whole calendar month is inside the calendar window
               (date(substr(c.date, 1, 7) || '-01') >= w.first_day
                AND date(substr(c.date, 1, 7) || '-01', '+1 month', '-1 day') <= w.last_day) AS is_full_month
        FROM calendar c
        JOIN listings l USING (listing_id)
        JOIN window_ w ON w.city = c.city
        GROUP BY l.city, l.area, c.date""",
    "fact_reviews_monthly": """
        SELECT l.city, l.area, l.city || ' | ' || l.area AS area_key, r.month || '-01' AS month_start, SUM(r.reviews) AS reviews
        FROM reviews_monthly r JOIN listings l USING (listing_id)
        GROUP BY l.city, l.area, r.month""",
    "dim_area": """
        SELECT city, area, city || ' | ' || area AS area_key, COUNT(*) AS listings
        FROM listings GROUP BY city, area""",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB)) as con:
        for name, sql in QUERIES.items():
            df = pd.read_sql_query(sql, con)
            df.to_csv(OUT / f"{name}.csv", index=False)
            print(f"  {name + '.csv':28s} {len(df):>8,} rows")


if __name__ == "__main__":
    main()
