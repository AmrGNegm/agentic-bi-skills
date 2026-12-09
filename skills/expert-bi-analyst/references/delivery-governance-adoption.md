# Delivery, Governance and Adoption (Power BI Service, Pro)

A solution isn't delivered when it's published. It's delivered when the target users trust it, use it in their decision rhythm, and the old process is retired.

## Contents
1. Pro licence reality check
2. Workspace and environment design on Pro
3. Source control and release (PBIP + Git)
4. Security design
5. Governance and trust signals
6. Testing and UAT
7. Refresh operations and monitoring
8. Documentation pack
9. Launch, adoption and change management
10. Value tracking and iteration

---

## 1. Pro licence reality check

| Capability | Pro | When it matters |
|---|---|---|
| Viewers need a licence | Every viewer needs Pro (or PPU). Free users can't view shared content unless the workspace is on F64+ capacity | Audience size drives cost — count viewers early |
| Model size | 1 GB | Large history or high-cardinality columns |
| Scheduled refresh | 8/day, 2-hour timeout | "Near real-time" asks |
| Incremental refresh | Supported for semantic models | Large facts |
| Deployment pipelines | Not available | Dev/Test/Prod promotion must be manual or scripted |
| XMLA read/write | Not available | Tabular Editor write-back to Service, ALM Toolkit deploy |
| Paginated reports | Available | Printable/regulatory output |
| Apps, subscriptions, data alerts, usage metrics | Available | Distribution and adoption |
| Dataflows Gen1 | Available (no computed/linked entities, no incremental refresh) | Shared staging |
| Copilot / Fabric items | Not available | Don't design around them |
| Sensitivity labels | Available if the organisation has Microsoft Purview Information Protection licensing | Confidential data |

When a requirement breaks the envelope, write a short options note: stay on Pro with a workaround / PPU for a small group / Fabric capacity — with cost and what each unlocks.

## 2. Workspace and environment design on Pro

- **Separate workspaces per lifecycle stage:** `<Area> [DEV]`, `<Area> [TEST]` (optional on small teams), `<Area>` (PROD). Consumers only ever see PROD via the app.
- **Separate data and report workspaces** when a semantic model is shared by many reports: shared model in a data workspace, thin reports elsewhere connecting live.
- **Workspace roles** — Admin (few), Member, Contributor (developers), Viewer (rarely; prefer the app). Use security groups, not individuals.
- **App audiences** — one app per business area, audiences per group to show only relevant pages/reports.
- **Naming conventions** — consistent prefixes for workspaces, models, reports, measures (e.g. measure folders by KPI family); documented once.

## 3. Source control and release (PBIP + Git)

- Save as **Power BI Project (PBIP)** with TMDL model and PBIR report format so changes are diff-able; commit to the team's Git repo (e.g. Azure DevOps).
- Branch per change; pull request with a reviewer; link the work item.
- **Release on Pro (no deployment pipelines):**
  1. Publish from Desktop to DEV; validate.
  2. Promote to PROD by publishing the approved commit (manually or via Power BI REST API import from an Azure DevOps pipeline).
  3. Re-apply data source credentials / gateway binding and parameters for PROD; refresh; update the app.
- Use **parameters** for environment-specific values (server, database, SharePoint path).
- Run Best Practice Analyzer rules on the model before release (via Tabular Editor locally).
- Keep a **release note** per version: what changed, why, which KPIs affected.

## 4. Security design

- **Workspace/app access** — who can see the content at all (security groups).
- **Row-level security** — who sees which rows. Derive roles from the stakeholder map: static roles (by region) or dynamic (`USERPRINCIPALNAME()` against a user-to-scope mapping table). Test with "View as" in Service. Workspace Admins/Members/Contributors are not restricted by RLS — keep consumers as app viewers.
- **Object-level security** — hiding whole tables/columns requires external tools and is better avoided on Pro; prefer separate models when column-level confidentiality is needed.
- **Build permission** — controls who can create new reports on the model; grant deliberately.
- **Export controls** — decide whether export to Excel/CSV is allowed for confidential data.
- **Sensitivity labels** — classify (Public / Internal / Confidential / Highly confidential); labels follow exports where Purview is in place.
- **Personal data** — minimise, aggregate, mask; document the lawful purpose (PDPL/GDPR); involve the data protection office for customer-level data.

