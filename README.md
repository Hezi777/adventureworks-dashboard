# AdventureWorks Sales Insights

A personal Power BI report built against the public AdventureWorks sample dataset. It documents a star-schema model, explicit DAX measures, time intelligence and SVG KPI sparklines.

---

## Repository structure

```
.
├── adventureworks-sales/
│   ├── AdventureWorks_Sales_Insights.pbix
│   ├── AdventureWorks_Theme.json
│   ├── Measures.txt                         ← DAX reference measures
│   ├── Conditional_Formatting_Colors.txt
│   ├── data/
│   │   ├── AdventureWorks_Sales.xlsx
│   │   └── Budget.xlsx
│   ├── backgrounds/
│   │   ├── background.png
│   │   └── logo.png
│   ├── nav-bar/                             ← SVG navigation assets
│   └── screenshots/
│       ├── overview.png
│       └── customer_insights.png
└── README.md
```

---

## Report

<p align="left">
  <img src="adventureworks-sales/backgrounds/logo.png" alt="AdventureWorks Logo" height="60"/>
</p>

The committed PBIX contains development and older sections alongside newer report canvases. Its stored section inventory is not the final five-page inventory for the current Windows report, so page titles and export order remain pending reconciliation. The navigation asset filenames are also not a verified page list.

Open [`adventureworks-sales/AdventureWorks_Sales_Insights.pbix`](adventureworks-sales/AdventureWorks_Sales_Insights.pbix) in Power BI Desktop.

### Screenshots

**Overview**
![Overview](adventureworks-sales/screenshots/overview.png)

**Customer Insights**
![Customer Insights](adventureworks-sales/screenshots/customer_insights.png)

## Model and measures

The stored model diagram contains Sales, Customer, Product, Date and SalesTerritory tables, plus MonthTable and a dedicated Measure Table. The supplied [`Measures.txt`](adventureworks-sales/Measures.txt) includes explicit sales, profit and customer measures, prior-year comparisons and SVG sparklines.

Examples below are copied from that reference file.

```dax
Total Sales = SUM(Sales[Sales Amount])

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

```dax
Total Profit =
SUM ( Sales[Sales Amount] ) - SUM ( Sales[Total Product Cost] )

Gross Profit Margin % =
DIVIDE ( [Total Profit], [Total Sales] )
```

The full measure reference includes customer and order metrics, prior-year calculations and SVG sparkline measures.

## Files and data

| File | Description |
|------|-------------|
| `data/AdventureWorks_Sales.xlsx` | Sales transactions, products, customers, territories, returns |
| `data/Budget.xlsx` | Supplied budget workbook; integration with the stored report is not verified |

All data is the publicly available [AdventureWorks sample dataset](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure) from Microsoft. No real or proprietary data is included.

---

## Open locally

1. Clone this repository:
   ```bash
   git clone https://github.com/Hezi777/adventureworks-dashboard.git
   ```

2. **Open the report**
   - Open `adventureworks-sales/AdventureWorks_Sales_Insights.pbix` in Power BI Desktop.

3. If prompted, update the source path to the checked-out files under `adventureworks-sales/data/` and refresh. The stored report's use of `Budget.xlsx` needs verification against the current report.

---

## 👤 Author

Hen Zrihen

---

## 📄 License

This project is licensed under the MIT License.
