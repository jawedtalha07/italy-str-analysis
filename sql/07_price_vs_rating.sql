-- Business question: do better-rated listings charge more and book more? Tells us how much
-- guest experience is worth.
SELECT city, rating_band,
       COUNT(*)                          AS listings,
       ROUND(AVG(price), 0)              AS avg_price,
       ROUND(AVG(est_occupancy_rate), 3) AS avg_occupancy,
       ROUND(AVG(est_annual_revenue), 0) AS avg_revenue,
       ROUND(100.0 * AVG(host_is_superhost), 1) AS superhost_pct
FROM listings
GROUP BY city, rating_band
ORDER BY city,
         CASE rating_band WHEN '<4.5' THEN 1 WHEN '4.5-4.7' THEN 2 WHEN '4.7-4.85' THEN 3
                          WHEN '4.85-4.95' THEN 4 WHEN '4.95-5' THEN 5 ELSE 6 END;
