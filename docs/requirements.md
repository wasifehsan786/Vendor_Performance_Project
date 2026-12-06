# Business Requirements: Vendor Performance Analysis

This document sets out what the project had to deliver, for whom, and how each requirement was met. The stakeholder roles are illustrative and frame the analysis; the data and results are real.

## 1. Background and decision

An 80-store drinks retailer buys from about 130 vendors and sells over 11,000 products. Before the next buying round the buying team must decide:

1. **Which vendors to renegotiate with**, and what to ask for.
2. **Which products to reprice or promote.**
3. **How much stock to hold**, and where cash is stuck on the shelf.

The team needs evidence on vendor dependence, margins, price terms and slow stock, and a way to look at any single vendor without writing code.

**Out of scope:** store costs (rent, staff), demand forecasting, promotions already run, other years, and tax beyond excise reported separately.

## 2. Stakeholders

| Stakeholder | Interest | What they need from the project | Influence |
|---|---|---|---|
| Head of buying (primary user) | Better terms and a healthier product range | Ranked actions with dollar impact; vendor-level facts for negotiations | High |
| Category buyers | Know which brands to push, reprice or drop | Product lists: promotion candidates, loss-making products | High |
| Finance / CFO | Free up cash, protect margin | Cash tied up in stock, margin, gross profit | High |
| Supply chain / inventory planner | Right stock levels | Turnover, days of stock, slow-moving stock by vendor | Medium |
| Analyst (project owner) | Keep the analysis correct and repeatable | Tested pipeline, data checks, documented decisions | Medium |

## 3. Business questions

