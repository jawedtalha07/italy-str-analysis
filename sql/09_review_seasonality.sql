-- Business question: which months are peak season? Historical demand proxy: reviews
-- left per calendar month over the last 3 full years, as a share of each city's year
-- (a review is left shortly after a stay).
-- Reviews of currently active listings only (survivorship: dormant listings' history is excluded).
-- Update with each new snapshot: last 3 full years before the snapshot date.
WITH monthly AS (
    SELECT city, CAST(substr(month, 6, 2) AS INTEGER) AS month_num, SUM(reviews) AS reviews
    FROM reviews_monthly
    WHERE month BETWEEN '2023-01' AND '2025-12'
    GROUP BY city, month_num
)
SELECT city, month_num, reviews,
       ROUND(100.0 * reviews / SUM(reviews) OVER (PARTITION BY city), 1) AS share_of_year_pct,
       ROUND(1.0 * reviews / AVG(reviews) OVER (PARTITION BY city), 2)   AS seasonality_index,
       RANK() OVER (PARTITION BY city ORDER BY reviews DESC)             AS busiest_rank
FROM monthly
ORDER BY city, month_num;
