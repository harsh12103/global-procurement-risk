WITH history AS (
 SELECT p.*, LAG(price, 12) OVER w AS prior_year,
   AVG(price) OVER (PARTITION BY commodity ORDER BY month ROWS BETWEEN 12 PRECEDING AND 1 PRECEDING) AS baseline,
   COUNT(*) OVER (PARTITION BY commodity ORDER BY month ROWS BETWEEN 12 PRECEDING AND 1 PRECEDING) AS history_months
 FROM prices p
 WINDOW w AS (PARTITION BY commodity ORDER BY month)
)
SELECT month, commodity, unit, price, baseline,
       100.0 * (price / baseline - 1) AS variance_pct,
       100.0 * (price / prior_year - 1) AS yoy_pct
FROM history WHERE history_months = 12 ORDER BY month, commodity;
