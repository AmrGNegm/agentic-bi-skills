# Migration to Microsoft Fabric Reference

## Phase 1 — Assessment

### Source Inventory Template
| Source System | Type | Tables/Objects | Avg Daily Volume | SLA | Owner |
|--------------|------|---------------|-----------------|-----|-------|
| SQL Server | OLTP DB | 45 tables | 500K rows | < 2hr | Finance |
| SSIS Packages | ETL | 12 packages | N/A | Daily 2AM | IT |
| Flat Files | CSV/XLS | 8 feeds | 50K rows | Daily | Ops |

### SSIS → Fabric Mapping
| SSIS Component | Fabric Equivalent |
|---------------|------------------|
| OLE DB Source | `spark.read.jdbc()` |
| Flat File Source | `spark.read.csv/parquet/excel()` |
| Derived Column | `df.withColumn()` |
| Conditional Split | `df.filter()` + separate writes |
| Lookup | `df.join(broadcast(lookup_df))` |
| Aggregate | `df.groupBy().agg()` |
| OLE DB Destination | `df.write.format("delta").saveAsTable()` |
| Execute SQL Task | `spark.sql(...)` |
| Data Flow | PySpark notebook |
| Control Flow | Fabric Data Pipeline |
| Package Parameters | Fabric Pipeline Parameters → Notebook Parameters |

## Phase 2 — Migration Execution

### SQL Server Table → Delta Table
```python
jdbc_url = f"jdbc:sqlserver://{SERVER};databaseName={DB}"
props = {
    "user": mssparkutils.credentials.getSecret(KV_NAME, "sql-user"),
    "password": mssparkutils.credentials.getSecret(KV_NAME, "sql-password"),
    "driver": "com.microsoft.sqlserver.jdbc.SQLServerDriver"
}

# Full load
df = spark.read.jdbc(jdbc_url, TABLE_NAME, properties=props)

# Incremental (push-down predicate)
df = spark.read.jdbc(jdbc_url, TABLE_NAME,
                     column="UpdatedDate",
                     lowerBound=p_StartDate,
                     upperBound=p_EndDate,
                     numPartitions=8,
                     properties=props)
```

### Validation Query (Row Count Check)
```python
src_count  = spark.read.jdbc(jdbc_url, TABLE_NAME, properties=props).count()
dest_count = spark.table(TARGET_TABLE).count()
delta      = abs(src_count - dest_count)
logger.info(f"Source: {src_count} | Destination: {dest_count} | Delta: {delta}")
assert delta == 0, f"Row count mismatch! Delta = {delta}"
```

### Checksum Validation
```python
src_hash  = spark.read.jdbc(...).agg(F.sum(F.crc32(F.col("id").cast("string"))).alias("hash")).collect()[0]["hash"]
dest_hash = spark.table(TARGET_TABLE).agg(F.sum(F.crc32(F.col("id").cast("string"))).alias("hash")).collect()[0]["hash"]
assert src_hash == dest_hash, "Checksum mismatch between source and destination!"
```

## Phase 3 — Cutover Checklist
- [ ] All pipelines validated in dev/test environment
- [ ] Row counts match for all migrated tables
- [ ] Checksums validated on critical tables
- [ ] Incremental load tested for at least 3 days
- [ ] Power BI reports connected to new consumer layer
- [ ] Old pipelines paused (not deleted) for 2-week rollback window
- [ ] Monitoring & alerting configured on new pipelines
- [ ] Data owners signed off on sample data comparison
- [ ] Runbook for rollback documented and tested
