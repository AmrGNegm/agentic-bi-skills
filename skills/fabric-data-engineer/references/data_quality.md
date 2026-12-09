# Data Quality Reference

## Standard DQ Check Suite

```python
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from dataclasses import dataclass, field
from typing import List
import logging

logger = logging.getLogger(__name__)

@dataclass
class DQResult:
    table: str
    check: str
    column: str
    status: str  # PASS / WARN / FAIL
    value: float
    threshold: float = None
    message: str = ""

def check_nulls(df: DataFrame, table: str, required_cols: list, warn_threshold=0.05) -> List[DQResult]:
    results = []
    total = df.count()
    for col in required_cols:
        null_count = df.filter(F.col(col).isNull()).count()
        rate = null_count / total if total > 0 else 0
        status = "PASS" if rate == 0 else ("WARN" if rate <= warn_threshold else "FAIL")
        results.append(DQResult(table, "null_check", col, status, rate, warn_threshold,
                                f"{null_count}/{total} nulls ({rate:.1%})"))
    return results

def check_duplicates(df: DataFrame, table: str, business_keys: list) -> DQResult:
    total = df.count()
    distinct = df.dropDuplicates(business_keys).count()
    dupes = total - distinct
    status = "PASS" if dupes == 0 else "FAIL"
    return DQResult(table, "duplicate_check", str(business_keys), status, dupes, 0,
                    f"{dupes} duplicate rows on keys {business_keys}")

def check_referential_integrity(df_fact: DataFrame, df_dim: DataFrame, 
                                 fact_key: str, dim_key: str, table: str) -> DQResult:
    orphans = df_fact.join(df_dim, df_fact[fact_key] == df_dim[dim_key], "left_anti").count()
    status = "PASS" if orphans == 0 else "FAIL"
    return DQResult(table, "ref_integrity", fact_key, status, orphans, 0,
                    f"{orphans} orphaned records (no match in dimension)")

def check_date_range(df: DataFrame, table: str, date_col: str, 
                     expected_min: str, expected_max: str) -> List[DQResult]:
    results = []
    stats = df.agg(F.min(date_col).alias("min_dt"), F.max(date_col).alias("max_dt")).collect()[0]
    for bound, expected, actual in [("min", expected_min, str(stats["min_dt"])),
                                     ("max", expected_max, str(stats["max_dt"]))]:
        status = "PASS" if actual >= expected else "WARN"
        results.append(DQResult(table, f"date_{bound}", date_col, status, 0, 0,
                                f"{bound}: expected {expected}, got {actual}"))
    return results

def run_all_dq(df: DataFrame, table: str, config: dict) -> List[DQResult]:
    """
    config = {
        "required_cols": ["id", "date"],
        "business_keys": ["id"],
        "date_col": "transaction_date",
        "expected_min": "2024-01-01",
        "expected_max": "2024-12-31"
    }
    """
    results = []
    results += check_nulls(df, table, config.get("required_cols", []))
    results.append(check_duplicates(df, table, config.get("business_keys", [])))
    if config.get("date_col"):
        results += check_date_range(df, table, config["date_col"],
                                    config.get("expected_min",""), config.get("expected_max",""))
    
    # Log summary
    for r in results:
        log_fn = logger.info if r.status == "PASS" else (logger.warning if r.status == "WARN" else logger.error)
        log_fn(f"[DQ] {r.status} | {r.check} | {r.column} | {r.message}")
    
    fails = [r for r in results if r.status == "FAIL"]
    if fails:
        raise ValueError(f"DQ FAILED: {len(fails)} check(s) failed. Review logs above.")
    
    return results
```

## Great Expectations Integration (Optional)

```python
# Install in Fabric notebook: %pip install great_expectations
import great_expectations as gx
from great_expectations.dataset import SparkDFDataset

def run_ge_suite(df: DataFrame, suite_name: str):
    ge_df = SparkDFDataset(df)
    
    ge_df.expect_column_values_to_not_be_null("id")
    ge_df.expect_column_values_to_be_unique("id")
    ge_df.expect_column_values_to_be_between("amount", min_value=0)
    ge_df.expect_column_values_to_match_strftime_format("transaction_date", "%Y-%m-%d")
    
    result = ge_df.validate()
    if not result["success"]:
        failed = [r for r in result["results"] if not r["success"]]
        raise ValueError(f"GE validation failed: {len(failed)} expectations not met.")
    
    return result
```

## Schema Drift Detection

```python
def detect_schema_drift(df_new: DataFrame, expected_schema: StructType) -> dict:
    expected_cols = {f.name: f.dataType for f in expected_schema.fields}
    actual_cols   = {f.name: f.dataType for f in df_new.schema.fields}
    
    added   = set(actual_cols) - set(expected_cols)
    removed = set(expected_cols) - set(actual_cols)
    changed = {c for c in expected_cols & actual_cols if str(expected_cols[c]) != str(actual_cols[c])}
    
    drift = {"added": list(added), "removed": list(removed), "type_changed": list(changed)}
    
    if removed or changed:
        raise ValueError(f"Breaking schema drift detected: {drift}")
    if added:
        logger.warning(f"New columns detected (non-breaking): {added}")
    
    return drift
```
