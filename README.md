# 📊 Power BI Practice Dashboards

A collection of Power BI reports built against publicly available sample datasets, used for practising data modelling, DAX, and dashboard design.

---

## 📁 Repository Structure

```
.
├── adventureworks-sales/
│   ├── AdventureWorks_Sales_Insights.pbix   ← Main report file
│   ├── AdventureWorks_Theme.json            ← Custom colour theme
│   ├── Measures.txt                         ← All DAX measures (reference)
│   ├── Conditional_Formatting_Colors.txt
│   ├── data/
│   │   ├── AdventureWorks_Sales.xlsx        ← Core sales data
│   │   └── Budget.xlsx                      ← Budget targets
│   ├── backgrounds/
│   │   ├── background.png
│   │   └── logo.png
│   ├── nav-bar/                             ← Custom SVG nav icons
│   └── screenshots/
│       ├── overview.png
│       └── customer_insights.png
└── README.md
```

---

## 📈 AdventureWorks Sales

<p align="left">
  <img src="adventureworks-sales/backgrounds/logo.png" alt="AdventureWorks Logo" height="60"/>
</p>

A multi-page sales analytics dashboard built on the AdventureWorks sample dataset. Covers revenue performance, customer behaviour, product analysis, and time intelligence.

### Dashboard Pages

| Page | Description |
|------|-------------|
| Overview | Total sales, profit, orders, and return rate KPIs with sparklines |
| Customer Insights | Active customers, new vs. returning, avg. revenue per customer |
| Product Insights | Top products by revenue, profit margin, and return rate |
| Time Trends | Month-over-month and year-over-year revenue comparisons |
| Geo | Sales by region / territory map |

### Screenshots

**Overview**
![Overview](adventureworks-sales/screenshots/overview.png)

**Customer Insights**
![Customer Insights](adventureworks-sales/screenshots/customer_insights.png)

### Key DAX Measures

**Sales Performance**
```dax
Total Sales = SUM(Sales[Sales Amount])

Total Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Date'[Date]))

Sales Growth % = DIVIDE([Total Sales] - [Total Sales LY], [Total Sales LY])
```

**Profit**
```dax
Total Profit = SUM(Sales[Sales Amount]) - SUM(Sales[Total Product Cost])

Gross Profit Margin % = DIVIDE([Total Profit], [Total Sales])
```

**Customers**
```dax
Active Customers = CALCULATE(DISTINCTCOUNT(Sales[CustomerKey]))

New Customers =
CALCULATE(
    COUNTROWS('Customer'),
    FILTER(
        'Customer',
        'Customer'[First Order Date] >= MIN('Date'[Date])
            && 'Customer'[First Order Date] <= MAX('Date'[Date])
    )
)

Avg Revenue per Customer = DIVIDE([Total Sales], [Active Customers])
```

> All measures are documented in full in [`adventureworks-sales/Measures.txt`](adventureworks-sales/Measures.txt).

### Data Sources

| File | Description |
|------|-------------|
| `data/AdventureWorks_Sales.xlsx` | Sales transactions, products, customers, territories, returns |
| `data/Budget.xlsx` | Monthly budget targets by product category |

All data is the publicly available [AdventureWorks sample dataset](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure) from Microsoft. No real or proprietary data is included.

---

## ⚙️ Setup

1. **Clone this repo**
   ```bash
   git clone https://github.com/Hezi777/powerbi-practice-dashboards.git
   ```

2. **Open the report**
   - Open `adventureworks-sales/AdventureWorks_Sales_Insights.pbix` in Power BI Desktop.

3. **Reconnect the data source** *(if prompted)*
   - Go to **Home → Transform Data → Data Source Settings**
   - Update the path to point to `adventureworks-sales/data/AdventureWorks_Sales.xlsx` and `Budget.xlsx`.
   - Click **Refresh**.

---

## 👤 Author

Hen Zrihen

---

## 📄 License

This project is licensed under the MIT License.
