# Data Dictionary: Vendor Performance Analysis

Six raw tables are loaded into DuckDB and summarised by the SQL in [`sql/`](../sql). The dashboard and notebooks read the summary tables. Period: 1 January to 31 December 2024 (366 days). A **brand** here is one product: the brand number identifies a product name in one bottle size.

## Entity relationship diagram

```mermaid
erDiagram
    purchase_prices ||--o{ purchases : "Brand"
    purchase_prices ||--o{ sales : "Brand"
    purchase_prices ||--o{ begin_inventory : "Brand"
    purchase_prices ||--o{ end_inventory : "Brand"
    vendor_invoice ||--o{ purchases : "VendorNumber + PONumber"
    purchase_prices {
        bigint Brand PK
        varchar Description
        varchar Size
        double Price "shelf price"
        double PurchasePrice "unit cost"
        bigint VendorNumber FK
        varchar VendorName
    }
    purchases {
        varchar InventoryId
        bigint Store
        bigint Brand FK
        bigint VendorNumber FK
        bigint PONumber FK
        double PurchasePrice
        bigint Quantity
        double Dollars
    }
    sales {
        varchar InventoryId
        bigint Store
        bigint Brand FK
        bigint VendorNo FK
        bigint SalesQuantity
        double SalesDollars
        double ExciseTax
        date SalesDate
    }
    vendor_invoice {
        bigint VendorNumber FK
        bigint PONumber
        double Dollars
        double Freight
    }
    begin_inventory {
        varchar InventoryId
        bigint Brand FK
        bigint onHand
    }
    end_inventory {
        varchar InventoryId
        bigint Brand FK
        bigint onHand
    }
```

## Raw tables

| Table | Rows | One row per | File |
|---|---:|---|---|
| `purchases` | 2,372,474 | purchase order line (a product bought for a store) | `data/raw/purchases.parquet` |
| `sales` | 12,825,363 | product sold in a store on a day | `data/raw/sales/<month>/*.parquet` |
| `purchase_prices` | 12,261 | product: shelf price, unit cost, size, vendor | `data/raw/purchase_prices.parquet` |
| `vendor_invoice` | 5,543 | vendor invoice, with freight | `data/raw/vendor_invoice.parquet` |
| `begin_inventory` | 206,529 | product in a store on 1 Jan 2024 | `data/raw/begin_inventory.parquet` |
| `end_inventory` | 224,489 | product in a store on 31 Dec 2024 | `data/raw/end_inventory.parquet` |

### `purchases`
| Column | Type | Meaning |
|---|---|---|
| InventoryId | text | Store, city and brand key of the stocked product |
| Store | integer | Store number (80 stores) |
| Brand | integer | Product number |
| Description, Size | text | Product name and bottle size |
| VendorNumber, VendorName | integer, text | Supplier |
| PONumber | integer | Purchase order number; links to `vendor_invoice` |
| PODate, ReceivingDate, InvoiceDate, PayDate | date | Order, delivery, invoice and payment dates |
| PurchasePrice | decimal | Unit cost paid |
| Quantity | integer | Units bought |
| Dollars | decimal | Line value = PurchasePrice × Quantity (checked to 1 cent) |
| Classification | integer | Product class code |

### `sales`
| Column | Type | Meaning |
|---|---|---|
| InventoryId, Store, Brand, Description, Size | | Same keys as `purchases` |
| SalesQuantity | integer | Units sold in the line |
| SalesDollars | decimal | Revenue |
| SalesPrice | decimal | Unit selling price |
| SalesDate | date | Sale date (all in 2024; checked) |
| Volume | decimal | Bottle volume in ml |
| Classification | integer | Product class code |
| ExciseTax | decimal | Excise tax on the sale, reported separately from profit |
| VendorNo, VendorName | integer, text | Supplier of the product |
| month | text | Partition folder the file was read from |

### `purchase_prices`
| Column | Type | Meaning |
|---|---|---|
| Brand | integer | Product number (one row per brand; checked) |
| Description, Size, Volume, Classification | | Product attributes |
| Price | decimal | Shelf (retail) price |
| PurchasePrice | decimal | Unit cost |
| VendorNumber, VendorName | integer, text | Listed vendor of the product |

