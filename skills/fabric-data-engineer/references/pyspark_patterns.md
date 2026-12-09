# PySpark Patterns Reference

## Schema Enforcement (Always use in production)
```python
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType, DoubleType

SCHEMA = StructType([
    StructField("id", StringType(), nullable=False),
    StructField("amount", DoubleType(), nullable=True),
    StructField("transaction_date", TimestampType(), nullable=True),
])

df = spark.read.schema(SCHEMA).format("parquet").load(SRC_PATH)
```

## Deduplication
```python
from pyspark.sql import Window

def deduplicate(df: DataFrame, partition_keys: list, order_col: str = "_ingestion_ts") -> DataFrame:
    w = Window.partitionBy(*partition_keys).orderBy(F.col(order_col).desc())
    return (df.withColumn("_rn", F.row_number().over(w))
              .filter(F.col("_rn") == 1)
              .drop("_rn"))
```

## Window Functions
```python
# Running total
w_running = Window.partitionBy("customer_id").orderBy("transaction_date").rowsBetween(Window.unboundedPreceding, 0)
df = df.withColumn("running_total", F.sum("amount").over(w_running))

# Lag/Lead
df = df.withColumn("prev_amount", F.lag("amount", 1).over(Window.partitionBy("customer_id").orderBy("transaction_date")))

# Rank
df = df.withColumn("rank", F.dense_rank().over(Window.partitionBy("category").orderBy(F.col("score").desc())))
```

## SCD Type 2
```python
def apply_scd2(spark, df_new: DataFrame, target_table: str, business_keys: list, tracked_cols: list):
    """
    Applies SCD Type 2 logic to a Delta table.
    Closes existing records and inserts new versions when tracked columns change.
    """
    from delta.tables import DeltaTable
    
    delta = DeltaTable.forName(spark, target_table)
    
    merge_condition = " AND ".join([f"t.{k} = s.{k}" for k in business_keys])
    change_condition = " OR ".join([f"t.{c} <> s.{c}" for c in tracked_cols])
    
    staged = (df_new
              .withColumn("_effective_from", F.current_date())
              .withColumn("_effective_to", F.lit("9999-12-31").cast("date"))
              .withColumn("_is_current", F.lit(True)))
    
    # Step 1: Expire changed records
    (delta.alias("t")
     .merge(staged.alias("s"), f"{merge_condition} AND t._is_current = true AND ({change_condition})")
     .whenMatchedUpdate(set={
         "_effective_to": "current_date()",
         "_is_current": "false"
     })
     .execute())
    
    # Step 2: Insert new versions
    (delta.alias("t")
     .merge(staged.alias("s"), f"{merge_condition} AND t._is_current = true")
     .whenNotMatchedInsertAll()
     .execute())
```

## Z-Ordering (Consumer & Structured Layer)
```python
spark.sql(f"""
    OPTIMIZE {TABLE_NAME}
    ZORDER BY (date_key, customer_id)
""")
```

## Vacuum (run after optimize, retain 7 days)
```python
spark.sql(f"VACUUM {TABLE_NAME} RETAIN 168 HOURS")
```

## Schema Merge on Write
```python
df.write.format("delta") \
    .mode("append") \
    .option("mergeSchema", "true") \
    .option("compression", "snappy") \
    .partitionBy("year", "month") \
    .saveAsTable(TABLE_NAME)
```

## Handling Nested JSON
```python
from pyspark.sql.functions import explode, col

# Explode array
df_flat = df.withColumn("item", explode(col("items"))).select("id", "item.*")

# Flatten struct
def flatten_struct(df: DataFrame) -> DataFrame:
    flat_cols = []
    for field in df.schema.fields:
        if isinstance(field.dataType, StructType):
            for nested in field.dataType.fields:
                flat_cols.append(F.col(f"{field.name}.{nested.name}").alias(f"{field.name}_{nested.name}"))
        else:
            flat_cols.append(F.col(field.name))
    return df.select(flat_cols)
```

## Broadcast Join (small lookup tables)
```python
from pyspark.sql.functions import broadcast

df_result = df_large.join(broadcast(df_small), on="key_col", how="left")
```

## Performance Tips
- `spark.conf.set("spark.sql.adaptive.enabled", "true")` — enable AQE
- `.cache()` / `.persist()` only when a DataFrame is reused 2+ times
- Avoid `.count()` in loops — collect stats once
- Use `spark.sql()` for complex multi-step logic — optimizer handles it better
- Filter as early as possible (predicate pushdown)
