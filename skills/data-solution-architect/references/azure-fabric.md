# Azure & Microsoft Fabric — Patterns & Anti-Patterns

## Table of Contents
1. [Microsoft Fabric Architecture Overview](#1-microsoft-fabric-architecture-overview)
2. [Medallion Architecture in Fabric](#2-medallion-architecture-in-fabric)
3. [Fabric vs. Legacy Azure Stack](#3-fabric-vs-legacy-azure-stack)
4. [Ingestion Patterns](#4-ingestion-patterns)
5. [Storage & File Format Guidance](#5-storage--file-format-guidance)
6. [Compute & Processing Patterns](#6-compute--processing-patterns)
7. [Security & Governance](#7-security--governance)
8. [Networking](#8-networking)
9. [Monitoring & Observability](#9-monitoring--observability)
10. [Anti-Patterns & Common Mistakes](#10-anti-patterns--common-mistakes)
11. [Migration Paths to Fabric](#11-migration-paths-to-fabric)

---

## 1. Microsoft Fabric Architecture Overview

Microsoft Fabric is a unified SaaS analytics platform built on OneLake (a single logical data lake per tenant). It unifies previously separate services under one experience.

### Core Fabric Workloads

| Workload | Replaces / Equivalent | Best For |
|----------|----------------------|----------|
| **Data Factory** | ADF v2 pipelines | Orchestration, ingestion, low-code ETL |
| **Lakehouse** | ADLS Gen2 + Databricks | Raw-to-curated Delta storage + notebooks |
| **Data Warehouse** | Synapse Dedicated Pool | Structured SQL analytics, semantic layer |
| **Notebooks** | Databricks / Synapse Spark | PySpark/Scala data transformation |
| **Eventstream** | Event Hubs + Stream Analytics | Real-time streaming ingestion |
| **KQL Database** | Azure Data Explorer | Time-series, IoT, log analytics |
| **Power BI** | Power BI Service | BI reports and semantic models |
| **Data Activator** | Custom alerting | Trigger actions from data changes |
| **Real-Time Intelligence** | Azure Stream Analytics | Real-time analytics end-to-end |

### OneLake Key Concepts
- One logical lake per Fabric tenant, physically on ADLS Gen2
- Workspaces are the unit of collaboration and governance
- Shortcuts allow referencing external data (ADLS, S3, GCS) without copying
- All Fabric items (Lakehouses, Warehouses) read/write Delta Parquet on OneLake

---

## 2. Medallion Architecture in Fabric

### Standard Layer Mapping

```
Sources → [Bronze/Raw Lakehouse] → [Silver/Curated Lakehouse] → [Gold/Serving Layer]
                                                                      ↓
                                                            Power BI Semantic Model
```

| Layer | Fabric Item | Format | Purpose |
|-------|-------------|--------|---------|
| **Bronze (Raw)** | Lakehouse | Delta (or raw files) | Land as-is, no transformation, append-only |
| **Silver (Curated)** | Lakehouse | Delta | Cleansed, typed, deduplicated, conformed |
| **Gold (Serving)** | Lakehouse or Warehouse | Delta / SQL tables | Business-ready, aggregated, semantic-layer ready |
| **Semantic** | Power BI Dataset (Direct Lake) | In-memory via Direct Lake | BI consumption, DAX measures |

### Direct Lake Mode
- Power BI reads Delta tables directly from OneLake — no import, no DirectQuery overhead
- Enables near-real-time BI on large Gold tables without Premium capacity compute limits
- Requires: Fabric capacity (F-SKU or P-SKU), Delta format in Gold layer
- Fallback: If memory pressure occurs, automatically drops to DirectQuery

---

## 3. Fabric vs. Legacy Azure Stack

### When to Use Fabric (New Build)
- Greenfield analytics platform
- Organization is Microsoft-aligned and wants unified governance
- Power BI is the primary BI tool
- Want to reduce operational overhead (no cluster management)

### When to Keep Legacy Stack
- Already invested in Azure Databricks with Unity Catalog — Fabric doesn't replace UC maturity yet
- Heavy Python/ML workloads — Databricks MLflow + Delta Live Tables often more mature
- Need fine-grained compute control (spot instances, custom Spark configs)
- Multi-cloud strategy where Azure is not primary

### Side-by-Side: Fabric Lakehouse vs. Azure Databricks

| Dimension | Fabric Lakehouse | Azure Databricks |
|-----------|-----------------|------------------|
| Spark runtime | Microsoft-managed (Spark 3.4+) | Custom, tunable |
| Unity Catalog | Not available | Full support |
| Delta Live Tables | Not available | Yes |
| MLflow / ML | Limited | Full MLOps suite |
| Cost model | Fabric CU (capacity units) | DBUs + compute |
| Power BI integration | Native (Direct Lake) | Connector-based |
| Best for | BI-first analytics | ML-first / data engineering |

---

## 4. Ingestion Patterns

### Batch Ingestion (ADF / Fabric Data Factory)

**Metadata-driven pipeline pattern** (recommended for enterprise):
- Single generic pipeline parameterized by a config table
- Config table stores: source system, table name, watermark column, load type (full/incremental), target layer
- Avoids pipeline proliferation — one pipeline handles hundreds of tables

**Watermark / Incremental Load**:
- Use `LastModifiedDate` or CDC columns for incremental extraction
- Store high-watermark in a control table; update atomically after successful load
- Never trust source `GETDATE()` — always use your pipeline's execution timestamp

**Full Load with Overwrite**:
- Use for small dimension tables or sources without change tracking
- Write to staging → validate → atomic swap (rename / overwrite partition)

### Streaming Ingestion

**Eventstream → Lakehouse path**:
```
IoT / App events → Eventstream → Bronze Lakehouse (Delta streaming table)
                                           ↓
                               Notebook (micro-batch) → Silver
```

**Event Hubs → Fabric Eventstream**: Preferred for existing Event Hubs investments. Use consumer groups to avoid competing reads.

**Latency targets by pattern**:
| Pattern | Typical Latency | Use Case |
|---------|----------------|----------|
| Eventstream → KQL | < 1 second | Fraud alerts, IoT monitoring |
| Eventstream → Lakehouse | 1–5 minutes | Near-real-time reporting |
| Batch (ADF hourly) | 1 hour | Operational dashboards |
| Batch (nightly) | 8–12 hours | Regulatory / financial reporting |

### API Ingestion
- Use Fabric Notebooks (PySpark) with `requests` + `delta.write` for REST API ingestion
- Parameterize pagination, auth tokens, and retry logic
- Store raw JSON responses in Bronze before parsing — enables reprocessing without re-calling APIs

---

## 5. Storage & File Format Guidance

### File Format Decision Tree

```
Is data structured/tabular?
├── Yes → Use Delta Lake (preferred) or Parquet
│         Delta if: you need ACID, schema evolution, time travel, CDC
│         Parquet if: read-only archive, interoperability with non-Delta engines
└── No  → Semi-structured (JSON/XML): land as-is in Bronze, parse at Silver
          Unstructured (PDF, image): store in ADLS, index metadata only
```

### Delta Lake Best Practices
- **Enable Optimize & Auto-compaction**: Prevents small-file problem in streaming tables
- **Z-Order on query columns**: Dramatically reduces scan for high-cardinality filters (e.g., `ZORDER BY CustomerId, TransactionDate`)
- **Vacuum regularly**: Remove stale files; default retention = 7 days (don't go below unless you know what you're doing)
- **Schema enforcement**: Always on in Delta — document expected schema per table
- **Table naming convention**: `<layer>_<domain>_<entity>` e.g., `silver_finance_transactions`

### Partitioning Strategy
| Table Size | Partition Strategy |
|-----------|-------------------|
| < 10 GB | No partitioning — overhead not worth it |
| 10 GB – 1 TB | Partition by date (Year/Month) |
| > 1 TB | Partition by date + high-cardinality business key |

> ⚠️ **Anti-pattern**: Over-partitioning by high-cardinality columns (e.g., CustomerId) creates millions of small files — kills performance.

---

## 6. Compute & Processing Patterns

### Notebook Orchestration in Fabric
- Use **Fabric Pipelines** (not notebooks with `%run`) for production orchestration
- Pass parameters to notebooks via pipeline variables — avoids hardcoded values
- Use `notebookutils.notebook.run()` only for utility sub-notebooks (logging, schema validation)

### Spark Optimization in Fabric
- **Broadcast joins**: Force for small dimensions (< 100 MB): `spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "104857600")`
- **AQE (Adaptive Query Execution)**: Enabled by default in Fabric — leave on
- **Avoid `collect()`**: Never pull large DataFrames to driver — use Delta writes instead
- **Cache sparingly**: Only cache DataFrames reused 3+ times in the same session

### Warehouse vs. Lakehouse SQL
| Need | Use |
|------|-----|
| Complex multi-table joins, aggregations for BI | Fabric Data Warehouse |
| Exploratory queries, data engineering, PySpark | Lakehouse SQL Endpoint |
| Sub-second dashboards on large tables | Power BI Direct Lake on Lakehouse |
| Historical/time-travel queries | Lakehouse (Delta `VERSION AS OF`) |

---

## 7. Security & Governance

### Fabric Security Layers

```
Tenant Admin → Capacity Admin → Workspace Admin → Item-level permissions
```

| Layer | Controls |
|-------|---------|
| **Tenant** | Which features are enabled, external sharing, guest access |
| **Capacity** | Workload limits, contributor assignments |
| **Workspace** | Admin / Member / Contributor / Viewer roles |
| **Item** | Share individual Lakehouse, Warehouse, Report |
| **Row-Level Security** | Defined in Power BI semantic model or Warehouse |
| **Column-level** | Column masking in Warehouse (preview); Object-level security in Power BI |

### Microsoft Purview Integration
- Connect Fabric to Purview for automated lineage scanning
- Purview scans OneLake and registers Delta tables as assets
- Use Purview sensitivity labels — they flow from data source through to Power BI reports
- Data Quality: Use Purview Data Quality rules or notebook-based quality checks writing to a `_quality` control table

### Key Vault Integration
- Store all secrets (connection strings, API keys, SAS tokens) in Azure Key Vault
- Reference in Fabric via Linked Services — never hardcode credentials in notebooks
- Use Managed Identity (not service principals) where possible for pipeline authentication

---

## 8. Networking

### Private Endpoint Architecture for Fabric
```
Corporate Network
     │
     ├── ExpressRoute / VPN Gateway
     │         │
     │    Azure VNet
     │         ├── Private Endpoint → OneLake (ADLS)
     │         ├── Private Endpoint → Power BI / Fabric tenant
     │         └── On-prem IR (Self-hosted Integration Runtime)
     │
     └── Internet (blocked for data plane)
```

- **Fabric tenant-level private link**: Restricts all Fabric traffic to private endpoints — blocks public internet access
- **Managed VNet in Fabric**: Runs Data Factory activities inside a Microsoft-managed VNet (no self-hosted IR needed for cloud-to-cloud)
- **Self-hosted IR**: Required for on-premises source connectivity; deploy in a VM inside the corporate VNet

### Firewall Rules
- ADLS Gen2 firewall: Allow only the Fabric managed VNet service tag + your SHIR VM subnet
- SQL Server (on-prem): Allow SHIR VM outbound on port 1433

---

## 9. Monitoring & Observability

### Fabric Monitoring Hub
- Built-in workspace-level activity monitor — tracks pipeline runs, notebook runs, Spark jobs
- Set up **Capacity Metrics App** (Power BI template app) to track CU consumption vs. throttling thresholds

### Custom Logging Pattern
Implement a `pipeline_log` Delta table in a dedicated `ops_lakehouse`:

```
Columns: pipeline_name | run_id | status | rows_read | rows_written 
         | error_message | start_time | end_time | duration_seconds
```

- Write to this table at start, success, and failure of every pipeline/notebook
- Build a Power BI monitoring dashboard on top

### Alerting
- Use **Data Activator** to trigger Teams/email alerts when KPIs breach thresholds in real-time data
- Use Azure Monitor + Log Analytics for infrastructure-level alerts (capacity throttling, failed runs)

---

## 10. Anti-Patterns & Common Mistakes

| Anti-Pattern | Problem | Correct Approach |
|-------------|---------|-----------------|
| One giant notebook doing everything | Untestable, unorchestrated, unmaintainable | Split into ingestion / transform / quality notebooks, orchestrate via pipeline |
| Landing files directly to Gold | No lineage, can't reprocess | Always Bronze → Silver → Gold |
| Using Fabric Warehouse for raw storage | Warehouse is costly for cold/raw data | Raw/Bronze in Lakehouse, Warehouse only for Gold serving |
| Importing large tables into Power BI | Memory explosion, stale data | Use Direct Lake mode |
| Storing secrets in notebook cells | Security risk, source control exposure | Azure Key Vault + Linked Service |
| No partitioning strategy | Full-table scans on large tables | Partition by date at minimum |
| Skipping schema validation at ingestion | Data quality issues propagate silently | Assert schema at Bronze write; fail fast |
| One workspace for all environments | Dev changes break Prod | Separate workspaces: Dev / UAT / Prod with deployment pipelines |

---

## 11. Migration Paths to Fabric

### From Azure Synapse Analytics
- Synapse Dedicated Pool SQL → Fabric Data Warehouse (near-direct migration)
- Synapse Spark Notebooks → Fabric Notebooks (minor syntax changes)
- Synapse Pipelines → Fabric Data Factory (compatible activity types)
- Timeline estimate: 3–6 months for medium platform (50–100 pipelines)

### From Azure Data Factory + ADLS Gen2
- ADF Pipelines → Fabric Data Factory (JSON export/import supported)
- ADLS Gen2 data → OneLake Shortcut (no data copy needed initially)
- Migrate workloads incrementally; use shortcuts as a bridge
- Timeline estimate: 2–4 months

### From Azure Databricks
- Unity Catalog ↔ Fabric: No native bridge today — use shortcuts to share Delta tables
- Databricks Notebooks → Fabric Notebooks: Mostly compatible PySpark, test thoroughly
- Recommended: Hybrid model — keep Databricks for ML/heavy engineering, use Fabric for BI serving layer
- Timeline estimate: 4–8 months (depends on Databricks dependency depth)

### Key Migration Risks
| Risk | Mitigation |
|------|-----------|
| Feature parity gaps (e.g., no Unity Catalog in Fabric) | Document gaps before committing; plan workarounds |
| Direct Lake limitations (column types, table size) | Test semantic model against Gold tables early |
| Capacity throttling in Fabric | Right-size F-SKU; use bursting strategy for peak loads |
| Loss of fine-grained Spark config | Profile jobs in Databricks first; retest in Fabric |
