-- Business question: which amenities go with higher revenue? (Correlation, not cause:
-- e.g. pools come with bigger villas.) Entire homes only, to compare like with like.
-- Rows where either group has fewer than 30 listings are dropped: too small to compare.
WITH homes AS (
    SELECT * FROM listings WHERE room_type = 'Entire home/apt'
),
flags AS (
              SELECT city, 'Air conditioning' AS amenity, has_air_conditioning AS has_it, price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Pool',             has_pool,          price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Free parking',     has_free_parking,  price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Sea view / beach', has_sea_view,      price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Self check-in',    has_self_checkin,  price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Workspace',        has_workspace,     price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Outdoor space',    has_outdoor_space, price, est_annual_revenue FROM homes
    UNION ALL SELECT city, 'Washer',           has_washer,        price, est_annual_revenue FROM homes
),
agg AS (
    SELECT city, amenity,
           SUM(has_it)                                            AS n_with,
           SUM(NOT has_it)                                        AS n_without,
           ROUND(100.0 * AVG(has_it), 1)                          AS share_with_pct,
           AVG(CASE WHEN has_it THEN price END)                   AS price_with,
           AVG(CASE WHEN NOT has_it THEN price END)               AS price_without,
           AVG(CASE WHEN has_it THEN est_annual_revenue END)      AS revenue_with,
           AVG(CASE WHEN NOT has_it THEN est_annual_revenue END)  AS revenue_without
    FROM flags
    GROUP BY city, amenity
)
SELECT city, amenity, n_with, n_without, share_with_pct,
       ROUND(price_with, 0) AS price_with, ROUND(price_without, 0) AS price_without,
       ROUND(revenue_with, 0) AS revenue_with, ROUND(revenue_without, 0) AS revenue_without,
       ROUND(100.0 * (revenue_with / revenue_without - 1), 1) AS revenue_premium_pct,
       RANK() OVER (PARTITION BY city ORDER BY revenue_with / revenue_without DESC) AS premium_rank
FROM agg
WHERE n_with >= 30 AND n_without >= 30
ORDER BY city, premium_rank;
