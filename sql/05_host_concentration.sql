-- Business question: how professionalised is each area? High multi-property share means
-- managers are already there (competition, but also proof the model works).
SELECT city, area,
       COUNT(*) AS listings,
       ROUND(100.0 * AVG(is_multi_host), 1)                                       AS multi_host_share_pct,
       ROUND(100.0 * AVG(host_type = 'Professional (10+)'), 1)                    AS pro_host_share_pct,
       ROUND(100.0 * SUM(CASE WHEN is_multi_host THEN est_annual_revenue END)
                   / SUM(est_annual_revenue), 1)                                  AS multi_host_revenue_share_pct,
       COUNT(DISTINCT host_id)                                                    AS hosts,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT host_id), 2)                         AS listings_per_host
FROM listings
GROUP BY city, area
UNION ALL
SELECT city, '(all)', COUNT(*),
       ROUND(100.0 * AVG(is_multi_host), 1),
       ROUND(100.0 * AVG(host_type = 'Professional (10+)'), 1),
       ROUND(100.0 * SUM(CASE WHEN is_multi_host THEN est_annual_revenue END) / SUM(est_annual_revenue), 1),
       COUNT(DISTINCT host_id),
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT host_id), 2)
FROM listings
GROUP BY city
ORDER BY city, listings DESC;
