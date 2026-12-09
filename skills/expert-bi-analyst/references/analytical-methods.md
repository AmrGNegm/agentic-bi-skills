# Analytical Methods

Choose the method from the question, not from the visuals you like. Then make sure the statistics are honest.

## Contents
1. Question → method map
2. Descriptive statistics done right
3. Time-series thinking
4. Diagnostic methods
5. Predictive, with humility
6. Prescriptive patterns
7. Inference and causality
8. Power BI (Pro) native capabilities map
9. Bias and ethics checks

---

## 1. Question → method map

| Business question | Method | Notes |
|---|---|---|
| How are we doing vs plan? | KPI with variance to target, YTD vs plan | Show absolute + % variance |
| Is it getting better or worse? | Trend with rolling average; seasonality-aware comparison | Avoid MoM on seasonal series |
| Why did it change? | Variance bridge (waterfall) by driver; mix vs rate decomposition | Driver tree must be exact |
| Where is the problem concentrated? | Pareto (80/20), decomposition tree, ranked bar with share | Show cumulative % line |
| Is this value unusual? | Control chart, z-score, IQR outlier rule | Needs a stable baseline |
| How long do things take? | Distribution: median, P75, P90, histogram/box plot; aging buckets | Never only the mean |
| Where do items get stuck? | Funnel / stage-conversion; process cycle time per stage | Count + time per stage |
| Do customers/items behave differently by start period? | Cohort analysis (retention, repayment, default curves) | Align on months-since-start |
| What drives the outcome? | Correlation, key influencers, segmented comparison | Association, not causation |
| What will happen? | Run-rate, seasonal naive, exponential smoothing (forecast pane) | Show interval, state assumptions |
| What should we do first? | Ranked exception list by impact × likelihood; what-if parameter | Ends in an action |
| Did the change work? | Before/after with control group; A/B test; difference-in-differences | Significance and effect size |

## 2. Descriptive statistics done right

**Central tendency**
- **Mean** — symmetric data without extreme outliers (scores, many rates).
- **Median** — skewed data: durations, amounts, balances, salaries, ticket sizes. Typical case in operations and banking.
- **Mode** — categorical "most common" (most frequent failure reason).
- Report mean *and* median when they diverge a lot — the gap itself is information (a long tail).

**Dispersion**
- **Range** — fragile; one outlier dominates.
- **IQR (P75 − P25)** — robust spread for skewed data.
- **Standard deviation** — for roughly normal data; basis for control limits.
- **Coefficient of variation (σ/μ)** — compare variability across units with different scales.
- **Percentiles (P90, P95)** — SLA thinking: "90% of CRs delivered within N days."

**Shape**
- **Skewness** — right-skewed is the norm for times and money; drives the median choice.
- **Kurtosis / heavy tails** — many extremes; percentiles beat σ.
- **Distribution visuals** — histogram (binning matters; try 2–3 bin widths), box plot logic, dot strip for small n.

**Outliers**
- Rule: below Q1 − 1.5·IQR or above Q3 + 1.5·IQR (3·IQR for "extreme").
- Investigate before excluding: data error, real exception, or different process? Never delete silently; flag and show with/without when material.

**Missing values**
- Quantify (% missing per field) and characterise: random, or systematic (a branch never fills a field)?
- Show "Unknown" as an explicit member rather than dropping rows; impute only with a stated method.

## 3. Time-series thinking

- **Decompose mentally:** trend + seasonality + noise (+ one-off events). Annotate known events (holidays, Ramadan, quarter-end, system cutovers).
- **Seasonality** — compare to the same period last year, or deseasonalise. Saudi/GCC context: Ramadan and Eid move ~11 days earlier each Gregorian year — a Gregorian YoY comparison can be distorted; consider Hijri-aligned or event-aligned comparisons.
- **Rolling windows** — 3/6/12-period rolling averages smooth noise; label them clearly.
- **Calendar effects** — working days per month differ; normalise per working day when comparing months.
- **Period-to-date** — compare MTD to the same number of elapsed days in the comparison period, not the full prior month.
- **Fiscal vs calendar** — confirm which year the business uses; build both if needed.

## 4. Diagnostic methods

**Variance bridge (waterfall)** — start value → each driver's contribution → end value. For ratios, separate **volume, mix and rate** effects:
- Volume effect = Δtotal volume × prior rate
- Mix effect = change in segment share × (segment prior rate − overall prior rate), summed
- Rate effect = current share × Δsegment rate, summed
Present the bridge in the order of the metric tree.

**Pareto** — sort contributors descending; plot cumulative %; highlight where the top ~20% contributors reach ~80% of the effect. Directs effort.

