"""Streamlit app: Sicily vs Bologna short-term rental market.

Reads only sql/results/*.csv (committed, ~70 KB), so it runs anywhere without the raw data.
Run locally:  streamlit run app.py
"""
import io
import zipfile
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

RESULTS = Path(__file__).resolve().parent / "sql" / "results"
# lighter than the Power BI navy so both read well on the dark theme (.streamlit/config.toml)
BOLOGNA, SICILY = "#6D8FF2", "#F0913F"
CITY_COLORS = alt.Scale(domain=["Bologna", "Sicily"], range=[BOLOGNA, SICILY])
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

st.set_page_config(page_title="Italy STR: Sicily vs Bologna", page_icon="🏠", layout="wide")


@st.cache_data
def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / f"{name}.csv")


@st.cache_data
def results_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(RESULTS.glob("*.csv")):
            z.write(f, f.name)
    return buf.getvalue()


def city_bars(df: pd.DataFrame, x: str, y: str, x_title: str | None, y_title: str, y_format: str,
              x_sort=None, horizontal: bool = False) -> alt.Chart:
    """Bars coloured by city, grouped side by side when both cities share a category."""
    cat = alt.X(f"{x}:N", title=x_title, sort=x_sort, axis=alt.Axis(labelAngle=0, labelLimit=140)) if not horizontal \
        else alt.Y(f"{x}:N", title=x_title, sort=x_sort, axis=alt.Axis(labelLimit=220))
    val = alt.Y(f"{y}:Q", title=y_title, axis=alt.Axis(format=y_format)) if not horizontal else \
        alt.X(f"{y}:Q", title=y_title, axis=alt.Axis(format=y_format))
    shared = df[x].duplicated().any()  # a category appears for both cities (one row per city and category)
    offset = {} if not shared else ({"xOffset": "city:N"} if not horizontal else {"yOffset": "city:N"})
    return (alt.Chart(df).mark_bar()
            .encode(cat, val, color=alt.Color("city:N", scale=CITY_COLORS, title=None),
                    tooltip=["city", x, alt.Tooltip(f"{y}:Q", format=y_format)], **offset)
            .properties(height=320))


summary = load("12_area_summary")
cities = summary[summary["area"] == "(all)"].set_index("city")
areas = summary[summary["area"] != "(all)"]

st.title("Should we expand in Sicily or Bologna?")
st.caption("Short-term rental market analysis from Inside Airbnb snapshots (Sicily 25 Sep 2026, "
           "Bologna 19 Sep 2026). Active listings only. Occupancy and revenue are estimates from "
           "reviews, not real bookings.")

tab_overview, tab_areas, tab_demand, tab_price, tab_hosts, tab_data = st.tabs(
    ["Overview", "Areas", "Seasonality & demand", "How to price", "Hosts", "Data (CSV)"])

# ---------------------------------------------------------------- Overview
with tab_overview:
    b, s = cities.loc["Bologna"], cities.loc["Sicily"]
    st.subheader(f"Bologna earns about {b.median_revenue / s.median_revenue:.0f}× more per listing")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Median revenue / listing / year", f"€{b.median_revenue:,.0f}",
              f"{b.median_revenue / s.median_revenue:.1f}× Sicily (€{s.median_revenue:,.0f})", delta_color="off", delta_arrow="off")
    c2.metric("Median nightly price", f"€{b.median_price:,.0f}",
              f"{b.median_price / s.median_price:.1f}× Sicily (€{s.median_price:,.0f})", delta_color="off", delta_arrow="off")
    c3.metric("Avg estimated occupancy", f"{b.avg_occupancy:.0%}",
              f"{b.avg_occupancy / s.avg_occupancy:.1f}× Sicily ({s.avg_occupancy:.0%})", delta_color="off", delta_arrow="off")
    c4.metric("Active listings", f"{b.listings:,.0f}", f"Sicily {s.listings:,.0f}", delta_color="off", delta_arrow="off")

    long = cities.reset_index().melt(id_vars="city", value_vars=["median_revenue", "median_price", "avg_occupancy"])
    cols = st.columns(3)
    for col, (metric, title, fmt) in zip(cols, [("median_revenue", "Median revenue (€/year)", ",.0f"),
                                                ("median_price", "Median price (€/night)", ",.0f"),
                                                ("avg_occupancy", "Avg estimated occupancy", ".0%")]):
        d = long[long["variable"] == metric]
        col.altair_chart(city_bars(d, "city", "value", None, title, fmt).properties(height=260),
                         width="stretch")
    st.info("**Recommendation:** expand in Bologna, starting in the historic centre "
            "(Porto–Saragozza and Santo Stefano). Demand there holds up all year, while Sicily is a "
            "summer market.")

