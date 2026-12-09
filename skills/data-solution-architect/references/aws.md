# AWS — Data Platform Patterns & Architecture Guide

## Table of Contents
1. [AWS Data Platform Overview](#1-aws-data-platform-overview)
2. [Modern Data Architecture on AWS](#2-modern-data-architecture-on-aws)
3. [Ingestion Patterns](#3-ingestion-patterns)
4. [Storage & Lake Formation](#4-storage--lake-formation)
5. [Processing & Compute](#5-processing--compute)
6. [Serving & Analytics](#6-serving--analytics)
7. [Streaming Architecture](#7-streaming-architecture)
8. [Security & Governance](#8-security--governance)
9. [Networking](#9-networking)
10. [Cost Optimization](#10-cost-optimization)
11. [Anti-Patterns & Common Mistakes](#11-anti-patterns--common-mistakes)
12. [Migration Paths to AWS](#12-migration-paths-to-aws)

---

## 1. AWS Data Platform Overview

### Core Data Services Map

| Layer | Primary Service | Alternative |
|-------|----------------|-------------|
| **Object Storage** | S3 | — |
| **Data Catalog** | AWS Glue Data Catalog | Apache Hive Metastore |
| **Batch ETL** | AWS Glue (Spark) | EMR, MWAA + custom |
| **Orchestration** | MWAA (Managed Airflow) | Step Functions, EventBridge |
| **Stream Ingestion** | Kinesis Data Streams | MSK (Managed Kafka) |
| **Stream Processing** | Kinesis Data Analytics (Flink) | EMR Spark Streaming |
| **Data Warehouse** | Redshift | Athena (serverless) |
| **Interactive SQL** | Athena | Redshift Spectrum |
| **Big Data / Spark** | EMR | Glue Spark |
| **ML Platform** | SageMaker | EMR + MLflow |
| **BI** | QuickSight | Partner (Tableau, Power BI) |
| **Governance** | Lake Formation | Macie (PII detection) |
| **CDC / Replication** | DMS (Database Migration Service) | Debezium on MSK |

---

## 2. Modern Data Architecture on AWS

### Lake House Architecture (AWS Reference Pattern)

```
Sources
  │
  ├── Batch (RDS, On-prem DB, Files)
  │       └── DMS / Glue → S3 Raw (Bronze)
  │
  └── Streaming (App events, IoT)
          └── Kinesis / MSK → Kinesis Firehose → S3 Raw (Bronze)

S3 Raw (Bronze)
  └── Glue / EMR Spark → S3 Curated (Silver) [Parquet / Iceberg]
                └── Glue / EMR Spark → S3 Serving (Gold) [Iceberg / Parquet]
                        ├── Redshift Spectrum (external table over S3)
                        ├── Athena (ad-hoc SQL)
                        └── QuickSight / BI tools
```

### Medallion on S3

| Layer | S3 Prefix Convention | Format | Glue Table |
|-------|---------------------|--------|------------|
| Bronze | `s3://bucket/raw/domain/entity/year=.../` | JSON, CSV, Avro as-is | External (raw) |
| Silver | `s3://bucket/curated/domain/entity/year=.../` | Parquet or Iceberg | Glue Catalog |
| Gold | `s3://bucket/serving/domain/entity/` | Parquet or Iceberg | Glue Catalog |

**Apache Iceberg on AWS** (strongly recommended over Hive tables):
- Native support in Athena, Glue, EMR, and Redshift Spectrum
- ACID transactions, schema evolution, time travel
- Use `glue:CreateTable` with `TableType=ICEBERG` to register

---

## 3. Ingestion Patterns

### Batch Ingestion

**AWS Glue (Spark-based, serverless)**:
- Best for: cloud-native ETL with minimal ops overhead
- Use Glue job bookmarks for incremental loads — tracks processed S3 objects/DynamoDB keys
- Glue DynamicFrame vs. Spark DataFrame: use DynamicFrame for schema flexibility; convert to DataFrame for performance-sensitive transforms

**AWS DMS (Database Migration Service)**:
- Best for: CDC replication from OLTP sources (Oracle, SQL Server, MySQL, PostgreSQL)
- Full load + ongoing replication mode: migrates initial snapshot then streams changes via CDC
- Target: S3 (Parquet), Redshift, or Kinesis
- Limitation: No transformation logic — land raw, transform with Glue

**Custom Glue Python Shell / PySpark**:
- REST API ingestion, complex business logic
- Use Glue Connections for JDBC sources; store credentials in Secrets Manager

### Streaming Ingestion

**Kinesis Data Streams → Firehose → S3**:
```
Producer (app/IoT) → Kinesis Streams → Kinesis Firehose → S3 (buffered, Parquet conversion)
                                                         → Redshift (direct COPY)
```
- Firehose handles batching, compression (GZIP/Snappy), format conversion (JSON → Parquet), and S3 partitioning automatically
- Buffer size: 64–128 MB / 60–300 seconds — tune based on latency vs. cost trade-off

**MSK (Managed Kafka) → S3**:
- Use MSK Connect with S3 Sink Connector for Kafka → S3 landing
- Use MSK → Lambda for lightweight event-driven processing
- Prefer MSK over Kinesis when: multi-consumer fan-out needed, Kafka ecosystem tools required (ksqlDB, Kafka Streams)

---

## 4. Storage & Lake Formation

### S3 Design Principles

**Bucket strategy** (use separate buckets per environment, not prefixes):
```
s3://companyname-data-raw-prod/
s3://companyname-data-curated-prod/
s3://companyname-data-serving-prod/
s3://companyname-data-raw-dev/
...
```

**S3 Storage Classes for cost optimization**:
| Class | Use Case | Cost |
|-------|----------|------|
| S3 Standard | Hot data (< 30 days) | Highest |
| S3 Standard-IA | Warm data (30–90 days) | ~45% cheaper |
| S3 Glacier Instant Retrieval | Cold archive, ms retrieval needed | ~68% cheaper |
| S3 Glacier Deep Archive | Regulatory archive (7+ years) | Lowest |

Use **S3 Lifecycle Policies** to automate tier transitions — e.g., move raw Bronze to IA after 30 days, Glacier after 1 year.

### AWS Lake Formation

Lake Formation is the governance layer on top of S3 + Glue Catalog. Always use it for enterprise data lakes.

**Key capabilities**:
- Fine-grained access control: database, table, column, and row-level
- Tag-based access control (LF-Tags) — assign tags to resources, grant access to tag combinations
- Data sharing across AWS accounts (via RAM + Lake Formation)
- Cross-account data access without data copy

**LF-Tag strategy** (recommended over resource-based for scale):
```
Sensitivity=PII | Sensitivity=Confidential | Sensitivity=Public
Domain=Finance  | Domain=HR | Domain=Customer
Environment=Prod | Environment=Dev
```

Grant access: `ALLOW data_scientists WHERE Sensitivity=Public AND Domain=Finance`

---

## 5. Processing & Compute

### Glue vs. EMR Decision

| Dimension | AWS Glue | Amazon EMR |
|-----------|----------|-----------|
| Ops overhead | None (serverless) | High (cluster mgmt) |
| Startup time | 2–5 min cold start | 5–15 min cluster start |
| Cost (bursty) | Lower (pay per DPU-hour) | Higher (EC2 always running) |
| Cost (continuous) | Higher (DPU premium) | Lower (Reserved/Spot) |
| Customization | Limited Spark config | Full control |
| Streaming | Glue Streaming (limited) | Spark Structured Streaming |
| Use case | ETL jobs, batch transforms | Long-running Spark, Hive, HBase |

> **Rule of thumb**: Use Glue for ETL pipelines < 2 hours. Use EMR for heavy engineering, ML preprocessing, or when you need fine-grained Spark tuning.

### EMR Best Practices
- **EMR on EKS**: Containerized Spark on Kubernetes — good for microservice-style data workloads
- **EMR Serverless**: No cluster management, auto-scales workers — closer to Glue but with full Spark control
- **Spot Instances**: Use for task nodes (not core/master) — up to 70% cost saving with graceful preemption handling
- **Instance Fleet**: Mix instance types to increase Spot availability
- **Bootstrap Actions**: Use to install custom libraries at cluster launch

### Step Functions for Orchestration
Use Step Functions when: pipeline has complex branching, parallel branches, error/retry logic, and Lambda integration.
Use MWAA (Airflow) when: data engineering team is Airflow-familiar, complex DAG dependencies, sensor-based triggering.

---

## 6. Serving & Analytics

### Redshift Architecture

**Cluster types**:
| Type | Best For |
|------|---------|
| RA3 (managed storage) | Large warehouse, storage and compute scale independently |
| Serverless | Variable/unpredictable workloads, dev/test |
| Dense Compute (DC2) | Small-medium, latency-sensitive |

**Redshift Spectrum**: Query S3 data directly from Redshift without loading — ideal for Gold layer on S3 with Redshift as query engine.

**Distribution styles** (critical for performance):
- `EVEN`: Uniform distribution — use for fact tables without a clear join key
- `KEY`: Distribute by join column — co-locates matching rows for joins
- `ALL`: Replicate to all nodes — use for small dimension tables (< 3 GB)

**Sort keys**:
- `COMPOUND`: Best for range queries on single column (e.g., date)
- `INTERLEAVED`: Best for multi-column equality filters — use sparingly (high vacuum cost)

### Athena (Serverless SQL on S3)
- Pay per query ($5/TB scanned) — optimize with Parquet + partitioning to reduce scan
- Use **Athena workgroups** to enforce per-team cost limits
- Use **Athena prepared statements** for parameterized queries in applications
- Best for: ad-hoc analysis, data exploration, lightweight reporting
- Not for: sub-second BI dashboards, highly concurrent workloads (use Redshift)

---

## 7. Streaming Architecture

### Real-Time Pattern (Kinesis + Flink)

```
Events → Kinesis Data Streams
              └── Kinesis Data Analytics (Flink)
                      ├── Aggregations / anomaly detection
                      └── Kinesis Firehose → S3 (near-real-time landing)
                                          → DynamoDB (stateful lookups)
                                          → OpenSearch (search/alerting)
```

### Lambda Architecture on AWS
For platforms needing both real-time and batch accuracy:

```
Batch Layer:  S3 → Glue → Redshift (accurate, T+1)
Speed Layer:  Kinesis → Flink → DynamoDB / ElastiCache (fast, approximate)
Serving:      Application queries DynamoDB for real-time, Redshift for historical
```

> Modern preference: **Kappa Architecture** — single streaming pipeline that also handles batch (replay from S3/Kafka). Simpler to maintain. Use Lambda only when batch accuracy is legally required alongside real-time.

---

## 8. Security & Governance

### IAM Design for Data Platforms

**Role-based pattern** (never use long-lived access keys):
```
Human users     → IAM Identity Center (SSO) → Permission Sets → Roles
Glue/EMR jobs   → IAM Service Role (least privilege per job)
Lambda          → Execution Role
Cross-account   → Trust Policy + assume role
```

**S3 bucket policy + Lake Formation**: S3 bucket policies should DENY everything except the Lake Formation service role — let LF handle all fine-grained access.

### Data Encryption
| At Rest | In Transit |
|---------|-----------|
| S3: SSE-S3 (default), SSE-KMS (controlled keys), SSE-C (customer keys) | TLS 1.2+ enforced on all service endpoints |
| Redshift: AES-256 with KMS | VPC endpoints for S3 (no internet) |
| Glue: encrypted job bookmarks, encrypted metadata catalog | PrivateLink for cross-VPC service access |

### Amazon Macie
- Automatically discovers and classifies PII in S3 (credit cards, SSNs, emails)
- Integrates with Security Hub and EventBridge for automated remediation
- Run Macie discovery jobs on Bronze/Raw buckets regularly

### AWS Audit & Compliance
- **CloudTrail**: All API calls logged — enable in all regions, centralize to a dedicated security account
- **AWS Config**: Tracks configuration changes — define rules for compliance (e.g., "S3 buckets must have encryption enabled")
- **Security Hub**: Aggregates findings from Macie, GuardDuty, Config into a single compliance dashboard

---

## 9. Networking

### VPC Design for Data Platforms

```
AWS Account (Data Platform)
└── VPC: 10.0.0.0/16
      ├── Private Subnet A (10.0.1.0/24) — Glue, EMR, Redshift
      ├── Private Subnet B (10.0.2.0/24) — RDS, DMS replication instance
      ├── Private Subnet C (10.0.3.0/24) — MSK brokers
      └── VPC Endpoints (no internet required):
              ├── S3 Gateway Endpoint (free)
              ├── Glue Interface Endpoint
              ├── Secrets Manager Interface Endpoint
              └── KMS Interface Endpoint
```

**VPC Endpoints**: Always use for S3, Glue, Secrets Manager, KMS — keeps traffic within AWS backbone, reduces NAT Gateway costs.

**On-premise connectivity**:
- AWS Direct Connect: Dedicated private connection (1–100 Gbps) — use for large-scale data transfers
- VPN Gateway: Encrypted tunnel over internet — use for low-volume or backup connectivity

### Transit Gateway
For multi-account / multi-VPC architectures — routes traffic between VPCs and on-premise without N×(N-1) VPC peering complexity.

---

## 10. Cost Optimization

| Service | Optimization Lever |
|---------|-------------------|
| **S3** | Lifecycle policies, Intelligent-Tiering for unpredictable access, S3 Inventory to find orphaned data |
| **Glue** | Right-size DPUs, use G.1X for memory-intensive vs G.2X, enable job bookmarks to skip reprocessing |
| **EMR** | Spot instances for task nodes, auto-scaling, terminate clusters when idle |
| **Redshift** | Pause serverless when unused, use Reserved Instances for stable RA3 clusters, Concurrency Scaling only when needed |
| **Athena** | Parquet + Snappy compression reduces scanned data by 60–90%, partition pruning, workgroup query cost limits |
| **Kinesis** | Right-size shard count (1 shard = 1 MB/s in, 2 MB/s out), use enhanced fan-out only when sub-70ms latency required |

---

## 11. Anti-Patterns & Common Mistakes

| Anti-Pattern | Problem | Correct Approach |
|-------------|---------|-----------------|
| Storing everything in S3 Standard | Unnecessary storage cost | Implement lifecycle policies from day one |
| One IAM user / access key for all jobs | Security blast radius, no audit trail | Service roles per job, no long-lived keys |
| No S3 partitioning | Athena/Glue full scans, high cost | Partition by date at minimum |
| Skipping Lake Formation | Table-level S3 bucket policies don't scale | Use LF for all fine-grained access control |
| Glue for everything including heavy Spark | Cold starts and DPU costs spiral | Use EMR Serverless for heavy/frequent jobs |
| Single AWS account for all environments | Dev cost bleeds into prod, no blast radius isolation | Separate accounts per environment (AWS Organizations) |
| Loading raw JSON into Redshift | Slow queries, storage waste | Transform to columnar (Parquet/Iceberg) before Redshift load |
| Ignoring Redshift distribution keys | Massive data redistribution during joins | Model distribution keys based on most frequent join pattern |
| No query result caching | Repeated identical queries cost money | Enable Redshift result caching, Athena workgroup result reuse |

---

## 12. Migration Paths to AWS

### On-Premise → AWS (Common Patterns)

| Source | AWS Target | Tool |
|--------|-----------|------|
| Oracle / SQL Server | S3 + Glue + Redshift | DMS (full load + CDC) |
| Hadoop / HDFS | S3 | S3DistCp, AWS DataSync |
| Teradata | Redshift | AWS SCT + DMS |
| Informatica pipelines | AWS Glue | Manual rewrite (ETL replatform) |
| SSIS packages | AWS Glue / Step Functions | Manual rewrite |
| On-prem Kafka | MSK | MirrorMaker 2 |

### Migration Phases
1. **Assess**: AWS Migration Evaluator — inventory workloads, model costs
2. **Design**: Define target architecture, VPC, IAM, Lake Formation policies
3. **Pilot**: Migrate 2–3 non-critical pipelines end-to-end
4. **Migrate**: Parallel run (old + new), validate row counts, reconcile outputs
5. **Cut over**: Redirect producers and consumers, decommission on-prem pipelines
6. **Optimize**: Right-size instances, implement lifecycle policies, tune Redshift

### Timeline Estimates
| Scope | Duration |
|-------|---------|
| Small (< 20 pipelines) | 3–5 months |
| Medium (20–100 pipelines) | 6–12 months |
| Large (100+ pipelines, multi-system) | 12–24 months |
