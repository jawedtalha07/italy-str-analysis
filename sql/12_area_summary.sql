-- Business question: what does a typical listing look like in each city and area?
-- Median price and revenue, average occupancy, per area and for the whole city ('(all)').
-- Feeds the headline cards and the area chart of the Streamlit app (app.py).
-- Medians use ROW_NUMBER / COUNT windows (SQLite has no MEDIAN()).
WITH scoped AS (
    SELECT city, area, price, est_occupancy_rate, est_annual_revenue FROM listings
    UNION ALL
    SELECT city, '(all)', price, est_occupancy_rate, est_annual_revenue FROM listings
),
price_ranked AS (
    SELECT city, area, price,
           ROW_NUMBER() OVER (PARTITION BY city, area ORDER BY price) AS rn,
           COUNT(*)     OVER (PARTITION BY city, area)                AS n
    FROM scoped
),
revenue_ranked AS (
    SELECT city, area, est_annual_revenue,
           ROW_NUMBER() OVER (PARTITION BY city, area ORDER BY est_annual_revenue) AS rn,
           COUNT(*)     OVER (PARTITION BY city, area)                             AS n
    FROM scoped
),
medians AS (
    SELECT p.city, p.area, p.median_price, r.median_revenue
    FROM (SELECT city, area, AVG(price) AS median_price FROM price_ranked
          WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY city, area) p
    JOIN (SELECT city, area, AVG(est_annual_revenue) AS median_revenue FROM revenue_ranked
          WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY city, area) r USING (city, area)
)
SELECT s.city, s.area,
       COUNT(*)                            AS listings,
       ROUND(m.median_price, 0)            AS median_price,
       ROUND(AVG(s.est_occupancy_rate), 3) AS avg_occupancy,
       ROUND(m.median_revenue, 0)          AS median_revenue
FROM scoped s
JOIN medians m USING (city, area)
GROUP BY s.city, s.area
ORDER BY s.city, s.area = '(all)' DESC, median_revenue DESC;
