# Vendor Performance Analysis

**Which suppliers and products actually make a drinks retailer money, and where is its cash stuck on the shelf?**

**Who it is for:** the buying team of an 80-store drinks retailer deciding which vendors to renegotiate with, which products to reprice or promote, and how much stock to hold. Every finding below ends in an action for that team.

An end-to-end analytics project on one year of real-scale retail data (15.6 million rows): SQL in DuckDB, a tested Python pipeline, an analysis notebook and a live dashboard.

[![tests](https://github.com/wasifehsan786/Vendor_Performance_Project/actions/workflows/tests.yml/badge.svg)](https://github.com/wasifehsan786/Vendor_Performance_Project/actions/workflows/tests.yml)
[![Open the dashboard](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://wasif-vendor-performance.streamlit.app)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![SQL](https://img.shields.io/badge/SQL-DuckDB-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

![Dashboard walkthrough](images/streamlit_demo.gif)

*A 15-second tour of the live dashboard: overview, vendor explorer, products and pricing, inventory and cash.*

---

## The project in plain words

A retailer buys from about 130 vendors, sells over 11,000 products in 80 stores, and ends the year with stock on its shelves. This project joins the six records of that year (what was bought, what was sold, the price list, the vendor invoices and the stock counted on 1 January and 31 December) and asks eight questions a buying team would ask:

1. Which brands earn a high margin but barely sell?
2. Who are the top vendors and brands?
3. How dependent is the business on a few vendors?
4. Does buying in bulk get a lower price?
5. Whose stock sells slowest?
6. How much cash is tied up in slow-moving stock?
7. & 8. Do large vendors earn different margins from small ones, and is the difference statistically real?

## Key findings

| | Finding | Evidence |
|---|---|---|
| 1 | **$10.7M of cash sits in slow-moving stock.** | Of $55.3M of year-end stock (at cost), $10.7M would take more than 180 days to sell at the 2024 rate. Three vendors (Martignetti, Ultra Beverage and Perfecta Wines) hold $4.8M of it. |
| 2 | **The business gets no volume discounts.** | Every one of 10,664 products was bought at one price all year, whatever the order size. Large orders only *look* cheaper because they are mostly cheaper products. |
| 3 | **107 products were sold below cost.** | They lost $270K, for example a Zinfandel costing $20.26 sold at $14.00. Small against $138.7M of gross profit, but easy to fix. |
| 4 | **Ten vendors supply two-thirds of everything.** | The top 10 supply 65% of purchases; Diageo alone supplies 16%. Concentration is moderate (HHI 601), but the risk sits with a few relationships. |
| 5 | **Large vendors earn slightly higher margins, not lower.** | 31.5% against 27.8% for the smallest quarter of vendors (Welch's t-test, p = 0.049): a modest, just-significant difference. |

**Business overall in 2024:** $452.1M sales, $138.7M gross profit (30.7% margin), stock turning about 6 times a year.

## Recommendations

| # | Recommendation | Expected impact |
|---|---|---|
| 1 | **Clear slow stock**, starting with products that sold nothing, then cap orders for the slowest wine lines. | Clearing half releases about **$5.3M** of cash. |
| 2 | **Negotiate tiered (volume) pricing** with the top 10 vendors. | 2% off their prices ≈ **$4.2M a year**. |
| 3 | **Reprice the 107 products sold below cost.** | Removes a **$270K** annual loss. |
| 4 | **Manage the top vendors as strategic partners** with backup suppliers for their best-selling brands. | Reduces supply risk on 65% of purchases. |
| 5 | **Order slow vendors' lines in smaller, more frequent batches.** | The slowest vendors hold 6–17 months of stock against a typical 2½ months. |

Full analysis with charts: [notebook 03](notebooks/03_vendor_performance_analysis.ipynb). One-page summary for non-technical readers: [case study (PDF)](docs/case_study.pdf). Stakeholders, user stories and KPI definitions: [requirements](docs/requirements.md). Every table and column: [data dictionary and ERD](docs/data_dictionary.md).

| Cash tied up in slow stock | Bulk buying: no discount, only product mix |
|---|---|
| ![Slow-moving stock](images/07_rq6_slow_moving_stock.png) | ![Bulk purchasing](images/05_rq4_bulk_purchasing.png) |
| **Vendor concentration** | **Products sold below cost** |
| ![Vendor concentration](images/04_rq3_vendor_concentration.png) | ![Loss-making products](images/09_loss_making_products.png) |

---

## How I did it

```mermaid
flowchart LR
    A[6 raw tables<br/>15.6M rows] -->|DuckDB| B[21 data checks]
    B --> C[SQL summary tables<br/>vendor x product, vendor]
    C --> D[Analysis notebook<br/>8 research questions]
    C --> E[Streamlit dashboard]
    C --> F[CSV for Power BI / Excel]
```

1. **Checked the data could be trusted.** 21 automated checks, including a stock reconciliation: opening stock + units bought − units sold equals closing stock exactly (4,219,275 + 33,584,377 − 32,917,876 = 4,885,776).
2. **Built the summary tables in SQL** (`sql/`): one row per vendor and product with sales, cost of goods sold, gross profit, freight, and stock at cost.
3. **Answered each question in Python** with a chart and a code-generated finding, so the text cannot drift from the numbers.
4. **Published a dashboard** so the buying team can explore any vendor without code.

## My decisions

This is the second version of the project. Rebuilding it, I found that several conclusions of the first version came from the method, not the data. These are the decisions that fixed them:

- **Profit uses the cost of what was sold, not of what was bought.** The first version subtracted purchases from sales, so stock bought but still on the shelf counted as a loss. The data has one price per product, so the cost of goods sold is exact.
- **I kept loss-making products.** The first version dropped every product with negative profit before calculating anything, which made every margin look better than it was and hid 107 problem products.
- **Freight is counted once.** Freight is billed per vendor invoice; the first version copied each vendor's total freight onto every one of its products.
- **Stock is valued at cost.** "Capital tied up" is what the stock cost, not its shelf price.
- **I compared like with like for bulk buying.** The first version found large orders 74% cheaper; looking within each product shows the price never changes. That reversed the recommendation from "keep buying in bulk" to "start negotiating volume discounts".
- **Vendor questions are answered at vendor level.** The first version's "small vendors earn higher margins" compared individual products after removing losses; at vendor level, the opposite holds, and only just.
- **I moved from SQL Server to DuckDB** so anyone can clone and run the project with no database server, and converted 2 GB of CSV into 187 MB of Parquet so the data lives in the repository without Git LFS.

**What I learned:** a clean-looking result is not a correct one. The biggest improvements came from asking "what exactly is being compared?" before trusting a number, and from writing checks (like the stock reconciliation) that would fail loudly if a join double-counted anything.

## Data and limitations

| Table | Rows | One row per |
|---|---:|---|
| Sales | 12,825,363 | product sold in a store on a day |
| Purchases | 2,372,474 | purchase order line |
| Begin / end inventory | 206,529 / 224,489 | product in a store on 1 Jan / 31 Dec 2024 |
| Purchase prices | 12,261 | product (unit cost, shelf price, size, vendor) |
| Vendor invoices | 5,543 | invoice (with freight) |

- One year of data, so seasonality and trends can't be separated.
- Profit is **gross** profit: store costs such as rent and staff are not in the data. Excise tax is reported separately.
- The data is a public practice dataset of a drinks retailer, used here for analysis practice only.

---

## Run it yourself

```bash
git clone https://github.com/wasifehsan786/Vendor_Performance_Project.git
cd Vendor_Performance_Project
python -m venv venv
venv\Scripts\activate            # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements-dev.txt

python run_pipeline.py           # load, check, build tables, run notebooks (about 1 minute)
pytest                           # 31 tests
streamlit run dashboard/app.py   # the dashboard at http://localhost:8501
```

## Project structure

```
data/raw/            six raw tables as Parquet (sales split by month)
data/processed/      summary tables, Parquet + CSV (open the CSVs in Power BI or Excel)
sql/                 DuckDB queries: data checks, summary tables, analysis queries
src/vendor_analysis/ the pipeline, metrics, data checks and chart style
notebooks/           01 data quality · 02 SQL summary tables · 03 analysis and recommendations
dashboard/           Streamlit app (4 pages)
tests/               unit tests on a hand-checked toy dataset, and dashboard tests
docs/                requirements, data dictionary with ERD, case study, and the DAX measure library
images/              charts used in this README
dashboards/powerbi/  Power BI v2 project (PBIP): semantic model and 7 report pages
dashboards/themes/   light and dark Power BI themes
dashboards/archive_v1/  the version 1 Power BI file (archived)
scripts/             one-off conversion of the original CSVs to Parquet
```

## Power BI report (v2)

`dashboards/powerbi/Vendor_Performance.pbip` is a Power BI project (text files, so every change shows in Git). It reads the CSVs in `data/processed/`, uses a star schema (vendor, category and month dimensions around two fact tables) and 90 DAX measures kept in `docs/dax_measures.dax`. Four pages follow one story, with a hidden drill-through page, a hover-tooltip page and a help page:

1. **Overview**: six KPI cards, each with a comparison, monthly sales, supplier concentration and spirits against wine.
2. **Vendors**: a margin-against-sales scatter, margin by vendor size and a top-20 scorecard with in-cell bars.
3. **Inventory and cash**: stock by days needed to sell, with a *slow after (days)* control and a clearance what-if.
4. **Pricing and actions**: the products sold below cost, margin by price band, a discount what-if and five recommendations whose numbers come from the model.

To open it: install Power BI Desktop, open the `.pbip`, set the `ProjectPath` parameter to your clone of this repository (Transform data, Manage parameters), then Refresh. `dashboards/themes/` holds a light theme (the one used) and a dark one for showcasing.

### Design decisions

- **One question, one audience.** Which suppliers and products make money, and where is cash stuck? Built for the buying team; every page answers one part of it, in the order are we OK, who is good or bad, where is money stuck, what do we do.
- **Colour means something.** Blue is the main measure, burgundy is wine, and red is used only for problems: slow stock, turnover under 4x and losses. Green is only for improvements. Arrows and labels repeat every colour, so nothing depends on colour alone.
- **Titles say the finding.** Chart titles are measures, so they update with the filters (for example, "Top 10 vendors supply 65% of purchases").
- **Every KPI has a comparison**: freight against purchases, margin against all vendors, turnover in days, slow stock as a share of total.
- **The slow-stock rule is adjustable.** The project defines slow as more than 180 days or no sales; the *slow after (days)* control lets a reader test 90 or 365 days and see every slow-stock number change.
- **Two levers turn insight into money**: clearing a share of slow stock, and a volume discount from the top-10 vendors.
- **Accessibility.** Alt text and a reading-order tab sequence on every visual, text contrast of at least 4.5:1, and a help page explaining each term.
- **Reconciled to the pipeline.** The headline totals are locked by `tests/test_headline_numbers.py`, so the report and the Python results cannot drift apart.

## Note on the first Power BI file

`dashboards/archive_v1/Vendor_Performance_Dashboard.pbix` is the dashboard from **version 1** of this project, kept as a record. It uses version 1's numbers, which this rebuild corrected (profit, freight and the bulk-purchasing result). **Do not quote figures from it**: the v2 report, the Streamlit dashboard and the tables above are the current results.

## Tools

SQL (DuckDB) · Python (pandas, SciPy, Matplotlib) · Streamlit and Plotly · pytest and GitHub Actions · Jupyter · Power BI (PBIP, DAX)

## Author

**Wasif Ehsan** · Data and Business Analyst (MS Business Analytics) · [GitHub @wasifehsan786](https://github.com/wasifehsan786) · [LinkedIn](https://www.linkedin.com/in/wasif-ehsan/) · [wasifehsan2864@gmail.com](mailto:wasifehsan2864@gmail.com)
