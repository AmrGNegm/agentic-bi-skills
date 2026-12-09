# Built-in visual library

## Contents
- [Permitted visuals](#permitted-visuals)
- [Choosing the right visual](#choosing-the-right-visual)
- [Cards and KPIs](#cards-and-kpis) — card, new card, multi-row card, KPI
- [Cartesian charts](#cartesian-charts) — column, bar, line, area, combo, ribbon, scatter
- [Part-to-whole](#part-to-whole) — pie, donut, treemap, funnel
- [Financial and flow](#financial-and-flow) — waterfall, gauge
- [Tabular](#tabular) — table, matrix
- [Slicers](#slicers)
- [Maps](#maps)
- [Analytical](#analytical) — decomposition tree, key influencers, smart narrative

## Permitted visuals

These are the visuals that ship in the Visualizations pane. Nothing outside this list may appear on the canvas.

Stacked bar · Stacked column · Clustered bar · Clustered column · 100% stacked bar · 100% stacked column · Line · Area · Stacked area · Line and stacked column · Line and clustered column · Ribbon · Waterfall · Funnel · Scatter · Pie · Donut · Treemap · Map (bubble) · Filled map · Shape map · Gauge · Card · New card · Multi-row card · KPI · Slicer · Table · Matrix · Decomposition tree · Key influencers · Smart narrative

Deliberately excluded from HTML mockups even though they exist in Power BI: R visual, Python visual, Q&A, Power Apps, Power Automate, Paginated report visual, ArcGIS and Azure maps. They either need a runtime that can't be reproduced or a live service. If a user asks for one, offer the closest reproducible substitute and name the limitation.

## Choosing the right visual

| Data shape | Visual | Notes |
|---|---|---|
| One number, headline importance | Card / New card | New card supports multiple values in one container with dividers |
| One number against a target | KPI or Gauge | KPI when there's a time trend; gauge when there's a fixed target range |
| 3–8 metrics, secondary importance | Multi-row card | Compact; avoids a strip of eight separate cards |
| Value across categories | Clustered column (≤8 categories) or bar (>8, or long labels) | Bar when category names would rotate |
| Value over continuous time | Line | Column only when periods are few and discrete |
| Two measures with different scales over time | Line and clustered column | Line on the secondary axis |
| Part-to-whole, single moment, ≤5 parts | Donut | Pie only if the user insists; donut is the modern default |
| Part-to-whole, many parts | Treemap | Above ~8 parts a donut becomes unreadable |
| Part-to-whole across time | 100% stacked column | Not a set of pies |
| Composition change in rank over time | Ribbon | Rank shifts are its whole purpose |
| Bridge from start to end value | Waterfall | Budget vs actual, margin bridge, headcount movement |
| Stage-to-stage drop-off | Funnel | Pipeline, conversion, recruitment |
| Correlation between two measures | Scatter | Add a third measure as bubble size |
| Row-level detail | Table | Flat list, no hierarchy |
| Cross-tab with row and column hierarchy | Matrix | Subtotals, expand/collapse, conditional formatting |
| Geographic values | Filled map (regions) or Map (points) | See the maps section for HTML limitations |
| Free-form root-cause exploration | Decomposition tree | Interactive drill by dimension |
| What drives a metric up or down | Key influencers | Only when there's enough data to be credible |

## Cards and KPIs

### Card
Single measure, no chrome beyond the container. Value 40px/600 `#252423` on top, category label 12px `#605E5C` beneath. Value is vertically centred in the container. Format per the rules in `runtime.md` — a card showing `1234567.89` should read `1.23M`.

### New card
Multiple measures in one container, separated by 1px `#E1DFDD` vertical dividers, each with its own value and label. Optional small trend sparkline (40px tall, 2px stroke, no axes) under each value. This is the modern replacement for a strip of individual cards, and it's usually the better choice for a KPI header row.

Alignment is where this visual goes wrong, and it's visible immediately:

- **Give every cell the same row structure.** Lay each cell out as a three-row grid — value, label, delta — and render the delta row even when a cell has no delta, filled with a non-breaking space. Vertically centring a two-child cell next to a three-child cell puts their values at different heights, and a card strip with values on inconsistent baselines is the fastest way to make a mockup look homemade.
- **Drop the outer padding on the first and last cells.** Inner cells need horizontal padding to sit off their dividers, but keeping it on the first cell indents the leading value away from the visual title above it. Power BI aligns them.
- **Use `font-variant-numeric: tabular-nums` on values.** Proportional digits change width as the data changes, so values shift sideways every time a slicer moves.
- **`white-space: nowrap` with ellipsis on labels and deltas.** A label that wraps to two lines in one cell and one line in another breaks the row alignment for the whole strip.

Cap the strip at five values. Beyond that the dividers dominate and a multi-row card or a small matrix reads better.

### Multi-row card
Vertical list. Each row: value 24px/600 on the left, label 12px `#605E5C` beneath it, 1px `#E1DFDD` divider between rows, 12px vertical padding. Left-aligned throughout.

### KPI
Anatomy top to bottom: indicator value (32px/600), goal line ("Goal: 4.5M · 12.3% above" in 11px `#605E5C`), and a trend area chart filling the lower two-thirds of the container as a background band. The value colour is `--good` or `--bad` depending on whether it beats the goal — never both, never neutral. The trend area is the same colour at 0.15 opacity with a 2px stroke.

## Cartesian charts

Shared rules for everything in this section:

- Horizontal gridlines only, 1px `#E1DFDD`. No vertical gridlines, no axis spine.
- Y-axis starts at zero for column/bar/area. Line charts may start elsewhere if the user asks, but the default is zero.
- Y-axis tick labels 12px `#605E5C`, right-aligned, 4 or 5 ticks — Power BI does not crowd the axis.
- X-axis labels 12px `#605E5C`. Rotate to −45° only when they overlap; if they'd still overlap, switch to a bar chart.
- Legend at the top-left below the title when there's more than one series, 12px, 8px circular swatches. Omit entirely for single-series charts.
- Data labels off by default. Turn them on for ≤6 data points or when the user asks.
- Plot area inset: 40px left (axis labels), 8px right, 8px top, 24px bottom.

### Column and bar
Category gap 20% of band width; series gap within a cluster 0. Corner radius 0 — Power BI's default bars are square. Stacked variants order series bottom-up in palette order. 100% stacked normalises each band to the full height and formats labels as percentages.

### Line
2px stroke, `stroke-linejoin: round`. Markers off by default; on when there are fewer than 15 points, drawn as 5px filled circles. Never smooth the curve unless asked — Power BI defaults to straight segments.

### Area and stacked area
Same as line, plus a fill at 0.25 opacity for a single series. Stacked area uses full-opacity fills in palette order with no stroke.

### Combo (line and column)
Columns on the primary axis, line on the secondary. The secondary axis sits on the right with its own tick labels. The line always renders above the columns. Use different palette slots that are clearly distinguishable — `--c1` for columns and `--c3` for the line works well.

### Ribbon
Stacked columns per period, with the ribbons between periods drawn as filled bezier bands connecting each series' band from one period to the next, at 0.6 opacity. Series are re-ordered each period by value, largest at the top — that reordering is the point of the visual.

### Scatter
5px circles at 0.8 opacity, `--c1` unless a legend field splits the series. With a size measure, scale radius by square root of value between 4px and 22px so area stays proportional. Both axes get gridlines here, unlike other cartesian charts.

## Part-to-whole

### Pie and donut
Slices in palette order, largest first, clockwise from 12 o'clock. Donut inner radius is 60% of outer. 2px white stroke between slices. Legend to the right, one line per category with a value. Detail labels off by default; when on, show category and percentage outside the arc with a leader line. Cap at 6 slices plus "Other".

### Treemap
Squarified layout, largest rectangle top-left. 2px white gaps. Labels inside each rectangle at 12px `#FFFFFF` — but drop the label when the rectangle is under 40×20px rather than letting it overflow. Colours in palette order.

### Funnel
Horizontal bars, widest at the top, each stage a full-width band that narrows. Stage label left, value right, conversion percentage from the previous stage in 11px `#605E5C`. Single colour (`--c1`) with each stage at a slightly lower opacity, or palette order if the stages are unrelated.

## Financial and flow

### Waterfall
Floating bars connected by 1px dashed `#C8C6C4` leader lines at each bar's top or bottom edge. Increases `--good`, decreases `--bad`, start and end totals `--neutral`. Data labels are on by default here and show the delta with a sign, not the running total. Order the categories as the business narrative runs — never sort by value.

### Gauge
180° arc, `stroke-linecap: butt`, 22px arc width. Background arc `#E1DFDD`, value arc in `--c1` (or `--good`/`--bad` against the target). Target drawn as a 3px `#252423` tick across the arc. Value in the centre at 28px/600, min and max at the arc ends in 11px `#605E5C`.

## Tabular

### Table
- Header row: 12px/600, 1px `#E1DFDD` bottom border, no fill.
- Rows: 32px tall, 12px text, 1px `#E1DFDD` bottom border. Row banding off by default.
- Hover: `#F3F2F1` row fill.
- Numeric columns right-aligned; text left-aligned; dates left-aligned.
- Data bars (in-cell horizontal bars behind the number, `--c1` at 0.3 opacity) and colour scales are conditional-formatting features — use them when a column is comparative rather than reference.
- Scroll the body, keep the header sticky. Do not paginate — Power BI tables scroll.
- Totals row: 1px `#E1DFDD` top border, 600 weight, no fill.

### Matrix
Everything from the table, plus:
- Row headers form a hierarchy with `+`/`−` expand toggles and 16px indent per level.
- Column headers can be hierarchical too, with a grouping row above.
- Subtotal rows: `#F3F2F1` fill, 600 weight. Grand total pinned at the bottom with a 1px `#C8C6C4` top border.
- Stepped layout is the default — child levels indent inside the same column rather than getting their own column.

## Slicers

Slicers filter; they do not highlight. Their state lives in `state.filters` (see `runtime.md`).

- **List**: header with the field name (12px/600) plus a clear `⌫` and expand `⌄` icon row on hover. Items 12px with 16px square checkboxes, `#C8C6C4` border, `--c1` fill when checked. Multi-select is on with ctrl by default; free multi-select is a setting.
- **Dropdown**: a 32px field with the current selection and a `⌄` chevron, opening a floating panel of checkboxes with a 1px `#E1DFDD` border and a shadow.
- **Between (numeric/date)**: two input boxes with a two-handle track between them, track `#E1DFDD`, active range `--c1`, handles 14px white circles with a `--c1` border.
- **Relative date**: dropdowns reading "Last / 30 / Days".
- **Tile**: horizontal pill buttons, 1px `#C8C6C4` border, selected pill `--c1` fill with white text. Good for a filter row across the top of an executive page.
- **Hierarchy**: nested list with expand toggles.

A "Clear all filters" control is not a Power BI native — use the per-slicer eraser icon instead.

## Maps

HTML can't reproduce Bing basemaps, so be explicit with the user about what they're getting.

- **Filled map**: use inline SVG paths for the region set. For Saudi regions, GCC countries, US states, or world countries, generate a simplified path set inline. Colour by a sequential ramp from `--gridline` to `--c2`; unmapped regions `#F3F2F1`. Region labels only when there are fewer than 12.
- **Map (bubble)**: plot circles on an equirectangular projection over a light landmass silhouette — `x = (lon+180)/360*w`, `y = (90−lat)/180*h`. Radius by square root of measure, 4px to 24px, `--c1` at 0.7 opacity with a white 1px stroke.
- **Shape map**: same as filled map but with no basemap behind it.

Say in the delivery note that the real visual will render on a Bing basemap with tooltips and zoom.

## Analytical

### Decomposition tree
Levels as columns left to right, connected by curved 1px `#C8C6C4` links whose thickness is proportional to contribution. Each node is a 180px card showing the category name, the measure value, and a horizontal bar at 0.3 opacity representing its share of the parent. The root node shows the total. Each level has a `+` button that opens a dimension picker — wire it to actually add a level from the available dimensions and re-render, since exploration is the entire visual.

### Key influencers
Two-pane layout: left pane shows "What influences [measure] to increase?" with a ranked list of influencer cards (each: the condition, the effect size, a small bar), right pane shows a scatter or column chart for the selected influencer. Only build this when the data genuinely supports the claims — a fabricated influencer list is misleading in a way a fabricated bar chart isn't.

### Smart narrative
A text block in a normal visual container, 12px `#252423`, 1.5 line height, with the dynamic values rendered in `--c1` and semibold. Generate the sentences from the actual data in the file so they update when slicers change.
