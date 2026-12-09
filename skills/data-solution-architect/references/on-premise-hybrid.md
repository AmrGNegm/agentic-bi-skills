# On-Premise & Hybrid — Data Platform Patterns & Architecture Guide

## Table of Contents
1. [On-Premise Data Platform Landscape](#1-on-premise-data-platform-landscape)
2. [Hybrid Architecture Patterns](#2-hybrid-architecture-patterns)
3. [ETL & Integration Tools](#3-etl--integration-tools)
4. [Database & Warehouse Technologies](#4-database--warehouse-technologies)
5. [Data Ingestion & CDC Patterns](#5-data-ingestion--cdc-patterns)
6. [Connectivity: On-Prem ↔ Cloud](#6-connectivity-on-prem--cloud)
7. [Security & Governance On-Premise](#7-security--governance-on-premise)
8. [Infrastructure & Networking](#8-infrastructure--networking)
9. [Migration Planning](#9-migration-planning)
10. [Anti-Patterns & Common Mistakes](#10-anti-patterns--common-mistakes)
11. [Tool Comparison Tables](#11-tool-comparison-tables)

---

## 1. On-Premise Data Platform Landscape

### Common On-Premise Stack Profiles

| Profile | Typical Stack | Typical Org Size |
|---------|--------------|-----------------|
| **Traditional Enterprise DW** | Oracle / Teradata + Informatica PowerCenter + Business Objects / Cognos | Large enterprise, financial sector |
| **Microsoft Stack** | SQL Server + SSIS + SSAS + Power BI Report Server | Mid-market, government |
| **IBM Stack** | IBM Db2 / Netezza + IBM DataStage + Cognos | Large enterprise, telco, banking |
| **Open Source Hadoop** | CDH / HDP (Hive, Spark, HDFS) + Oozie + HUE | Tech-forward enterprise |
| **Mixed / Legacy** | Combination of above, often acquired systems | Post-M&A enterprises |

### Key On-Premise Challenges Driving Cloud Migration
- Hardware refresh cycles (3–5 years, high CapEx)
- Storage scaling — must over-provision to avoid running out
- No elasticity — peak load sizing means idle capacity in off-peak
- Patching and upgrade burden on internal teams
- Lack of managed ML/AI capabilities
- Talent retention — engineers prefer cloud-native skills

---

## 2. Hybrid Architecture Patterns

### Pattern 1: Cloud Landing Zone (Most Common Entry Pattern)

Keep existing on-prem systems running; add cloud as a new consumption and analytics layer.

```
On-Premise Sources (ERP, CRM, Core Banking, Files)
        │
        ├── SFTP / File Transfer      → Cloud Object Storage (S3 / ADLS / GCS)
        ├── JDBC / Database Link      → Cloud ETL (ADF / Glue / Dataflow)
        └── CDC (Debezium / DMS)      → Cloud Streaming (Event Hubs / Kinesis / Pub/Sub)
                                                │
                                        Cloud Data Platform
                                        (Lakehouse / Warehouse)
                                                │
                                          BI & Analytics
                                       (Power BI / Tableau)
```

**When to use**: Org wants cloud analytics without decommissioning on-prem transactional systems. Source-of-record stays on-prem; analytics moves to cloud.

---

### Pattern 2: Bidirectional Hybrid (Operational + Analytics)

```
On-Premise                          Cloud
──────────                          ─────
Core Banking (OLTP)   ←──────────── Enriched data write-back
      │                             (ML scores, aggregates)
      └──── CDC ──────────────────► Cloud Lakehouse
                                          │
                                    ML Model Training
                                          │
                                    Scored results ──► On-prem application
```

**When to use**: ML models trained on cloud need to serve predictions back to on-prem applications. Common in fraud detection, recommendation engines.

---

### Pattern 3: Hybrid with Data Sovereignty Boundary

```
Regulated Data (stays on-prem)        Non-Regulated Data (cloud)
──────────────────────────────        ──────────────────────────
PII, financial records                Aggregated, anonymized
Patient data (HIPAA)                  Operational metrics
Government classified data            Product analytics

        │                                     │
   On-Prem DW / Vault              Cloud Data Platform
        │                                     │
        └──── Anonymized / Aggregated ────────┘
              (no raw PII crosses boundary)
```

**When to use**: Regulatory constraints (SAMA, PDPL, GDPR, HIPAA) prohibit certain data from leaving on-prem or specific geographic regions.

---

### Pattern 4: Burst-to-Cloud (Elastic Compute Hybrid)

```
On-Prem Cluster (baseline capacity, always running)
        │
        └── Overflow jobs / peak processing ──► Cloud Spark (EMR / Dataproc / Databricks)
                                                        │
                                               Results written back to on-prem
                                               or cloud serving layer
```

**When to use**: On-prem cluster sized for average load; cloud absorbs seasonal peaks (e.g., year-end financial close, batch re-processing).

---

### Pattern 5: Parallel Run / Shadow Mode (Migration Transition)

```
On-Prem (existing, source of truth)
        │
        ├──── Existing pipelines ──► On-prem DW ──► Existing BI
        │
        └──── Replicated data ────► Cloud Platform ──► New BI (validation)
```

**When to use**: During cloud migration — run both systems simultaneously, validate output parity, then cut over. Typically 1–3 months parallel run period.

---

## 3. ETL & Integration Tools

### Informatica PowerCenter (On-Premise)

The most widely deployed enterprise ETL tool in large organizations (banking, telco, insurance).

**Architecture components**:
- **Repository Service**: Stores metadata, mappings, workflows
- **Integration Service**: Executes ETL sessions
- **PowerCenter Designer**: Mapping development IDE
- **Workflow Manager**: Orchestration of sessions and tasks
- **Repository Manager**: Admin, deployment, version control

**Key concepts**:
| Concept | Description |
|---------|-------------|
| **Mapping** | Data transformation logic (source → transformation → target) |
| **Session** | Runtime instance of a mapping with configuration |
| **Workflow** | Orchestration of sessions with dependencies, conditions, and scheduling |
| **Transformation** | Individual component (Filter, Aggregator, Joiner, Router, Lookup, etc.) |
| **Parameter file** | Externalizes connection strings, paths — enables env promotion |

**Best practices**:
- Always use **parameter files** — never hardcode connection strings in mappings
- Use **pushdown optimization** where possible — offloads transformations to database engine
- Partitioned pipelines for large tables — use **pipeline partitioning** with round-robin or key-range
- **Version control**: Export all objects to XML and commit to Git
- **Session recovery**: Enable for long-running sessions — resumes from last checkpoint on failure

**Migration to cloud (Informatica IICS)**:
Informatica Intelligent Cloud Services (IICS) is the cloud-native successor. Mappings migrate with moderate effort — most transformation logic is compatible; connection objects and workflow orchestration need rebuilding.

---

### IBM DataStage

IBM's enterprise ETL platform, common in Db2 / Netezza environments.

**Architecture**:
- **Information Server Engine**: Core ETL execution
- **DataStage Designer / Flow Designer**: Job development
- **DataStage Director**: Monitor, run, and schedule jobs
- **DataStage Manager**: Admin and metadata

**Key concepts**:
| Concept | Description |
|---------|-------------|
| **Parallel job** | Distributed ETL job using multiple stages and partitioning |
| **Server job** | Legacy single-threaded job (avoid for new development) |
| **Stage** | Individual component (Transformer, Join, Filter, Aggregator, etc.) |
| **Link** | Data flow connection between stages |
| **Parameter set** | Externalized configuration (equivalent to Informatica parameter file) |

**Migration path**: IBM DataStage → AWS Glue, Azure ADF, or Informatica IICS. No automated migration tool — manual rewrite required. Prioritize by business criticality and data volume.

---

### Microsoft SSIS (SQL Server Integration Services)

The standard ETL tool in Microsoft on-prem environments.

**Package types**:
- **Control Flow**: Orchestration logic (loops, conditions, event handlers)
- **Data Flow**: ETL transformation pipeline within a task
- **Connection Managers**: Reusable data source/target definitions

**Deployment models**:
- **Project Deployment** (recommended): Deploy entire project to SSISDB catalog; parameterized environments for Dev/UAT/Prod
- **Package Deployment** (legacy): Deploy individual .dtsx files to file system

**Migration to cloud**:
- SSIS → **Azure Data Factory (SSIS IR)**: Lift-and-shift — run existing SSIS packages in ADF using Azure-SSIS Integration Runtime. No rewrite needed; ideal for quick migration.
- SSIS → **ADF native pipelines**: Replatform — rewrite as ADF activities. Better long-term, more cloud-native.
- SSIS → **Fabric Data Factory**: Same as ADF, with Fabric workspace integration.

---

### Apache NiFi (On-Premise & Hybrid)

Open-source data routing and transformation platform. Common in Cloudera environments and as a standalone ingestion hub.

**Key concepts**:
| Concept | Description |
|---------|-------------|
| **FlowFile** | The unit of data in NiFi (content + attributes) |
| **Processor** | Individual operation (GetFile, PutS3, ConvertRecord, RouteOnAttribute) |
| **Connection** | Queue between processors with back-pressure and prioritization |
| **Process Group** | Logical grouping of processors (reusable as a template) |
| **Controller Service** | Shared service (DBCPConnectionPool, AvroSchemaRegistry) |

**NiFi strengths**:
- Visual drag-and-drop pipeline design
- 300+ built-in processors (SFTP, HTTP, Kafka, HDFS, S3, databases)
- Back-pressure and data provenance (full audit trail of data movement)
- Clustering with NiFi Registry for version control

**NiFi migration to cloud**: NiFi is often replaced by cloud-native ingestion (ADF, Glue, Dataflow) for cloud workloads. For hybrid scenarios, keep NiFi as the edge/on-prem ingestion hub routing to cloud.

---

### Apache Kafka (On-Premise)

See also: Cloudera reference (Kafka on CDP), AWS reference (MSK), Azure reference (Event Hubs).

**On-prem Kafka best practices**:
- Minimum 3 brokers for production (odd number for ZooKeeper quorum)
- Replication factor = 3 for critical topics; 2 for non-critical
- Separate ZooKeeper ensemble from Kafka brokers (3 or 5 ZK nodes)
- Use **KRaft mode** (Kafka 3.3+) to eliminate ZooKeeper dependency
- Monitor: consumer group lag, under-replicated partitions, disk usage per broker
- **Schema Registry** (Confluent or Apicurio): Enforce Avro/JSON schema for all topics

**Kafka → Cloud migration options**:
| On-Prem Kafka | Cloud Target | Migration Tool |
|--------------|-------------|---------------|
| Self-managed Kafka | AWS MSK | MirrorMaker 2 |
| Self-managed Kafka | Azure Event Hubs | Kafka protocol compatible — redirect producers |
| Self-managed Kafka | GCP Pub/Sub | Pub/Sub Kafka connector |
| Self-managed Kafka | Confluent Cloud | Cluster Linking (zero-lag replication) |

---

## 4. Database & Warehouse Technologies

### Oracle Database (On-Premise)

**Common use in data platforms**:
- OLTP source: ERP (Oracle EBS, SAP on Oracle), CRM, core banking
- Data Warehouse: Oracle Exadata, Oracle Autonomous DW (on-prem or OCI)

**Key Oracle features relevant to architects**:
| Feature | Purpose |
|---------|---------|
| **Golden Gate** | Real-time CDC replication from Oracle to any target |
| **External Tables** | Query flat files on filesystem via SQL |
| **Partitioning** | Range, list, hash, composite — critical for DW performance |
| **Materialized Views** | Pre-aggregated query results with refresh options |
| **PDB / CDB** | Pluggable database architecture (12c+) — multi-tenancy |

**Oracle → Cloud migration**:
- Oracle → AWS: DMS (full load + CDC); Schema Conversion Tool (SCT) for DDL translation
- Oracle → Azure: Azure DMS; consider Azure SQL or Synapse as target
- Oracle → GCP: Datastream for CDC; BigQuery Migration Service for SQL translation
- Retain Oracle on-prem when: Oracle Golden Gate is deeply embedded, licensing costs manageable, strict data sovereignty required

---

### Teradata (On-Premise / Cloud)

Enterprise data warehouse, common in large financial institutions and telcos.

**Architecture concepts**:
| Concept | Description |
|---------|-------------|
| **AMP (Access Module Processor)** | Processing unit; data is distributed across AMPs |
| **Primary Index (PI)** | Determines data distribution — critical design decision |
| **Secondary Index (SI)** | Additional access path; use sparingly |
| **MLPPI** | Multi-Level Partition Primary Index — combines distribution + partitioning |
| **Fastload / Multiload / BTEQ** | Bulk load utilities |
| **TDMS** | Teradata Migration Suite for cloud migration |

**Primary Index selection** (most impactful design decision):
- Choose column(s) with high cardinality and frequent join/filter usage
- Bad PI → data skew → one AMP overwhelmed → slow queries
- Use `EXPLAIN` to detect skew; `SHOW TABLE` to inspect PI

**Teradata → Cloud migration**:
- AWS: AWS SCT + DMS; Teradata native TPT export to S3
- Azure: Teradata Azure Migration; Synapse or Fabric as target
- GCP: BigQuery Migration Service (best automated SQL translation for Teradata)
- Databricks: Teradata JDBC → Databricks; rewrite BTEQ/SQL as Spark SQL

---

### SQL Server (On-Premise)

**Roles in data platform**:
- OLTP source (most common)
- Data Warehouse (SSAS + SSAS Tabular for semantic layer)
- Staging database for ETL pipelines

**SQL Server → Azure migration paths**:
| Workload | Target |
|---------|-------|
| OLTP / transactional | Azure SQL Managed Instance (near-zero compatibility) |
| Data Warehouse | Azure Synapse / Microsoft Fabric |
| SSAS Tabular | Power BI Premium (import semantic model) |
| SSIS | Azure-SSIS IR (lift-and-shift) or ADF native |

**Azure Database Migration Service (DMS)**: Handles SQL Server → Azure SQL / MI with online (minimal downtime) migration mode.

---

## 5. Data Ingestion & CDC Patterns

### Change Data Capture (CDC) — On-Premise Sources

CDC captures row-level changes (INSERT/UPDATE/DELETE) from source databases without full table scans.

**CDC mechanisms by database**:

| Database | CDC Mechanism | Cloud Tool |
|---------|--------------|-----------|
| Oracle | LogMiner / Golden Gate | AWS DMS, GCP Datastream, Azure DMS |
| SQL Server | SQL Server CDC (transaction log) | AWS DMS, Azure DMS, Debezium |
| MySQL / MariaDB | Binary log (binlog) | Debezium, AWS DMS, GCP Datastream |
| PostgreSQL | Logical replication slots | Debezium, AWS DMS, GCP Datastream |
| DB2 | DB2 CDC / IIDR | IBM CDC, Debezium |
| Oracle GoldenGate | Native replication | GoldenGate for BigData (Kafka target) |

**Debezium** (open-source CDC, Kafka-based):
- Connects to database transaction logs → publishes change events to Kafka topics
- Supported sources: MySQL, PostgreSQL, Oracle, SQL Server, MongoDB, DB2
- Kafka topic per table; change events in Avro or JSON with schema registry
- Deploy as Kafka Connect connectors (standalone or distributed mode)
- **Outbox pattern**: Write events to an "outbox" table → Debezium captures → Kafka; avoids dual-write inconsistency

---

### File-Based Ingestion (Still Common On-Premise)

Many on-prem source systems only export flat files (CSV, fixed-width, XML).

**Reliable file ingestion pattern**:
```
Source System
    └── Drop files to SFTP / shared drive (with .done flag file)
            └── NiFi / ADF / custom script watches for .done flag
                    └── Move file to processing zone
                            └── Validate (row count, checksum, schema)
                                    └── Load to Bronze / staging
                                            └── Archive original file
                                                └── Write success/failure log
```

**Key design rules**:
- Never process a file until a companion `.done` or `.ctrl` file arrives — avoids partial reads
- Always archive raw files before transformation — enables reprocessing
- Validate row counts against control file if provided by source
- Use file naming convention: `<system>_<entity>_<YYYYMMDD>_<sequence>.csv`

---

## 6. Connectivity: On-Prem ↔ Cloud

### Network Connectivity Options

| Option | Bandwidth | Latency | Cost | Use Case |
|--------|-----------|---------|------|---------|
| **Site-to-Site VPN** | Up to 1.25 Gbps | Medium (internet) | Low | Small data volumes, backup connectivity |
| **AWS Direct Connect** | 1–100 Gbps | Low (dedicated) | Medium–High | Production hybrid, large data transfer |
| **Azure ExpressRoute** | 50 Mbps–100 Gbps | Low (dedicated) | Medium–High | Production hybrid, Azure-primary |
| **GCP Cloud Interconnect** | 10–100 Gbps | Low (dedicated) | Medium–High | Production hybrid, GCP-primary |
| **Internet (TLS)** | Variable | High | None | Non-sensitive, low-volume, acceptable latency |

**Recommendation**: Use dedicated connectivity (Direct Connect / ExpressRoute) for any production hybrid data platform with regular large-volume transfers (> 100 GB/day).

---

### Self-Hosted Integration Runtime (SHIR) — Azure ADF / Fabric

Deploy SHIR on a VM inside the corporate network to bridge on-prem sources to ADF/Fabric:

```
Azure ADF (cloud)
    └── SHIR (on-prem VM, inside corporate network)
            ├── JDBC → Oracle / SQL Server / DB2
            ├── File system → Shared drives
            └── SAP BAPI → SAP on-prem
```

**SHIR sizing**:
| Concurrent copy activities | Recommended VM |
|---------------------------|---------------|
| Up to 4 | 4 vCPU, 16 GB RAM |
| Up to 8 | 8 vCPU, 32 GB RAM |
| Up to 16 | 16 vCPU, 64 GB RAM |

- Deploy 2+ SHIR nodes for high availability
- SHIR communicates outbound only (port 443) — no inbound firewall rules needed
- Register SHIR with ADF using authentication key (stored in Key Vault)

---

### AWS Self-Hosted Integration (Glue / DMS)

**AWS Glue with JDBC on-prem**:
- Deploy **AWS Glue Connector** on a VM with Glue VPC endpoint
- Or use **Glue DataBrew** with custom JDBC connector over VPN/Direct Connect

**AWS DMS Replication Instance**:
- Deployed inside a VPC subnet; connects to on-prem DB via VPN or Direct Connect
- Source endpoint: on-prem DB (Oracle, SQL Server, MySQL, etc.)
- Target endpoint: S3, Redshift, Kinesis, Aurora

---

### SAP Integration Patterns

SAP is the most common on-prem source requiring special handling:

| Method | Description | Best For |
|--------|-------------|---------|
| **SAP ODP (Operational Data Provisioning)** | Native SAP extraction via delta queues | BW extractors, CDS views |
| **SAP SLT (Landscape Transformation Replication)** | Real-time CDC from SAP tables | High-frequency SAP replication |
| **BAPI / RFC** | Function module calls via SAP JCo connector | Small lookups, master data |
| **SAP BW Open Hub** | Batch export from SAP BW to flat file or DB | BW-centric landscapes |
| **SAP HANA Smart Data Integration (SDI)** | HANA-native ETL with adapters | HANA-centric architectures |

**Cloud connectors for SAP**:
- Azure: SAP connector in ADF (ODP, BAPI, Table), SAP on Azure reference architectures
- AWS: AWS Glue SAP OData connector; partner solutions (Theobald, Winshuttle)
- GCP: Cloud Data Fusion SAP plugin; partner solutions

---

## 7. Security & Governance On-Premise

### Identity & Access Management

**Active Directory (AD) Integration** — the backbone of on-prem security:
- All data platform services should authenticate against AD via Kerberos or LDAP
- Use **AD groups** (not individual users) for all data access grants — manage membership centrally
- Service accounts: one per system component; password rotation policy enforced
- Privileged accounts (DBA, ETL admin): enforce MFA and separate from standard user accounts

**RBAC Pattern for On-Prem DW**:
```
AD Groups:
  ├── DW_Admins       → Full DDL + DML access
  ├── DW_ETL_Writers  → INSERT/UPDATE on staging and curated schemas only
  ├── DW_Analysts     → SELECT on curated and serving schemas
  ├── DW_BI_Readers   → SELECT on serving schema only (via views)
  └── DW_Auditors     → SELECT on audit/log tables only
```

### Data Masking & Encryption On-Premise

| Technique | Tools | Use Case |
|-----------|-------|---------|
| **Static masking** | Informatica Data Masking, IBM Optim | Mask PII in non-prod environments |
| **Dynamic masking** | Oracle VPD (Virtual Private Database), SQL Server RLS | Mask at query time per user role |
| **Tokenization** | Voltage, Protegrity | Replace PII with tokens for analytics |
| **Transparent Data Encryption (TDE)** | Oracle TDE, SQL Server TDE | Encrypt database files at rest |
| **Column encryption** | Oracle dbms_crypto, SQL Server Always Encrypted | Field-level encryption |

### Data Catalog & Lineage On-Premise

| Tool | Type | Strengths |
|------|------|-----------|
| **Apache Atlas** | Open source | Native Hadoop/Hive lineage, Ranger integration |
| **Informatica Enterprise Data Catalog** | Commercial | Deep Informatica mapping lineage, AI classification |
| **IBM Watson Knowledge Catalog** | Commercial | IBM stack integration, AI-powered discovery |
| **Collibra** | Commercial | Business glossary, stewardship workflows, multi-source |
| **Alation** | Commercial | SQL query lineage, self-service discovery |
| **Microsoft Purview** | Cloud (hybrid) | On-prem scanner for SQL Server, SSIS, Oracle |

---

## 8. Infrastructure & Networking

### On-Premise Data Warehouse Server Sizing

**General guidelines (adjust based on workload profiling)**:

| Component | Small DW (< 1 TB) | Medium DW (1–20 TB) | Large DW (> 20 TB) |
|-----------|------------------|--------------------|--------------------|
| CPU | 16 cores | 32–64 cores | 64–128 cores (MPP) |
| RAM | 128 GB | 256–512 GB | 512 GB–2 TB |
| Storage | 10 TB SSD | 50–200 TB SAN | 200 TB+ SAN / NAS |
| Network | 10 GbE | 25 GbE | 100 GbE |

**Storage tiers**:
- **Hot** (NVMe SSD): Active DW tables, frequently queried data
- **Warm** (SAS SSD/HDD): Historical data, archives accessed monthly
- **Cold** (NAS / tape): Regulatory archives, 7+ year retention

### High Availability Patterns

| Pattern | RTO | RPO | Cost |
|---------|-----|-----|------|
| **Active-Passive (hot standby)** | Minutes | Seconds | High (2× hardware) |
| **Active-Active** | Near-zero | Near-zero | Very High |
| **Backup + Restore** | Hours–Days | Hours | Low |
| **Log shipping** | Minutes–Hours | Minutes | Medium |
| **Database mirroring / AlwaysOn** | Seconds | Near-zero | Medium–High |

**Recommendation for on-prem DW**: Active-Passive with log shipping or AlwaysOn AG for SQL Server; Oracle Data Guard for Oracle — provides RPO < 1 minute and RTO < 15 minutes at reasonable cost.

---

## 9. Migration Planning

### Migration Assessment Framework

Before recommending cloud migration, assess:

| Dimension | Questions to Answer |
|-----------|-------------------|
| **Workload inventory** | How many pipelines, tables, reports? What are the data volumes? |
| **Dependency map** | What does each pipeline depend on? What consumes its output? |
| **Business criticality** | Which workloads are mission-critical vs. experimental? |
| **Data sensitivity** | Which datasets contain PII, financial, or regulated data? |
| **TCO analysis** | Current hardware + license + staff cost vs. cloud run rate |
| **Skills gap** | What cloud skills does the team have? What training is needed? |
| **Regulatory constraints** | Any data residency or sovereignty requirements? |

### Migration Wave Planning

Group workloads into waves by risk and complexity:

| Wave | Profile | Examples |
|------|---------|---------|
| **Wave 0 (Foundation)** | Infrastructure only — no workloads | VPC, IAM, storage buckets, connectivity |
| **Wave 1 (Quick wins)** | Low risk, low complexity, high visibility | Simple batch reports, non-PII analytics |
| **Wave 2 (Core analytics)** | Medium complexity, cross-system dependencies | Core DW tables, main BI dashboards |
| **Wave 3 (Complex pipelines)** | High complexity, real-time, heavy dependencies | CDC pipelines, streaming, ML workloads |
| **Wave 4 (Sensitive / Regulated)** | PII, financial, regulatory reporting | Finance close, compliance reports, audit trails |
| **Final (Decommission)** | Remove on-prem after validation | Hardware decommission, license termination |

### Migration Patterns per Tool

| On-Prem Tool | Lift & Shift | Re-platform |
|-------------|-------------|------------|
| **SSIS** | Azure-SSIS IR in ADF (run unchanged) | Rewrite as ADF native pipelines |
| **Informatica PowerCenter** | Informatica IICS (cloud version, compatible) | Rewrite in ADF / Glue / Dataflow |
| **IBM DataStage** | IBM DataStage on Cloud Pak | Rewrite in Glue / ADF |
| **Oracle DB** | Oracle on IaaS VM (lift-and-shift) | Migrate to cloud-native DB (Aurora, Azure SQL, AlloyDB) |
| **Teradata** | Teradata on Azure / AWS (Vantage) | Rewrite for Redshift / BigQuery / Synapse |
| **SQL Server** | SQL Server on Azure VM | Azure SQL Managed Instance / Fabric |
| **NiFi** | NiFi on IaaS | Rewrite as ADF / Glue / Dataflow |
| **Oozie** | Keep on CDH/HDP during migration | Rewrite as MWAA / Composer / ADF |

### Parallel Run Validation Checklist

Before cutting over to cloud, validate:
- [ ] Row counts match between on-prem and cloud output (per table, per day)
- [ ] Aggregated totals match (sum, count distinct) on key business metrics
- [ ] Null rates match (unexpected nulls indicate mapping errors)
- [ ] Pipeline latency is within SLA
- [ ] BI reports produce identical results on both sources
- [ ] Security: only authorized users can access cloud data
- [ ] Monitoring: alerts are firing correctly on cloud platform
- [ ] Rollback plan documented and tested

---

## 10. Anti-Patterns & Common Mistakes

| Anti-Pattern | Problem | Correct Approach |
|-------------|---------|-----------------|
| Lifting SSIS packages to cloud without review | Hardcoded server names, UNC paths fail in cloud | Audit all connection strings and paths before migration |
| Migrating Informatica mappings without parameter files | Environment-specific configs fail in cloud | Refactor to use parameter files before migration |
| Copying on-prem database usernames/passwords to cloud | Credential exposure, no secret rotation | Migrate to cloud IAM roles and secret management |
| Treating cloud as "just another data center" | Misses cloud-native cost and scaling benefits | Re-platform where feasible, not just lift-and-shift |
| No control file validation for file-based ingestion | Partial files loaded silently | Always validate against control file or .done flag |
| Direct on-prem DB connection without network security review | Bypasses firewall, exposes DB to internet | Use SHIR / DMS replication instance inside VPN |
| Migrating all workloads in one big bang | High risk, long freeze, no rollback | Wave-based migration with parallel run per wave |
| Forgetting to migrate audit logs and historical archives | Compliance gap — audit trail breaks mid-migration | Include archive migration in scope from day one |
| Assuming on-prem SQL dialects are cloud-compatible | Oracle PL/SQL, Teradata SQL don't run on BigQuery/Redshift | Run SQL compatibility scan before migration start |
| Decommissioning on-prem before validation window | No rollback if cloud issues emerge | Maintain on-prem in read-only mode for 4–8 weeks post-cutover |

---

## 11. Tool Comparison Tables

### ETL Tool Comparison

| Dimension | Informatica PowerCenter | IBM DataStage | SSIS | Apache NiFi |
|-----------|------------------------|--------------|------|-------------|
| License model | Commercial | Commercial | Included with SQL Server | Open source |
| Learning curve | Medium | High | Low–Medium | Low |
| Performance | High (parallel) | Very high (parallel) | Medium | Medium |
| Cloud migration | IICS (cloud successor) | Cloud Pak for Data | Azure-SSIS IR | Replace with cloud-native |
| Lineage | Yes (EDC add-on) | Limited | No native | Yes (provenance) |
| Best for | Enterprise DW, complex transforms | High-volume IBM stack | Microsoft stack, SSIS investment | Data routing, edge ingestion |

### On-Prem DW Comparison

| Dimension | Oracle Exadata | Teradata | SQL Server DW | IBM Netezza |
|-----------|---------------|----------|--------------|-------------|
| Scale | Very large | Very large | Medium–Large | Large |
| Performance | Excellent | Excellent | Good | Very good |
| License cost | Very high | Very high | Medium | High |
| Cloud path | Oracle OCI / Aurora | Vantage on cloud | Azure SQL / Fabric | IBM Cloud / migrate to BQ |
| Skills availability | Medium | Low (declining) | High | Low |
| Best for | Oracle-centric, banking | Large-scale analytics, telco | Microsoft shops | IBM shops |

### Connectivity Tool Comparison

| Tool | Direction | Latency | Best For |
|------|-----------|---------|---------|
| **AWS DMS** | On-prem → AWS | Minutes (CDC) | Oracle/SQL Server CDC to S3/Redshift |
| **Azure DMS** | On-prem → Azure | Minutes (CDC) | SQL Server/Oracle to Azure SQL/Fabric |
| **GCP Datastream** | On-prem → GCP | Seconds (CDC) | Oracle/MySQL/PostgreSQL to BQ/GCS |
| **Debezium** | On-prem → Kafka | Sub-second | Cloud-agnostic CDC via Kafka |
| **Oracle GoldenGate** | Oracle → anywhere | Sub-second | Oracle-centric, high-volume CDC |
| **SHIR (ADF)** | On-prem → Azure | Batch/near-RT | Any JDBC source to Azure |
| **Informatica IICS** | On-prem → any cloud | Batch | Existing Informatica investment |