| # | Question | Answered in |
|---|---|---|
| RQ1 | Which brands earn a high margin but sell little? | Notebook 03, dashboard *Products and pricing* |
| RQ2 | Who are the top vendors and brands? | Notebook 03, dashboard *Overview* |
| RQ3 | How dependent is the business on a few vendors? | Notebook 03, dashboard *Overview* and *Vendor explorer* |
| RQ4 | Does buying in bulk get a lower price? | Notebook 03, dashboard *Products and pricing* |
| RQ5 | Whose stock sells slowest? | Notebook 03, dashboard *Inventory and cash* |
| RQ6 | How much cash is tied up in slow-moving stock? | Notebook 03, dashboard *Inventory and cash* |
| RQ7 and RQ8 | Do large vendors earn different margins from small ones, and is the difference real? | Notebook 03 (Welch's t-test) |

## 4. User stories and acceptance criteria

**US-1: Cash in slow stock.** As finance, I want to see how much cash is in stock that sells slowly and which vendors hold it, so that I can decide what to clear first.
- Year-end stock is valued at cost, not at shelf price.
- "Slow-moving" is stock that would take more than 180 days to sell at the 2024 rate, and the user can change the number of days.
- The page shows slow stock by vendor, and the cash released if half is cleared.

**US-2: Vendor negotiation facts.** As head of buying, I want a single vendor's sales, margin, turnover, stock and best and worst products next to the typical vendor, so that I can prepare a negotiation.
- Any vendor can be selected, largest first.
- Margin and turnover are compared with the median vendor, ignoring vendors with under $10,000 of sales.
- Monthly sales show seasonality for that vendor.

**US-3: Dependence on a few vendors.** As head of buying, I want to know how concentrated purchasing is, so that I can plan backup suppliers.
- The top 10 vendors' share of purchases and the HHI are shown.
- Concentration is reported at vendor level, with the top vendor named.

**US-4: Price terms.** As head of buying, I want to know whether larger orders earn a lower price, so that I know whether to ask for volume discounts.
- Prices are compared within each product, not across different products.
- The result states how many products had more than one price all year.

**US-5: Products that lose money.** As a category buyer, I want the list of products sold below cost, so that I can reprice them.
- Loss-making products are kept in every margin calculation, not removed.
- The list shows cost, price and the loss in dollars.

**US-6: Promotion candidates.** As a category buyer, I want brands with a high margin and low sales, so that I can promote them.
- "Low sales" and "high margin" are adjustable cut-offs (default bottom and top 15% of brands).

**US-7: Trustworthy numbers.** As finance, I want the data checked and every total reconciled, so that I can quote the figures.
- 21 automated data checks run, and the pipeline stops if one fails.
- Opening stock + units bought − units sold equals closing stock exactly.
- 26 tests run on every push.

## 5. KPI definitions

Defined once in `sql/` and `src/vendor_analysis/analysis.py`, and reused by the notebooks and the dashboard. See the [data dictionary](data_dictionary.md).

| KPI | Definition | Unit | Used for |
|---|---|---|---|
| Sales | Sum of sales dollars | $ | RQ2 |
| Cost of goods sold | Units sold × purchase price per unit | $ | all margins |
| Gross profit | Sales − cost of goods sold | $ | RQ1, RQ7 |
| Gross margin | Gross profit / sales | % | RQ1, RQ7 |
| Freight | Invoice freight, split across a vendor's products by purchase value | $ | vendor costs |
| Year-end stock at cost | Units in stock on 31 Dec × purchase price | $ | RQ6 |
| Inventory turnover | Cost of goods sold / average stock at cost | times a year | RQ5 |
| Days of inventory | 366 / turnover | days | RQ5 |
| Slow-moving stock | Year-end stock that would take more than 180 days to sell at the 2024 rate | $ | RQ6 |
| Top-10 purchase share | Purchases from the 10 largest vendors / all purchases | % | RQ3 |
| HHI | Sum of squared vendor purchase shares × 10,000 | index | RQ3 |
| Loss-making product | Product with gross profit below zero | count and $ | US-5 |

## 6. Process: before and after

**Before (manual):** the buyer pulls reports from the ordering system, builds a spreadsheet per question, and has no reconciled view of stock or profit.

```mermaid
flowchart LR
    A[Export purchases,<br/>sales, stock] --> B[Join in a<br/>spreadsheet] --> C[Subtract purchases<br/>from sales] --> D[Pick a vendor<br/>to chase] --> E[Negotiate]
    E -. numbers disagree between reports .-> A
```

**After (this project):** one tested pipeline produces every number, and a dashboard lets the team explore.

```mermaid
flowchart LR
    A[6 raw tables<br/>15.6M rows] --> B{21 data checks<br/>+ 26 tests pass?}
    B -- no --> X[Stop: nothing<br/>published]
    B -- yes --> C[SQL summary tables<br/>vendor x brand, vendor]
    C --> D[Notebook:<br/>8 research questions]
    C --> E[Streamlit dashboard]
    C --> F[CSV for Power BI / Excel]
    D --> G[Recommendations]
    E --> G
```

## 7. Requirements traceability

| Requirement | Delivered by | Verified by |
|---|---|---|
| US-1 Cash in slow stock | `analysis.slow_moving_stock`, notebook 03, *Inventory and cash* | `test_slow_moving_stock` |
| US-2 Vendor negotiation facts | `vendor_turnover`, *Vendor explorer* | `test_vendor_turnover_filters_small_vendors`, `test_page_runs` |
| US-3 Dependence on a few vendors | `analysis.concentration`, `sql/05_vendor_concentration.sql` | `test_concentration` |
| US-4 Price terms | `analysis.bulk_purchasing` | `test_bulk_purchasing_separates_product_mix_from_discounts` |
| US-5 Products that lose money | `sql/07_loss_making_products.sql` | `test_products_sold_below_cost_keep_their_loss` |
| US-6 Promotion candidates | `analysis.promotion_candidates` | `test_promotion_candidates_are_low_sales_and_high_margin` |
| US-7 Trustworthy numbers | `sql/01_data_checks.sql`, `sql/04_inventory_reconciliation.sql`, `validate.py` | `test_inventory_reconciles`, `test_validation_catches_wrong_row_counts`, CI |
