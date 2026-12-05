-- Business question: are weekends booked more than weekdays, and where? A big gap means
-- room for weekend price premiums.
-- The calendar has no prices in this snapshot, so we compare the share of nights that
-- are unavailable (booked or blocked by the host) over the next 12 months.
-- Weekend = Friday and Saturday nights (strftime %w: 5, 6).
WITH nights AS (
    SELECT l.city, l.area,
           CASE WHEN strftime('%w', c.date) IN ('5', '6') THEN 'weekend' ELSE 'weekday' END AS day_type,
           1 - c.available AS booked
    FROM calendar c
    JOIN listings l USING (listing_id)
),
agg AS (
    SELECT city, area,
           AVG(CASE WHEN day_type = 'weekend' THEN booked END) AS weekend_booked,
           AVG(CASE WHEN day_type = 'weekday' THEN booked END) AS weekday_booked
    FROM nights
    GROUP BY city, area
)
SELECT city, area,
       ROUND(100 * weekend_booked, 1) AS weekend_booked_pct,
       ROUND(100 * weekday_booked, 1) AS weekday_booked_pct,
       ROUND(100 * (weekend_booked - weekday_booked), 1) + 0.0 AS gap_pts,  -- + 0.0 turns -0.0 into 0.0
       RANK() OVER (PARTITION BY city ORDER BY weekend_booked - weekday_booked DESC) AS gap_rank
FROM agg
ORDER BY city, gap_rank;
