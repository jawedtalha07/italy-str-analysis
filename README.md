# Italian Short-Term Rental Market Analysis: Sicily vs Bologna

**Business question:** A property-management company wants to grow in Italy. Should it
expand in Sicily or Bologna, which areas should it target, and how should it price?

**Tools:** Python (pandas) · SQL (SQLite) · Power BI (DAX) · Streamlit

## Key findings
- **Bologna earns ~3× more per listing.** Median estimated revenue is €13.8k/year vs €4.2k
  in Sicily, with higher prices (€179 vs €115 median/night) *and* higher occupancy (28% vs 16%).
- **Bologna's demand is year-round; Sicily's is a summer spike.** Reviews peak in Oct and May in
  Bologna (Jan is still ~0.6× an average month). In Sicily Aug–Sep run at 1.7× and Dec–Feb at 0.3×.
- **Best areas:** Porto–Saragozza (€16.5k median) and Santo Stefano (€15.6k) in Bologna.
  In Sicily only Taormina (€11.2k) comes close among the larger markets, followed by Cefalù (€7.7k)
  and Palermo city (€6.6k). Two small towns near Taormina (under 60 listings each) also rank high.
- **Bologna is more professionalised:** the top 10 hosts run 15% of listings (Sicily: 3%), and
  32% of listings belong to hosts with 10+ properties (Sicily: 15%).
- **Better-rated listings earn more.** Listings rated 4.85–4.95 earn ~2.5× the estimated revenue
  of those below 4.5 in Bologna (~3.5× in Sicily). Part of this is built into the method: revenue
  is estimated from review counts, and the top bands also have more reviews.
- **Cheaper listings are only a little busier.** In central Bologna the cheapest fifth of 2–4 guest
  apartments is 6–15 points busier than the dearest fifth but earns about half as much. This shows
  where top earners price today, not that raising a price would raise revenue: estimated occupancy
  barely moves with price, and pricier homes may simply be better homes.

## Dashboard
The Power BI report "Italy STR Dashboard" is built in the Power BI service on the semantic model
"Italy STR Analysis", from the tables in `data/powerbi/`. It has 4 pages:

| Page | Shows |
|------|-------|
| Overview | Bologna vs Sicily multiples (revenue, price, occupancy) and a KPI table |
| Areas & Pricing | Median revenue by area, price by room type, area scorecard (city slicer) |
| Seasonality & Demand | Unavailable nights by month, weekend vs weekday, review seasonality 2023–2025 |
| How to Price | Revenue and occupancy by price band, revenue by rating band, amenity revenue gaps |

The How to Price page groups entire homes for 2–4 guests into fixed price bands per city
(under €100 … €250+). The recommendation uses `sql/11`, which splits each area into price
quintiles instead.

`powerbi/model_setup.tmdl` holds the model's measures, calculated columns and tables, and
relationships. `powerbi/dim_date.pq` is the Power Query script for the date table. To rebuild,
load the four `data/powerbi/` tables and `dim_date`, then paste the TMDL file into TMDL view and
Apply. `powerbi/theme.json` holds the colours. There is no `.pbix`, PDF export or screenshot in the repo yet.

## Streamlit app
`app.py` is an interactive web version of the dashboard (overview, areas, seasonality, pricing, hosts,
CSV downloads), live at https://italy-str-analysis.streamlit.app.
It reads only `sql/results/`, so it runs without downloading the raw data:

```bash
streamlit run app.py
```

## KPIs
| KPI | Definition |
|-----|------------|
| Median nightly price | Median listed price per night, by city, area and room type |
| Estimated occupancy | Reviews in the last 12 months ÷ 0.5 review rate × max(min nights, 3), capped at 70% of the year (Inside Airbnb method) |
| Estimated annual revenue | Price × estimated occupied nights |
| Host concentration | Share of listings run by hosts with 2+ properties |
| Supply density | Listings per neighbourhood |
| Guest satisfaction | Average review score and its relation to price |

Figures describe **active** listings (at least one review in the last 12 months) and use the
Inside Airbnb occupancy model; our estimates match Inside Airbnb's own `estimated_occupancy_l365d`
(correlation 1.00). See [`recommendation.md`](recommendation.md) for the full caveats.

## Method
1. `01_download_data.py` downloads the raw files
2. `notebooks/01_explore.ipynb` takes a first look and lists the data-quality issues
3. `02_clean_data.py` cleans the data; every rule is in [`cleaning_log.md`](cleaning_log.md)
4. `03_load_sqlite.py` + [`sql/`](sql/) run 12 analyses with CTEs and window functions; results are in `sql/results/`
5. `04_export_powerbi.py` writes model-ready tables to `data/powerbi/`
6. `powerbi/` holds the model definition and theme for the 4-page dashboard; `app.py` is the Streamlit version
7. [`recommendation.md`](recommendation.md) gives the answer and its limitations

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # + requirements-notebook.txt for the notebook
python 01_download_data.py      # ~330 MB of raw files
python 02_clean_data.py         # ~30 s
python 03_load_sqlite.py        # ~1 min: builds data/italy_str.db and runs sql/
python 04_export_powerbi.py
```

## Data source and credit
Data from [Inside Airbnb](https://insideairbnb.com), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Snapshots: Sicily 25 Sep 2026, Bologna 19 Sep 2026.
