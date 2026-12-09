# Databricks — Architecture Patterns & Best Practices

## Table of Contents
1. [Databricks Platform Overview](#1-databricks-platform-overview)
2. [Unity Catalog — Governance & Security](#2-unity-catalog--governance--security)
3. [Lakehouse Architecture on Databricks](#3-lakehouse-architecture-on-databricks)
4. [Delta Lake Deep Dive](#4-delta-lake-deep-dive)
5. [Compute Patterns](#5-compute-patterns)
6. [Delta Live Tables (DLT)](#6-delta-live-tables-dlt)
7. [Databricks Workflows & Orchestration](#7-databricks-workflows--orchestration)
8. [Streaming Architecture](#8-streaming-architecture)
9. [MLflow & AI/ML Patterns](#9-mlflow--aiml-patterns)
10. [Databricks SQL & BI Serving](#10-databricks-sql--bi-serving)
11. [Security & Networking](#11-security--networking)
12. [Cost Optimization](#12-cost-optimization)
13. [Anti-Patterns & Common Mistakes](#13-anti-patterns--common-mistakes)
14. [Databricks vs. Alternatives](#14-databricks-vs-alternatives)

---

## 1. Databricks Platform Overview

Databricks is a unified data intelligence platform built on Apache Spark and Delta Lake. It runs on the customer's cloud account (AWS, Azure, GCP) — the control plane is Databricks-managed SaaS, the data plane runs in the customer's VPC/VNet.

### Architecture Split

```
Databricks Control Plane (Databricks-managed, SaaS)
  ├── Workspace UI, Jobs scheduler, Unity Catalog metastore
  ├── Cluster management API
  └── DBFS root (small metadata storage)

Customer Data Plane (Customer's cloud account)
  ├── Cluster VMs (EC2 / Azure VMs / GCE)
  ├── Storage (S3 / ADLS Gen2 / GCS) — customer owns, Databricks accesses
  └── VPC / VNet with private connectivity to control plane
```

### Cloud-Specific Names
| Feature | AWS | Azure | GCP |
|---------|-----|-------|-----|
| Platform | Databricks on AWS | Azure Databricks | Databricks on GCP |
| Primary storage | S3 + Delta | ADLS Gen2 + Delta | GCS + Delta |
| Managed identity | Instance Profile (IAM) | Managed Identity | Service Account |
| Private connectivity | PrivateLink | Private Link | Private Service Connect |
| Unity Catalog metastore storage | S3 | ADLS Gen2 | GCS |

---

## 2. Unity Catalog — Governance & Security

Unity Catalog (UC) is Databricks' unified governance layer. It is the most mature fine-grained access control solution in the Databricks ecosystem — significantly ahead of Fabric or native cloud lake governance for Spark workloads.

### Three-Level Namespace
```
catalog.schema.table

Examples:
  prod_catalog.finance.transactions
  dev_catalog.hr.employees
  raw_catalog.bronze.api_responses
```

**Metastore**: One UC metastore per region per Databricks account (not per workspace). Multiple workspaces share one metastore — enforcing consistent policies.

### UC Object Hierarchy

```
Metastore (regional)
├── Catalogs
│     ├── Schemas (databases)
│     │     ├── Tables (managed or external)
│     │     ├── Views
│     │     ├── Volumes (file access — UC-governed files on cloud storage)
│     │     └── Functions (UDFs)
│     └── ...
├── Storage Credentials (IAM role / Managed Identity)
├── External Locations (cloud storage paths governed by UC)
└── Shares (Delta Sharing — cross-org data sharing)
```

### Access Control

| Object | Privilege Example |
|--------|-----------------|
| Catalog | `USE CATALOG`, `CREATE SCHEMA` |
| Schema | `USE SCHEMA`, `CREATE TABLE` |
| Table | `SELECT`, `MODIFY`, `ALL PRIVILEGES` |
| Column | Column masking function |
| Row | Row filter function |
| Volume | `READ VOLUME`, `WRITE VOLUME` |

**Column masking** (UC):
```sql
CREATE FUNCTION mask_account(col STRING)
RETURN CASE WHEN is_account_group_member('pii_readers') THEN col ELSE '****' END;

ALTER TABLE finance.transactions ALTER COLUMN account_number SET MASK mask_account;
```

**Row filters** (UC):
```sql
CREATE FUNCTION region_filter(region_col STRING)
RETURN region_col = current_user_region();  -- UDF that returns user's region

ALTER TABLE finance.transactions SET ROW FILTER region_filter ON (region);
```

### Data Lineage in Unity Catalog
- UC automatically captures column-level lineage for SQL queries, notebooks, DLT pipelines, and Spark DataFrames
- Viewable in the Catalog Explorer UI — no manual tagging required
- Use lineage for impact analysis: "which dashboards break if I rename this column?"

### Delta Sharing
- Share Delta tables to external organizations without copying data
- Recipient accesses via open Delta Sharing protocol (works from Spark, Pandas, Power BI, Tableau)
- Governance: shares are controlled by UC — revoke access instantly

---

## 3. Lakehouse Architecture on Databricks

### Medallion Architecture (Standard Pattern)

```
Sources → Bronze (raw_catalog)  →  Silver (curated_catalog)  →  Gold (serving_catalog)
                                                                        ↓
                                                                  Databricks SQL
                                                                  Power BI / Tableau
                                                                  ML Models
```

| Layer | UC Catalog | Delta Table Type | Characteristics |
|-------|-----------|-----------------|----------------|
| Bronze | `raw_catalog` | External (append-only) | As-is from source, never modified, full history |
| Silver | `curated_catalog` | Managed or External | Cleaned, typed, deduplicated, conformed |
| Gold | `serving_catalog` | Managed | Business-aggregated, semantic-layer ready |

**Managed vs. External tables in UC**:
- Managed: Databricks controls storage location; `DROP TABLE` deletes data
- External: Customer-controlled cloud storage path; `DROP TABLE` removes metadata only, data preserved
- Recommendation: Use **external tables** for Bronze (immutable landing), managed for Silver/Gold

### Multi-Hop Pipeline Pattern

```python
# Bronze: raw append
df_raw = spark.readStream.format("cloudFiles")  # Auto Loader
df_raw.writeStream.format("delta").outputMode("append").table("raw_catalog.bronze.orders")

# Silver: clean and deduplicate
df_silver = spark.read.table("raw_catalog.bronze.orders")
df_clean = df_silver.dropDuplicates(["order_id"]).filter("amount > 0")
df_clean.write.format("delta").mode("overwrite").saveAsTable("curated_catalog.silver.orders")

# Gold: aggregate
df_gold = df_clean.groupBy("customer_id", "date").agg(sum("amount").alias("daily_spend"))
df_gold.write.format("delta").mode("overwrite").saveAsTable("serving_catalog.gold.customer_daily")
```

---

## 4. Delta Lake Deep Dive

Delta Lake is the open-source storage layer underpinning Databricks. It adds ACID transactions, versioning, and schema enforcement to Parquet files.

### Key Features

| Feature | Description |
|---------|-------------|
| **ACID transactions** | Serializable isolation — concurrent reads and writes are safe |
| **Time travel** | Query any historical version: `VERSION AS OF 10` or `TIMESTAMP AS OF '2026-01-01'` |
| **Schema enforcement** | Writes fail if schema doesn't match — prevents silent data corruption |
| **Schema evolution** | Opt-in: `mergeSchema` option adds new columns without rewriting |
| **Streaming + batch** | Same Delta table used as stream source and batch target |
| **Change Data Feed (CDF)** | Expose row-level changes (INSERT/UPDATE/DELETE) as a stream |
| **Deletion vectors** | Mark deleted rows without rewriting files (faster deletes, useful for GDPR) |
| **Liquid clustering** | Replace static partitioning — auto-optimizes file layout dynamically |

### MERGE (Upsert) Pattern — CDC Target

```sql
MERGE INTO silver.customers AS target
USING bronze.cdc_customers AS source
ON target.customer_id = source.customer_id
WHEN MATCHED AND source.op = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
```

### Optimize & Vacuum

```sql
-- Compact small files (run after streaming jobs or frequent small writes)
OPTIMIZE serving_catalog.gold.transactions;

-- Z-order for query optimization on filter columns
OPTIMIZE serving_catalog.gold.transactions ZORDER BY (customer_id, transaction_date);

-- Remove stale files (default 7-day retention)
VACUUM serving_catalog.gold.transactions RETAIN 168 HOURS;
```

**Liquid Clustering** (Delta 3.1+, preferred over static partitioning):
```sql
CREATE TABLE transactions
CLUSTER BY (customer_id, transaction_date)  -- auto-managed, no partition columns
AS SELECT ...;
```

### Change Data Feed (CDF)

Enable on tables that feed downstream Structured Streaming pipelines:
```sql
ALTER TABLE silver.orders SET TBLPROPERTIES ('delta.enableChangeDataFeed' = true);

-- Read changes
spark.readStream.format("delta")
  .option("readChangeFeed", "true")
  .option("startingVersion", 0)
  .table("silver.orders")
```

---

## 5. Compute Patterns

### Cluster Types

| Type | Best For | Auto-terminate |
|------|---------|---------------|
| **All-purpose** | Interactive notebooks, development | Set to 30–60 min |
| **Job cluster** | Production pipelines — spins up fresh per job run | Yes (after job) |
| **SQL Warehouse** | Databricks SQL, BI queries | Yes (configurable) |
| **Instance Pool** | Reduce cold-start time by pre-warming VMs | N/A |

**Always use job clusters for production** — all-purpose clusters stay alive and accumulate cost.

### Cluster Sizing

| Workload | Config |
|----------|--------|
| ETL / Spark batch | Memory-optimized workers (r5/E-series); start small and scale |
| ML training | GPU instances (p3/NC-series) for deep learning |
| SQL analytics | Databricks SQL Serverless (auto-scales, no cluster config needed) |
| Streaming | Fixed worker count (predictable throughput), not autoscaled |

### Photon Engine
- Databricks-native vectorized query engine (replaces Spark SQL engine for SQL workloads)
- 2–8× faster on SQL queries and Delta reads/writes
- Available on all clusters (additional DBU cost — worth it for SQL-heavy workloads)
- Automatically used by Databricks SQL warehouses

### Auto Loader (CloudFiles)
The standard way to incrementally ingest files from cloud storage into Delta:

```python
spark.readStream.format("cloudFiles") \
  .option("cloudFiles.format", "json") \
  .option("cloudFiles.schemaLocation", "/mnt/schema_store/orders") \
  .load("s3://raw-bucket/orders/") \
  .writeStream.format("delta") \
  .option("checkpointLocation", "/mnt/checkpoints/orders") \
  .table("raw_catalog.bronze.orders")
```

- Tracks processed files in a checkpoint — exactly-once guarantees
- Schema inference and evolution built-in
- Works with S3, ADLS Gen2, GCS

---

## 6. Delta Live Tables (DLT)

DLT is Databricks' declarative pipeline framework — define tables, not jobs. The framework handles dependencies, retries, data quality, and backfilling automatically.

### DLT Table Types

```python
import dlt

# Streaming Live Table — incremental, append-only
@dlt.table(name="bronze_orders")
def bronze_orders():
    return spark.readStream.format("cloudFiles").load("s3://raw/orders/")

# Live Table — full refresh or incremental
@dlt.table(name="silver_orders")
@dlt.expect("valid_amount", "amount > 0")          # Data quality constraint
@dlt.expect_or_drop("non_null_id", "order_id IS NOT NULL")
def silver_orders():
    return dlt.read_stream("bronze_orders").dropDuplicates(["order_id"])

# Materialized view (Gold)
@dlt.table(name="gold_daily_revenue")
def gold_daily_revenue():
    return dlt.read("silver_orders").groupBy("date").agg(sum("amount"))
```

### DLT Expectations (Data Quality)
| Constraint | On Violation |
|-----------|-------------|
| `@dlt.expect` | Log violation, keep row |
| `@dlt.expect_or_drop` | Drop offending row |
| `@dlt.expect_or_fail` | Fail entire pipeline |

### DLT Pipeline Modes
- **Triggered**: Run on schedule or on-demand — cost-efficient for batch
- **Continuous**: Streaming mode — low-latency, always-on

---

## 7. Databricks Workflows & Orchestration

Databricks Workflows is the native orchestration layer — use it over external Airflow for Databricks-native pipelines.

### Job Types in Workflows
- Notebook task
- Python script task
- DLT pipeline task
- SQL task (Databricks SQL)
- dbt task (native dbt Core integration)
- Spark JAR / Python wheel task

### Multi-Task Job Pattern

```
Job: daily_finance_pipeline
  ├── Task 1: ingest_raw (Notebook) [no depends]
  ├── Task 2: transform_silver (Notebook) [depends: Task 1]
  ├── Task 3: build_gold (DLT pipeline) [depends: Task 2]
  └── Task 4: notify_success (Python script) [depends: Task 3]
```

- Use **repair run** to rerun only failed tasks, not the entire job
- Use **task values** to pass outputs between tasks (`dbutils.jobs.taskValues.set`)
- **Job clusters** are recommended — fresh cluster per run, auto-terminated

### When to Use External Airflow (MWAA / Composer)
- Pipeline spans multiple systems (Databricks + Redshift + Salesforce API)
- Team already uses Airflow with established DAG patterns
- Complex cross-platform dependencies or external sensors needed

---

## 8. Streaming Architecture

### Structured Streaming on Databricks

```python
# Read from Kafka / Event Hubs
stream_df = spark.readStream \
  .format("kafka") \
  .option("kafka.bootstrap.servers", "broker:9092") \
  .option("subscribe", "transactions") \
  .load()

# Parse + transform
parsed = stream_df.select(from_json(col("value"), schema).alias("data")).select("data.*")

# Write to Delta
parsed.writeStream \
  .format("delta") \
  .outputMode("append") \
  .option("checkpointLocation", "/checkpoints/transactions") \
  .trigger(availableNow=True)  # Micro-batch: process all available, then stop \
  .table("silver.transactions")
```

**Trigger modes**:
| Mode | Behavior | Use Case |
|------|---------|---------|
| `trigger(processingTime="1 minute")` | Fixed interval micro-batch | Near-real-time, balanced cost |
| `trigger(availableNow=True)` | Process backlog, then stop | Scheduled batch-style streaming |
| `trigger(once=True)` | Single micro-batch, then stop | Legacy, prefer `availableNow` |
| `trigger(continuous="1 second")` | True continuous, low latency | Sub-second latency (experimental) |

### Stateful Streaming (Windowed Aggregations)

```python
parsed \
  .withWatermark("event_time", "10 minutes") \
  .groupBy(window("event_time", "5 minutes"), "customer_id") \
  .agg(sum("amount").alias("window_spend"))
```

Watermark: allows late data up to N minutes; older data is dropped — prevents unbounded state growth.

---

## 9. MLflow & AI/ML Patterns

### MLflow in Databricks (Managed)
- Every Databricks workspace includes a managed MLflow tracking server
- Experiments, runs, metrics, artifacts, and models are logged and versioned automatically
- Unity Catalog integration: models registered in UC Model Registry with full lineage

### ML Workflow Pattern

```
1. Feature Engineering   → Delta Feature Store (feature tables in UC)
2. Model Training        → MLflow Experiment (log params, metrics, artifacts)
3. Model Registry        → UC Model Registry (Staging → Production promotion)
4. Model Serving         → Databricks Model Serving (REST endpoint, auto-scaling)
5. Monitoring            → Databricks Lakehouse Monitoring (drift detection on Delta tables)
```

### Feature Store
- Store reusable features as Delta tables in Unity Catalog
- Point-in-time correct feature lookups for training (prevents data leakage)
- Consistent features between training and serving — eliminates training-serving skew

### Databricks Model Serving
- Deploy MLflow models as scalable REST endpoints
- Supports: scikit-learn, XGBoost, LightGBM, PyTorch, TensorFlow, LLMs (DBRX, Llama, etc.)
- Foundation Model APIs: access DBRX, Llama 2/3, Mistral via API without GPU management
- A/B testing: route % traffic to different model versions

---

## 10. Databricks SQL & BI Serving

### SQL Warehouse Types

| Type | Best For |
|------|---------|
| **Serverless** | Variable BI workloads, fastest startup (< 5 sec), recommended default |
| **Pro** | Predictable workloads, compliance requiring no shared compute |
| **Classic** | Legacy; prefer Serverless or Pro for new deployments |

### BI Tool Integration

| Tool | Integration Method |
|------|--------------------|
| Power BI | Databricks connector (Direct Query or Import via Databricks SQL) |
| Tableau | Simba JDBC/ODBC connector |
| Looker | Databricks dialect (native LookML support) |
| Looker Studio | Databricks partner connector |
| Excel | ODBC connector |

**Power BI + Databricks**: Use DirectQuery on Databricks SQL Serverless for live data; use Photon for query speed; avoid Import mode for large tables — defeats the purpose of a lakehouse.

---

## 11. Security & Networking

### Network Architecture

```
Customer VPC / VNet
├── Public Subnet  — Databricks NAT Gateway (control plane connectivity)
└── Private Subnet — Databricks cluster VMs (no public IPs)
        └── Private Link / PrivateLink → Databricks Control Plane
        └── VPC Endpoint → S3 / ADLS Gen2 / GCS (data access, no internet)
```

**Bring Your Own VPC (Customer-managed VNet)**: Always use for production — Databricks deploys cluster VMs into your VPC, giving you network control.

**Private Link (Azure) / AWS PrivateLink**: Connects workspace UI and API to control plane without internet — mandatory for regulated workloads.

### Secrets Management
- Use Databricks Secret Scopes backed by Azure Key Vault or AWS Secrets Manager
- Access in notebooks: `dbutils.secrets.get(scope="kv-scope", key="db-password")`
- Never store secrets in notebook cells or `spark.conf.set()` in plain text

### Unity Catalog Security Checklist
- [ ] Revoke all legacy `hive_metastore` privileges — migrate to UC
- [ ] No `account admins` assigned beyond necessary — use workspace admins
- [ ] All sensitive columns have masking functions applied
- [ ] All PII tables have row filters where multi-tenant
- [ ] External locations mapped to minimum required storage paths
- [ ] Delta Sharing recipients reviewed quarterly

---

## 12. Cost Optimization

| Lever | Action |
|-------|--------|
| **Terminate idle clusters** | Set all-purpose clusters to auto-terminate after 30 min |
| **Job clusters over all-purpose** | Never use all-purpose clusters in production workflows |
| **Spot / Preemptible VMs** | Use for worker nodes (not driver) — 60–80% cheaper, handle preemption with checkpoints |
| **Databricks SQL Serverless** | Scales to zero when idle — no idle DBU cost |
| **Right-size clusters** | Start with smaller workers, profile memory/CPU usage before scaling |
| **Delta OPTIMIZE** | Reduce small files → fewer S3 LIST operations → lower cloud storage costs |
| **Photon** | Higher DBU rate but faster query → fewer DBU-hours total for SQL workloads |
| **Commit-based pricing** | Negotiate Databricks pre-purchase (commit discounts: 10–40% vs. on-demand) |
| **Autoscaling** | Enable for batch jobs with variable data volumes; disable for streaming |

---

## 13. Anti-Patterns & Common Mistakes

| Anti-Pattern | Problem | Correct Approach |
|-------------|---------|-----------------|
| All-purpose clusters in production | Cluster stays alive, cost accumulates | Job clusters per pipeline run |
| No checkpoint on streaming jobs | On failure, reprocesses all data from start | Always set `checkpointLocation` |
| Writing to Parquet instead of Delta | No ACID, no time travel, no schema enforcement | Always use Delta in production |
| `collect()` on large DataFrames | OOM on driver node | Write to Delta instead of collecting |
| Single `hive_metastore` for everything | No fine-grained governance, no UC lineage | Migrate to Unity Catalog |
| Hardcoding credentials in notebooks | Security exposure, fails in production | Databricks Secret Scopes |
| One giant notebook | Untestable, unorchestrable, unmaintainable | Modular notebooks orchestrated by Workflows |
| No VACUUM on Delta tables | Stale files accumulate, storage cost grows | Schedule VACUUM weekly |
| Static partitioning on high-cardinality columns | Millions of small files | Use Liquid Clustering instead |
| Using DatabricksIQ without UC | No lineage, no AI-generated insights | UC is required for AI/BI features |

---

## 14. Databricks vs. Alternatives

### Databricks vs. Microsoft Fabric

| Dimension | Databricks | Microsoft Fabric |
|-----------|-----------|-----------------|
| Spark maturity | Best-in-class | Good (Microsoft-managed runtime) |
| Unity Catalog | Full (most mature) | Not available — uses Fabric workspace security |
| ML / AI | Full MLOps suite (MLflow, Model Serving, LLMs) | Limited (Fabric ML is maturing) |
| Power BI integration | Via connector (DirectQuery or Import) | Native Direct Lake (superior) |
| Cost model | DBUs + cloud compute | Fabric CU (capacity units) |
| Multi-cloud | Yes (AWS, Azure, GCP) | Azure only |
| Open source | Yes (Delta Lake, MLflow open source) | Mostly proprietary |
| Best for | ML-first, data engineering-heavy, multi-cloud | BI-first, Azure-only, simpler ops |

### Databricks vs. AWS EMR

| Dimension | Databricks | AWS EMR |
|-----------|-----------|---------|
| Ops overhead | Low (managed) | High (cluster management) |
| Unity Catalog | Full | Use AWS Lake Formation |
| Delta Lake | Native | Supported but not native |
| MLflow | Managed, integrated | Self-hosted |
| Cost | DBU premium | Raw EC2 (cheaper at scale) |
| Best for | Teams wanting managed platform | Cost-optimized, AWS-native teams |

### Databricks vs. Google Dataproc

| Dimension | Databricks | Dataproc |
|-----------|-----------|---------|
| Managed experience | Higher (fully managed) | Medium (cluster management) |
| BigQuery integration | Via connector | Native (Spark-BQ connector) |
| Unity Catalog | Full | Use Dataplex |
| Cost | DBU premium | Raw GCE (cheaper at scale) |
| Best for | Platform teams prioritizing governance | GCP-native, cost-sensitive Spark |
