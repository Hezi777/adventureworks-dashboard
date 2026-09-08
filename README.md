<a id="readme-top"></a>

<h1 align="center">
  <b>AdventureWorks Sales Insights</b>
</h1>

<p align="center">
  A Power BI sales report built on a single-fact star schema, published as a Power BI Project (PBIP) so the semantic model is reviewable as text rather than locked inside a binary.
</p>

<p align="center">
  <a href="https://powerbi.microsoft.com"><img src="https://img.shields.io/badge/Power_BI-Desktop-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI" /></a>
  <a href="https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview"><img src="https://img.shields.io/badge/TMDL-semantic_model-0078D4?style=for-the-badge" alt="TMDL" /></a>
  <a href="https://learn.microsoft.com/en-us/dax/"><img src="https://img.shields.io/badge/DAX-46_measures-107C10?style=for-the-badge" alt="DAX" /></a>
  <a href="https://learn.microsoft.com/en-us/powerquery-m/"><img src="https://img.shields.io/badge/Power_Query-M-742774?style=for-the-badge" alt="Power Query M" /></a>
</p>

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about">About</a></li>
    <li><a href="#what-the-rebuild-found">What the Rebuild Found</a></li>
    <li><a href="#the-model">The Model</a></li>
    <li><a href="#data-sources">Data Sources</a></li>
    <li><a href="#report-pages">Report Pages</a></li>
    <li><a href="#techniques">Techniques</a></li>
    <li><a href="#opening-the-project">Opening the Project</a></li>
    <li><a href="#project-structure">Project Structure</a></li>
    <li><a href="#documentation">Documentation</a></li>
    <li><a href="#known-limitations">Known Limitations</a></li>
  </ol>
</details>

---

## About

A sales report over the AdventureWorks sample dataset, covering 121,253 order lines and $109.8M of revenue between July 2017 and June 2020, across the Internet and Reseller channels.

The report was originally built in mid 2025 while moving from QlikSense to Power BI, with most of the effort going into the report interface: custom SVG navigation, inline sparklines, KPI cards with delta indicators. It was rebuilt in September 2026 to bring the semantic model up to the same standard as the visuals, and to publish it in a form a reviewer can actually inspect.

The model is committed as TMDL, not as a `.pbix`. Tables, relationships, Power Query steps and all 46 DAX measures are plain text files you can read in the browser without opening Power BI.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## What the Rebuild Found

The original model filtered `CustomerKey = -1` in Power Query. That looks like routine cleanup of an unknown member. In this dataset it maps **exactly** onto `Channel = 'Reseller'`: 60,855 rows on both sides, a perfect one to one match.

| Channel | Rows | Sales Amount |
|---|---|---|
| Internet | 60,398 | $29,358,677 |
| Reseller | 60,855 | $80,450,597 |
| **Total** | **121,253** | **$109,809,274** |

The report was discarding 50.2% of the fact table and 73% of revenue, then presenting the remaining $29.4M as total sales.