## 5. Governance and trust signals

- **Endorsement:** mark the shared model *Promoted*; *Certified* where a certification process exists — tells users "build on this".
- **Single source of truth:** one model per subject area; retire duplicate Excel packs.
- **Definitions visible:** KPI definitions in tooltips, an "About this report" page, and the data dictionary.
- **Data freshness visible:** "Data as of …" on every page; data-quality notes where relevant.
- **Ownership:** named report owner, model owner, and KPI owners on the About page.
- **Lineage:** keep lineage view clean (sources → dataflows → model → reports).
- **Change control:** definition changes go through the KPI owner and are versioned.

## 6. Testing and UAT

| Test | What | Who |
|---|---|---|
| Reconciliation | Each KPI equals the source of truth for 2–3 chosen periods/units (tolerance agreed) | BI + data owner |
| Definition | Measures match the KPI definition cards, edge cases included (cancelled, nulls, boundary dates) | BI |
| Aggregation | Totals correct at every hierarchy level (ratio of sums, distinct counts) | BI |
| Security | Each RLS role sees exactly its scope; test with "View as" | BI + security |
| Performance | Each page < 3–5 s in Service; Performance Analyzer on slowest visuals | BI |
| Usability | Target users answer the top questions unaided within minutes | Business users |
| Accessibility | Contrast, alt text, tab order | BI |
| Refresh | Scheduled refresh succeeds end-to-end in PROD, within timeout | BI + platform |

UAT acceptance = the user stories' acceptance criteria pass + sign-off from the sponsor and KPI owners.

## 7. Refresh operations and monitoring

- Schedule refresh *after* source loads complete; chain dataflow → model refresh (Power Automate "when a dataflow refresh completes" can trigger the model).
- Add failure notification recipients (team alias), not only the owner.
- Gateway: cluster for resilience; documented owner.
- Watch for: 4 consecutive failures disables the schedule; 2 months without views pauses it.
- Keep a simple operations log (refresh failures, cause, fix).

## 8. Documentation pack

- Solution blueprint (this skill's output) — purpose, audience, KPIs, design
- Data dictionary — KPI definition cards + table/column descriptions (also stored as descriptions in the model)
- Model diagram and grain statements
- Source-to-model mapping and data-quality rules
- RLS design and access matrix
- Release notes and run book (refresh, gateway, credentials, contacts)
- User guide / "how to read this report" (one page) and a short video walkthrough

## 9. Launch, adoption and change management

- **Champions:** one per consuming team; involve them in UAT.
- **Launch in the decision rhythm:** use the report live in the next weekly/monthly meeting — that's the moment it becomes real.
- **Retire the old thing:** set a date to stop the legacy Excel/email pack; otherwise two truths survive.
- **Training:** 20–30 minute walkthrough per audience; focus on questions they answer, not features.
- **Feedback channel:** a Teams channel or form; triage weekly.
- **ADKAR lens** for resistance: Awareness (why), Desire (what's in it for them), Knowledge (how), Ability (practice), Reinforcement (leaders use it publicly).

## 10. Value tracking and iteration

- **Usage metrics** (workspace usage metrics report): unique viewers, views per page, trend — review at 30/60/90 days against success criteria.
- Pages nobody visits → simplify or remove. Pages everybody visits → invest.
- **Outcome evidence:** decisions made using the report, time saved, manual effort removed, KPI movement after interventions.
- **Backlog:** prioritise change requests by decision impact; release in small increments with release notes.
- Re-validate KPI definitions and targets at each planning cycle (annually at least).