**Decomposition / drill** — follow the metric tree down one dimension at a time; at each level pick the dimension with the biggest variance concentration.

**Segmentation** — compare rates across segments with n shown; beware small segments with extreme rates.

**Process / funnel** — counts and conversion between stages, plus time-in-stage distribution. The bottleneck is the stage with the largest queue *and* time, not the slowest single item.

**Cohort** — group by start period (account opening month, CR creation month), track the metric by months-since-start. Separates genuine change from mix of old and new items.

## 5. Predictive, with humility

| Method | Use | Requirement |
|---|---|---|
| Run-rate / linear projection | "Will we reach target by year end?" | Stable trend; state it's a projection |
| Seasonal naive (last year × growth) | Seasonal business planning | ≥ 1 full year of history |
| Exponential smoothing (Power BI forecast pane) | Short-horizon line forecasts with intervals | ≥ 2–3 seasonal cycles for seasonal patterns; regular dates |
| Linear regression | Quantify a relationship, what-if | Check residuals; no causal claim |
| Classification / scoring (outside Power BI) | Churn, default, fraud | Built upstream (Python/Fabric/AutoML); Power BI only displays scores |

Always show the prediction interval or a range, the horizon, the history used, and the date of the last actual. Never let a forecast look like an actual (dashed line, lighter colour, label).

## 6. Prescriptive patterns

Prescriptive in BI usually means **turning the analysis into a ranked list of what to do**:
- Exception lists: items breaching thresholds, ranked by impact (value at risk, customers affected, days overdue).
- Priority score: impact × likelihood × urgency, with the formula shown.
- What-if parameters: "If we add 2 developers to squad X, projected backlog clears in N weeks" — label assumptions.
- Next-best-action fields from upstream models, displayed with their rationale.

The test of a prescriptive page: a user can leave it with a to-do list.

## 7. Inference and causality

- **Population vs sample** — dashboards usually show the full population; significance tests matter when you compare samples, experiments or short windows.
- **Confidence intervals** — for rates on small n (e.g. survey satisfaction from 40 responses), show the interval or at least n. Wilson interval for proportions behaves well at small n.
- **Hypothesis tests** — t-test (means), chi-square (proportions/categories), Mann–Whitney (skewed distributions). Report effect size, not just p-value; p < 0.05 is not "important".
- **Correlation ≠ causation** — confounders (seasonality, size, mix), reverse causality, coincidence. Wording on reports: "associated with", not "drives", unless there is an experiment or a defensible causal design (control group, difference-in-differences, regression discontinuity).
- **Regression to the mean** — the worst performers last month usually improve this month regardless of intervention. Don't credit the intervention without a control.

## 8. Power BI (Pro) native capabilities map

| Need | Native option on Pro | Watch out |
|---|---|---|
| Trend + forecast | Line chart → Analytics pane → Forecast | Needs continuous date axis; limited to line charts; show interval |
| Anomalies on a trend | Line chart → Find anomalies | Explanations are suggestive, validate |
| Reference/target lines | Analytics pane constant/min/max/average/median/percentile lines | Percentile lines on supported visuals only |
| Driver analysis | Key influencers visual | Association only; needs enough rows per category |
| Drill by largest contribution | Decomposition tree (AI splits) | Pin the path for executives |
| Variance bridge | Waterfall chart (breakdown) | Order drivers deliberately |
| Distribution | Column chart on binned/grouped field; scatter; error bars | No native box plot — build from percentiles or use an approved custom visual |
| Pareto | Combo chart (column + cumulative % line) via measures | Use visual calculations or DAX for running %. |
| Running totals / rank within visual | Visual calculations | Lives in the visual, not reusable across reports |
| Natural-language summary | Smart narrative / Q&A | Review wording; Copilot needs Fabric capacity, not on Pro |
| What-if | Numeric range parameter | Label scenario values clearly |
| Python/R statistics | Python/R visuals, Python in Power Query | Refresh in Service needs the right gateway mode; check tenant settings |

## 9. Bias and ethics checks

- **Selection bias** — whose data is missing? (Branches not on the new system, customers who never complained.)
- **Measurement bias** — fields filled differently by different teams.
- **Algorithmic bias** — scores that disadvantage protected groups; check outcomes by segment.
- **Privacy** — aggregate to protect individuals; minimum cell size for personal data (e.g. suppress groups < 5–10); follow PDPL (KSA), GDPR, or applicable regulation; confirm lawful purpose for personal data use.
- **Individual performance data** — showing named employees' metrics is sensitive; agree purpose and audience with HR and the sponsor first.