Channel is now an explicit dimension on the fact, and `Reseller` is loaded as a real dimension. Scoping a page to one channel is a visible filter rather than a hidden step in Power Query. The full account is in [`docs/model.md`](docs/model.md#the-reseller-problem).

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## The Model

A single-fact star schema. `Sales` at order line grain, five dimensions, no snowflaking and no bidirectional filters.

```mermaid
erDiagram
    Customer       ||--o{ Sales : CustomerKey
    Product        ||--o{ Sales : ProductKey
    SalesTerritory ||--o{ Sales : SalesTerritoryKey
    Reseller       ||--o{ Sales : ResellerKey
    Date           ||--o{ Sales : "OrderDateKey (active)"
    Date           ||--o{ Sales : "Due / Ship (inactive)"
```

| Table | Role | Rows | Notes |
|---|---|---|---|
| `Sales` | Fact | 121,253 | One row per product per order line |
| `Customer` | Dimension | 18,485 | Includes the `-1` unknown member |
| `Reseller` | Dimension | 702 | Includes the `-1` unknown member |
| `Product` | Dimension | 397 | Flat: Category and Subcategory are columns |
| `SalesTerritory` | Dimension | 11 | 4 regions across 7 countries |
| `Date` | Dimension | 1,461 | Marked as a date table, range derived from the fact |
| `Measure Table` | Measures only | 0 | Holds all 46 measures |

Three points a reviewer usually checks first:

- **The date dimension is marked as a date table** and the fact joins it on an integer `yyyymmdd` key. Automatic date/time is off.
- **`Date` plays three roles.** Order date is active. Due date and ship date are present as inactive relationships, activated inside a measure with `USERELATIONSHIP`.
- **Unknown members are kept rather than filtered**, so every fact row joins cleanly and Power BI never generates a blank row.

Full rationale, including what is deliberately not done, is in [`docs/model.md`](docs/model.md).

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Data Sources

| Source | Contents |
|---|---|
| `data/AdventureWorks_Sales.xlsx` | All seven source tables as named Excel tables |

Every query reads that one workbook through a Power Query parameter called `DataFolder`. Change that single value to relocate the project.

The workbook is the standard AdventureWorks sample with one modification: `Gender`, `Age` and `Age Group` were added to the customer table to support demographic analysis. Those three columns are **not authentic AdventureWorks data**. They are synthetic and are flagged as such wherever they appear.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Report Pages

| Page | Contents |
|---|---|
| Overview | Revenue, profit and order KPIs with sparklines and year over year deltas |
| Customer Insights | New versus returning customers, demographics, customer concentration |
| Time Trends | Weekly and monthly revenue trend with peak and trough markers |
| Geo Trends | Revenue by territory, country and region |
| Products | Category and subcategory performance, top products |

Products is reached from the navigation bar rather than the tab strip. Three working pages (`Test`, `Template`, `Time`) are hidden from view mode.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Techniques

| Technique | Where |
|---|---|
| Inline SVG sparklines as `ImageUrl` measures | `Total Sales Sparkline` and three siblings |
| Role-playing date dimension | Inactive due and ship date relationships |
| Unknown member handling | `-1` rows retained in `Customer` and `Reseller` |
| Degenerate dimension | `Channel` merged onto the fact from the SalesOrder table |
| Dynamic date table | Range derived from the fact in Power Query |
| Min and max markers on a trend line | `Min Marker Sales` and `Max Marker Sales` families |
| Conditional formatting flags | `Is Top Customer`, `Is Max Age Group by Customer Count` |
| Custom SVG navigation with hover states | `nav-bar/` |

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Opening the Project

**Prerequisites:** Power BI Desktop, with **Store semantic model using TMDL format** enabled under File > Options and settings > Options > Preview features.

```
1. Clone the repository.
2. Open AdventureWorks_Sales_Insights.pbip in Power BI Desktop.
3. If the workbook path differs on your machine, update the DataFolder parameter
   under Transform data > Manage parameters.
4. Refresh.
```

There is no `.pbix` in this repository by design. The PBIP folder is the source of truth, so the model is a readable diff rather than a binary blob. Power BI Desktop opens a `.pbip` the same way it opens a `.pbix`.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Project Structure

```
AdventureWorks_Sales_Insights.pbip            Project entry point
AdventureWorks_Sales_Insights.SemanticModel/
  definition/
    model.tmdl                                Model settings, table order
    relationships.tmdl                        All 7 relationships
    expressions.tmdl                          DataFolder parameter
    tables/                                   One .tmdl per table
      Sales.tmdl  Customer.tmdl  Reseller.tmdl
      Product.tmdl  SalesTerritory.tmdl  Date.tmdl
      Measure Table.tmdl                      All 46 measures
AdventureWorks_Sales_Insights.Report/
  definition/pages/                           One folder per report page
  StaticResources/                            Backgrounds and images
data/
  AdventureWorks_Sales.xlsx                   Source workbook
  Budget.xlsx                                 Not loaded, see Known Limitations
docs/
  model.md                                    Modelling rationale and ERD
  data-dictionary.md                          Every table and column
  measures.md                                 All measures with DAX
nav-bar/                                      Custom SVG navigation icons
backgrounds/  screenshots/                    Report assets
Reference Dashboards/                         Design references
old-versions/                                 Superseded design iterations
scratch/                                      Unused experiments
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Documentation

| Document | Contents |
|---|---|
| [`docs/model.md`](docs/model.md) | ERD, relationships, design decisions, the reseller problem, known weaknesses |
| [`docs/data-dictionary.md`](docs/data-dictionary.md) | Every table and column with type, visibility and description |
| [`docs/measures.md`](docs/measures.md) | All 46 measures grouped by display folder, with DAX |

`data-dictionary.md` and `measures.md` are generated from the TMDL definition, so they cannot drift from the model.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Known Limitations

- `Gender`, `Age` and `Age Group` are synthetic additions to the source workbook, not authentic AdventureWorks data.
- `Order Count` counts order lines, not distinct orders.
- `data/Budget.xlsx` is present but not loaded. Budget versus actual was never built.
- The four sparkline measures duplicate the same 60 lines of SVG construction. A calculation group would remove that duplication.
- No row level security, incremental refresh, or perspectives. Not required at this size.

<p align="right">(<a href="#readme-top">back to top</a>)</p>
