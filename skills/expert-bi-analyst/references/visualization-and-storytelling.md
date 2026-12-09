# Visualization and Storytelling

A report page is an argument: a claim (the headline), evidence (trend and breakdown), and a consequence (what to do). Design it with perception science, not taste.

## Contents
1. Perception science in one page
2. Question type → visual
3. Page architecture (layout as narrative)
4. Navigation follows the metric tree
5. Colour
6. Text, numbers and labels
7. Interactivity design
8. Misleading-chart checklist
9. Accessibility
10. Report vs dashboard vs paginated vs app
11. Executive storytelling
12. Arabic / RTL considerations

---

## 1. Perception science in one page

**Accuracy of encodings (Cleveland & McGill, Mackinlay)** — most to least accurate for quantities:
position on a common scale → position on unaligned scales → length → angle/slope → area → volume → colour saturation/hue.
So bar and line charts beat pies, donuts, gauges, bubbles and treemaps when precise comparison matters.

**Pre-attentive attributes** — colour, size, position, orientation, enclosure are processed in < 250 ms. Use **one** of them to make the important thing pop (one highlighted bar, everything else grey). Using all of them means nothing pops.

**Gestalt** — proximity (things close together are related), similarity (same colour = same thing), enclosure (a container groups visuals), alignment (a grid signals order). Use these to group a KPI with its trend and its breakdown.

**Cognitive load** — working memory holds ~4 chunks. A page with 15 visuals forces scanning, not reading. Target 5–8 visuals per page (strategic: fewer).

**Data-ink ratio (Tufte)** — remove what doesn't carry data: heavy gridlines, borders, backgrounds, 3D, shadows, redundant axis titles, legends you can replace with direct labels.

## 2. Question type → visual

| Question type | Best built-in visual | Avoid |
|---|---|---|
| Single headline number | Card / KPI card with target & variance | Gauge for anything but one target with a clear range |
| Compare categories | Horizontal bar (sorted) | Pie with > 3 slices, 3D |
| Compare over time | Line (continuous), column (few discrete periods) | Area for multiple overlapping series |
| Actual vs target over time | Line + target line, or column + line combo | Two separate charts |
| Part-to-whole (few parts) | 100% stacked bar, donut ≤ 3–4 parts | Pie with many slices |
| Part-to-whole over time | 100% stacked column / stacked area (≤ 4 series) | Multiple pies |
| Ranking | Sorted bar with value labels | Unsorted column |
| Distribution | Histogram (binned column), dot plot, percentile table | Mean-only bar |
| Relationship | Scatter (+ size for a third measure sparingly) | Dual-axis lines implying correlation |
| Contribution to change | Waterfall | Stacked column of deltas |
| Concentration (80/20) | Pareto combo (bar + cumulative line) | Treemap for precise comparison |
| Many small comparisons | Small multiples | One chart with 12 lines |
| Detail / lookup / action | Table or matrix with conditional formatting | Huge unformatted table on an executive page |
| Hierarchical drill | Matrix with drill, decomposition tree | Nested pies |
| Geography | Filled map only if geography matters to the decision; otherwise bar by region | Maps "because we have region" |
| Flow between stages | Funnel (sequential stages) or bar per stage with conversion % | Sankey from AppSource unless approved |

## 3. Page architecture — layout as narrative

Western (LTR) eyes scan in a **Z / F pattern** from top-left. Place by importance:

```
┌──────────────────────────────────────────────────────────┐
│ Title (states the conclusion) · Last refresh · Filters set │
├──────────┬──────────┬──────────┬──────────┬──────────────┤
│ KPI 1    │ KPI 2    │ KPI 3    │ KPI 4    │ (KPI 5)       │  ← headline: value, vs target, trend
├──────────┴──────────┴──────────┼──────────┴──────────────┤
│ Trend of the main KPI vs target │ Breakdown: where is the  │  ← evidence
│                                 │ variance concentrated?   │
├─────────────────────────────────┴─────────────────────────┤
│ Detail / exception list to act on (operational/tactical)   │  ← action
└──────────────────────────────────────────────────────────┘
```

Rules:
- **Inverted pyramid:** summary → trend → breakdown → detail.
- **Titles state the insight**, not the field names: "On-time delivery fell to 78% — Squad C drives 60% of the drop" beats "On-time delivery by squad". (Dynamic titles via measures.)
- **Grid and alignment:** consistent margins, a column grid (e.g. 12-col on 1280×720), equal visual heights per row.
- **Slicers:** left rail (tactical/operational) or a single top row (strategic); never scattered. Show the current filter state.
- **White space** is a design element — it groups and calms.
- **Consistency across pages:** same KPI in same place with same colour on every page.

## 4. Navigation follows the metric tree

- **Overview page** = root of the tree (the 4–8 KPIs).
- **Driver pages** = branches (each answers "why did X move?").
- **Detail pages** = drill-through targets with the item list to act on.
- Use drill-through (right-click "go to details for squad C") and buttons/page navigator; add a "back" button and breadcrumb.
- For strategic audiences, a curated bookmark story ("This month in 3 slides") can replace free exploration.

## 5. Colour