# ---------------------------------------------------------------- Areas
with tab_areas:
    pick = st.radio("City", ["Both", "Bologna", "Sicily"], horizontal=True, key="areas_city")
    d = areas if pick == "Both" else areas[areas["city"] == pick]
    st.subheader("Median revenue per listing by area")
    chart = (alt.Chart(d).mark_bar()
             .encode(alt.Y("area:N", sort="-x", title=None),
                     alt.X("median_revenue:Q", title="Median estimated revenue (€/year)", axis=alt.Axis(format=",.0f")),
                     alt.Color("city:N", scale=CITY_COLORS, title=None),
                     tooltip=["city", "area", alt.Tooltip("median_revenue:Q", format=",.0f"), "listings"])
             .properties(height=max(220, 28 * len(d))))
    st.altair_chart(chart, width="stretch")
    st.caption("Areas are Bologna's quartieri and Sicily's provinces.")

    hosts = load("05_host_concentration")
    gap = load("02_price_gap_room_type")[["city", "area", "entire_avg_price", "private_avg_price"]]
    card = (d.merge(hosts[["city", "area", "multi_host_share_pct", "pro_host_share_pct"]], on=["city", "area"])
             .merge(gap, on=["city", "area"], how="left")
             .sort_values("median_revenue", ascending=False)
             .assign(avg_occupancy=lambda x: x["avg_occupancy"] * 100))  # fraction -> % for display
    st.subheader("Area scorecard")
    st.dataframe(card, hide_index=True, width="stretch", column_config={
        "city": "City", "area": "Area", "listings": st.column_config.NumberColumn("Listings", format="%d"),
        "median_price": st.column_config.NumberColumn("Median price", format="euro"),
        "avg_occupancy": st.column_config.NumberColumn("Occupancy", format="%.1f%%"),
        "median_revenue": st.column_config.NumberColumn("Median revenue", format="euro"),
        "multi_host_share_pct": st.column_config.NumberColumn("Multi-host %", format="%.1f%%"),
        "pro_host_share_pct": st.column_config.NumberColumn("Pro host %", format="%.1f%%"),
        "entire_avg_price": st.column_config.NumberColumn("Avg price, entire home", format="euro"),
        "private_avg_price": st.column_config.NumberColumn("Avg price, private room", format="euro"),
    })

# ---------------------------------------------------------------- Demand
with tab_demand:
    rev = load("09_review_seasonality").assign(month=lambda x: x["month_num"].map(lambda m: MONTHS[m - 1]))
    st.subheader("Sicily peaks in Aug–Sep; Bologna is flatter")
    st.altair_chart(
        alt.Chart(rev).mark_line(point=True)
        .encode(alt.X("month:N", sort=MONTHS, title=None),
                alt.Y("share_of_year_pct:Q", title="Share of the year's reviews (%)"),
                alt.Color("city:N", scale=CITY_COLORS, title=None),
                tooltip=["city", "month", "share_of_year_pct", "seasonality_index"])
        .properties(height=320), width="stretch")
    st.caption("Reviews left in each calendar month, 2023–2025. A review usually follows a stay within days.")

    cal = load("08_seasonality")
    st.subheader("Share of nights unavailable, next 12 months")
    st.altair_chart(
        alt.Chart(cal).mark_line(point=True)
        .encode(alt.X("month:N", title=None), alt.Y("booked_pct:Q", title="Nights unavailable (%)"),
                alt.Color("city:N", scale=CITY_COLORS, title=None), tooltip=["city", "month", "booked_pct"])
        .properties(height=300), width="stretch")
    st.caption("Unavailable = booked or blocked by the host, so it overstates demand. Full months only. "
               "Far-off months fill up later, so compare cities, not months.")

    wk = load("04_weekend_vs_weekday")
    st.subheader("Weekends are only slightly busier")
    st.altair_chart(city_bars(wk, "area", "gap_pts", None, "Weekend minus weekday (points)", ".1f",
                              x_sort="-x", horizontal=True).properties(height=420), width="stretch")

