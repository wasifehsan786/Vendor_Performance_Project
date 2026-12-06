-- Year-end stock that would take more than 180 days to sell at the 2024 sales rate, by vendor.
-- Products that sold nothing all year count as slow-moving.
WITH product AS (
    SELECT vendor_name, end_inventory_cost,
           end_units / NULLIF(sales_qty / 366.0, 0) AS days_of_stock
    FROM vendor_brand_summary
    WHERE end_units > 0
)
SELECT vendor_name,
       round(SUM(end_inventory_cost), 0) AS year_end_stock_at_cost,
       round(SUM(end_inventory_cost) FILTER (WHERE days_of_stock > 180 OR days_of_stock IS NULL), 0) AS slow_moving_at_cost
FROM product
GROUP BY vendor_name
ORDER BY slow_moving_at_cost DESC NULLS LAST
LIMIT 10;
