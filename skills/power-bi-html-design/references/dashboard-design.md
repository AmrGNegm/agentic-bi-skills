# Dashboard design: audience, analytics type, and story

Read this **before** choosing a single visual. Fidelity to Power BI's look is worthless if the page answers the wrong question at the wrong altitude. Layout is a consequence of two decisions — who is reading it, and which of the four analytics questions it answers — and those decisions have to be made explicitly, not absorbed from whatever the user's first sentence implied.

## Contents
- [The design brief](#the-design-brief)
- [The three management tiers](#the-three-management-tiers)
- [The four analytics types](#the-four-analytics-types)
- [Tier × analytics matrix](#tier--analytics-matrix)
- [Layout as narrative](#layout-as-narrative)
- [Visual encoding rules](#visual-encoding-rules)
- [Cognitive load](#cognitive-load)
- [Accessibility](#accessibility)
- [Common failures](#common-failures)

## The design brief

Before laying out anything, state four lines back to the user and build against them. It takes one sentence each and it prevents the most expensive kind of rework:

```
Tier:      Strategic | Tactical | Operational
Analytics: Descriptive | Diagnostic | Predictive | Prescriptive  (usually a primary + a secondary)
Question:  the single question this page answers
Decision:  what the reader does differently after reading it
```

If the user hasn't given you enough to fill these in, ask — one round, not an interrogation. A dashboard that doesn't change a decision is a report, and it should be built differently.

## The three management tiers

|  | **Strategic** | **Tactical** | **Operational** |
|---|---|---|---|
| Reader | Board, C-level, EVP | Department heads, managers, team leads | Analysts, supervisors, agents |
| Scope | Whole organisation | Department or portfolio | Process, queue, individual |
| Horizon | 1–3 years, YoY, trailing 12 | Quarter and month, vs plan | Today, shift, live |
| Question | Are we winning? | Are we on track, and why? | What needs action right now? |
| Granularity | 4–8 aggregated KPIs | 8–15 measures with breakdowns | Row-level, unaggregated |
| Refresh | Monthly | Daily | Hourly or near real-time |
| Density | Very low — large numbers, generous whitespace | Medium | High — the table is the point |
| Pages | 1 (2 at most) | 2–5, one per theme | 1 dense page |
| Interaction | Almost none; must survive being printed or read on a phone | Slicers, drill, cross-filter | Filter, search, sort, export |
| Typical visuals | Card, new card, KPI, single trend line, gauge against target, small multiples | Combo chart, clustered bar, waterfall, matrix, decomposition tree, scatter | Table, matrix with conditional formatting, status bars, aging buckets |
| Colour | Almost monochrome, one accent | Palette for categories | Semantic status colour doing real work |

The failure modes are symmetric. A strategic page fails by being dense — twelve visuals mean the executive reads none of them. An operational page fails by being pretty — whitespace and big cards cost the analyst the rows they came for.

When the user hasn't specified a tier, infer it from who they named. "The CTO wants to see" is strategic. "My team needs to track" is tactical. "The service desk uses this all day" is operational. Then confirm it in the design brief.

## The four analytics types

Each type demands different visuals and a different amount of interaction. Most real dashboards are primarily one type with a supporting second.

### Descriptive — what happened?
The floor, not the ceiling. Totals, trends, distributions, rankings.

- Visuals: card, new card, multi-row card, line, column, bar, table, matrix, treemap, donut.
- Requirement: **every number needs a reference point.** A bare total is not information. Pair it with vs target, vs prior period, vs peer, or a trend sparkline — otherwise the reader cannot tell whether to care.
- Interaction: minimal. Slicers for scope.

### Diagnostic — why did it happen?
Decomposition, comparison, correlation. This is where most dashboards are weakest, because it requires deliberately designed drill paths rather than more charts.

- Visuals: waterfall (bridge from expected to actual), decomposition tree (free-form root cause), scatter (correlation), small multiples (which segment broke), key influencers, variance columns in a matrix, 100% stacked column (mix shift).
- Requirement: at least one path from the headline number to a cause. Cross-highlight between a KPI's drivers is the mechanism — the reader clicks the deviation and every other visual re-expresses itself around it.
- Interaction: heavy. Drill, cross-filter, expandable hierarchy.

### Predictive — what will happen?
Power BI's built-in predictive surface is narrow, and honesty about that matters more than an impressive-looking mockup.

- Built-in only: forecast with confidence band on a line chart (Analytics pane), trend line, moving average, anomaly detection on line charts, key influencers segments.
- In HTML, render forecast as a dashed continuation of the line with a shaded band at 0.15 opacity, clearly separated from actuals by a vertical rule at "today".
- Run-rate and pace-to-target projections are legitimate and simple: they're arithmetic, not modelling, and they belong on tactical pages.
- Never present a fabricated forecast without labelling it. If the mockup shows a projection the user has no model for, say so in the delivery note and in a visible subtitle.

### Prescriptive — how do we make it happen?
Rare and valuable. The page ends in an action, ranked by impact.

- Visuals: a matrix sorted by opportunity size rather than by name, a waterfall of achievable gain by lever, a what-if parameter driving a scenario, a ranked action table with owner and due date.
- Power BI's native mechanism is the **what-if parameter** — a numeric slicer that feeds a measure. In HTML, reproduce it as a range slicer that recomputes the affected measures on input.
- Requirement: the top row of the action list must be the highest-impact action, not the alphabetically first.

## Tier × analytics matrix

Use this to sanity-check the brief. The cells marked "rare" aren't forbidden, but if you land in one, be sure it's deliberate.

| | Descriptive | Diagnostic | Predictive | Prescriptive |
|---|---|---|---|---|
| **Strategic** | Core — KPI strip + trend | One visual only (a bridge) | Forecast or pace-to-target | Rare — belongs in the discussion, not the page |
| **Tactical** | Supporting | **Core** — this is the tier's whole job | Pace vs plan | Ranked levers |
| **Operational** | Core — current state | Rare — no time to explore mid-shift | Rare | Core — the work queue *is* the prescription |

The most common brief in practice is **tactical + descriptive/diagnostic**, and the most common mistake is building it as strategic + descriptive: pretty cards, no way to ask why.

## Layout as narrative

A report page is read, not scanned at random. Western readers sweep in a Z or F: top-left carries the most weight, bottom-right the least. Spend that real estate accordingly.

**Inverted pyramid** — the default arrangement, top to bottom:

1. **Headline** — the one number that answers the page's question, with its reference point. Top-left.
2. **Trend** — is it getting better or worse. Upper band, widest visual.
3. **Breakdown** — where the number comes from. Middle band, 2–3 visuals.
4. **Detail** — row-level evidence. Bottom, full width.

**Story arc** — map the three-act structure onto the bands:

- *Context*: header band and KPI strip establish scope and scale.
- *Conflict*: the variance visual — waterfall, vs-target bar, breach count — shows where reality departed from plan. This is the visual the reader is actually looking for; do not bury it bottom-right.
- *Resolution*: the detail table or action list gives them somewhere to go.

**Titles carry the story.** Power BI titles are conventionally field-based ("Revenue by Region"), which wastes the most-read line on the page. Keep the conventional title, then use the subtitle line for the insight, generated from the data so it updates with the filters: "Eastern is 12% behind plan and driving 60% of the gap." A page whose subtitles read as sentences is a page someone can act on.

**Grouping.** Related visuals share an edge and a gutter; unrelated groups get a wider gap or sit on separate rows. Alignment is not decoration — misaligned edges read as unrelated content and force the eye to re-anchor.

**Slicer placement.** Left rail for tactical and operational pages (persistent, scannable). A tile row across the top for strategic pages (fewer options, reads as context not control). Never scatter slicers between visuals.

## Visual encoding rules

- **Colour is an encoding, not decoration.** Give the primary measure one accent and render everything contextual in grey. If every series is coloured, nothing is emphasised.
- **Reserve red and green for good and bad**, exclusively. A category coloured red that isn't bad will be read as bad.
- **Keep a category's colour constant across the whole report.** If Retail is `--c1` on page 1, it is `--c1` everywhere.
- **Sort by value, descending**, unless the categories have an inherent order — stages, dates, size bands, severity. Alphabetical sorting hides the finding.
- **Bar over column** when labels are long or categories exceed eight. Rotated axis labels are a design failure, not a feature.
- **Zero baseline for anything with area** — bars, columns, area charts. Truncating the axis exaggerates the difference and is the most cited chart crime in the room you're presenting to.
- **Cap categories.** Six slices in a donut plus "Other"; ten bars; above that use a bar chart or a matrix.
- **One question per visual.** A chart with a secondary axis, a legend of eight, and data labels is three visuals fighting.
- **Data labels on ≤6 points, off above.** With an axis and gridlines present, labels are duplication.
- **Kill the noise**: no 3D, no gradients on bars, no drop shadows inside plot areas, no legends for single-series charts, no vertical gridlines, no decimals that no one acts on.

## Cognitive load

- **The 5-second test.** Someone who has never seen the page should be able to state the headline answer within five seconds. If they can't, the hierarchy is wrong — usually the most important number isn't the largest element.
- **Visual budget**: strategic ≤7 visuals, tactical ≤12, operational one dominant table plus context. Beyond that, split the page.
- **Working memory holds about four things.** A KPI strip of eight cards is a wall, not a summary. Four cards, or a new card with four values.
- **No horizontal scrolling, ever.** Vertical scroll inside a table is fine and expected.
- **Consistency beats cleverness.** Same container chrome, same gutter, same date format, same number format across every page. Each inconsistency costs the reader a re-read.

## Accessibility

- Never encode meaning in colour alone — pair it with a sign, an arrow, a position, or a label. Around 8% of male readers cannot separate the red/green pair you are relying on.
- Text contrast at least 4.5:1 against its background. `#605E5C` on white passes; lighter greys do not.
- Use the accessible palette in `design-system.md` whenever red/green carries meaning and the audience is unknown.
- Every visual needs alt text in real Power BI; in the HTML mockup, add a `title` on the container so the intent survives.
- Don't rely on hover to reveal anything essential — hover doesn't exist on touch, and executives read on phones.

## Common failures

Check the draft against these before delivering. Each one is common enough that catching it is worth the pass:

- A number with no reference point — no target, no prior period, no trend.
- A strategic page carrying a tactical payload: fifteen visuals for someone with ninety seconds.
- Diagnostic intent with no drill path — charts that show the deviation but offer no way to ask why.
- A forecast presented with the same visual weight as actuals, with no band and no boundary.
- Alphabetical sorting on a ranking question.
- The variance visual placed bottom-right, where nobody looks.
- Categorical colours applied to a single-series chart.
- A donut with eleven slices.
- Slicers scattered across the page rather than in a rail or a row.
- The action the reader should take is not on the page anywhere.
