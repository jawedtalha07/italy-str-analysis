-- Business question: which neighbourhoods earn the most per listing in each city?
-- Neighbourhood = quartiere in Bologna, municipality in Sicily. Only areas with 30+ active
-- listings, so the ranking is not driven by a handful of properties.
-- Median is computed with ROW_NUMBER / COUNT windows (SQLite has no MEDIAN()).
WITH ordered AS (
    SELECT city, area, neighbourhood, est_annual_revenue,
           ROW_NUMBER() OVER (PARTITION BY city, neighbourhood ORDER BY est_annual_revenue) AS rn,
           COUNT(*)     OVER (PARTITION BY city, neighbourhood)                             AS n
    FROM listings
),
medians AS (
    SELECT city, neighbourhood, AVG(est_annual_revenue) AS median_revenue
    FROM ordered
    WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
    GROUP BY city, neighbourhood
),
stats AS (
    SELECT city, area, neighbourhood,
           COUNT(*)                          AS listings,
           ROUND(AVG(price), 0)              AS avg_price,
           ROUND(AVG(est_occupancy_rate), 3) AS avg_occupancy,
           ROUND(AVG(est_annual_revenue), 0) AS avg_revenue
    FROM listings
    GROUP BY city, area, neighbourhood
    HAVING COUNT(*) >= 30
)
SELECT s.city, s.area, s.neighbourhood, s.listings, s.avg_price, s.avg_occupancy,
       s.avg_revenue, ROUND(m.median_revenue, 0) AS median_revenue,
       RANK() OVER (PARTITION BY s.city ORDER BY m.median_revenue DESC) AS revenue_rank
FROM stats s
JOIN medians m USING (city, neighbourhood)
ORDER BY s.city, revenue_rank;
