-- One row per vendor, built from vendor_brand_summary.
CREATE OR REPLACE TABLE vendor_summary AS
SELECT
    vendor_number,
    max(vendor_name) AS vendor_name,
    COUNT(*) FILTER (WHERE sales_qty > 0) AS brands_sold,
    SUM(purchase_dollars) AS purchase_dollars,
    SUM(sales_dollars) AS sales_dollars,
    SUM(cogs) AS cogs,
    SUM(gross_profit) AS gross_profit,
    SUM(gross_profit) / NULLIF(SUM(sales_dollars), 0) AS gross_margin,
    SUM(freight_allocated) AS freight,
    SUM(freight_allocated) / NULLIF(SUM(purchase_dollars), 0) AS freight_rate,
    SUM(profit_after_freight) AS profit_after_freight,
    SUM(end_inventory_cost) AS end_inventory_cost,
    SUM(avg_inventory_cost) AS avg_inventory_cost,
    SUM(cogs) / NULLIF(SUM(avg_inventory_cost), 0) AS inventory_turnover,
    SUM(sales_dollars) / SUM(SUM(sales_dollars)) OVER () AS sales_share,
    SUM(purchase_dollars) / SUM(SUM(purchase_dollars)) OVER () AS purchase_share
FROM vendor_brand_summary
GROUP BY vendor_number;
