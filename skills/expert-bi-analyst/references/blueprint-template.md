# BI Solution Blueprint — Template

Use these sections in this order. Keep each tight; tables over prose where content is list-like. Mark every assumption `[ASSUMPTION]`. Write for two readers: the sponsor (sections 0–2, 9) and the developer (sections 3–8).

---

## 0. Executive summary
One paragraph: the business problem, who the solution serves, the 3–5 headline KPIs, the page structure in one line, the main risk, and the decision needed from the sponsor (if any).

## 1. Purpose and decisions
- Business goal(s)
- Decisions supported — table: Decision | Decision maker | Cadence | Question(s) it needs answered
- Success criteria (adoption + outcome, measurable at 30/60/90 days)
- In scope / out of scope (non-goals)

## 2. Audience and tier
- Stakeholder map — table: Stakeholder | Role (sponsor/consumer/owner/steward/IT/compliance) | Needs | Influence
- Tier per audience (strategic / tactical / operational) and what that implies: cadence, grain, KPI count, interactivity, device
- Language / accessibility / brand requirements

## 3. Measurement design
- Metric tree (indented text or simple diagram)
- KPI definition cards — one per KPI (see kpi-design.md §3); supporting metrics listed briefly
- Comparisons and threshold logic per KPI
- Guardrail pairs (KPI ↔ counter-metric)

## 4. Analytical approach
Table: Question | Analytics type | Method | Statistic(s) | Power BI expression | Caveat

## 5. Data assessment and conceptual model
- Source inventory (system of record per measure)
- Data quality assessment — table: Dimension | Test | Result/risk | Mitigation | Owner
- Grain statements per fact; bus matrix
- Conceptual star schema: facts, dimensions, keys, SCD, role-playing dates, calendar(s), config tables
- Storage mode and refresh plan; fit within the Pro envelope (size, refreshes/day, timeout)

## 6. Report design
- Page map following the metric tree — table: Page | Tier | Question answered | Headline (5-second takeaway) | Visuals (region → visual → measure/dimension) | Interactions | Drill-through target
- Layout notes (grid, slicer placement, RTL if Arabic)
- Colour/theme rules and status logic
- Distribution: app / audiences / subscriptions / paginated output

## 7. Security and governance
- Access model (security groups, app audiences, workspace roles)
- RLS roles and key; export settings; sensitivity label
- Endorsement, ownership, definitions visibility, freshness indicator

## 8. Delivery plan
- Release scope: MVP vs later increments
- Environments and release steps on Pro (PBIP + Git, DEV → PROD)
- Test & UAT plan with reconciliation targets
- Launch and adoption: champions, training, first live meeting, legacy retirement date
- Value review at 30/60/90 days (usage metrics + success criteria)

## 9. Risks, assumptions, open questions
- Risks — table: Risk | Impact | Likelihood | Mitigation | Owner
- Assumptions (all `[ASSUMPTION]` items collected)
- Open questions — table: Question | Who answers | Needed by

## 10. Next steps and hand-offs
- Build: specify for power-bi-expert (tables, relationships, measures from the KPI cards, RLS, refresh)
- Mockup: page map for power-bi-html-design (if the sponsor needs to see it before build)
- Immediate actions with owners and dates
