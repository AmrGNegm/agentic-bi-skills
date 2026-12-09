# Consumer Layer & Power BI Reference

## Star Schema Design Rules

### Fact Table Standards
```python
# Fact table columns pattern
fact_schema = StructType([
    StructField("fact_sk",          LongType(),      False),  # Surrogate key
    StructField("date_sk",          IntegerType(),   False),  # FK → dim_date
    StructField("customer_sk",      IntegerType(),   True),   # FK → dim_customer
    StructField("product_sk",       IntegerType(),   True),   # FK → dim_product
    # Measures (additive):
    StructField("amount",           DoubleType(),    True),
    StructField("quantity",         IntegerType(),   True),
    # Audit:
    StructField("_ingestion_ts",    TimestampType(), True),
    StructField("_batch_id",        StringType(),    True),
])
```

### Dimension Table Standards
```python
# Every dimension needs a surrogate key
dim_schema = StructType([
    StructField("customer_sk",      IntegerType(),   False),  # Surrogate key (PK)
    StructField("customer_id",      StringType(),    False),  # Natural/business key
    StructField("customer_name",    StringType(),    True),
    # SCD2 fields:
    StructField("_effective_from",  DateType(),      True),
    StructField("_effective_to",    DateType(),      True),
    StructField("_is_current",      BooleanType(),   True),
])
```

### Date Dimension Generator
```python
def generate_date_dim(spark, start_date: str, end_date: str) -> DataFrame:
    return (spark.sql(f"""
        SELECT
            CAST(DATE_FORMAT(d, 'yyyyMMdd') AS INT) AS date_sk,
            d                                        AS full_date,
            YEAR(d)                                  AS year,
            MONTH(d)                                 AS month,
            DAY(d)                                   AS day,
            QUARTER(d)                               AS quarter,
            DAYOFWEEK(d)                             AS day_of_week,
            DATE_FORMAT(d, 'EEEE')                   AS day_name,
            DATE_FORMAT(d, 'MMMM')                   AS month_name,
            CASE WHEN DAYOFWEEK(d) IN (1,7) THEN true ELSE false END AS is_weekend
        FROM (
            SELECT EXPLODE(SEQUENCE(DATE('{start_date}'), DATE('{end_date}'), INTERVAL 1 DAY)) AS d
        )
    """))
```

## DirectLake Optimization

### Table Framing for DirectLake
- Delta tables must be **v-ordered** (auto in Fabric)
- Partition by the primary filter column in Power BI (usually date)
- Avoid columns with very high cardinality as partition keys
- Use `OPTIMIZE` + `ZORDER BY` on the most-filtered columns weekly

```python
# Weekly maintenance job
spark.sql(f"OPTIMIZE {TABLE_NAME} ZORDER BY (date_sk, customer_sk)")
spark.sql(f"VACUUM {TABLE_NAME} RETAIN 168 HOURS")
```

### Column Naming Conventions for Power BI
- No spaces in column names (use underscores)
- Boolean columns: prefix with `is_` or `has_`
- Date columns: suffix with `_date` or `_dt`
- Amount/measure columns: include unit if ambiguous (`amount_sar`, `duration_minutes`)
- Foreign keys: suffix with `_sk` (surrogate) or `_id` (natural)

## Row-Level Security (RLS) at Consumer Layer

```python
# Add security column before writing
df_consumer = df.withColumn("security_group", 
    F.when(F.col("region") == "NORTH", F.lit("north_team"))
     .when(F.col("region") == "SOUTH", F.lit("south_team"))
     .otherwise(F.lit("all_access")))

# In Power BI, create a DAX RLS rule:
# [security_group] = USERPRINCIPALNAME() || [security_group] = "all_access"
```

## Pre-Aggregation Pattern (for large fact tables)

```python
# Daily summary table for dashboard KPIs (avoids heavy DirectLake scans)
df_summary = (df_fact
    .groupBy("date_sk", "customer_sk", "product_sk")
    .agg(
        F.sum("amount").alias("total_amount"),
        F.count("fact_sk").alias("transaction_count"),
        F.avg("amount").alias("avg_amount")
    ))

df_summary.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable("104_consumer.fact_daily_summary")
```

## Checklist Before Power BI Connection
- [ ] All dimension tables have surrogate keys
- [ ] Fact table foreign keys match dimension surrogate keys exactly (type match)
- [ ] Date dimension covers full range of fact dates
- [ ] No orphaned keys in fact tables (referential integrity check passed)
- [ ] Table is OPTIMIZED and VACUUMED
- [ ] Column names follow Power BI conventions (no spaces, no special chars)
- [ ] Delta table is in Fabric Lakehouse (not external storage)
- [ ] DirectLake dataset created and refreshed
