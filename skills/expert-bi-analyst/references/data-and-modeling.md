# Data Assessment and Conceptual Modeling

You don't write the M or DAX here — power-bi-expert does. Your job is to decide whether the data can be trusted for the decision, at what grain, in what shape, and within what platform envelope.

## Contents
1. Source inventory
2. Data quality: fitness for purpose
3. Profiling: what to look at first
4. Grain declaration and the bus matrix
5. Conceptual star schema decisions
6. Architecture choices on Pro
7. Pro platform envelope for data
8. Handoff to power-bi-expert

---

## 1. Source inventory

| Source | Owner | Content | Access path | Latency | History | Volume | Issues |
|---|---|---|---|---|---|---|---|
| e.g. Azure DevOps | Delivery PMO | Work items, states | Analytics OData / API | Daily | Since 2023 | 40k rows | Custom states differ per project |

For every source answer: is it the **system of record** for this measure? If two systems disagree, which wins? Write the answer down — UAT will ask.

## 2. Data quality — fitness for purpose

Quality is relative to the decision. A 2% error may be fine for a strategic trend and fatal for a regulatory report.

| Dimension | Question | Concrete test |
|---|---|---|
| Accuracy | Does it reflect reality? | Reconcile totals to the source system / finance ledger / regulator submission |
| Completeness | Is anything missing? | % null per critical field; expected vs actual row counts per period/branch |
| Consistency / coherence | Do related values agree within and across sources? | Same KPI from two systems; status vs dates (closed items with no close date) |
| Timeliness | Is it fresh enough when needed? | Max(load date) vs now; refresh lag vs decision cadence |
| Validity | Does it conform to rules/domains? | Values outside allowed lists, negative amounts, future dates |
| Uniqueness | No duplicates? | Duplicate keys; same business event recorded twice |
| Relevance | Does it measure what we need? | Proxy vs real measure (e.g. "ticket closed" as a proxy for "issue resolved") |
| Interpretability | Can users understand it? | Codes without descriptions; undocumented flags |

For each failed test: impact on which KPI, severity, workaround in the model (flag/exclude/"Unknown"), permanent fix at source, owner, date. Put the data-quality status on a hidden or admin page and, where material, on the report itself ("Data complete to 03-Nov; Branch X missing").

## 3. Profiling — what to look at first

1. Row counts per period (gaps, spikes = load issues or real events?)
2. Key uniqueness and orphan keys (facts without dimension match)
3. Null/blank rates on fields used in KPI definitions
4. Distinct values of status/category fields (spelling variants, legacy codes)
5. Date sanity: min/max, future dates, end < start
6. Distribution of amounts/durations (skew, outliers, zeros, negatives)
7. Definition drift: did a status or field change meaning at some date?

Power BI's column quality / distribution / profile (Power Query) is enough for a first pass; profile on the full dataset, not the top 1,000 rows.

## 4. Grain declaration and the bus matrix

**Declare the grain of every fact in one sentence** before choosing columns:
> "One row per change request per state transition."
> "One row per loan account per month-end."

Grain rules:
- The lowest grain any requirement needs decides the fact grain. You can aggregate up; you can't break down later.
- Never mix grains in one fact (daily actuals with monthly targets → separate facts).
- Transaction, periodic snapshot, and accumulating snapshot facts answer different questions — choose deliberately:
  - **Transaction** — events (payments, deployments).
  - **Periodic snapshot** — state at period end (balances, backlog size, headcount). Semi-additive over time.
  - **Accumulating snapshot** — one row per item with milestone dates (CR created → approved → developed → deployed). Ideal for lifecycle/cycle-time analysis.

**Bus matrix** — facts × conformed dimensions. Shows reuse and where a shared dimension (Date, Organisation, Product, Customer) must be conformed across facts.

| Fact \ Dimension | Date | Org unit | Product | Customer | Employee |
|---|---|---|---|---|---|
| Sales transactions | ✓ | ✓ | ✓ | ✓ | ✓ |
| Monthly targets | ✓ (month) | ✓ | ✓ | | |

## 5. Conceptual star schema decisions

- **Star by default.** Dimensions describe, facts measure. Snowflake only when a dimension is huge and its hierarchy is shared.
- **Date dimension** — one contiguous calendar table; add fiscal year, working-day flag, Hijri month/year if the business uses it, holiday/event flags.
- **Role-playing dates** — e.g. created/approved/deployed: one active relationship plus inactive ones activated per measure, or separate date tables when users must slice by both at once.
- **Slowly changing dimensions** — decide per attribute: overwrite (type 1) when history doesn't matter; keep history (type 2) when results must reflect the org structure *at the time* (e.g. branch moved region).
- **Targets at a coarser grain** — separate target fact related at the matching grain (month × unit); handle allocation explicitly.
- **Many-to-many** — via a bridge table; justify it.
- **Unknown members** — every dimension has an "Unknown" row so facts never disappear from totals.
- **Security attributes** — the dimension that carries the RLS key (org unit, region, manager) must be in the model and clean.
- **Configuration tables** — thresholds, mappings, KPI metadata kept in a business-maintained table (e.g. SharePoint list / Excel on SharePoint) so changes don't require a release.

## 6. Architecture choices on Pro

| Need | Pro-friendly choice |
|---|---|
| Reuse cleaned tables across several models | Dataflow Gen1 (shared staging) — note: legacy, no new features; no computed/linked entities or incremental refresh in dataflows on Pro |
| One source of truth for many reports | Shared semantic model in a "data" workspace; thin reports connect live; endorse it |
| Large history | Incremental refresh on the semantic model (supported on Pro) + only needed columns |
| On-premises sources | On-premises data gateway (standard mode), cluster for resilience |
| Near real-time | Usually not justified; DirectQuery only for genuine minute-level decisions, and accept the performance cost |
| Mixed fresh + historical | Composite model (Import for history, DirectQuery for today) — only if justified |

If the requirement truly exceeds Pro (model > 1 GB after optimisation, > 8 refreshes/day, deployment pipelines, XMLA tooling, free-licence viewers), document it as a decision with options and cost: PPU for a small author/viewer group, Fabric capacity (F64+ for free viewers) for broad distribution.

## 7. Pro platform envelope for data

| Limit (Pro, shared capacity) | Value |
|---|---|
| Semantic model size | 1 GB (compressed) |
| Uncompressed data processed during refresh | 10 GB |
| Scheduled refreshes | 8 per day per model |
| Refresh timeout | 2 hours |
| DirectQuery result rows | 1 million per query |
| Scheduled refresh paused | After 2 months with no report views |
| Refresh disabled | After 4 consecutive failures |

Design to sit comfortably inside these — remove unused columns, reduce cardinality (split datetime, round decimals), aggregate where detail isn't needed.

## 8. Handoff to power-bi-expert

Hand over:
- Grain statements and bus matrix
- Table list (fact/dimension, keys, SCD type, storage mode)
- Relationship list (from → to, cardinality, direction, active?)
- KPI definition cards (become measures)
- RLS role design (who sees what, the key column)
- Data-quality rules to implement (flags, Unknown members, exclusions)
- Refresh plan (sources, gateway, schedule, incremental policy)

Ask power-bi-expert for: Power Query/M, DAX measures, calculation groups (note: calculation groups can be authored in Power BI Desktop's model view today; Tabular Editor optional), performance tuning and RLS implementation.