- **Default to grey; colour means something.** Highlight the focal series in the brand accent colour.
- **Palette types:**
  - Categorical — distinct hues for unordered categories; ≤ 6–8 before it fails; same category = same colour on every page.
  - Sequential — light→dark single hue for ordered magnitude (heatmap, conditional formatting).
  - Diverging — two hues around a meaningful midpoint (target, zero) for variance.
- **Status colours (green/amber/red) are reserved for status** — never reuse them for categories.
- **Colour-blind safe:** ~8% of men have red-green deficiency. Pair RAG colour with icons, position or labels; prefer blue/orange for good/bad when possible.
- **Brand theme:** apply via a report theme JSON (colours, fonts, visual defaults) so every page is consistent and changeable in one place.

## 6. Text, numbers and labels

- Units and scale in the label ("SAR M", "days"), not just the axis title.
- Sensible precision: 1 decimal for %, whole numbers for counts, K/M abbreviations on cards.
- Direct labels over legends where possible.
- Sort bars by value unless the category has a natural order (months, stages, age buckets).
- Start bar/column axes at zero. Line charts may zoom but must label the axis clearly.
- Footnotes for definitions and data caveats; tooltips carry the KPI definition card's one-line definition.
- Show "Data as of <timestamp>" on every page.

## 7. Interactivity design

Decide interactions; don't accept defaults blindly.

| Interaction | Use for | Design note |
|---|---|---|
| Cross-filter vs cross-highlight | Exploring related visuals | Turn off edit interactions where they confuse (e.g. KPI cards that shouldn't move with a breakdown click) |
| Slicers | Scope (period, unit, product) | Sync across pages when the scope is global; default to the most common view |
| Drill-down | Hierarchies within a visual | Make the hierarchy obvious (icons, title hint) |
| Drill-through | From summary to detail page | Carry all filters; add a back button |
| Report-page tooltips | Context on hover (mini trend, definition) | Small, fast pages |
| Bookmarks | Toggle views, guided stories, reset filters | Name them; test with filters applied |
| Field parameters | Let users switch measure/dimension | Great for reducing duplicate pages |
| What-if parameters | Scenarios | Label as scenario |
| Personalise visuals / Explore | Self-service on top of a governed report | Enable for analyst audiences |

## 8. Misleading-chart checklist

- [ ] Bar/column axes start at zero
- [ ] No dual axes implying a relationship that isn't there (or both axes clearly labelled and justified)
- [ ] Consistent scales across small multiples (or explicitly marked as independent)
- [ ] No 3D, no pie with > 4 slices, no area/bubble where length would do
- [ ] Periods are complete or marked partial (current month MTD flagged)
- [ ] Percent changes on small bases flagged with n
- [ ] Cherry-picked time windows avoided — default window justified
- [ ] Cumulative charts not used to hide a declining rate
- [ ] Forecasts visually distinct from actuals
- [ ] Colour intensity/size encodes the right measure

## 9. Accessibility

- Contrast ≥ 4.5:1 for text; avoid light grey text on white.
- Never colour alone for meaning — add icons/labels.
- Alt text on every visual (can be dynamic via measure).
- Logical tab order; titles on every visual; keyboard-navigable.
- Minimum font ~10–12 pt on canvas for reading distance; larger for TV walls.
- Test with the high-contrast theme and at 100% zoom on a laptop.

## 10. Report vs dashboard vs paginated vs app

| Artifact | Best for |
|---|---|
| Power BI report (interactive) | Exploration, diagnosis, multi-page story |
| Power BI dashboard (pinned tiles) | Single-glance monitoring across several reports; data-driven alerts on card/KPI tiles |
| Paginated report (RDL) | Pixel-perfect, printable, long tables, statements, regulatory packs, scheduled PDF/Excel delivery (available on Pro) |
| Power BI app | Distributing a curated set of reports to audiences with navigation; the default way to publish to consumers |
| Subscriptions | Push a page/report snapshot to inboxes on a schedule |

## 11. Executive storytelling

- **Big Idea first:** one sentence — what's happening and what you recommend.
- **SCQA:** Situation (context) → Complication (what changed) → Question (what should we do?) → Answer (recommendation with evidence).
- **Executive summary (≤ 1 page/one panel):** problem/opportunity, 3 key findings with numbers, recommended actions, expected benefit, decision needed by when.
- **Explain variance in business language:** "Collections fell 4% because early-bucket roll rates rose in the SME segment after the June policy change," not "the measure decreased."
- **Annotate events** directly on trends (policy change, system go-live).
- For a monthly executive review, consider a fixed narrative page or a paginated pack — executives like the same structure every month.

## 12. Arabic / RTL considerations

- Mirror the layout: headline KPI top-right, reading flow right-to-left, slicer rail on the right.
- Power BI renders Arabic text but chart axes still run left-to-right; time series flowing LTR is accepted convention — don't reverse time axes.
- Use a font with good Arabic support (e.g. the brand's Arabic face, or Segoe UI / Tahoma / Arial).
- Decide Western (0-9) vs Arabic-Indic numerals once; banking reports typically use Western digits.
- Hijri dates where the audience expects them, Gregorian otherwise; label which.
- Bilingual pages only when the audience is genuinely mixed — otherwise build two language versions or use field parameters for labels.
