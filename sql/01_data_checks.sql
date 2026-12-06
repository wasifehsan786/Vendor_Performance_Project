-- Data quality checks on the raw tables. Each row is one check; passed = true when it holds.
SELECT 'every purchase has a positive quantity' AS check_name,
       COUNT(*) FILTER (WHERE Quantity <= 0) = 0 AS passed,
       COUNT(*) FILTER (WHERE Quantity <= 0) AS failing_rows
FROM purchases
UNION ALL
SELECT 'purchase dollars = price x quantity (within 1 cent)',
       COUNT(*) FILTER (WHERE abs(Dollars - PurchasePrice * Quantity) > 0.01) = 0,
       COUNT(*) FILTER (WHERE abs(Dollars - PurchasePrice * Quantity) > 0.01)
FROM purchases
UNION ALL
SELECT 'every sale has a positive quantity',
       COUNT(*) FILTER (WHERE SalesQuantity <= 0) = 0,
       COUNT(*) FILTER (WHERE SalesQuantity <= 0)
FROM sales
UNION ALL
SELECT 'all sales are dated in 2024',
       COUNT(*) FILTER (WHERE year(SalesDate) <> 2024) = 0,
       COUNT(*) FILTER (WHERE year(SalesDate) <> 2024)
FROM sales
UNION ALL
SELECT 'one purchase price per brand (no volume discounts)',
       COUNT(*) FILTER (WHERE n_prices > 1) = 0,
       COUNT(*) FILTER (WHERE n_prices > 1)
FROM (SELECT Brand, COUNT(DISTINCT PurchasePrice) AS n_prices FROM purchases GROUP BY Brand)
UNION ALL
SELECT 'one row per brand in purchase_prices',
       COUNT(*) = COUNT(DISTINCT Brand),
       COUNT(*) - COUNT(DISTINCT Brand)
FROM purchase_prices
UNION ALL
SELECT 'every brand sold has a known unit cost',
       COUNT(*) = 0,
       COUNT(*)
FROM (SELECT DISTINCT s.Brand FROM sales s
      LEFT JOIN purchase_prices pp ON pp.Brand = s.Brand
      WHERE pp.Brand IS NULL);
