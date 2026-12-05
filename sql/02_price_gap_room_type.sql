-- Business question: how much more does an entire home charge than a private room,
-- by area? Tells us which property type to acquire where.
WITH by_type AS (
    SELECT city, area, room_type,
           COUNT(*)                          AS listings,
           AVG(price)                        AS avg_price,
           AVG(est_annual_revenue)           AS avg_revenue
    FROM listings
    GROUP BY city, area, room_type
),
pivoted AS (
    SELECT city, area,
           SUM(CASE WHEN room_type = 'Entire home/apt' THEN listings END)    AS entire_listings,
           SUM(CASE WHEN room_type = 'Private room'    THEN listings END)    AS private_listings,
           MAX(CASE WHEN room_type = 'Entire home/apt' THEN avg_price END)   AS entire_avg_price,
           MAX(CASE WHEN room_type = 'Private room'    THEN avg_price END)   AS private_avg_price,
           MAX(CASE WHEN room_type = 'Entire home/apt' THEN avg_revenue END) AS entire_avg_revenue,
           MAX(CASE WHEN room_type = 'Private room'    THEN avg_revenue END) AS private_avg_revenue
    FROM by_type
    GROUP BY city, area
)
SELECT city, area, entire_listings, private_listings,
       ROUND(entire_avg_price, 0)  AS entire_avg_price,
       ROUND(private_avg_price, 0) AS private_avg_price,
       ROUND(entire_avg_price - private_avg_price, 0)               AS price_gap_eur,
       ROUND(100.0 * (entire_avg_price / private_avg_price - 1), 1) AS price_gap_pct,
       ROUND(entire_avg_revenue, 0)  AS entire_avg_revenue,
       ROUND(private_avg_revenue, 0) AS private_avg_revenue
FROM pivoted
ORDER BY city, price_gap_pct DESC;
