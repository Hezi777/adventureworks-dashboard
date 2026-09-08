# Data dictionary

Every table and column in the semantic model, generated from the TMDL definition.

Source for all tables is `data/AdventureWorks_Sales.xlsx`, read through the `DataFolder` Power Query parameter. Each table binds to a named Excel table inside that workbook, not to a worksheet.

Columns marked hidden are surrogate keys. They are present for relationships and are hidden from the report field list.

## Sales

Fact table at sales order line grain. One row per product per order, covering both sales channels.

| Column | Type | Hidden | Description |
|---|---|---|---|
| `SalesOrderLineKey` | int64 | yes | Unique key for one order line. This is the grain of the table. |
| `ResellerKey` | int64 | yes | Reseller who placed the order. -1 for Internet sales. |
| `CustomerKey` | int64 | yes | End customer. -1 for Reseller sales. |
| `ProductKey` | int64 | yes | Product sold on this line. |
| `OrderDateKey` | int64 | yes | Date the order was placed. Drives the active date relationship. |
| `DueDateKey` | int64 | yes | Date the order was due. Inactive relationship, use USERELATIONSHIP. |
| `ShipDateKey` | int64 | yes | Date the order shipped. Inactive relationship, use USERELATIONSHIP. |
| `SalesTerritoryKey` | int64 | yes | Territory the sale is attributed to. |
| `Channel` | string |  | Internet or Reseller. Degenerate dimension merged in from the SalesOrder table. |
| `Order Quantity` | int64 |  | Units sold on this line. |
| `Unit Price` | double |  | Price per unit. Not additive, do not aggregate. |
| `Extended Amount` | double |  | Quantity multiplied by unit price, before discount. |
| `Unit Price Discount Pct` | int64 |  | Discount percentage applied to the unit price. |
| `Product Standard Cost` | double |  | Standard cost per unit. Not additive. |
| `Total Product Cost` | double |  | Total cost of goods for this line. Base for Total Profit. |
| `Sales Amount` | double |  | Net revenue for this line. Base for Total Sales. |
| `OrderDate` | dateTime |  | Order date rebuilt from OrderDateKey in Power Query. |

## Customer

Customer dimension. Keeps the -1 [Not Applicable] unknown member so Reseller sales retain a valid join.

| Column | Type | Hidden | Description |
|---|---|---|---|
| `CustomerKey` | int64 | yes | Surrogate key. -1 is the unknown member used by Reseller sales. |
| `Customer ID` | string |  | Business identifier from the source system. |
| `Customer` | string |  | Customer full name. |
| `City` | string |  | Customer city. |
| `State-Province` | string |  | Customer state or province. |
| `Country-Region` | string |  | Customer country or region. |
| `Postal Code` | string |  | Customer postal code. |
| `Gender` | string |  | Added to the source workbook for demographic analysis. Not present in stock AdventureWorks. |
| `Age` | int64 |  | Added to the source workbook for demographic analysis. Not present in stock AdventureWorks. |
| `Age Group` | string |  | Banded age. Added to the source workbook. Not present in stock AdventureWorks. |
| `First Order Date` | calculated |  | Date of the first order placed by this customer. Drives the New versus Returning split. |

## Reseller

Reseller dimension. Keeps the -1 [Not Applicable] unknown member used by Internet sales.

| Column | Type | Hidden | Description |
|---|---|---|---|
| `ResellerKey` | int64 | yes | Surrogate key. -1 is the unknown member used by Internet sales. |
| `Reseller ID` | string |  | Business identifier from the source system. |
| `Business Type` | string |  | Reseller category, for example Warehouse or Specialty Bike Shop. |
| `Reseller` | string |  | Reseller trading name. |
| `City` | string |  | Reseller city. |
| `State-Province` | string |  | Reseller state or province. |
| `Country-Region` | string |  | Reseller country or region. |
| `Postal Code` | string |  | Reseller postal code. |

## Product

Product dimension. Deliberately flat: Category and Subcategory stay as columns rather than snowflaked tables.

| Column | Type | Hidden | Description |
|---|---|---|---|
| `ProductKey` | int64 | yes | Surrogate key. |
| `SKU` | string |  | Stock keeping unit code. |
| `Product` | string |  | Product name. |
| `Standard Cost` | double |  | Standard cost per unit. |
| `Color` | string |  | Product colour. |
| `List Price` | double |  | Catalogue price per unit. |
| `Model` | string |  | Product model name. |
| `Subcategory` | string |  | Product subcategory. |
| `Category` | string |  | Product category. |

## SalesTerritory

Sales territory dimension. Column names corrected to remove trailing spaces.

| Column | Type | Hidden | Description |
|---|---|---|---|
| `SalesTerritoryKey` | int64 | yes | Surrogate key. |
| `SalesTerritory` | string |  | Territory name, for example Northwest. |
| `SalesCountry` | string |  | Country the territory sits in. |
| `SalesRegion` | string |  | Region grouping, for example North America. |

## Date

Date dimension generated in Power Query. Marked as a date table. Range is derived from the Sales fact.

| Column | Type | Hidden | Description |
|---|---|---|---|
| `DateKey` | int64 | yes | Integer date key in yyyymmdd form. Joins to Sales on OrderDateKey. |
| `Date` | dateTime |  | Calendar date. Primary key of the date table. |
| `Quarter` | string |  | Calendar quarter, Q1 to Q4. Calendar, not fiscal. |
| `MonthKey` | int64 | yes | Integer month key in yyyymm form. |
| `Year` | calculated |  | Calendar year. |
| `Month` | calculated |  | Short month name, sorted by MonthNumber. |
| `MonthNumber` | calculated | yes | Month number 1 to 12. Sort column for Month. |
| `Start of Month` | calculated |  | First day of the month. Used by the sparkline measures. |
| `Day Of Week Number` | calculated | yes | Day of week 1 to 7, Monday first. Sort column for Day Of Week Name. |
| `Day Of Week Name` | calculated |  | Day name, sorted by Day Of Week Number. |
| `Week Of Year` | calculated |  | ISO-style week number, Monday first. |