### `vendor_invoice`
| Column | Type | Meaning |
|---|---|---|
| VendorNumber, VendorName | integer, text | Supplier |
| PONumber | integer | Purchase order |
| InvoiceDate, PODate, PayDate | date | Key dates |
| Quantity | integer | Units invoiced |
| Dollars | decimal | Invoice value |
| Freight | decimal | Freight charged on the invoice |
| Approval | text | Approval field of the invoice |

### `begin_inventory` and `end_inventory`
| Column | Type | Meaning |
|---|---|---|
| InventoryId, Store, City, Brand, Description, Size | | Store and product |
| onHand | integer | Units in stock on the count date |
| Price | decimal | Shelf price on the count date (stock is valued at **cost**, not at this price) |
| startDate / endDate | date | Count date (1 Jan / 31 Dec 2024) |

## Summary tables (built by SQL, read by the notebooks and dashboard)

### `vendor_brand_summary`: one row per vendor and brand (`sql/02_vendor_brand_summary.sql`)
| Column | Meaning |
|---|---|
| vendor_number, vendor_name, brand, description, size, volume_ml, classification | Keys and product attributes |
| retail_price | Shelf price |
| unit_cost | Purchase price per unit (from the price list; falls back to dollars ÷ units bought) |
| purchase_qty, purchase_dollars, purchase_orders | Units, value and number of orders bought in 2024 |
| sales_qty, sales_dollars, excise_tax | Units, revenue and excise tax sold in 2024 |
| begin_units, end_units | Units in stock on 1 Jan and 31 Dec, counted for the brand's listed vendor |
| freight_allocated | Vendor freight × the brand's share of that vendor's purchases (counted once) |
| cogs | **Cost of goods sold** = sales_qty × unit_cost |
| gross_profit | sales_dollars − cogs (losses are kept) |
| gross_margin | gross_profit ÷ sales_dollars |
| profit_after_freight | gross_profit − freight_allocated |
| begin_inventory_cost, end_inventory_cost | Stock at cost = units × unit_cost |
| avg_inventory_cost | Average of begin and end stock at cost |
| inventory_turnover | cogs ÷ avg_inventory_cost |
| sell_through | sales_qty ÷ (begin_units + purchase_qty) |

### `vendor_summary`: one row per vendor (`sql/03_vendor_summary.sql`)
| Column | Meaning |
|---|---|
| vendor_number, vendor_name, brands_sold | Vendor and number of brands sold |
| purchase_dollars, sales_dollars, cogs, gross_profit, gross_margin | Vendor totals, same definitions as above |
| freight, freight_rate, profit_after_freight | Freight billed, freight as a share of purchases, and profit after freight |
| end_inventory_cost, avg_inventory_cost, inventory_turnover | Stock at cost and turnover |
| sales_share, purchase_share | Share of all sales and of all purchases |

### `monthly_sales` and `monthly_vendor_sales` (`sql/09_monthly_sales.sql`)
| Column | Meaning |
|---|---|
| month | 1 to 12 (2024) |
| vendor_number | Vendor (`monthly_vendor_sales` only) |
| sales_dollars, units | Revenue and units sold in the month |

## Data quality checks

`validate.py` runs 21 checks and the pipeline stops if one fails: 6 raw row counts, the 7 data-quality queries in `sql/01_data_checks.sql`, the stock reconciliation, and checks that the summary tables keep every sales, purchase and freight dollar, have one row per vendor and brand, have a unit cost for every product sold, and add up from product to vendor. For example:
- Every purchase and sale has a positive quantity; all sales are dated in 2024.
- Purchase dollars equal price × quantity within 1 cent.
- One purchase price per brand across the whole year (this is why there are no volume discounts).
- One row per brand in `purchase_prices`.
- Freight is allocated once, not repeated per brand.

`sql/04_inventory_reconciliation.sql` proves that opening stock + units bought − units sold equals closing stock: 4,219,275 + 33,584,377 − 32,917,876 = 4,885,776.

## Assumptions and limitations
- One year of data: seasonality and trends cannot be separated.
- Profit is **gross** profit; store costs (rent, staff) are not in the data.
- Unit cost is the price-list cost, which is exact because each brand had one purchase price all year.
- Inventory is recorded by brand, so it is assigned to the brand's listed vendor.
- The data is a public practice dataset of a drinks retailer and is used for analysis practice only.
