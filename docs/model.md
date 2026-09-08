# The model

This is the document to read before the report. It covers the shape of the semantic model, why it is shaped that way, and what changed in the September 2026 rebuild.

## Contents

- [Grain](#grain)
- [Diagram](#diagram)
- [Relationships](#relationships)
- [Design decisions](#design-decisions)
- [The reseller problem](#the-reseller-problem)
- [The Date table](#the-date-table)
- [The customer measures](#the-customer-measures)
- [What changed in the rebuild](#what-changed-in-the-rebuild)
- [Known weaknesses](#known-weaknesses)

## Grain

One row in `Sales` is **one product on one order line**. 121,253 rows covering 2017-07-01 to 2020-06-15, across both sales channels.

Everything else in the model is a dimension hanging off that fact.

## Diagram

```mermaid
erDiagram
    Customer       ||--o{ Sales : "CustomerKey"
    Product        ||--o{ Sales : "ProductKey"
    SalesTerritory ||--o{ Sales : "SalesTerritoryKey"
    Reseller       ||--o{ Sales : "ResellerKey"
    Date           ||--o{ Sales : "OrderDateKey (active)"
    Date           ||--o{ Sales : "DueDateKey (inactive)"
    Date           ||--o{ Sales : "ShipDateKey (inactive)"

    Sales {
        int  SalesOrderLineKey PK
        int  CustomerKey       FK
        int  ProductKey        FK
        int  ResellerKey       FK
        int  SalesTerritoryKey FK
        int  OrderDateKey      FK
        int  DueDateKey        FK
        int  ShipDateKey       FK
        text Channel
        int  Order_Quantity
        num  Sales_Amount
        num  Total_Product_Cost
    }
    Customer {
        int  CustomerKey PK
        text Customer
        text Country_Region
        text Gender
        int  Age
        text Age_Group
        date First_Order_Date
    }
    Product {
        int  ProductKey PK
        text Product
        text Category
        text Subcategory
    }
    SalesTerritory {
        int  SalesTerritoryKey PK
        text SalesTerritory
        text SalesCountry
        text SalesRegion
    }
    Reseller {
        int  ResellerKey PK
        text Reseller
        text Business_Type
    }
    Date {
        int  DateKey PK
        date Date
        int  Year
        text Month
        text Quarter
    }
```

A single-fact star. No snowflaking, no bridge tables, no bidirectional filters.

## Relationships

| From | To | Cardinality | Direction | Active |
|---|---|---|---|---|
| `Sales[CustomerKey]` | `Customer[CustomerKey]` | many to one | single | yes |
| `Sales[ProductKey]` | `Product[ProductKey]` | many to one | single | yes |
| `Sales[SalesTerritoryKey]` | `SalesTerritory[SalesTerritoryKey]` | many to one | single | yes |
| `Sales[ResellerKey]` | `Reseller[ResellerKey]` | many to one | single | yes |
| `Sales[OrderDateKey]` | `Date[DateKey]` | many to one | single | yes |
| `Sales[DueDateKey]` | `Date[DateKey]` | many to one | single | no |
| `Sales[ShipDateKey]` | `Date[DateKey]` | many to one | single | no |

Every relationship is many to one and single direction. Nothing is bidirectional, which keeps filter propagation predictable and avoids ambiguity.

`Date` plays three roles. Only the order date is active, because that is the question the report answers by default. The other two are present and inactive so they can be activated inside a measure without changing the model:

```dax
Sales Amount by Ship Date =
CALCULATE (
    [Total Sales],
    USERELATIONSHIP ( Sales[ShipDateKey], 'Date'[DateKey] )
)
```

## Design decisions

**The fact joins the date dimension on an integer key, not a date.** `Sales[OrderDateKey]` is a `yyyymmdd` integer and joins `Date[DateKey]`. This is the standard dimensional pattern and the shape the AdventureWorks source already uses. Integer keys compress well in VertiPaq and the join is unambiguous. A `date` column is still available on both tables for anything that needs it.

**`Product` is deliberately flat.** `Category` and `Subcategory` stay as columns rather than becoming their own tables. Snowflaking them would add two joins and buy nothing: a tabular model does not need normalisation to perform, and a flat dimension is easier to slice. This is a positive choice, not an oversight.

**Measures live in a dedicated `Measure Table`.** It is a table with no columns whose only purpose is to hold the 46 measures. This keeps them out of the fact table in the field list.

**Unknown members are kept, not filtered.** Both `Customer` and `Reseller` carry a `-1` row labelled `[Not Applicable]`. Internet sales carry `ResellerKey = -1`, reseller sales carry `CustomerKey = -1`. Keeping those rows means every fact row has a valid join on every relationship, so Power BI never has to invent a blank row. The measures that count customers exclude the `-1` member explicitly.

## The reseller problem

This is the most important thing in the model, and it is worth understanding before quoting any number from the report.

The original model filtered `CustomerKey <> -1` in the `Sales` Power Query step. That looks like routine dimension cleanup. It is not. In this dataset `CustomerKey = -1` maps **exactly** onto `Channel = 'Reseller'`: 60,855 rows on both sides, a perfect one to one match.

The effect:

| Channel | Rows | Sales Amount |
|---|---|---|
| Internet | 60,398 | $29,358,677 |
| Reseller | 60,855 | $80,450,597 |
| **Total** | **121,253** | **$109,809,274** |

The filter removed 50.2% of the fact rows and 73% of the revenue, and the report presented the remaining $29.4M as total sales.

The fix has three parts:

1. The row filter is gone. All 121,253 rows load.
2. `Channel` is merged in from the workbook's `SalesOrder` table and sits on the fact as a degenerate dimension.
3. `Reseller` is loaded as a real dimension, so reseller sales can be analysed rather than discarded.

Scoping to one channel is now an explicit, visible filter on a page rather than a hidden step in Power Query. That is the actual difference: the same number can be correct or misleading depending on whether the reader can see the scope.

## The Date table

Generated in Power Query rather than DAX, and **marked as a date table** (`dataCategory: Time`, with `isKey` on `Date[Date]`). Marking matters: it tells the engine this is the model's calendar so `SAMEPERIODLASTYEAR`, `DATEADD` and the rest behave correctly.

The range is derived from the fact, not hardcoded:

```m
MinYear = Date.Year(List.Min(Sales[OrderDate])),
MaxYear = Date.Year(List.Max(Sales[OrderDate])),
StartDate = #date(MinYear, 1, 1),
EndDate = #date(MaxYear, 12, 31)
```

Expanding to whole years is deliberate. A date table must be contiguous and cover complete years or year over year comparisons break at the edges. With the current data this produces 2017-01-01 to 2020-12-31, which is 1,461 days.

Note that `Quarter` and `Year` are **calendar**, not fiscal. The original model called them `Fiscal Year` and `Fiscal Quarter` while computing plain calendar values. They were renamed rather than made genuinely fiscal, because the source data does not state a fiscal year start and inventing one would be worse than not having it.

Power BI's automatic date/time is **off**. Left on, it silently creates a hidden date table per date column. This model had four of them and three of its seven relationships existed only to serve them.

## The customer measures

`New Customers` is the one worth explaining, because the pattern is not obvious.

```dax
CALCULATE (
    COUNTROWS ( 'Customer' ),
    FILTER (
        'Customer',
        'Customer'[CustomerKey] <> -1
            && 'Customer'[First Order Date] >= MIN ( 'Date'[Date] )
            && 'Customer'[First Order Date] <= MAX ( 'Date'[Date] )
    )
)
```

It counts rows in the **dimension**, not the fact. `Customer[First Order Date]` is a calculated column holding the date of that customer's first ever order, computed once at refresh:

```dax
CALCULATE ( MIN ( 'Sales'[OrderDate] ), ALLEXCEPT ( 'Customer', 'Customer'[CustomerKey] ) )
```

Because that date is fixed per customer, a customer is counted as new exactly once, in the period containing their first order. Counting the fact instead would count them as new in every period they bought in.

`Returning Customers` is then simply `[Active Customers] - [New Customers]`, and the two always reconcile because they are drawn from the same population.

## What changed in the rebuild

September 2026. The model was built around June 2025 as a Power BI learning exercise, with most of the effort going into the report UI rather than the model.

| Change | Reason |
|---|---|
| Reseller rows restored, `Channel` and `Reseller` added | Report was silently reporting 27% of revenue as the total |
| Auto date/time disabled, 4 hidden tables removed | Removed 3 spurious relationships and 4 junk tables |
| `MonthTable` deleted | Disconnected calculated table duplicating `Date` month grain |
| Due and ship date relationships added, inactive | Role-playing dates, available via `USERELATIONSHIP` |
| `Customer[Age]` retyped from text to whole number | Could not be aggregated or banded as text |
| Source paths replaced with a `DataFolder` parameter | Three tables pointed at a folder that no longer existed, one pointed at `Downloads` |
| `SalesRegion` and `SalesCountry` trailing spaces removed | Column names ending in a space |
| `Fiscal Year` and `Fiscal Quarter` renamed to `Year`, `Quarter` | Values were calendar, names said fiscal |
| `Full Date` and `Month Year` dropped | Duplicated `Date` and `Start of Month` |
| Keys hidden, `summarizeBy` set to none | Keys were aggregatable and cluttered the field list |
| 4 duplicate or dead measures removed | `Gross Profit Margin %` and `YoY Growth %` duplicated existing measures |
| Descriptions added to all 46 measures and every column | Model had zero descriptions |
| 5 broken report references repaired | Visuals pointed at measure names that no longer existed |
| Report saved as PBIP/TMDL, `.pbix` removed | The model is now reviewable as text in source control |

## Known weaknesses

Stated plainly rather than left for a reviewer to find.

- **The `Age` and `Gender` columns are not authentic AdventureWorks data.** They were added to the source workbook to support demographic analysis. They are plausible but synthetic. Treat any demographic conclusion as a demonstration of technique, not a finding.
- **`Order Count` counts order lines, not distinct orders.** A five line order counts as five. The workbook has a `Sales Order` number that would support a true distinct order count, and it is not currently loaded.
- **`Unit Price Discount Pct` is typed as an integer and is zero throughout.** It is carried for completeness and is not used by any measure.
- **The four sparkline measures are near-identical.** A calculation group would remove the duplication. Left as is because the duplication is readable and the model is small.
- **No row level security, no incremental refresh, no perspectives.** Not needed at this size, but worth naming as things a production model would have.

<!-- TODO: the original reason for filtering CustomerKey = -1 is not recorded. If it was a deliberate scoping decision rather than incidental cleanup, say so here and the framing above should change. -->
<!-- TODO: confirm whether a true distinct order count is wanted. If so, load the SalesOrder table properly rather than only borrowing its Channel column. -->
