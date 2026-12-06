-- Opening stock + units bought - units sold should equal closing stock.
-- A match confirms the four tables describe the same stores and year.
SELECT
    (SELECT SUM(onHand) FROM begin_inventory) AS opening_units,
    (SELECT SUM(Quantity) FROM purchases) AS units_bought,
    (SELECT SUM(SalesQuantity) FROM sales) AS units_sold,
    (SELECT SUM(onHand) FROM end_inventory) AS closing_units,
    (SELECT SUM(onHand) FROM begin_inventory) + (SELECT SUM(Quantity) FROM purchases)
        - (SELECT SUM(SalesQuantity) FROM sales) - (SELECT SUM(onHand) FROM end_inventory) AS difference;
