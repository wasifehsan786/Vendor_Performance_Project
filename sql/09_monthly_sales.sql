-- Sales and units by month, to show seasonality.
SELECT month(SalesDate) AS month,
       round(SUM(SalesDollars), 0) AS sales_dollars,
       SUM(SalesQuantity) AS units
FROM sales
GROUP BY 1
ORDER BY 1;
