-- Business question: how should we price? Split each area's entire homes into price
-- quintiles (NTILE) and see which band earns the most per year: too cheap leaves money on
-- the table, too expensive sits empty. Only entire homes for 2-4 guests, so bigger
-- villas don't make high prices look better than they are.
WITH banded AS (
    SELECT city, area, price, est_occupancy_rate, est_annual_revenue,
           NTILE(5) OVER (PARTITION BY city, area ORDER BY price) AS price_quintile
    FROM listings
    WHERE room_type = 'Entire home/apt' AND accommodates BETWEEN 2 AND 4
),
agg AS (
    SELECT city, area, price_quintile,
           COUNT(*)                          AS listings,
           ROUND(MIN(price), 0)              AS price_from,
           ROUND(MAX(price), 0)              AS price_to,
           ROUND(AVG(est_occupancy_rate), 3) AS avg_occupancy,
           ROUND(AVG(est_annual_revenue), 0) AS avg_revenue
    FROM banded
    GROUP BY city, area, price_quintile
    HAVING COUNT(*) >= 20
)
SELECT *,
       RANK() OVER (PARTITION BY city, area ORDER BY avg_revenue DESC) AS revenue_rank_in_area
FROM agg
ORDER BY city, area, price_quintile;
