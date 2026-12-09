# Cloudera — Architecture Patterns & Migration Guidance

## Table of Contents
1. [Cloudera Platform Overview](#1-cloudera-platform-overview)
2. [CDP Architecture (Public & Private Cloud)](#2-cdp-architecture-public--private-cloud)
3. [Core Services & Component Mapping](#3-core-services--component-mapping)
4. [Data Architecture Patterns on Cloudera](#4-data-architecture-patterns-on-cloudera)
5. [Security & Governance (Ranger + Atlas)](#5-security--governance-ranger--atlas)
6. [Networking & Infrastructure](#6-networking--infrastructure)
7. [Performance Tuning](#7-performance-tuning)
8. [Anti-Patterns & Common Mistakes](#8-anti-patterns--common-mistakes)
9. [Migration: CDH/HDP → CDP](#9-migration-cdhdp--cdp)
10. [Migration: Cloudera → Cloud (Azure / AWS / GCP)](#10-migration-cloudera--cloud-azure--aws--gcp)

---

## 1. Cloudera Platform Overview

### Platform Generations

| Platform | Status | Notes |
|----------|--------|-------|
| **CDH** (Cloudera Distribution Hadoop) | End of Life (Jan 2022) | Widely deployed; many clients still running it |
| **HDP** (Hortonworks Data Platform) | End of Life (Jan 2022) | Merged into Cloudera after Hortonworks acquisition (2019) |
| **CDP Private Cloud Base** | Active | On-premise successor to CDH/HDP; Cloudera-managed |
| **CDP Public Cloud** | Active | Managed Hadoop/Spark on AWS, Azure, GCP |
| **CDP One** | Active | Fully managed SaaS on Cloudera's cloud |

> **Architect note**: Most on-premise clients are still on CDH 6.x or HDP 3.x. Migration urgency is high — no security patches post-EoL. Position CDP Private Cloud Base as the path forward for on-prem committed clients, and CDP Public Cloud for hybrid/cloud movers.

---

## 2. CDP Architecture (Public & Private Cloud)

### CDP Private Cloud Base (On-Premise)

```
┌─────────────────────────────────────────────────┐
│                 CDP Private Cloud                │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐ │
│  │  HDFS /  │  │  Hive /  │  │   Impala      │ │
│  │  Ozone   │  │  Spark   │  │  (MPP SQL)    │ │
│  └──────────┘  └──────────┘  └───────────────┘ │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐ │
│  │  NiFi    │  │  Kafka   │  │  HBase / Kudu │ │
│  │(Ingest)  │  │(Stream)  │  │  (NoSQL)      │ │
│  └──────────┘  └──────────┘  └───────────────┘ │
│         ┌──────────────────────────┐            │
│         │  Ranger (Security)       │            │
│         │  Atlas (Governance)      │            │
│         │  Cloudera Manager (Ops)  │            │
│         └──────────────────────────┘            │
└─────────────────────────────────────────────────┘
```

### CDP Public Cloud Architecture

```
Control Plane (Cloudera-managed, SaaS)
        │
        ├── Management Console
        ├── Replication Manager
        └── Data Catalog (powered by Atlas)

Data Plane (Customer's cloud account: AWS / Azure / GCP)
        ├── Environment (VPC/VNet, credentials, storage)
        │       └── Data Lake (SDX: Ranger + Atlas + IDBroker)
        ├── Data Hub Clusters (ephemeral compute — spin up/down)
        │       ├── Data Engineering (Spark, NiFi)
        │       ├── Data Warehouse (Impala / Hive LLAP)
        │       └── Operational Database (HBase)
        ├── CDE — Cloudera Data Engineering (managed Spark)
        ├── CDW — Cloudera Data Warehouse (managed Impala/Hive)
        └── CML — Cloudera Machine Learning (managed Jupyter/MLflow)
```

**Key Concept — SDX (Shared Data Experience)**: Security and governance policies (Ranger) + metadata (Atlas) are defined once and shared across all Data Hub clusters in the environment. This is Cloudera's key differentiator — centralized governance across all workloads.

---

## 3. Core Services & Component Mapping

### CDH/HDP → CDP → Cloud Equivalents

| CDH/HDP Component | CDP Equivalent | Azure | AWS | GCP |
|-------------------|---------------|-------|-----|-----|
| HDFS | HDFS / Ozone (CDP) or Cloud Storage | ADLS Gen2 | S3 | GCS |
| Hive | Hive 3 / Iceberg | Fabric / Synapse | Athena / Glue | BigQuery |
| Impala | CDW Impala | Synapse / Fabric DW | Redshift / Athena | BigQuery |
| Spark | CDE (managed Spark) | Fabric Notebooks / Databricks | EMR / Glue | Dataproc |
| NiFi | NiFi (CDP) | ADF | Glue / MSK Connect | Dataflow |
| Kafka | Kafka (CDP) / Streams Messaging Manager | Event Hubs | MSK | Pub/Sub |
| HBase | Operational Database (CDP) | Cosmos DB | DynamoDB | Bigtable |
| Kudu | Kudu (CDP Private Cloud only) | No direct equivalent | No direct equivalent | No direct equivalent |
| Oozie | CDE (Airflow-based) | ADF | MWAA (Managed Airflow) | Cloud Composer |
| Ranger | Ranger (SDX) | Purview + RBAC | Lake Formation | Dataplex |
| Atlas | Atlas (SDX) | Microsoft Purview | AWS Glue Catalog | Dataplex |
| Hue | Hue (CDP) | Fabric UI / Synapse Studio | Athena Console | BigQuery UI |

---

## 4. Data Architecture Patterns on Cloudera

### Hadoop Data Lake (Traditional CDH/HDP Pattern)

```
Sources → NiFi (Ingest) → HDFS Raw Zone → Spark (Transform) → HDFS Curated Zone → Impala / Hive → BI
```

- Raw zone: immutable, compressed (Avro/ORC), partitioned by ingestion date
- Curated zone: ORC or Parquet, partitioned by business key + date
- Impala for ad-hoc SQL; Hive for batch; Spark for complex transforms

### Lakehouse Pattern on CDP (Modern)

Migrate from traditional Hive tables to **Apache Iceberg** (the open table format replacing Hive ACID and Kudu for most use cases on CDP):

```
Raw (ORC/Parquet on HDFS) → Iceberg Tables (Curated) → CDW Impala / Hive LLAP → BI
```

**Why Iceberg on CDP**:
- ACID transactions without locking
- Schema evolution (add/drop/rename columns without rewriting)
- Time travel and snapshot isolation
- Partition evolution — change partitioning without data migration
- Works with Impala, Hive, and Spark simultaneously

### Streaming Architecture on CDP

```
Source Systems → Kafka (SMM for monitoring)
                    ├── NiFi (stateless routing, enrichment)
                    └── Spark Structured Streaming (stateful aggregations)
                              ↓
                    HDFS / Kudu / Iceberg (landing)
                              ↓
                    Impala (real-time queries)
```

**Kafka → NiFi vs. Kafka → Spark decision**:
- NiFi: routing, format conversion, fan-out, no aggregation needed
- Spark Streaming: stateful operations, windowed aggregations, ML scoring

---

## 5. Security & Governance (Ranger + Atlas)

### Apache Ranger — Authorization

Ranger provides centralized policy management across all CDP services.

**Policy types**:
| Policy Type | Applies To | Example |
|-------------|-----------|---------|
| Resource-based | HDFS paths, Hive DB/table/column, Kafka topics | `ALLOW finance_team READ ON hive://gold_db/transactions` |
| Row-level filter | Hive / Impala tables | `WHERE region = {USER.region}` |
| Column masking | Sensitive columns (PII, PCI) | Mask `account_number` for non-privileged users |
| Tag-based | Atlas tags flowing to Ranger | Auto-deny access to columns tagged `PII` for non-compliance group |

> **Best practice**: Use tag-based policies wherever possible — tagging a column `PII` in Atlas automatically enforces masking in Ranger across all query engines without updating individual policies.

### Apache Atlas — Metadata & Lineage

Atlas auto-captures:
- HDFS file metadata
- Hive/Impala table definitions
- Spark job lineage (source → transform → target)
- NiFi flow lineage
- Kafka topic schemas

**Lineage propagation**: Atlas traces column-level lineage through Spark and Hive — critical for regulatory audits (SAMA, GDPR, Basel III).

**Tagging strategy**:
```
Sensitivity Tags:  PII, PCI, PHI, Confidential, Internal, Public
Domain Tags:       Finance, HR, Customer, Operations
Quality Tags:      Certified, Experimental, Deprecated
```

### Kerberos & Authentication
- All CDP components require Kerberos (MIT Kerberos or Active Directory integration)
- Use **IDBroker** (CDP Public Cloud) to map Kerberos identities to cloud IAM roles — no static cloud credentials stored in cluster
- TLS everywhere — enable wire encryption for all inter-service communication
- LDAP/AD sync for user/group management via Cloudera Manager

---

## 6. Networking & Infrastructure

### On-Premise Network Architecture

```
Corporate Network
    └── Cloudera Cluster Network (isolated VLAN recommended)
            ├── Master Nodes (NameNode, ResourceManager, HiveServer2) — dedicated hosts
            ├── Worker Nodes (DataNode, NodeManager) — high-disk, high-RAM
            ├── Edge Nodes (NiFi, Kafka brokers, external connectivity) — DMZ-adjacent
            └── Utility Nodes (Cloudera Manager, Ranger, Atlas)
```

**Hardware sizing rules of thumb**:
| Node Type | CPU | RAM | Disk |
|-----------|-----|-----|------|
| Master | 16–32 cores | 128–256 GB | 2× SSD (OS + logs) |
| Worker | 24–48 cores | 256–512 GB | 12–24× HDD (HDFS data) |
| Edge | 8–16 cores | 64–128 GB | 2× SSD |

**HDFS Replication Factor**:
- Default: 3 (one per rack)
- Never go below 2 for production data
- Use rack awareness to ensure replicas span physical racks

### CDP Public Cloud Networking (Azure Example)

```
Azure VNet
    ├── Subnet: Control Plane connectivity (outbound to Cloudera SaaS)
    ├── Subnet: Data Lake (Ranger, Atlas, IDBroker nodes)
    ├── Subnet: Data Hub Workers (ephemeral — scale up/down)
    └── Private Endpoints: ADLS Gen2, Key Vault
```

- Use Private Endpoints for ADLS Gen2 — never expose storage publicly
- NSG rules: Allow intra-cluster communication on all ports; restrict inbound to jump host only
- IDBroker subnet needs outbound HTTPS to Cloudera Control Plane

---

## 7. Performance Tuning

### Impala Tuning
- **Statistics**: Always run `COMPUTE STATS <table>` after large data loads — Impala's query planner depends on them
- **Partitioning**: Partition large tables by date; use `PARTITION PRUNING` in WHERE clauses
- **File format**: ORC and Parquet outperform Text/Avro for analytical queries — use Parquet for Impala
- **Memory**: Set `MEM_LIMIT` per query to prevent one query starving the cluster
- **Admission control**: Configure resource pools in Impala with queue limits to prevent overload

### Spark on YARN Tuning
- **Dynamic allocation**: Enable for production batch jobs; disable for streaming (fixed executors better)
- **Executor sizing**: `spark.executor.memory` = 75% of worker RAM / number of executors per worker
- **Shuffle partitions**: Default 200 is too high for small datasets and too low for large ones — tune `spark.sql.shuffle.partitions`
- **Kryo serialization**: Use instead of Java serialization for 10–20% speedup on large jobs
- **Off-heap memory**: Enable for jobs processing large objects to reduce GC pressure

### HDFS Small Files Problem
- Symptom: Millions of small files → NameNode memory exhaustion, slow Impala/Spark scans
- Fix: Compact with `INSERT OVERWRITE ... SELECT * FROM ...` or use Hadoop Archive (HAR) for cold data
- Prevention: Never write one file per Kafka message — batch in NiFi before landing to HDFS

---

## 8. Anti-Patterns & Common Mistakes

| Anti-Pattern | Problem | Correct Approach |
|-------------|---------|-----------------|
| Storing all data in Text/CSV on HDFS | 5–10× slower queries | Convert to ORC or Parquet at Bronze |
| No partition pruning in queries | Full table scans on petabyte tables | Always filter on partition column |
| Replication factor = 1 | Single point of data loss | Minimum 2, prefer 3 |
| Using Hive for interactive queries | Too slow (minutes per query) | Impala for interactive; Hive for batch |
| Ignoring Kerberos in dev clusters | Dev habits break in prod | Enable Kerberos from day one |
| No COMPUTE STATS after loads | Poor Impala query plans | Automate stats after every pipeline run |
| Using YARN default queue for all jobs | Resource contention, SLA violations | Define resource pools per workload type |
| Running CDH/HDP past EoL | No security patches, CVEs unmitigated | Migrate to CDP Private Cloud or cloud |
| Ranger policies at file level only | No column/row masking | Use Hive/Impala table-level policies |
| One cluster for all environments | Dev jobs kill prod performance | Separate clusters or at minimum YARN queues |

---

## 9. Migration: CDH/HDP → CDP

### Migration Approach Options

| Approach | Risk | Effort | When |
|----------|------|--------|------|
| **In-place upgrade** (CM upgrade path) | High | Low | Small cluster, low complexity |
| **Side-by-side migration** | Low | High | Large cluster, parallel validation |
| **Replatform to CDP Public Cloud** | Medium | Medium | Cloud-ready workloads, scaling needs |

### Side-by-Side Migration Steps
1. **Assessment**: Inventory all tables, pipelines (Oozie workflows, Spark jobs, NiFi flows), Ranger policies, Atlas tags
2. **CDP cluster build**: New CDP Private Cloud Base cluster alongside existing CDH/HDP
3. **Data migration**: Use Cloudera Replication Manager to replicate HDFS data and Hive metastore
4. **Policy migration**: Export Ranger policies from CDH → import into CDP (JSON export/import)
5. **Atlas metadata**: Re-crawl CDP cluster; Atlas lineage rebuilds from scratch via hooks
6. **Job migration**: Test each Oozie workflow / Spark job on CDP; migrate to CDE (Airflow) where possible
7. **Cutover**: Redirect sources and consumers; keep CDH in read-only mode for 2–4 weeks rollback window
8. **Decommission**: Remove CDH after validation period

### Key Compatibility Risks
- **Hive 3 vs Hive 2**: Significant syntax changes (ACID tables default, transactional behavior); audit all HQL
- **Spark 3 vs Spark 2**: Breaking API changes in Dataset/DataFrame; test all jobs
- **Oozie → Airflow (CDE)**: Full rewrite of workflows — budget significant effort
- **Impala 4 vs Impala 2/3**: Generally backward compatible; test complex queries

---

## 10. Migration: Cloudera → Cloud (Azure / AWS / GCP)

### Migration Strategy Selection

| Strategy | Description | Best For |
|----------|-------------|---------|
| **Lift & Shift** | Run CDP Public Cloud (same stack, cloud infrastructure) | Minimize rewrite risk; team comfort with Cloudera |
| **Re-platform** | Replace Cloudera components with native cloud services | Long-term cost optimization; cloud-native skills |
| **Hybrid** | Keep Cloudera on-prem for some workloads, move others | Regulatory data sovereignty requirements |

### Re-platform Component Map (Azure)

| Cloudera | Azure Target | Notes |
|----------|-------------|-------|
| HDFS | ADLS Gen2 | Direct replacement; use AzCopy or distcp for migration |
| Hive (batch) | Fabric Notebooks / ADF | Rewrite HQL as Spark/SQL |
| Impala | Fabric Data Warehouse / Synapse | Re-test query performance |
| Spark | Fabric Notebooks / Databricks | PySpark largely compatible |
| NiFi | ADF + Event Hubs | Map NiFi processors to ADF activities |
| Kafka | Event Hubs (Kafka API) | Kafka-compatible; minimal code change |
| Ranger | Microsoft Purview + RBAC | Map Ranger policies to Purview + Entra ID groups |
| Atlas | Microsoft Purview | Auto-scan replaces Atlas hooks |
| Oozie | ADF Pipelines / Fabric Pipelines | Full rewrite |
| HBase | Azure Cosmos DB (NoSQL API) | Schema redesign likely needed |
| Kudu | No direct equivalent | Evaluate Cosmos DB or Fabric Warehouse |

### Data Migration Approach
1. **Hadoop DistCp**: Fastest bulk transfer from HDFS to ADLS Gen2 (`hadoop distcp hdfs://... abfss://...`)
2. **Azure Data Box**: For very large datasets (>100 TB) where network transfer is impractical
3. **Incremental sync**: Use Cloudera Replication Manager or a custom distcp loop during parallel run period
4. **Hive Metastore migration**: Use Apache Atlas export or manual DDL scripting; re-create tables in target metastore

### Migration Timeline Estimates

| Scope | Lift & Shift | Re-platform |
|-------|-------------|-------------|
| Small (< 20 pipelines, < 10 TB) | 2–3 months | 3–5 months |
| Medium (20–100 pipelines, 10–100 TB) | 4–6 months | 8–12 months |
| Large (100+ pipelines, > 100 TB) | 6–12 months | 12–24 months |

### Key Migration Risks

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| Hive SQL incompatibility with target | High | Run automated SQL compatibility scan before migration |
| Ranger policy gaps in target platform | Medium | Map all policies; validate with security team before cutover |
| Performance regression (Impala → Synapse/BigQuery) | Medium | Benchmark top 50 queries on target before cutover |
| Data loss during HDFS → Cloud migration | Low | Validate row counts and checksums post-migration |
| Team skill gap on cloud services | High | Plan training / hiring 3–6 months before migration start |
| Kudu workloads with no cloud equivalent | Medium | Evaluate early; may need application redesign |
