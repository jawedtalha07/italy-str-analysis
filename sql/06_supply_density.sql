-- Business question: where is supply concentrated? Shows how many neighbourhoods make up
-- most of each market (running share via a window SUM).
WITH counts AS (
    SELECT city, area, neighbourhood, COUNT(*) AS listings,
           ROUND(AVG(est_occupancy_rate), 3) AS avg_occupancy
    FROM listings
    GROUP BY city, area, neighbourhood
)
SELECT city, area, neighbourhood, listings, avg_occupancy,
       ROUND(100.0 * listings / SUM(listings) OVER (PARTITION BY city), 2) AS share_of_city_pct,
       ROUND(100.0 * SUM(listings) OVER (PARTITION BY city ORDER BY listings DESC, neighbourhood
                                         ROWS UNBOUNDED PRECEDING)
             / SUM(listings) OVER (PARTITION BY city), 2)                  AS cumulative_share_pct,
       ROW_NUMBER() OVER (PARTITION BY city ORDER BY listings DESC, neighbourhood) AS supply_rank
FROM counts
ORDER BY city, supply_rank;
