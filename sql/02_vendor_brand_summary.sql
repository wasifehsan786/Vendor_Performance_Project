CREATE OR REPLACE TABLE vendor_brand_summary AS
WITH purch AS (
    SELECT VendorNumber AS vendor_number, Brand AS brand,
           SUM(Quantity) AS purchase_qty, SUM(Dollars) AS purchase_dollars,
           COUNT(DISTINCT PONumber) AS purchase_orders
    FROM purchases
    WHERE PurchasePrice > 0
    GROUP BY 1, 2
), sale AS (
    SELECT VendorNo AS vendor_number, Brand AS brand,
           SUM(SalesQuantity) AS sales_qty, SUM(SalesDollars) AS sales_dollars,
           SUM(ExciseTax) AS excise_tax
    FROM sales
    GROUP BY 1, 2
), keys AS (
    SELECT vendor_number, brand FROM purch
    UNION
    SELECT vendor_number, brand FROM sale
), vendor_names AS (
    SELECT vendor_number, max(trim(name)) AS vendor_name
    FROM (SELECT VendorNumber AS vendor_number, VendorName AS name FROM purchase_prices
          UNION ALL SELECT VendorNumber, VendorName FROM purchases
          UNION ALL SELECT VendorNo, VendorName FROM sales)
    GROUP BY 1
), vendor_freight AS (
    SELECT VendorNumber AS vendor_number, SUM(Freight) AS freight
    FROM vendor_invoice GROUP BY 1
), vendor_purchases AS (
    SELECT vendor_number, SUM(purchase_dollars) AS vendor_purchase_dollars FROM purch GROUP BY 1
), unit_cost_from_purchases AS (
    SELECT Brand AS brand, SUM(Dollars) / NULLIF(SUM(Quantity), 0) AS unit_cost
    FROM purchases WHERE PurchasePrice > 0 GROUP BY 1
), begin_inv AS (
    SELECT Brand AS brand, SUM(onHand) AS begin_units FROM begin_inventory GROUP BY 1
), end_inv AS (
    SELECT Brand AS brand, SUM(onHand) AS end_units FROM end_inventory GROUP BY 1
), base AS (
    SELECT
        k.vendor_number,
        vn.vendor_name,
        k.brand,
        pp.Description AS description,
        pp.Size AS size,
        pp.Volume AS volume_ml,
        pp.Classification AS classification,
        pp.Price AS retail_price,
        COALESCE(pp.PurchasePrice, uc.unit_cost) AS unit_cost,
        COALESCE(p.purchase_qty, 0) AS purchase_qty,
        COALESCE(p.purchase_dollars, 0) AS purchase_dollars,
        COALESCE(p.purchase_orders, 0) AS purchase_orders,
        COALESCE(s.sales_qty, 0) AS sales_qty,
        COALESCE(s.sales_dollars, 0) AS sales_dollars,
        COALESCE(s.excise_tax, 0) AS excise_tax,
        -- inventory is recorded by brand; it belongs to the brand's listed vendor
        CASE WHEN pp.VendorNumber = k.vendor_number THEN COALESCE(bi.begin_units, 0) ELSE 0 END AS begin_units,
        CASE WHEN pp.VendorNumber = k.vendor_number THEN COALESCE(ei.end_units, 0) ELSE 0 END AS end_units,
        COALESCE(vf.freight, 0) * COALESCE(p.purchase_dollars, 0) / NULLIF(vp.vendor_purchase_dollars, 0) AS freight_allocated
    FROM keys k
    LEFT JOIN purch p USING (vendor_number, brand)
    LEFT JOIN sale s USING (vendor_number, brand)
    LEFT JOIN vendor_names vn USING (vendor_number)
    LEFT JOIN purchase_prices pp ON pp.Brand = k.brand
    LEFT JOIN unit_cost_from_purchases uc ON uc.brand = k.brand
    LEFT JOIN vendor_freight vf ON vf.vendor_number = k.vendor_number
    LEFT JOIN vendor_purchases vp ON vp.vendor_number = k.vendor_number
    LEFT JOIN begin_inv bi ON bi.brand = k.brand
    LEFT JOIN end_inv ei ON ei.brand = k.brand
)
SELECT
    *,
    sales_qty * unit_cost AS cogs,
    sales_dollars - sales_qty * unit_cost AS gross_profit,
    (sales_dollars - sales_qty * unit_cost) / NULLIF(sales_dollars, 0) AS gross_margin,
    sales_dollars - sales_qty * unit_cost - COALESCE(freight_allocated, 0) AS profit_after_freight,
    begin_units * unit_cost AS begin_inventory_cost,
    end_units * unit_cost AS end_inventory_cost,
    (begin_units + end_units) / 2.0 * unit_cost AS avg_inventory_cost,
    sales_qty * unit_cost / NULLIF((begin_units + end_units) / 2.0 * unit_cost, 0) AS inventory_turnover,
    sales_qty / NULLIF(begin_units + purchase_qty, 0) AS sell_through
FROM base;
