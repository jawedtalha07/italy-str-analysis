-- Business question: how does demand move through the year? Forward-looking: share of
-- nights already unavailable in each of the next 12 months (booked or blocked). Booking
-- pace naturally falls for months further away, so compare cities, not months far apart.
-- Only complete calendar months inside each city's calendar window are kept: the
-- partial first and last months would overstate or understate the booked share.
-- The window is the days that at least 99% of the city's listings cover, so one
-- listing scraped later (Sicily: one calendar runs to 3 Oct 2027) can't stretch it.
-- See 09_review_seasonality.sql for the historical pattern.
WITH daily AS (
    SELECT city, date, COUNT(*) AS n FROM calendar GROUP BY city, date
),
city_listings AS (
    SELECT city, COUNT(DISTINCT listing_id) AS listings FROM calendar GROUP BY city
),
window_ AS (
    SELECT d.city, MIN(d.date) AS first_day, MAX(d.date) AS last_day
    FROM daily d
    JOIN city_listings cl USING (city)
    WHERE d.n >= 0.99 * cl.listings
    GROUP BY d.city
),
monthly AS (
    SELECT c.city, substr(c.date, 1, 7) AS month,
           COUNT(DISTINCT c.listing_id)           AS listings,
           COUNT(*)                               AS listing_nights,
           ROUND(100.0 * AVG(1 - c.available), 1) AS booked_pct
    FROM calendar c
    GROUP BY c.city, month
)
SELECT m.*
FROM monthly m
JOIN window_ w ON w.city = m.city
WHERE date(m.month || '-01') >= w.first_day                      -- month starts inside the window
  AND date(m.month || '-01', '+1 month', '-1 day') <= w.last_day   -- and ends inside it
ORDER BY m.city, m.month;
