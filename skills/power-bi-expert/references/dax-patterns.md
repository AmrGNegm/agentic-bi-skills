# DAX Patterns Reference

## Time Intelligence Patterns

### YTD / QTD / MTD
```dax
Sales YTD =
CALCULATE( [Total Sales], DATESYTD( 'Date'[Date] ) )

Sales QTD =
CALCULATE( [Total Sales], DATESQTD( 'Date'[Date] ) )

Sales MTD =
CALCULATE( [Total Sales], DATESMTD( 'Date'[Date] ) )
```

### Fiscal Year YTD (e.g., fiscal year ends June 30)
```dax
Sales FYTD =
CALCULATE(
    [Total Sales],
    DATESYTD( 'Date'[Date], "06/30" )
)
```

### Prior Year Comparison
```dax
Sales PY =
CALCULATE( [Total Sales], SAMEPERIODLASTYEAR( 'Date'[Date] ) )

Sales YoY % =
VAR CurrentSales = [Total Sales]
VAR PriorSales = [Sales PY]
RETURN
    DIVIDE( CurrentSales - PriorSales, PriorSales )
```

### Rolling 12 Months
```dax
Sales Rolling 12M =
CALCULATE(
    [Total Sales],
    DATESINPERIOD(
        'Date'[Date],
        LASTDATE( 'Date'[Date] ),
        -12,
        MONTH
    )
)
```

### Custom Fiscal Calendar (when built-in functions don't fit)
```dax
Sales Custom FY =
VAR FYStart =
    CALCULATE(
        MIN( 'Date'[Date] ),
        'Date'[FiscalYear] = SELECTEDVALUE( 'Date'[FiscalYear] )
    )
VAR FYEnd =
    CALCULATE(
        MAX( 'Date'[Date] ),
        'Date'[FiscalYear] = SELECTEDVALUE( 'Date'[FiscalYear] )
    )
RETURN
    CALCULATE(
        [Total Sales],
        DATESBETWEEN( 'Date'[Date], FYStart, FYEnd )
    )
```

---

## Calculation Group Patterns

### Time Intelligence Switching (Calculation Group approach)
Calculation Item: "YTD"
```dax
CALCULATE(
    SELECTEDMEASURE(),
    DATESYTD( 'Date'[Date] )
)
```

Calculation Item: "PY"
```dax
CALCULATE(
    SELECTEDMEASURE(),
    SAMEPERIODLASTYEAR( 'Date'[Date] )
)
```

Calculation Item: "YoY %"
```dax
VAR Current = SELECTEDMEASURE()
VAR Prior =
    CALCULATE(
        SELECTEDMEASURE(),
        SAMEPERIODLASTYEAR( 'Date'[Date] )
    )
RETURN
    DIVIDE( Current - Prior, Prior )
```

### Format String Calculation Item (dynamic formatting)
```dax
-- Format String Expression for "YoY %" item
IF(
    ISSELECTEDMEASURE( [Sales Amount] ),
    "0.0%",
    "#,0"
)
```

---

## Row-Level Security Patterns

### Static RLS
```dax
-- In Role filter on DimRegion table:
[Region] = "North America"
```

### Dynamic RLS — UPN matching
```dax
-- In Role filter on DimEmployee table:
[Email] = USERPRINCIPALNAME()
```

### Dynamic RLS — Hierarchy (manager sees subordinates)
```dax
-- In Role filter on DimEmployee table:
[EmployeeKey] IN
    CALCULATETABLE(
        VALUES( DimEmployee[EmployeeKey] ),
        PATHCONTAINS(
            DimEmployee[ManagerPath],
            LOOKUPVALUE(
                DimEmployee[EmployeeKey],
                DimEmployee[Email],
                USERPRINCIPALNAME()
            )
        )
    )
```

---

## Filter Context Patterns

### Ignore slicer for a specific column
```dax
Sales All Regions =
CALCULATE(
    [Total Sales],
    REMOVEFILTERS( DimRegion[Region] )
)
```

### Apply filter without removing existing filters
```dax
Sales East Only =
CALCULATE(
    [Total Sales],
    KEEPFILTERS( DimRegion[Region] = "East" )
)
```

### Ratio to Total (% of Grand Total)
```dax
Sales % of Total =
DIVIDE(
    [Total Sales],
    CALCULATE( [Total Sales], REMOVEFILTERS( DimProduct ) )
)
```

### Ratio to Parent (% of Category Total)
```dax
Sales % of Category =
VAR CategorySales =
    CALCULATE(
        [Total Sales],
        REMOVEFILTERS( DimProduct[ProductName] )
    )
RETURN
    DIVIDE( [Total Sales], CategorySales )
```

---

## Semi-Additive Measures (Inventory, Balances)

### Last Balance (non-additive across time)
```dax
Closing Balance =
CALCULATE(
    LASTNONBLANK(
        'Date'[Date],
        CALCULATE( SUM( FactBalance[Balance] ) )
    )
)
```

### Opening Balance
```dax
Opening Balance =
CALCULATE(
    [Closing Balance],
    DATEADD( 'Date'[Date], -1, DAY )
)
```

---

## Advanced Patterns

### Segmentation / Banding
```dax
Customer Segment =
VAR CustomerSales = [Total Sales]
RETURN
    SWITCH(
        TRUE(),
        CustomerSales >= 100000, "Platinum",
        CustomerSales >= 50000,  "Gold",
        CustomerSales >= 10000,  "Silver",
        "Bronze"
    )
```

### Ranking with ties handled
```dax
Product Rank =
VAR CurrentSales = [Total Sales]
RETURN
    RANKX(
        ALLSELECTED( DimProduct[ProductName] ),
        [Total Sales],
        CurrentSales,
        DESC,
        DENSE
    )
```

### New vs. Returning Customers
```dax
New Customers =
VAR CurrentPeriodCustomers =
    VALUES( FactSales[CustomerKey] )
VAR PriorPeriodCustomers =
    CALCULATETABLE(
        VALUES( FactSales[CustomerKey] ),
        DATEADD( 'Date'[Date], -1, YEAR )
    )
RETURN
    COUNTROWS(
        EXCEPT( CurrentPeriodCustomers, PriorPeriodCustomers )
    )
```
