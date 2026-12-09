# GCP — Data Platform Patterns & Architecture Guide

## Table of Contents
1. [GCP Data Platform Overview](#1-gcp-data-platform-overview)
2. [Modern Data Architecture on GCP](#2-modern-data-architecture-on-gcp)
3. [BigQuery Deep Dive](#3-bigquery-deep-dive)
4. [Ingestion Patterns](#4-ingestion-patterns)
5. [Processing & Compute](#5-processing--compute)
6. [Streaming Architecture](#6-streaming-architecture)
7. [Security & Governance](#7-security--governance)
8. [Networking](#8-networking)
9. [Cost Optimization](#9-cost-optimization)
10. [Anti-Patterns & Common Mistakes](#10-anti-patterns--common-mistakes)
11. [Migration Paths to GCP](#11-migration-paths-to-gcp)

---

## 1. GCP Data Platform Overview

### Core Data Services Map

| Layer | Primary Service | Alternative |
|-------|----------------|-------------|
| **Object Storage** | Cloud Storage (GCS) | — |
| **Data Warehouse** | BigQuery | — |
| **Batch ETL** | Dataflow (Apache Beam) | Dataproc (Spark) |
| **Orchestration** | Cloud Composer (Airflow) | Workflows |
| **Stream Ingestion** | Pub/Sub | Datastream (CDC) |
| **Stream Processing** | Dataflow (Beam streaming) | Dataproc Spark Streaming |
| **Big Data / Spark** | Dataproc | Dataproc Serverless |
| **Data Catalog** | Dataplex (unified) | Data Catalog (legacy) |
| **ML Platform** | Vertex AI | Notebooks + BigQuery ML |
| **BI** | Looker / Looker Studio | Partner (Tableau, Power BI) |
| **CDC / Replication** | Datastream | — |
| **Governance** | Dataplex | Cloud DLP (PII detection) |

---

## 2. Modern Data Architecture on GCP

### Lakehouse on GCP

```
Sources
  ├── Batch (Cloud SQL, AlloyDB, on-prem)
  │       └── Datastream (CDC) / Transfer Service → GCS Raw (Bronze)
  │
  └── Streaming (App events, IoT)
          └── Pub/Sub → Dataflow → GCS Raw (Bronze) or BigQuery (direct)

GCS Raw (Bronze)
  └── Dataflow / Dataproc → GCS Curated (Silver) [Parquet / Iceberg]
                └── Dataflow / BigQuery → BigQuery (Gold — native tables)
                                └── Looker / Looker Studio / BI tools
```

### BigQuery-Centric Architecture (Most Common GCP Pattern)

Unlike AWS/Azure where the data warehouse is separate from the lake, BigQuery blurs this boundary:
- BigQuery can query GCS data directly via **External Tables** (like Athena/Redshift Spectrum)
- **BigQuery Omni** queries data in AWS S3 or Azure ADLS without moving it
- **BigQuery Storage API** enables fast reads from Spark/Dataflow into BigQuery
- Recommendation: Use BigQuery as the Gold layer natively; keep Bronze/Silver on GCS

### GCP Project Structure (Best Practice)

```
GCP Organization
├── Folder: Data Platform
│     ├── Project: data-raw-prod          (Bronze GCS buckets, minimal IAM)
│     ├── Project: data-curated-prod      (Silver GCS + Dataproc)
│     ├── Project: data-warehouse-prod    (BigQuery Gold datasets)
│     ├── Project: data-pipelines-prod    (Dataflow, Composer, service accounts)
│     └── Project: data-governance        (Dataplex, DLP, audit logs)
└── Folder: Data Platform (Non-prod)
      ├── Project: data-raw-dev
      └── ...
```

Separate projects per layer + environment isolates billing, IAM, and blast radius.

---

## 3. BigQuery Deep Dive

### BigQuery Storage Internals
- Columnar storage (Capacitor format) — optimized for analytical reads
- Serverless: no cluster to manage, auto-scales query slots
- Pricing modes: **On-demand** ($6.25/TB scanned) vs. **Capacity** (flat-rate slots)
- Data stored in **datasets** → **tables** or **views**

### Table Types

| Type | Description | Best For |
|------|-------------|---------|
| **Native table** | Managed BigQuery storage | Gold layer, primary analytics |
| **External table** | Points to GCS/Bigtable/Drive | Bronze/Silver queried in-place |
| **BigLake table** | External table with fine-grained access control | Governed external data |
| **Materialized view** | Auto-refreshed pre-aggregation | Repeated expensive queries |
| **Partitioned table** | Partitioned by date, integer, or ingestion time | All large tables |
| **Clustered table** | Physically sorted by 1–4 columns | High-cardinality filter columns |

### Partitioning & Clustering (Critical for Cost & Performance)

**Always partition large tables**:
```sql
CREATE TABLE dataset.transactions
PARTITION BY DATE(transaction_date)
CLUSTER BY customer_id, product_id
AS SELECT ...
```

- Partitioning reduces scanned bytes → direct cost saving
- Clustering reduces scan within a partition → performance boost
- Use `_PARTITIONDATE` pseudo-column for partition pruning in queries
- Partition expiry: set `partition_expiration_days` to auto-expire old partitions

**Partition type selection**:
| Data Characteristic | Partition Type |
|---------------------|---------------|
| Has a date/timestamp column | `PARTITION BY DATE(col)` |
| Integer ID-based segmentation | `PARTITION BY RANGE_BUCKET(id, ...)` |
| No natural partition column | `PARTITION BY _PARTITIONTIME` (ingestion time) |

### BigQuery ML
- Train ML models directly in SQL — no data movement to Vertex AI needed
- Supported: Linear/Logistic Regression, XGBoost, DNN, K-Means, ARIMA+, LLM (imported)
- Best for: rapid prototyping, business analysts who know SQL but not Python
- Not for: custom deep learning, complex feature engineering — use Vertex AI

### BigQuery Optimization Tips
- **Avoid `SELECT *`**: Always specify columns — scans entire row otherwise
- **Filter early**: Push WHERE clauses before JOINs in CTEs
- **Avoid self-joins on large tables**: Use window functions instead
- **Use APPROX functions**: `APPROX_COUNT_DISTINCT` is 10–100× faster than `COUNT(DISTINCT)` with ~1% error
- **Slot utilization**: If queries queue, upgrade to capacity pricing or use reservations
- **Query plan**: Use `EXPLAIN` (BigQuery information schema) to identify expensive stages

---

## 4. Ingestion Patterns

### Batch Ingestion

**Cloud Storage Transfer Service**: Managed transfers from AWS S3, Azure Blob, HTTP, or on-prem to GCS. Scheduled, incremental, with manifest tracking.

**Datastream (CDC)**:
- Managed CDC from Oracle, MySQL, PostgreSQL, SQL Server, AlloyDB
- Delivers change events to GCS (Avro/JSON) or directly to BigQuery
- BigQuery destination: creates/alters tables automatically, applies DML (INSERT/UPDATE/DELETE)
- Use for: real-time sync of OLTP → BigQuery without custom Debezium setup

**BigQuery Data Transfer Service**:
- Scheduled transfers from SaaS sources: Google Ads, YouTube, Campaign Manager, Google Play
- Also supports S3 → BigQuery and Teradata → BigQuery
- For cross-cloud: BigQuery Omni allows querying AWS/Azure data in place

**Custom Ingestion (Dataflow / Python)**:
- Use Apache Beam (Dataflow runner) for complex transformation + load pipelines
- BigQuery Storage Write API (preferred over legacy streaming insert):
  - `PENDING` mode: batch commit (atomic, exactly-once)
  - `COMMITTED` mode: streaming, immediate visibility
  - `BUFFERED` mode: micro-batch

### File Format Landing on GCS

| Format | When to Use |
|--------|-------------|
| Avro | Streaming event landing (schema embedded), Pub/Sub Avro output |
| Parquet | Batch processing landing, Dataproc/Spark interoperability |
| ORC | Hive/Dataproc-heavy environments |
| Newline JSON | Simple REST API outputs, low volume |
| CSV | Legacy source systems only — avoid for new pipelines |

---

## 5. Processing & Compute

### Dataflow (Apache Beam) vs. Dataproc (Spark)

| Dimension | Dataflow | Dataproc |
|-----------|----------|----------|
| Model | Apache Beam (unified batch + stream) | Apache Spark / Hadoop |
| Ops overhead | Serverless (fully managed) | Cluster management needed |
| Startup time | 3–5 min | 90 sec (with initialization) |
| Flexibility | Beam SDK only (Java/Python/Go) | Any Spark/Hadoop library |
| Streaming | Native, exactly-once | Spark Structured Streaming |
| Cost model | Per vCPU-hour + shuffle | Per node-hour (cluster) |
| Best for | ETL pipelines, streaming, BigQuery load | Heavy Spark, ML preprocessing, Hive migration |

**Dataproc Serverless**: Submit Spark batches without cluster management — closer to Glue/Fabric Notebooks. Good for ad-hoc Spark jobs.

### Cloud Composer (Managed Airflow)
- Use Composer 2 (Autopilot GKE-based) — scales to zero when idle
- DAG best practices: use GCS for DAG storage, task retries with exponential backoff, SLA sensors
- Use `BigQueryOperator`, `DataflowTemplateOperator`, `DataprocSubmitJobOperator` for native GCP tasks
- Secret Manager backend for Airflow connections — no credentials in Airflow UI

---

## 6. Streaming Architecture

### Standard Streaming Pipeline

```
Event Producers (apps, IoT, CDC)
    └── Pub/Sub Topic
            ├── Dataflow (Beam streaming)  →  BigQuery (streaming insert / Storage Write)
            │                              →  GCS (micro-batch landing)
            └── BigQuery Subscription      →  Direct BigQuery ingestion (no Dataflow needed)
```

**Pub/Sub key concepts**:
- Topics → Subscriptions (pull or push)
- At-least-once delivery — deduplicate in Dataflow using `GroupByKey` or `Distinct`
- Message retention: up to 7 days (configurable) — enables replay
- Ordering: enable message ordering per ordering key if sequence matters
- Dead-letter topic: route undeliverable messages for inspection

**Pub/Sub Lite**: For high-volume, cost-sensitive streaming where zonal availability is acceptable (not multi-region).

### Latency Targets on GCP

| Pattern | Typical Latency |
|---------|----------------|
| Pub/Sub → BigQuery Subscription | 1–5 seconds |
| Pub/Sub → Dataflow → BigQuery | 5–30 seconds |
| Pub/Sub → Dataflow → GCS (micro-batch) | 1–5 minutes |
| Datastream CDC → BigQuery | < 1 minute |
| Batch (Cloud Composer daily) | Hours |

---

## 7. Security & Governance

### IAM Design on GCP

**Use service accounts, not user credentials, for all workloads**:
```
Dataflow job       → Service Account: sa-dataflow-pipeline@project.iam
Composer DAG       → Service Account: sa-composer-worker@project.iam
BigQuery read      → Service Account: sa-bq-reader@project.iam
```

**Principle of least privilege**:
- Prefer predefined roles (`roles/bigquery.dataViewer`) over primitive roles (`roles/viewer`)
- Use **IAM Conditions** to restrict access by time, IP, or resource tag

### BigQuery Column & Row Security

**Column-level security** (Policy Tags via Dataplex):
```
Policy Tag Taxonomy:
  ├── Sensitive
  │     ├── PII (blocks access without fine-grained reader role)
  │     └── Financial
  └── Internal
```
Apply policy tags to BigQuery columns → access governed via IAM on the tag, not the table.

**Row-level security**:
```sql
CREATE ROW ACCESS POLICY finance_region_filter
ON dataset.transactions
GRANT TO ("group:finance-analysts@company.com")
FILTER USING (region = 'SAU');
```

### Cloud DLP (Data Loss Prevention)
- Scans GCS, BigQuery, and Datastore for PII (150+ built-in infotypes: names, IDs, credit cards, etc.)
- Actions: report findings, de-identify (mask/tokenize/redact), or quarantine
- Run DLP inspection jobs on Bronze GCS landing zone as a quality gate before Silver promotion

### Dataplex (Unified Governance)
- Organizes GCS buckets + BigQuery datasets into **Lakes → Zones → Assets**
- Auto-discovers schemas, builds Glue-compatible catalog
- Data Quality rules: SQL-based assertions run on schedule, results in BigQuery
- Lineage: tracks column-level lineage through Dataflow, Spark, BigQuery jobs
- Replace legacy Data Catalog with Dataplex for new builds

### Audit Logging
- **Data Access audit logs**: Track who read/wrote what in BigQuery and GCS
- Centralize all logs to a dedicated **Log Sink** (BigQuery dataset or GCS bucket) in a separate security project
- Use **BigQuery log analysis** to audit sensitive data access patterns

---

## 8. Networking

### VPC Design for Data Platforms

```
GCP VPC: data-platform-vpc (10.0.0.0/16)
├── Subnet: processing (10.0.1.0/24)  — Dataflow, Dataproc workers
├── Subnet: composer (10.0.2.0/24)    — Cloud Composer GKE nodes
└── Private Google Access: ENABLED    — all subnets reach Google APIs without internet

Private Service Connect (PSC):
├── BigQuery endpoint
├── GCS endpoint
└── Vertex AI endpoint

No public IPs on any data workload resources.
```

**Private Google Access**: Allows VMs without public IPs to reach Google APIs (BigQuery, GCS, Pub/Sub) — always enable.

**On-premise connectivity**:
- Cloud Interconnect: Dedicated (10–100 Gbps) or Partner — for large data transfers
- Cloud VPN: IPsec over internet — for low-volume or hybrid access

**VPC Service Controls (VPC-SC)**:
- Define a **security perimeter** around GCP projects — prevents data exfiltration
- Blocks API calls from outside the perimeter even with valid credentials
- Use for regulated workloads (financial data, healthcare, government)

---

## 9. Cost Optimization

| Service | Optimization Lever |
|---------|-------------------|
| **BigQuery** | Partition + cluster all large tables, use capacity slots for predictable workloads, set per-query cost limits, enable BI Engine for dashboard caching |
| **GCS** | Autoclass storage (auto-moves objects between tiers), lifecycle rules for Bronze → Nearline → Coldline → Archive |
| **Dataflow** | Horizontal autoscaling, Streaming Engine (reduces worker memory footprint), Flexible Resource Scheduling (FlexRS) for batch — up to 40% cheaper with preemptible workers |
| **Dataproc** | Preemptible worker nodes, autoscaling policies, ephemeral clusters (spin up/down per job) |
| **Pub/Sub** | Message compression (Snappy on publisher), message batching, Pub/Sub Lite for high-volume zonal workloads |
| **Composer** | Composer 2 Autopilot scales to zero, right-size scheduler/worker CPU and memory |

**BigQuery Reservations (Capacity Pricing)**:
- Buy flat-rate slots (100-slot increments) — better for >$2K/month on-demand spend
- Use **Reservations + Assignments** to allocate slots per project/team
- Idle slots can be shared (flex slots pool)

---

## 10. Anti-Patterns & Common Mistakes

| Anti-Pattern | Problem | Correct Approach |
|-------------|---------|-----------------|
| `SELECT *` on large BigQuery tables | Full column scan, high cost | Always specify columns needed |
| No partitioning on large BQ tables | TB-scale scans on every query | Partition by date on all tables > 1 GB |
| Using legacy streaming insert for high-volume | 1,000 rows/sec/table limit, higher cost | Use Storage Write API with PENDING mode |
| One GCP project for everything | No billing isolation, IAM sprawl | Separate projects per layer and environment |
| Using user accounts as service identities | Credential leakage risk, no audit trail | Dedicated service accounts per workload |
| Skipping VPC-SC for regulated data | Exfiltration risk even with correct IAM | Enable VPC Service Controls for production |
| Dataflow for simple GCS → BQ loads | Overkill, slower startup | Use BigQuery native load jobs (free) |
| Storing secrets in DAG code | Exposed in Composer GCS DAG bucket | Use Secret Manager backend for Airflow |
| Not setting table expiry on temp datasets | Orphaned data accumulates, silent cost | Set default_table_expiry_ms on staging datasets |
| Ignoring BI Engine reservations | Dashboard queries hit on-demand slots | Reserve BI Engine memory for Looker Studio datasets |

---

## 11. Migration Paths to GCP

### On-Premise → GCP

| Source | GCP Target | Tool |
|--------|-----------|------|
| Oracle / SQL Server | BigQuery | Datastream (CDC) + BigQuery |
| Teradata | BigQuery | BigQuery Migration Service (BQMS) — auto-translates SQL |
| Hadoop / HDFS | GCS + Dataproc | gsutil rsync, Storage Transfer Service |
| Hive | BigQuery | BQMS SQL translation + Dataproc for interim |
| Spark jobs | Dataproc / Dataflow | Manual rewrite (Beam) or lift-and-shift (Dataproc) |
| Informatica | Dataflow / Dataproc | Manual rewrite |
| On-prem Kafka | Pub/Sub or Confluent on GCP | Kafka MirrorMaker 2 |

### BigQuery Migration Service (BQMS)
GCP's automated SQL translation tool — converts Teradata, Redshift, Hive, Spark SQL, and others to BigQuery SQL.
- Upload source DDLs + queries → BQMS returns translated BigQuery SQL
- Not 100% accurate — review and test all translated queries
- Saves significant manual effort on large Teradata/Netezza migrations

### Migration Phases
1. **Assess**: GCP Migration Center inventory + BQMS SQL assessment report
2. **Foundation**: Landing zone (VPC, projects, IAM, GCS buckets, Dataplex)
3. **Pilot**: 3–5 pipelines end-to-end including BI validation
4. **Wave migrations**: Group pipelines by domain, migrate in waves
5. **Parallel run**: Old + new simultaneously, reconcile outputs
6. **Cut over**: Redirect producers/consumers, decommission source
7. **Optimize**: Partitioning, clustering, slot reservations, cost review

### Timeline Estimates

| Scope | Duration |
|-------|---------|
| Small (< 20 pipelines, Teradata → BQ) | 3–5 months |
| Medium (20–100 pipelines, mixed sources) | 6–12 months |
| Large (100+ pipelines, full platform) | 12–24 months |
