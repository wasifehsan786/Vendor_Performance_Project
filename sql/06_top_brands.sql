-- Top 10 brands by sales, with their gross profit and margin.
SELECT description, vendor_name,
       round(SUM(sales_dollars), 0) AS sales_dollars,
       round(SUM(gross_profit), 0) AS gross_profit,
       round(100 * SUM(gross_profit) / SUM(sales_dollars), 1) AS margin_pct
FROM vendor_brand_summary
GROUP BY brand, description, vendor_name
ORDER BY sales_dollars DESC
LIMIT 10;
