# Measures

All 46 measures live in the `Measure Table`, a table with no columns whose only job is to hold measures. They are grouped by display folder, which is how they appear in the Power BI field list.

This file replaces the old flat `Measures.txt`. It is generated from the TMDL definition, so it cannot drift from the model.

## Contents

- [Sales Performance](#sales-performance) (10)
- [Profit Metrics](#profit-metrics) (4)
- [Order Metrics](#order-metrics) (5)
- [Customer Overview](#customer-overview) (14)
- [Customer Revenue](#customer-revenue) (4)
- [Min Max Markers](#min-max-markers) (4)
- [Top Entities](#top-entities) (2)
- [Other](#other) (3)

## The base measures

Three measures carry everything else. Read these first.

| Measure | Definition | Why it matters |
|---|---|---|
| `Total Sales` | `SUM ( Sales[Sales Amount] )` | Every revenue figure resolves to this. |
| `Total Profit` | `SUM ( Sales[Sales Amount] ) - SUM ( Sales[Total Product Cost] )` | Base for both margin measures. |
| `Order Count` | `COUNTROWS ( Sales )` | Counts order lines, not distinct orders. |

Time intelligence is layered on top with a consistent naming pattern. For a metric `X` you will find `X`, `X LY`, `X` Δ `LY` and `X` Δ `LY Icon`. The `Icon` variants return an arrow glyph for KPI cards and carry no analytical meaning.

## The sparkline pattern

Four measures (`Total Sales Sparkline`, `Order Count Sparkline`, `Active Customers Sparkline`, `Orders per Customer Sparkline`) build an inline SVG line chart and return it as a data URI. Each is tagged `dataCategory: ImageUrl` so Power BI renders it as an image inside a table or card.

They all follow the same six steps:

1. Build a month grain table with `SUMMARIZE ( 'Date', 'Date'[Start of Month] )` and attach the metric with `ADDCOLUMNS`.
2. Find the x and y bounds with `MINX` and `MAXX`.
3. Guard against a zero range, so a single data point does not divide by zero.
4. Project each month onto a fixed pixel canvas.
5. Flatten the points into an SVG `polyline` with `CONCATENATEX`.
6. Wrap the path in an `<svg>` string with a gradient fill.

The four are near-identical by design. They differ only in the metric they plot and the canvas size. Refactoring them into one parameterised measure is possible with a calculation group, but that would trade readability for reuse in a model this size.

## Sales Performance

### `Avg Week Sales`

Mean weekly revenue over the weeks in the current filter context.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
AVERAGEX ( VALUES ( 'Date'[Week Of Year] ), [Total Sales] )
```

### `Highest Performing Month`

Name of the month with the highest revenue in the current filter context.

```dax
VAR SummaryTable =
    SUMMARIZE(
        'Date',
        'Date'[Month],
        "MonthlySales", CALCULATE(SUM('Sales'[Sales Amount]))
    )
VAR TopMonth =
    TOPN(1, SummaryTable, [MonthlySales], DESC)
RETURN
    SELECTCOLUMNS(TopMonth, "TopMonth", 'Date'[Month])
```

### `Highest Performing Month LY`

Name of the highest revenue month in the prior year period.

```dax
VAR LastYearTable =
    CALCULATETABLE(
        SUMMARIZE(
            'Date',
            'Date'[Month],
            "MonthlySales", CALCULATE(SUM('Sales'[Sales Amount]))
        ),
        SAMEPERIODLASTYEAR('Date'[Date])
    )
VAR TopMonth =
    TOPN(1, LastYearTable, [MonthlySales], DESC)
RETURN
    SELECTCOLUMNS(TopMonth, "TopMonth", 'Date'[Month])
```

### `Sales Growth %`

Year over year revenue growth. Blank when there is no prior year to compare against.

Format string: `0.0%;-0.0%;0.0%`

```dax
DIVIDE ( [Total Sales] - [Total Sales LY], [Total Sales LY] )
```

### `Sales Growth Δ LY`

Change in the growth rate itself: this year's growth rate minus last year's. Second derivative, not a revenue delta.

Format string: `0.0%;-0.0%;0.0%`

```dax
[Sales Growth %]
    - CALCULATE ( [Sales Growth %], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

### `Sales Growth Δ LY Icon`

Up or down arrow glyph for the Sales Growth delta KPI card. Presentation only.

```dax
IF (
    [Sales Growth Δ LY] >= 0,
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▲",
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▼"
)
```

### `Total Sales`

Net revenue across both sales channels. Base measure for everything in Sales Performance.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
SUM ( Sales[Sales Amount] )
```

### `Total Sales LY`

Total Sales shifted back one year using SAMEPERIODLASTYEAR.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

### `Total Sales Sparkline`

Inline SVG sparkline of Total Sales by month, returned as an image URL. See docs/measures.md for the shared sparkline pattern.

```dax
VAR LineColour = "#118DFF"
VAR FillTopColour = "#118DFF"
VAR FillBottomColour = "transparent"
VAR Defs = "<defs>
    <linearGradient id='grad' x1='0' y1='0' x2='0' y2='1'>
        <stop offset='0%' stop-color='" & FillTopColour & "' stop-opacity='0.9'/>
        <stop offset='40%' stop-color='" & FillTopColour & "' stop-opacity='0.5'/>
        <stop offset='100%' stop-color='" & FillBottomColour & "' stop-opacity='0.05'/>
    </linearGradient>
</defs>" -- Get distinct month list with alias
VAR MonthList =
    ADDCOLUMNS (
        SUMMARIZE ( 'Date', 'Date'[Start of Month] ),
        "Sales", CALCULATE ( [Total Sales] )
    ) -- Axis boundaries
VAR XMin =
    MINX ( MonthList, 'Date'[Start of Month] )
VAR XMax =
    MAXX ( MonthList, 'Date'[Start of Month] )
VAR XRange =
    DATEDIFF ( XMin, XMax, DAY )
VAR XFactor =
    IF ( XRange = 0, 1, XRange )
VAR YMin =
    MINX ( MonthList, [Sales] )
VAR YMax =
    MAXX ( MonthList, [Sales] )
VAR YRange = YMax - YMin
VAR YFactor =
    IF ( YRange = 0, 1, YRange ) -- Create sparkline points
VAR SparklineTable =
    ADDCOLUMNS (
        MonthList,
        "X", INT ( 160 * DIVIDE ( DATEDIFF ( XMin, 'Date'[Start of Month], DAY ), XFactor ) ),
        "Y",
            INT ( 100 * DIVIDE ( [Sales] - YMin, YFactor ) )
    ) -- Build path string
VAR Lines =
    CONCATENATEX (
        SparklineTable,
        [X] & "," & 100 - [Y],
        " ",
        'Date'[Start of Month]
    ) -- Final point (latest month)
VAR LastSparkX =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [X] )
VAR LastSparkY =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [Y] ) -- SVG output
VAR SVGImage = "data:image/svg+xml;utf8," & "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 180 180'>" & Defs & "<g transform='translate(10,40)'>" & // centers 160x100 inside 180x180
"<polyline fill='url(#grad)' fill-opacity='0.3' stroke='transparent' stroke-width='0' points='0 100 " & Lines & " 160 115 Z'/>" & "<polyline fill='transparent' stroke='" & LineColour & "' stroke-linecap='round' stroke-linejoin='round' stroke-width='2' points='" & Lines & "'/>" & "</g>" & "</svg>"
RETURN
    SVGImage
```

### `YoY Growth % LY`

Growth rate achieved in the prior year period, for comparison against the current growth rate.

Format string: `0%;-0%;0%`

```dax
VAR CurrSalesLY =
    CALCULATE(
        SUM(Sales[Sales Amount]),
        SAMEPERIODLASTYEAR('Date'[Date])
    )
VAR PrevSalesLY =
    CALCULATE(
        SUM(Sales[Sales Amount]),
        SAMEPERIODLASTYEAR(
            SAMEPERIODLASTYEAR('Date'[Date])
        )
    )
RETURN
    DIVIDE(CurrSalesLY - PrevSalesLY, PrevSalesLY)
```

## Profit Metrics

### `Profit Margin %`

Total Profit as a share of Total Sales.

Format string: `0%;-0%;0%`

```dax
DIVIDE ( [Total Profit], [Total Sales] )
```

### `Total Profit`

Revenue minus cost of goods sold.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
SUM ( Sales[Sales Amount] ) - SUM ( Sales[Total Product Cost] )
```

### `Total Profit Δ LY`

Absolute change in profit versus the same period last year.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
[Total Profit]
    - CALCULATE ( [Total Profit], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

### `Total Profit Δ LY Icon`

Up or down arrow glyph for the profit delta KPI card. Presentation only.

```dax
IF (
    [Total Profit Δ LY] >= 0,
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▲",
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▼"
)
```

## Order Metrics

### `Average Order Value`

Mean revenue per order line.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
[Total Sales] / [Order Count]
```

### `Order Count`

Number of sales order lines. Counts rows in the Sales fact, not distinct orders.

Format string: `0`

```dax
COUNTROWS ( Sales )
```

### `Order Count Sparkline`

Inline SVG sparkline of Order Count by month. See docs/measures.md.

```dax
VAR LineColour = "#118DFF"
VAR FillTopColour = "#118DFF"
VAR FillBottomColour = "transparent"
VAR Defs = "<defs>
    <linearGradient id='grad' x1='0' y1='0' x2='0' y2='1'>
        <stop offset='0%' stop-color='" & FillTopColour & "' stop-opacity='0.9'/>
        <stop offset='40%' stop-color='" & FillTopColour & "' stop-opacity='0.5'/>
        <stop offset='100%' stop-color='" & FillBottomColour & "' stop-opacity='0.05'/>
    </linearGradient>
</defs>" -- Get distinct month list with alias
VAR MonthList =
    ADDCOLUMNS (
        SUMMARIZE ( 'Date', 'Date'[Start of Month] ),
        "Sales", CALCULATE ( [Order Count] )
    ) -- Axis boundaries
VAR XMin =
    MINX ( MonthList, 'Date'[Start of Month] )
VAR XMax =
    MAXX ( MonthList, 'Date'[Start of Month] )
VAR XRange =
    DATEDIFF ( XMin, XMax, DAY )
VAR XFactor =
    IF ( XRange = 0, 1, XRange )
VAR YMin =
    MINX ( MonthList, [Sales] )
VAR YMax =
    MAXX ( MonthList, [Sales] )
VAR YRange = YMax - YMin
VAR YFactor =
    IF ( YRange = 0, 1, YRange ) -- Create sparkline points
VAR SparklineTable =
    ADDCOLUMNS (
        MonthList,
        "X", INT ( 150 * DIVIDE ( DATEDIFF ( XMin, 'Date'[Start of Month], DAY ), XFactor ) ),
        "Y",
            INT ( 50 * DIVIDE ( [Sales] - YMin, YFactor ) )
    ) -- Build path string
VAR Lines =
    CONCATENATEX (
        SparklineTable,
        [X] & "," & 50 - [Y],
        " ",
        'Date'[Start of Month]
    ) -- Final point (latest month)
VAR LastSparkX =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [X] )
VAR LastSparkY =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [Y] ) -- SVG output
VAR SVGImage = "data:image/svg+xml;utf8," & "<svg xmlns='http://www.w3.org/2000/svg' viewBox='-7 -7 164 64'>" & Defs & "<polyline fill='url(#grad)' fill-opacity='0.3' stroke='transparent' stroke-width='0' points='0 50 " & Lines & " 150 65 Z'/>" & "<polyline fill='transparent' stroke='" & LineColour & "' stroke-linecap='round' stroke-linejoin='round' stroke-width='2' points='" & Lines & "'/>" & "</svg>" -- no circle here
RETURN
    SVGImage
```

### `Orders per Customer`

Mean number of order lines per active customer.

Format string: `0.0`

```dax
DIVIDE ( [Order Count], [Active Customers] )
```

### `Orders per Customer Sparkline`

Inline SVG sparkline of Orders per Customer by month. See docs/measures.md.

```dax
VAR LineColour = "#118DFF"
VAR FillTopColour = "#118DFF"
VAR FillBottomColour = "transparent"
VAR Defs = "<defs>
    <linearGradient id='grad' x1='0' y1='0' x2='0' y2='1'>
        <stop offset='0%' stop-color='" & FillTopColour & "' stop-opacity='0.9'/>
        <stop offset='40%' stop-color='" & FillTopColour & "' stop-opacity='0.5'/>
        <stop offset='100%' stop-color='" & FillBottomColour & "' stop-opacity='0.05'/>
    </linearGradient>
</defs>" -- Get distinct month list with alias
VAR MonthList =
    ADDCOLUMNS (
        SUMMARIZE ( 'Date', 'Date'[Start of Month] ),
        "Sales", CALCULATE ( [Orders per Customer] )
    ) -- Axis boundaries
VAR XMin =
    MINX ( MonthList, 'Date'[Start of Month] )
VAR XMax =
    MAXX ( MonthList, 'Date'[Start of Month] )
VAR XRange =
    DATEDIFF ( XMin, XMax, DAY )
VAR XFactor =
    IF ( XRange = 0, 1, XRange )
VAR YMin =
    MINX ( MonthList, [Sales] )
VAR YMax =
    MAXX ( MonthList, [Sales] )
VAR YRange = YMax - YMin
VAR YFactor =
    IF ( YRange = 0, 1, YRange ) -- Create sparkline points
VAR SparklineTable =
    ADDCOLUMNS (
        MonthList,
        "X", INT ( 150 * DIVIDE ( DATEDIFF ( XMin, 'Date'[Start of Month], DAY ), XFactor ) ),
        "Y",
            INT ( 50 * DIVIDE ( [Sales] - YMin, YFactor ) )
    ) -- Build path string
VAR Lines =
    CONCATENATEX (
        SparklineTable,
        [X] & "," & 50 - [Y],
        " ",
        'Date'[Start of Month]
    ) -- Final point (latest month)
VAR LastSparkX =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [X] )
VAR LastSparkY =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [Y] ) -- SVG output
VAR SVGImage = "data:image/svg+xml;utf8," & "<svg xmlns='http://www.w3.org/2000/svg' viewBox='-7 -7 164 64'>" & Defs & "<polyline fill='url(#grad)' fill-opacity='0.3' stroke='transparent' stroke-width='0' points='0 50 " & Lines & " 150 65 Z'/>" & "<polyline fill='transparent' stroke='" & LineColour & "' stroke-linecap='round' stroke-linejoin='round' stroke-width='2' points='" & Lines & "'/>" & "</svg>" -- no circle here
RETURN
    SVGImage
```

## Customer Overview

### `Active Customers`

Distinct customers with at least one order in the current filter context. Excludes the -1 unknown member used by Reseller sales.

Format string: `0`

```dax
CALCULATE (
    DISTINCTCOUNT ( 'Sales'[CustomerKey] ),
    'Sales'[CustomerKey] <> -1
)
```

### `Active Customers Sparkline`

Inline SVG sparkline of Active Customers by month. See docs/measures.md.

```dax
VAR LineColour = "#118DFF"
VAR FillTopColour = "#118DFF"
VAR FillBottomColour = "transparent"
VAR Defs = "<defs>
    <linearGradient id='grad' x1='0' y1='0' x2='0' y2='1'>
        <stop offset='0%' stop-color='" & FillTopColour & "' stop-opacity='0.9'/>
        <stop offset='40%' stop-color='" & FillTopColour & "' stop-opacity='0.5'/>
        <stop offset='100%' stop-color='" & FillBottomColour & "' stop-opacity='0.05'/>
    </linearGradient>
</defs>" -- Get distinct month list with alias
VAR MonthList =
    ADDCOLUMNS (
        SUMMARIZE ( 'Date', 'Date'[Start of Month] ),
        "Sales", CALCULATE ( [Active Customers] )
    ) -- Axis boundaries
VAR XMin =
    MINX ( MonthList, 'Date'[Start of Month] )
VAR XMax =
    MAXX ( MonthList, 'Date'[Start of Month] )
VAR XRange =
    DATEDIFF ( XMin, XMax, DAY )
VAR XFactor =
    IF ( XRange = 0, 1, XRange )
VAR YMin =
    MINX ( MonthList, [Sales] )
VAR YMax =
    MAXX ( MonthList, [Sales] )
VAR YRange = YMax - YMin
VAR YFactor =
    IF ( YRange = 0, 1, YRange ) -- Create sparkline points
VAR SparklineTable =
    ADDCOLUMNS (
        MonthList,
        "X", INT ( 150 * DIVIDE ( DATEDIFF ( XMin, 'Date'[Start of Month], DAY ), XFactor ) ),
        "Y",
            INT ( 50 * DIVIDE ( [Sales] - YMin, YFactor ) )
    ) -- Build path string
VAR Lines =
    CONCATENATEX (
        SparklineTable,
        [X] & "," & 50 - [Y],
        " ",
        'Date'[Start of Month]
    ) -- Final point (latest month)
VAR LastSparkX =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [X] )
VAR LastSparkY =
    MAXX ( FILTER ( SparklineTable, 'Date'[Start of Month] = XMax ), [Y] ) -- SVG output
VAR SVGImage = "data:image/svg+xml;utf8," & "<svg xmlns='http://www.w3.org/2000/svg' viewBox='-7 -7 164 64'>" & Defs & "<polyline fill='url(#grad)' fill-opacity='0.3' stroke='transparent' stroke-width='0' points='0 50 " & Lines & " 150 65 Z'/>" & "<polyline fill='transparent' stroke='" & LineColour & "' stroke-linecap='round' stroke-linejoin='round' stroke-width='2' points='" & Lines & "'/>" & "</svg>"
RETURN
    SVGImage
```

### `Customer Count`

Distinct customers in the Customer dimension. Excludes the -1 unknown member.

Format string: `0`

```dax
CALCULATE (
    DISTINCTCOUNT ( 'Customer'[CustomerKey] ),
    'Customer'[CustomerKey] <> -1
)
```

### `Customer Share %`

Customer Count in context as a share of all customers.

Format string: `0.0%;-0.0%;0.0%`

```dax
DIVIDE ( [Customer Count], CALCULATE ( [Customer Count], ALL ( 'Customer' ) ) )
```

### `Is Max Age Group by Customer Count`

Flag returning 1 for the age group with the most customers. Used for conditional formatting.

Format string: `0`

```dax
IF (
    [Customer Count]
        = CALCULATE (
            MAXX ( VALUES ( Customer[Age Group] ), [Customer Count] ),
            ALLSELECTED ( Customer[Age Group] )
        ),
    1,
    0
)
```

### `Is Top Customer`

Flag returning 1 for the highest revenue customer. Used for conditional formatting.

Format string: `0`

```dax
IF ( RANKX ( ALL ( Customer ), [Total Sales] ) = 1, 1, 0 )
```

### `New Customers`

Customers whose first ever order falls inside the current date filter. Counts the Customer dimension, not the fact, so a customer is new exactly once.

Format string: `0`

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

### `New Customers LY`

New Customers for the same period one year earlier.

Format string: `0`

```dax
VAR PrevStartDate =
    MINX ( DATEADD ( 'Date'[Date], -1, YEAR ), 'Date'[Date] )
VAR PrevEndDate =
    MAXX ( DATEADD ( 'Date'[Date], -1, YEAR ), 'Date'[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( 'Customer' ),
        FILTER (
            'Customer',
            'Customer'[CustomerKey] <> -1
                && 'Customer'[First Order Date] >= PrevStartDate
                && 'Customer'[First Order Date] <= PrevEndDate
        )
    )
```

### `New Customers Share %`

New Customers as a share of Active Customers.

Format string: `0%;-0%;0%`

```dax
DIVIDE ( [New Customers], [Active Customers] )
```

### `New Customers Δ LY`

Change in new customer acquisition versus the same period last year.

Format string: `0`

```dax
[New Customers] - [New Customers LY]
```

### `New Customers Δ LY Icon`

Up or down arrow glyph for the new customer KPI card. Presentation only.

```dax
IF (
    [New Customers Δ LY] >= 0,
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▲",
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▼"
)
```

### `Returning Customers`

Active Customers minus New Customers.

Format string: `0`

```dax
[Active Customers] - [New Customers]
```

### `Top Customer Sales`

Revenue of the single highest spending customer, ignoring the [Not Applicable] unknown member.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
CALCULATE (
    [Total Sales],
    TOPN (
        1,
        FILTER (
            VALUES ( Customer[Customer] ),
            Customer[Customer] <> "[Not Applicable]"
                && NOT ( ISBLANK ( Customer[Customer] ) )
        ),
        [Total Sales]
    )
)
```

### `Top Customer Share %`

Top customer revenue as a share of Total Sales. A concentration risk indicator.

Format string: `0.00%;-0.00%;0.00%`

```dax
DIVIDE ( [Top Customer Sales], [Total Sales] )
```

## Customer Revenue

### `Avg Revenue per Customer`

Total Sales divided by Active Customers.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
DIVIDE ( [Total Sales], [Active Customers] )
```

### `Avg Revenue per Customer LY`

Average revenue per customer for the same period last year.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
CALCULATE ( [Avg Revenue per Customer], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

### `Avg Revenue per Customer Δ LY`

Percentage change in average revenue per customer versus last year.

Format string: `0.00%;-0.00%;0.00%`

```dax
DIVIDE (
    [Avg Revenue per Customer] - [Avg Revenue per Customer LY],
    [Avg Revenue per Customer LY]
)
```

### `Avg Revenue per Customer Δ LY Icon`

Up or down arrow glyph for the revenue per customer KPI card. Presentation only.

```dax
IF (
    [Avg Revenue per Customer Δ LY] >= 0,
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▲",
    REPT (
        UNICHAR ( 8207 ) & UNICHAR ( 8207 )
            & UNICHAR ( 8206 )
            & UNICHAR ( 8206 ),
        2
    ) & "▼"
)
```

## Min Max Markers

### `Max Marker Sales`

Total Sales only for the highest selling week, blank otherwise. Drives the peak marker on the trend chart.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
VAR _Sales = [Total Sales]
VAR _MaxOverallSales =
    MAXX ( ALL ( 'Date'[Week Of Year] ), [Total Sales] )
RETURN
    IF ( _Sales = _MaxOverallSales, _MaxOverallSales, BLANK () )
```

### `Max Marker Sales 2`

Offset copy of Max Marker Sales used to position the peak data label above the marker.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
VAR _Sales = [Total Sales]
VAR _MaxOverallSales =
    MAXX ( ALL ( 'Date'[Week Of Year] ), [Total Sales] )
RETURN
    IF ( _Sales = _MaxOverallSales, _MaxOverallSales + 100000, BLANK () )
```

### `Min Marker Sales`

Total Sales only for the lowest selling week, blank otherwise. Drives the trough marker on the trend chart.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
VAR _Sales = [Total Sales]
VAR _MinOverallSales =
    MINX ( ALL ( 'Date'[Week Of Year] ), [Total Sales] )
RETURN
    IF ( _Sales = _MinOverallSales, _MinOverallSales, BLANK () )
```

### `Min Marker Sales 2`

Offset copy of Min Marker Sales used to position the trough data label below the marker.

Format string: `\$#,0.0;(\$#,0.0);\$#,0.0`

```dax
VAR _Sales = [Total Sales]
VAR _MinOverallSales =
    MINX ( ALL ( 'Date'[Week Of Year] ), [Total Sales] )
RETURN
    IF ( [Total Sales] = _MinOverallSales, _MinOverallSales - 100000, BLANK () )
```

## Top Entities

### `Top Product`

Name of the highest revenue product in the current filter context.

```dax
CALCULATE (
    SELECTEDVALUE ( 'Product'[Product] ),
    TOPN ( 1, VALUES ( 'Product'[Product] ), [Total Sales], DESC )
)
```

### `Top Region by Sales`

Name of the highest revenue sales region in the current filter context.

```dax
CALCULATE (
    SELECTEDVALUE (SalesTerritory[SalesRegion] ),
    TOPN (
        1,
        VALUES ( SalesTerritory[SalesRegion] ),
        [Total Sales],
        DESC
    )
)
```

## Other

### `Constant One`

Returns 1. Used as a fixed axis or bar length in layout visuals. Presentation only.

Format string: `0`

```dax
1
```

### `Empty Sparkline`

Blank SVG placeholder used to reserve sparkline space in table visuals. Presentation only.

```dax
"data:image/svg+xml;utf8," & "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 30'></svg>"
```

### `Placeholder Label`

Returns BLANK. Used to reserve a slot in a visual. Presentation only.

Format string: `0`

```dax
BLANK ()
```
