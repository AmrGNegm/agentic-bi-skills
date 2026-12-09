# KPI and Metric Design

A KPI is a promise: "this number tells you whether we're winning at X, and everyone agrees how it's calculated." Most BI disputes are KPI-definition disputes discovered too late. Design measures like a scientist: precise, reproducible, and honest about their limits.

## Contents
1. Metric vs KPI vs indicator
2. The metric tree
3. The KPI definition card
4. Targets, thresholds and RAG
5. Comparisons: every number needs one
6. Aggregation science and traps
7. Behavioural traps (Goodhart and friends)
8. Quality checklist for a KPI set

---

## 1. Metric vs KPI vs indicator

- **Metric** — any quantified measure (number of tickets, revenue).
- **KPI** — a metric that is tied to a goal, has a target, an owner, and a direction. Few per audience.
- **Leading indicator** — moves before the outcome (pipeline coverage, backlog age, early-delinquency rate).
- **Lagging indicator** — confirms the outcome after the fact (revenue, NPL ratio, delivered CRs).
- **Health / guardrail metric** — must not degrade while you push the KPI (quality, cost, satisfaction).

A balanced page pairs lagging outcomes with the leading drivers that predict them and a guardrail that prevents gaming.

## 2. The metric tree

Decompose each goal into drivers until you reach things a team can directly influence. Prefer mathematically exact decompositions (multiplicative or additive) so variance can be attributed.

```
Revenue
├── # Customers  ──► New customers (leads × conversion) + Retained (base × retention)
└── Revenue per customer ──► # Products per customer × Avg. price
```

```
On-time delivery % (IT change requests)
├── Planning accuracy   ──► % CRs with realistic estimate (estimate vs actual ratio)
├── Flow efficiency     ──► Active time ÷ lead time; WIP per squad
└── Quality             ──► % CRs reopened / rolled back
```

Uses of the tree:
- **Page navigation** — overview shows the root; drill pages follow branches.
- **Diagnosis** — a variance in the root is explained by the branch that moved.
- **Ownership** — each node gets an owner at the right level of the organisation.

## 3. The KPI definition card

Write one for every KPI. This becomes the data dictionary, the UAT test basis and the tooltip text.

| Field | Content |
|---|---|
| Name | Short, unambiguous ("On-Time Delivery %", not "OTD") |
| Business question | The question it answers |
| Definition (words) | One sentence a business user can verify |
| Formula | Numerator ÷ denominator, each with its exact filter. Example: `CRs deployed on or before committed date ÷ CRs deployed`, period = deployment month |
| Grain & time anchor | Which date drives the period (created, approved, deployed?) — state it; it changes the number |
| Inclusions / exclusions | Cancelled? Emergency changes? Test data? Intercompany? |
| Unit & format | %, count, SAR, days; decimals; thousands separator |
| Direction | Higher is better / lower is better / target band |
| Target | Value + source (budget, SLA, regulator, benchmark, history) + who set it |
| Thresholds | Green/Amber/Red rules and the reasoning (see §4) |
| Owner | Person accountable for the outcome (not the BI team) |
| Data steward | Person accountable for the data |
| Frequency / latency | How often refreshed, how stale it may be |
| Source fields | System.table.column for each input |
| Known caveats | Data gaps, definition changes over time, small samples |

If you can't fill in Owner and Target, it isn't a KPI yet — present it as a metric.

## 4. Targets, thresholds and RAG

**Target sources, strongest first:** regulatory/contractual (SLA, Basel ratio) → board-approved plan/budget → external benchmark → statistically derived from own history → management judgement. Always show the source.

**Threshold logic — choose explicitly:**
- **Fixed tolerance:** Green ≥ target, Amber within X% below target, Red beyond. Simple, good for strategic.
- **Statistical (control limits):** mean ± 2σ (amber) / 3σ (red) of a stable baseline, or median ± k·IQR for skewed data. Flags genuine change instead of noise — best for operational/process metrics.
- **Trend-based:** Red if worsening N consecutive periods (e.g. 3), even if above target. Catches decline early.
- **Band targets:** some KPIs are bad if too high *or* too low (utilisation 75–90%, inventory days).

Never make RAG depend on a single noisy period with a tiny denominator — suppress or grey out status when n is below a minimum (e.g. < 20 items).

Colour is not the only signal: pair RAG with an icon/shape and the variance value (accessibility).

## 5. Comparisons — every number needs one

A number alone is trivia. Attach the comparison that matches the decision:

| Comparison | Use when |
|---|---|
| vs target / budget / SLA | Performance management |
| vs same period last year | Seasonal business |
| vs prior period (MoM, WoW) | Non-seasonal, fast-moving ops — beware noise |
| vs rolling average (3/6/12 period) | Smoothing volatile series |
| vs peer / benchmark / portfolio average | Ranking units fairly |
| YTD vs YTD prior / vs YTD plan | Cumulative goals |
| Forecast / run-rate vs target | "Will we make it?" |

State absolute and relative variance; choose which leads based on materiality (a +50% on a tiny base is misleading).

## 6. Aggregation science and traps

| Trap | What goes wrong | Do this instead |
|---|---|---|
| Average of averages | Branch averages averaged equally regardless of volume | Recompute from totals: Σnumerator ÷ Σdenominator |
| Summing ratios/percentages | Meaningless totals | Ratio of sums at every level |
| Mean for skewed data | Durations, amounts, sizes dominated by outliers | Median + P75/P90; show distribution |
| Distinct counts across periods | Monthly unique customers don't add to annual | Calculate at each grain; never sum |
| Semi-additive measures | Balances/headcount summed over time | Use period-end (or average) balance over time; sum across other dims |
| Simpson's paradox | Every segment improves while the total worsens (mix shift) | Show mix and rate separately; use a mix/rate variance bridge |
| Denominator drift | Definition of the base changes silently | Version the definition; annotate change points |
| Survivorship | Only completed items measured (fast ones finish first) | Include open items aged; use cohort views |
| Time-anchor ambiguity | "Deployed in March" vs "created in March" | Pick one anchor per KPI; state it on the card |
| Small n | 1 of 2 = 50% failure | Show n; suppress RAG under minimum n |
| Currency / unit mixing | Summing SAR and USD; hours and days | Convert at an agreed rate/date; one unit per measure |

## 7. Behavioural traps

- **Goodhart's law** — when a measure becomes a target, it stops being a good measure. Pair each target with a guardrail: speed ↔ quality, volume ↔ rework, cost ↔ satisfaction, approvals ↔ default rate.
- **Vanity metrics** — totals that only go up (cumulative users, total CRs ever). Prefer rates, ratios and cohorts.
- **Too many KPIs** — if everything is key, nothing is. Strategic page: ≤ 8.
- **Unowned KPIs** — they'll be ignored. No owner, no KPI.
- **Incentive misalignment** — check whether the KPI rewards a behaviour you don't want (closing tickets prematurely to hit resolution time).

## 8. Quality checklist for a KPI set

- [ ] Every KPI traces to a business goal via the metric tree
- [ ] Every KPI has a complete definition card with owner and target source
- [ ] Mix of leading and lagging; at least one guardrail per target-driven KPI
- [ ] Each KPI has an explicit comparison and threshold logic
- [ ] Aggregation verified at every level of every hierarchy (ratio of sums)
- [ ] Time anchor stated; semi-additive behaviour handled
- [ ] Minimum-n rule for status where denominators get small
- [ ] Definitions signed off by KPI owners before build
