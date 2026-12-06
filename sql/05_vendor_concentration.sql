-- How dependent is the business on its largest vendors?
-- Cumulative share of purchases, and the Herfindahl-Hirschman Index (HHI, 0-10,000; above 1,500 = moderately concentrated).
WITH ranked AS (
    SELECT vendor_name, purchase_share, sales_share,
           ROW_NUMBER() OVER (ORDER BY purchase_dollars DESC) AS rank
    FROM vendor_summary
)
SELECT rank, vendor_name,
       round(100 * purchase_share, 2) AS purchase_share_pct,
       round(100 * SUM(purchase_share) OVER (ORDER BY rank), 2) AS cumulative_share_pct,
       round(10000 * SUM(purchase_share * purchase_share) OVER (), 0) AS hhi
FROM ranked
QUALIFY rank <= 10
ORDER BY rank;
