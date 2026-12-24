<p align="center">
  <img src="adventureworks-sales/backgrounds/logo.png" width="128" alt="AdventureWorks report logo">
</p>

<h1 align="center">AdventureWorks Sales Insights</h1>

<p align="center">
  A Power BI sales report on a star-schema model, with explicit DAX measures and SVG sparklines.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge" alt="Power BI">
  <img src="https://img.shields.io/badge/DAX-measures-0B2545?style=for-the-badge" alt="DAX: measures">
  <img src="https://img.shields.io/github/license/Hezi777/adventureworks-dashboard?style=for-the-badge" alt="MIT license">
</p>

<p align="center">
  <a href="#highlights">Highlights</a> ·
  <a href="#open-the-report">Open the report</a> ·
  <a href="#measures">Measures</a>
</p>

![The Overview page: sales, profit, growth and order KPIs with monthly trends and margin by category](adventureworks-sales/screenshots/overview.png)

A practice report on Microsoft's public AdventureWorks data. It answers how sales and profit are moving, which products and regions drive them, and who the customers are.

![The Customer Insights page: active and new customers, top customers, gender and age split](adventureworks-sales/screenshots/customer_insights.png)

## Highlights

- **Star schema.** Sales in the middle, with Customer, Product, Date and SalesTerritory around it.
- **Explicit measures** in a dedicated measure table, not implicit sums.
- **Time intelligence** for prior-year comparisons and growth.
- **KPI sparklines** drawn as SVG by DAX.
- **A custom theme** and navigation bar.

## Open the report

You need [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) on Windows.

```bash
git clone https://github.com/Hezi777/adventureworks-dashboard.git
```

Open `adventureworks-sales/AdventureWorks_Sales_Insights.pbix`. If a refresh asks for the source, point it at the files in `adventureworks-sales/data/`.

## Measures

All of them are in [`Measures.txt`](adventureworks-sales/Measures.txt). For example:

```dax
Total Sales LY =
CALCULATE (
    [Total Sales],
    SAMEPERIODLASTYEAR ( 'Date'[Date] )
)

Sales Growth % =
DIVIDE (
    [Total Sales] - [Total Sales LY],
    [Total Sales LY]
)
```

## Repository

```
adventureworks-sales/
  AdventureWorks_Sales_Insights.pbix   the report
  AdventureWorks_Theme.json            color theme
  Measures.txt                         DAX reference
  data/                                sales and budget workbooks
  backgrounds/, nav-bar/               design assets
  screenshots/
```

The committed file still holds a few older development pages next to the finished ones, and its use of `Budget.xlsx` isn't verified.

## License

[MIT](LICENSE). The data is Microsoft's public [AdventureWorks sample](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure).
