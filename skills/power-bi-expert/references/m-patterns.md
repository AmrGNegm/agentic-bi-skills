# Power Query / M Patterns Reference

## Query Folding Checklist

Query folding pushes transformation steps back to the source as native queries. Loss of folding = all data loaded into Power Query engine = slow refreshes.

### Operations that FOLD (SQL sources)
- `Table.SelectRows` (filter)
- `Table.SelectColumns` (column selection)
- `Table.RenameColumns`
- `Table.TransformColumnTypes` (most cases)
- `Table.Join` / `Table.NestedJoin` (when both sides fold)
- `Table.Group` (basic aggregations)
- `Table.Sort`

### Operations that BREAK folding
- `Table.Buffer`
- `List.Accumulate`
- Custom functions applied via `Table.AddColumn` with row-by-row logic
- `Table.Pivot` / `Table.Unpivot` (source-dependent)
- Any step referencing a non-foldable query

### How to verify folding
Right-click any step in Power Query Editor → "View Native Query". If grayed out, folding has broken at or before that step.

---

## Parameterization Templates

### Environment switching (Dev / Test / Prod)
```m
// Parameter: Environment (type text, allowed values: "Dev", "Test", "Prod")

let
    ServerMap = [
        Dev  = "dev-sql.company.com",
        Test = "test-sql.company.com",
        Prod = "prod-sql.company.com"
    ],
    Server = Record.Field( ServerMap, Environment ),
    Source = Sql.Database( Server, "SalesDB" )
in
    Source
```

### Date range parameters
```m
// Parameters: StartDate (type date), EndDate (type date)

let
    Source = Sql.Database( "server", "db" ),
    SalesTable = Source{[Schema="dbo", Item="Sales"]}[Data],
    Filtered = Table.SelectRows(
        SalesTable,
        each [OrderDate] >= StartDate and [OrderDate] <= EndDate
    )
in
    Filtered
```

---

## Common Transformation Patterns

### Unpivot month columns to rows
```m
let
    Source = Excel.Workbook( File.Contents( FilePath ), true ),
    Sheet = Source{[Item="Sales"]}[Data],
    Unpivoted = Table.UnpivotOtherColumns(
        Sheet,
        {"Product", "Region"},   -- columns to keep as-is
        "Month",                  -- new attribute column name
        "Sales Amount"            -- new value column name
    )
in
    Unpivoted
```

### Merge / lookup from another query
```m
let
    Source = FactSales,
    Merged = Table.NestedJoin(
        Source, {"ProductKey"},
        DimProduct, {"ProductKey"},
        "ProductDetails",
        JoinKind.LeftOuter
    ),
    Expanded = Table.ExpandTableColumn(
        Merged,
        "ProductDetails",
        {"ProductName", "Category"},
        {"ProductName", "Category"}
    )
in
    Expanded
```

### Conditional column (M equivalent of IF)
```m
Table.AddColumn(
    Source,
    "Size Category",
    each if [Revenue] >= 1000000 then "Large"
         else if [Revenue] >= 100000 then "Medium"
         else "Small",
    type text
)
```

### Dynamic column type assignment
```m
let
    TypeMap = {
        {"OrderDate",    type date},
        {"ShipDate",     type date},
        {"Quantity",     Int64.Type},
        {"UnitPrice",    type number},
        {"CustomerName", type text}
    },
    Typed = Table.TransformColumnTypes( Source, TypeMap )
in
    Typed
```

---

## Performance Patterns

### Filter early — always before joins
```m
// GOOD: filter before join
let
    Source    = Sql.Database( "server", "db" ),
    Sales     = Source{[Schema="dbo", Item="Sales"]}[Data],
    Filtered  = Table.SelectRows( Sales, each [Year] = 2024 ),   // filter first
    Joined    = Table.NestedJoin( Filtered, {"ProductKey"}, DimProduct, {"ProductKey"}, "Prod", JoinKind.LeftOuter )
in
    Joined

// BAD: join first, then filter (loads all rows before filtering)
```

### Buffer a small lookup table to avoid re-evaluation
```m
// Only buffer small, static reference tables
let
    Source   = Excel.Workbook( File.Contents( LookupPath ), true ),
    Sheet    = Source{[Item="Lookup"]}[Data],
    Buffered = Table.Buffer( Sheet )   // OK for small static tables
in
    Buffered
```

### Disable load for intermediate queries
- In Power Query Editor: right-click query → uncheck "Enable Load"
- Keeps intermediate staging queries out of the model
- Reduces model size and refresh time

---

## Error Handling Patterns

### Safe type conversion (avoid refresh failures)
```m
Table.TransformColumns(
    Source,
    {{"Amount", each try Number.From(_) otherwise null, type number}}
)
```

### Remove error rows
```m
Table.RemoveRowsWithErrors( Source, {"Amount", "OrderDate"} )
```

### Replace errors in specific columns
```m
Table.ReplaceErrorValues(
    Source,
    {{"Amount", 0}, {"Discount", null}}
)
```

---

## Date Table Generation in M

```m
let
    StartDate  = #date( 2018, 1, 1 ),
    EndDate    = Date.EndOfYear( DateTime.Date( DateTime.LocalNow() ) ),
    DayCount   = Duration.Days( EndDate - StartDate ) + 1,
    DateList   = List.Dates( StartDate, DayCount, #duration(1,0,0,0) ),
    DateTable  = Table.FromList( DateList, Splitter.SplitByNothing() ),
    Renamed    = Table.RenameColumns( DateTable, {{"Column1", "Date"}} ),
    Typed      = Table.TransformColumnTypes( Renamed, {{"Date", type date}} ),
    WithYear   = Table.AddColumn( Typed,   "Year",        each Date.Year([Date]),        Int64.Type ),
    WithMonth  = Table.AddColumn( WithYear, "MonthNumber", each Date.Month([Date]),       Int64.Type ),
    WithMName  = Table.AddColumn( WithMonth,"Month",       each Date.MonthName([Date]),   type text ),
    WithQtr    = Table.AddColumn( WithMName, "Quarter",    each "Q" & Text.From( Date.QuarterOfYear([Date]) ), type text ),
    WithWk     = Table.AddColumn( WithQtr,  "WeekNumber",  each Date.WeekOfYear([Date]),  Int64.Type ),
    WithDay    = Table.AddColumn( WithWk,   "DayOfWeek",   each Date.DayOfWeekName([Date]), type text ),
    WithIsWknd = Table.AddColumn( WithDay,  "IsWeekend",   each Date.DayOfWeek([Date]) >= 5, type logical )
in
    WithIsWknd
```

---

## Web / API Source Patterns

### Paginated REST API
```m
let
    GetPage = ( page as number ) =>
        let
            Url      = "https://api.example.com/data?page=" & Text.From(page) & "&pageSize=1000",
            Response = Json.Document( Web.Contents( Url ) ),
            Rows     = Response[data]
        in
            Rows,

    PageNumbers = { 1 .. 10 },   // adjust range or make dynamic
    AllPages    = List.Transform( PageNumbers, GetPage ),
    Combined    = List.Combine( AllPages ),
    AsTable     = Table.FromList( Combined, Splitter.SplitByNothing() ),
    Expanded    = Table.ExpandRecordColumn( AsTable, "Column1", {"id","name","value"} )
in
    Expanded
```
