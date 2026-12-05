# SQL analyses

One query per file, numbered. Each file starts with a comment stating the business
question it answers. `python 03_load_sqlite.py` loads `data/italy_str.db` and saves
each result to `results/<file>.csv`.

Tables: `listings` (one row per cleaned listing), `calendar` (listing × day availability),
`reviews_monthly` (listing × month review counts).

| File | Question | Techniques |
|------|----------|------------|
| `01_neighbourhood_revenue_rank.sql` | Which neighbourhoods earn most per listing? | CTEs, ROW_NUMBER median, RANK() OVER PARTITION BY |
| `02_price_gap_room_type.sql` | Entire home vs private room price gap by area | Conditional aggregation pivot |
| `03_top_hosts_market_share.sql` | Top 10 hosts and their share | ROW_NUMBER, running SUM() OVER |
| `04_weekend_vs_weekday.sql` | Are weekends busier? (availability-based) | strftime, CASE, RANK |
| `05_host_concentration.sql` | Share of listings and revenue from multi-property hosts | UNION ALL city totals |
| `06_supply_density.sql` | Listings per neighbourhood and cumulative share | Windowed running total |
| `07_price_vs_rating.sql` | Review score bands vs price, occupancy, revenue | Custom sort order |
| `08_seasonality.sql` | Booked share by month over the next year (complete months only) | Date window CTE |
| `09_review_seasonality.sql` | Peak months from historical reviews | Share-of-total and index windows |
| `10_amenity_premium.sql` | Revenue with vs without key amenities (groups of 30+ only) | UNION ALL unpivot, RANK |
| `11_price_sweet_spot.sql` | Which price quintile earns most per area? | NTILE(5) |
| `12_area_summary.sql` | Median price and revenue, occupancy per area and city (feeds `app.py`) | ROW_NUMBER medians, UNION ALL roll-up |