# ---------------------------------------------------------------- Pricing
with tab_price:
    st.subheader("Price bands: entire homes for 2–4 guests, by area")
    sweet = load("11_price_sweet_spot")
    c1, c2 = st.columns(2)
    city = c1.selectbox("City", ["Bologna", "Sicily"], key="price_city")
    area = c2.selectbox("Area", sorted(sweet.loc[sweet["city"] == city, "area"].unique()), key="price_area")
    q = sweet[(sweet["city"] == city) & (sweet["area"] == area)].copy()
    q["band"] = "Q" + q["price_quintile"].astype(str) + ": €" + q["price_from"].astype(int).astype(str) + \
        "–" + q["price_to"].astype(int).astype(str)
    base = alt.Chart(q).encode(alt.X("band:N", title="Price fifth (€ per night)", sort=list(q["band"])))
    c1.altair_chart(base.mark_bar(color=BOLOGNA).encode(
        alt.Y("avg_revenue:Q", title="Avg estimated revenue (€/year)", axis=alt.Axis(format=",.0f")),
        tooltip=["band", alt.Tooltip("avg_revenue:Q", format=",.0f"), "listings"]).properties(height=300),
        width="stretch")
    c2.altair_chart(base.mark_bar(color=SICILY).encode(
        alt.Y("avg_occupancy:Q", title="Avg estimated occupancy", axis=alt.Axis(format=".0%")),
        tooltip=["band", alt.Tooltip("avg_occupancy:Q", format=".1%"), "listings"]).properties(height=300),
        width="stretch")
    st.caption("Higher price fifths earn more while occupancy barely moves. This shows where top earners "
               "price today, not that raising a price raises revenue: revenue = price × review-based "
               "nights, and pricier homes may simply be better homes.")

    rating = load("07_price_vs_rating")
    rating = rating[rating["rating_band"] != "No rating"]
    st.subheader("Revenue by guest rating")
    st.altair_chart(city_bars(rating, "rating_band", "avg_revenue", "Rating band", "Avg estimated revenue (€/year)",
                              ",.0f", x_sort=["<4.5", "4.5-4.7", "4.7-4.85", "4.85-4.95", "4.95-5"]),
                    width="stretch")
    st.caption("Correlation, partly built into the method: busier listings collect more reviews, which raises "
               "both their estimated revenue and the stability of their rating.")

    am = load("10_amenity_premium")
    st.subheader("Revenue gap: entire homes with vs without each amenity")
    st.altair_chart(city_bars(am, "amenity", "revenue_premium_pct", None, "Revenue gap (%)", ".0f",
                              x_sort="-x", horizontal=True).properties(height=380), width="stretch")
    st.caption("Correlation, not cause (pools come with bigger villas). Groups under 30 homes are not shown.")

# ---------------------------------------------------------------- Hosts
with tab_hosts:
    conc = load("05_host_concentration")
    allc = conc[conc["area"] == "(all)"].set_index("city")
    top = load("03_top_hosts_market_share")
    top10 = top[top["host_rank"] == 10].set_index("city")["cumulative_share_pct"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Top 10 hosts' share of listings", f"Bologna {top10['Bologna']:.0f}%", f"Sicily {top10['Sicily']:.0f}%",
              delta_color="off", delta_arrow="off")
    c2.metric("Listings run by hosts with 10+", f"Bologna {allc.loc['Bologna', 'pro_host_share_pct']:.0f}%",
              f"Sicily {allc.loc['Sicily', 'pro_host_share_pct']:.0f}%", delta_color="off", delta_arrow="off")
    c3.metric("Listings run by multi-property hosts", f"Bologna {allc.loc['Bologna', 'multi_host_share_pct']:.0f}%",
              f"Sicily {allc.loc['Sicily', 'multi_host_share_pct']:.0f}%", delta_color="off", delta_arrow="off")
    st.subheader("Top 10 hosts per market")
    pick = st.radio("City", ["Bologna", "Sicily"], horizontal=True, key="hosts_city")
    st.dataframe(top[top["city"] == pick][["host_rank", "host_name", "listings", "listing_share_pct",
                                           "cumulative_share_pct"]],
                 hide_index=True, width="stretch", column_config={
                     "host_rank": "Rank", "host_name": "Host", "listings": "Listings",
                     "listing_share_pct": st.column_config.NumberColumn("Share %", format="%.2f"),
                     "cumulative_share_pct": st.column_config.NumberColumn("Cumulative %", format="%.2f")})

# ---------------------------------------------------------------- Data (CSV)
with tab_data:
    st.subheader("Download the analysis results")
    st.caption("Each file is the output of one SQL query in sql/ (one business question per file). "
               "Active listings only; occupancy and revenue are review-based estimates.")
    # descriptions come from the table in sql/README.md, so they stay in one place
    # (blank descriptions rather than a crash if the README or its table changes)
    readme_path = RESULTS.parent / "README.md"
    readme = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
    about = {line.split("`")[1].removesuffix(".sql"): line.split("|")[2].strip()
             for line in readme.splitlines() if line.startswith("| `") and line.count("|") >= 3}
    files = sorted(RESULTS.glob("*.csv"))

    st.download_button(f"Download all {len(files)} files (.zip)", results_zip(),
                       file_name="italy_str_results.zip", mime="application/zip", type="primary")

    for f in files:
        df = load(f.stem)
        with st.expander(f"**{f.name}** · {about.get(f.stem, '')} · {len(df):,} rows"):
            st.dataframe(df, hide_index=True, width="stretch", height=min(400, 38 + 35 * len(df)))
            st.download_button(f"Download {f.name}", f.read_bytes(), file_name=f.name,
                               mime="text/csv", key=f"dl_{f.stem}")

st.divider()
st.caption("Data: [Inside Airbnb](https://insideairbnb.com), CC BY 4.0. Method and limitations: see the "
           "README and recommendation.md in the repository.")
