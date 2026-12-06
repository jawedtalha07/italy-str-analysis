-- Business question: who are the 10 biggest hosts in each market and how much of it
-- do they control? Big incumbents = competitors (or acquisition targets).
-- Only reviewed business names are shown; private hosts appear as 'Host <id>'.
WITH hosts AS (
    SELECT city, host_id, MAX(host_name) AS host_name,
           COUNT(*)                AS listings,
           SUM(est_annual_revenue) AS est_revenue
    FROM listings
    GROUP BY city, host_id
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY city ORDER BY listings DESC, est_revenue DESC) AS host_rank,
           SUM(listings)    OVER (PARTITION BY city) AS city_listings,
           SUM(est_revenue) OVER (PARTITION BY city) AS city_revenue
    FROM hosts
)
SELECT city, host_rank, host_id,
       CASE WHEN host_name IN ('Realkasa', 'Wonderful Italy Emilia-Romagna', 'Wonderful Italy Sicilia',
                               'GuestHost - Welcome To Emilia & Marche', 'GuestHost - Welcome To Our Homes',
                               'Bologna District', 'Design Club Collection', 'Studio In Real Estate',
                               'Ruralis', 'IsulaTravel')
            THEN host_name ELSE 'Host ' || host_id END AS host_name,
       listings,
       ROUND(100.0 * listings / city_listings, 2)   AS listing_share_pct,
       ROUND(100.0 * SUM(listings) OVER (PARTITION BY city ORDER BY host_rank) / city_listings, 2)
                                                    AS cumulative_share_pct,
       ROUND(est_revenue, 0)                        AS est_revenue,
       ROUND(100.0 * est_revenue / city_revenue, 2) AS revenue_share_pct
FROM ranked
WHERE host_rank <= 10
ORDER BY city, host_rank;
