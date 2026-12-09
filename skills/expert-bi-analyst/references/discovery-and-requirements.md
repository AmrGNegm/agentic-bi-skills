# Discovery and Requirements

The goal of discovery is not a list of fields. It is a shared, written understanding of **which decisions this solution improves, for whom, and how we'll know it worked.** Everything downstream — KPIs, grain, refresh, layout — is derived from that.

## Contents
1. Decision-first framing
2. Stakeholder mapping
3. BI tier: strategic / tactical / operational
4. Analytics type per question
5. The question bank (what to ask)
6. Turning answers into requirements
7. Scope, non-goals, success criteria
8. Red flags in a request

---

## 1. Decision-first framing

Work backwards along this chain. If any link is missing, the solution is at risk.

```
Business goal → Decision → Question → Measure → Data → Visual → Action
```

| Link | Test |
|---|---|
| Goal | Can you name the strategic objective or process outcome it serves? |
| Decision | Who decides what, how often, and what are the options? |
| Question | Is it phrased so data can answer it? ("Are we delivering CRs on time, and where not?") |
| Measure | Is there a precise, agreed definition? |
| Data | Does a trustworthy source exist at the needed grain and latency? |
| Visual | Does the visual make the answer obvious in seconds? |
| Action | What does the reader do differently after seeing it? |

**The "so what" test:** for every proposed number, ask "if this moves 10%, who does what?" No answer → it's context at best, clutter at worst.

## 2. Stakeholder mapping

Identify every party early. Missing one (usually the data owner or the security/compliance reviewer) is how projects stall at go-live.

| Role | What they care about | What you need from them |
|---|---|---|
| Sponsor | Outcome, ROI, visibility upward | Priority, decisions on scope conflicts |
| Primary consumers | Answering their questions fast | Questions, decisions, usage context |
| Secondary consumers | Their slice of the data | Security needs, drill needs |
| KPI owners | How "their" number is defined and judged | Definition sign-off, targets |
| Data owners / stewards | Correct use of their data | Access, definitions, quality fixes |
| IT / platform | Licences, gateways, security, support | Environment, refresh, workspace access |
| Compliance / data protection | Confidential/personal data, regulators | Classification, RLS, sensitivity labels |

Plot on **power × interest**: Manage closely (high/high), Keep satisfied (high power, low interest), Keep informed (low power, high interest), Monitor (low/low). Note where two stakeholders define the same KPI differently — resolve that before build, with the sponsor as tiebreaker.

## 3. BI tier — strategic / tactical / operational

Decide this first; it dictates most design choices.

| Dimension | Strategic | Tactical | Operational |
|---|---|---|---|
| Audience | C-level, board, EVPs | Department heads, managers | Team leads, analysts, front line |
| Horizon | 1–5 years; trend vs plan | 1–12 months; correction | Today/this week; act on items |
| Typical cadence | Monthly / quarterly | Weekly / monthly | Daily / intraday |
| KPI count per page | 4–8 | 6–12 | Few KPIs + work lists |
| Granularity shown | Aggregated, by business unit | By team, product, region | Item-level (case, CR, invoice) |
| Analytics weight | Descriptive + predictive (outlook) | Diagnostic (why, where) | Descriptive + prescriptive (what to do next) |
| Interactivity | Minimal; curated story | Slicers, drill-through | Filters, search, exception lists, export |
| Failure mode | Too much detail | No path from symptom to cause | No item list to act on |

One page = one tier. A solution can serve several tiers through separate pages linked along the metric tree.

## 4. Analytics type per question

| Type | Question | Typical Power BI expression |
|---|---|---|
| Descriptive | What happened? | KPI cards with comparison, trends, tables |
| Diagnostic | Why / where? | Variance bridge, decomposition tree, drill-through, key influencers, Pareto |
| Predictive | What's likely next? | Forecast in analytics pane, run-rate projection, simple regression (state uncertainty) |
| Prescriptive | What should we do? | Ranked action lists, threshold-driven exception lists, what-if parameters |

Most mature solutions are descriptive at the top and diagnostic one click down. Promising "predictive" without data history (≥ 2–3 seasonal cycles) is a credibility risk.

## 5. The question bank

Ask the few that unblock the most. Prioritise in this order when the request is thin:

**Purpose (always)**
1. What decision will this support, and who makes it?
2. What happens today without it — what's painful or wrong?
3. How will we know in 3 months that it succeeded?

**Audience**
4. Who will open it, how often, on what device (desktop, mobile, TV wall, emailed PDF)?
5. Same view for all, or does each person see only their scope (→ RLS)?

**Measures**
6. Which numbers do you look at today? Where do they come from? Which ones are disputed?
7. Are there targets/budgets/SLAs? Who owns them and where do they live?

**Data**
8. What are the source systems? Who owns each? Do we have access?
9. How fresh must it be (real-time / daily / weekly)? What history is needed?

**Constraints**
10. Confidentiality class? Personal or customer data? Language (Arabic/English/bilingual)? Brand?
11. Deadline and the event it serves (board meeting, quarter close)?

When the user can't answer: write the assumption, mark it `[ASSUMPTION]`, and list it in Open Questions with who should confirm.

## 6. Turning answers into requirements

Write each requirement as a user story with acceptance criteria that can be tested in UAT.

```
As a <role>, I need to <see/do something> so that I can <decision/action>.
Acceptance: Given <filter/context>, when <interaction>, then <exact expected result,
            reconciled to <source report/system> within <tolerance>>.
Priority: Must / Should / Could / Won't (this release)
```

Example:
> As the Head of Delivery, I need to see on-time delivery % by squad for the last 6 months so that I can reallocate capacity to squads trending below 85%.
> Acceptance: Given Month = Sep-2026, the squad matrix shows On-Time % matching the ADO extract count of CRs deployed ≤ committed date ÷ CRs deployed, ±0 records.
> Priority: Must.

Also capture non-functional requirements: refresh time and frequency, page load (< 3–5 s per page is a good target), availability window, export needs, accessibility, language, retention/history.

## 7. Scope, non-goals, success criteria

- **In scope / out of scope** — write non-goals explicitly ("No customer-level drill in v1"; "No predictive model in v1"). This is the best defence against scope creep.
- **Success criteria** — mix of adoption and outcome: e.g. "≥ 70% of target users open it weekly by day 60", "manual Excel pack retired", "monthly review meeting uses the report as its only source", "time to answer the question drops from 2 days to 2 minutes".
- **Release plan** — MVP that answers the top 2–3 questions first; iterate.

## 8. Red flags in a request — and the expert response

| Red flag | Response |
|---|---|
| "Put everything on one page" | Split by tier/question; offer an overview with drill-through |
| "Make it look like the Excel" | Find out what decision the Excel serves; keep the logic, redesign the experience |
| "We just need the data, we'll figure it out" | Offer a governed semantic model + a lean exploration report; still define the KPIs |
| "Real-time" | Ask what action happens within minutes. Usually daily or hourly is enough — and Pro caps scheduled refresh at 8/day |
| No owner for a KPI | Don't ship it as a KPI; show as a metric until someone owns the target |
| Two departments, two definitions | Escalate to sponsor; show both only if labelled and reconciled |
| "Executives want it by Thursday" | Deliver an MVP answering the top question, with the rest on a dated plan |
