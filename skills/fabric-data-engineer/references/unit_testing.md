# Unit Testing Reference

## conftest.py — Shared Fixtures
```python
import pytest
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from datetime import date

@pytest.fixture(scope="session")
def spark():
    return (SparkSession.builder
            .master("local[2]")
            .appName("fabric-unit-tests")
            .config("spark.sql.shuffle.partitions", "2")
            .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
            .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
            .getOrCreate())

@pytest.fixture
def sample_transactions(spark):
    data = [
        ("T001", "C001", 150.0, "2024-01-15"),
        ("T002", "C002", 200.0, "2024-01-16"),
        ("T003", "C001", None,  "2024-01-17"),   # null amount
        ("T002", "C002", 200.0, "2024-01-16"),   # duplicate
    ]
    return spark.createDataFrame(data, ["transaction_id", "customer_id", "amount", "transaction_date"])
```

## test_transforms.py — Business Logic Tests
```python
from pyspark.sql import functions as F
import pytest

def test_deduplication_removes_duplicates(spark, sample_transactions):
    from your_module.transforms import deduplicate
    result = deduplicate(sample_transactions, ["transaction_id"])
    assert result.count() == 3  # T001, T002, T003

def test_null_amount_handled(spark, sample_transactions):
    from your_module.transforms import fill_null_amounts
    result = fill_null_amounts(sample_transactions, default_value=0.0)
    assert result.filter(F.col("amount").isNull()).count() == 0

def test_date_parsing(spark):
    from your_module.transforms import parse_dates
    data = [("2024-01-15",), ("2024-13-01",)]  # second is invalid
    df = spark.createDataFrame(data, ["date_str"])
    result = parse_dates(df, "date_str", "transaction_date")
    # Invalid dates should be null, not crash
    assert result.filter(F.col("transaction_date").isNull()).count() == 1

def test_audit_columns_added(spark, sample_transactions):
    from your_module.transforms import add_audit_columns
    result = add_audit_columns(sample_transactions, batch_id="2024-01-01_2024-01-31")
    assert "_ingestion_ts" in result.columns
    assert "_batch_id" in result.columns
    assert result.filter(F.col("_batch_id") == "2024-01-01_2024-01-31").count() == result.count()
```

## test_dq.py — Data Quality Tests
```python
def test_null_check_passes_clean_data(spark):
    from your_module.dq import check_nulls
    data = [("A", "2024-01-01"), ("B", "2024-01-02")]
    df = spark.createDataFrame(data, ["id", "date"])
    results = check_nulls(df, "test_table", ["id", "date"])
    assert all(r.status == "PASS" for r in results)

def test_null_check_fails_on_nulls(spark):
    from your_module.dq import check_nulls
    data = [("A", None), ("B", "2024-01-02")]
    df = spark.createDataFrame(data, ["id", "date"])
    results = check_nulls(df, "test_table", ["date"], warn_threshold=0.0)
    assert any(r.status == "FAIL" for r in results)

def test_duplicate_check_detects_dupes(spark, sample_transactions):
    from your_module.dq import check_duplicates
    result = check_duplicates(sample_transactions, "test_table", ["transaction_id"])
    assert result.status == "FAIL"
    assert result.value == 1  # one duplicate

def test_schema_drift_raises_on_removed_column(spark):
    from pyspark.sql.types import StructType, StructField, StringType
    from your_module.dq import detect_schema_drift
    expected = StructType([StructField("id", StringType()), StructField("name", StringType())])
    data = [("A",)]
    df = spark.createDataFrame(data, ["id"])  # "name" is missing
    with pytest.raises(ValueError, match="Breaking schema drift"):
        detect_schema_drift(df, expected)
```

## test_schema.py — Schema Enforcement Tests
```python
def test_schema_mismatch_raises(spark):
    from pyspark.sql.types import StructType, StructField, IntegerType
    from your_module.schema import enforce_schema
    
    expected = StructType([StructField("amount", IntegerType())])
    data = [("not_a_number",)]
    df = spark.createDataFrame(data, ["amount"])
    
    with pytest.raises(Exception):
        enforce_schema(df, expected).collect()
```

## Running Tests in Fabric

In a Fabric notebook:
```python
# Install pytest if needed
%pip install pytest pytest-spark

# Run tests
import subprocess
result = subprocess.run(["python", "-m", "pytest", "tests/", "-v", "--tb=short"],
                       capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
```

Or from terminal in VS Code (Fabric Dev):
```bash
pytest tests/ -v --tb=short --cov=your_module --cov-report=term-missing
```

## Coverage Goals
| Layer | Coverage Target |
|-------|----------------|
| Transform functions | ≥ 80% |
| DQ checks | ≥ 90% |
| Schema enforcement | 100% |
| API connectors | ≥ 70% |
