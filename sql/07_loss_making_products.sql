-- Products sold for less than they cost (negative gross profit).
SELECT vendor_name, description, size,
       round(unit_cost, 2) AS unit_cost,
       round(sales_dollars / NULLIF(sales_qty, 0), 2) AS avg_selling_price,
       sales_qty,
       round(gross_profit, 0) AS gross_profit
FROM vendor_brand_summary
WHERE gross_profit < 0
ORDER BY gross_profit
LIMIT 20;
