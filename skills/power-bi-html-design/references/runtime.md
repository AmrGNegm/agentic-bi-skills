# Runtime: data, state and interactions

The interaction model is what separates a Power BI mockup from a picture of one. Power BI's semantics are specific and most web dashboards get them wrong, so follow this rather than improvising.

## Contents
- [Data contract](#data-contract)
- [State](#state)
- [Filter vs highlight](#filter-vs-highlight)
- [Selection rules](#selection-rules)
- [Render loop](#render-loop)
- [Number formatting](#number-formatting)
- [Tooltips](#tooltips)
- [Drill](#drill)

## Data contract

One flat array of row objects at the top of the file. Keep it flat even when the source is a star schema — the mockup denormalises, and a single array keeps every aggregation one `reduce` away.

```js
const DATA = [
  { date:"2026-01-31", region:"Central", segment:"Retail", product:"Current Account",
    revenue: 4820000, target: 4500000, accounts: 12840 },
  ...
];
```

Rules that save pain later:
- ISO date strings, parsed once into a `_d` field on load.
- Numbers as numbers, never pre-formatted strings.
- Every dimension a user might slice by must be a column, even if it's only used once.
- 200–2000 rows. Fewer and aggregates look fake; more and the file gets slow and unwieldy.

Define measures as functions over a row set so every visual computes the same way:

```js
const MEASURES = {
  revenue:  rows => rows.reduce((s,r)=>s+r.revenue,0),
  target:   rows => rows.reduce((s,r)=>s+r.target,0),
  variance: rows => MEASURES.revenue(rows) - MEASURES.target(rows),
  accounts: rows => rows.reduce((s,r)=>s+r.accounts,0),
  arpa:     rows => MEASURES.revenue(rows) / MEASURES.accounts(rows),
};
```

## State

```js
const state = {
  filters: {},      // { region: Set("Central","East"), ... }  — from slicers
  highlight: null,  // { field:"segment", values: Set("Retail") } — from chart clicks
  page: 0,
  drill: {},        // { hierarchyName: levelIndex }
};
```

Two derived row sets, and the distinction matters:

```js
const filtered = () => DATA.filter(r =>
  Object.entries(state.filters).every(([f,vals]) => !vals.size || vals.has(r[f])));

const isHighlighted = r =>
  !state.highlight || state.highlight.values.has(r[state.highlight.field]);
```

## Filter vs highlight

Power BI's default cross-interaction is **highlight**, not filter, and reproducing this correctly is the single most convincing detail in the whole mockup.

| Source | Effect on other visuals |
|---|---|
| Slicer | **Filters** — non-matching rows disappear entirely |
| Chart element (bar, slice, point, treemap rectangle) | **Highlights** — every category stays, matching portions render at full colour, the rest at 0.3 opacity |
| Table or matrix row | **Highlights**, same as a chart |
| Filter pane card | **Filters** |

So clicking "Retail" in a segment donut does *not* remove the East region from the region column chart. It keeps every region bar at its full height and renders the Retail share of each bar in full colour with the remainder dimmed. Concretely, a highlighted bar renders as two stacked rects: the highlighted value at full opacity and the difference at 0.3.

Cards and KPIs are the exception — they show the highlighted total rather than dimming, because there's nothing to dim.

## Selection rules

- Clicking an element selects it. Clicking the same element again deselects.
- Ctrl+click (or Cmd+click) adds to the selection.
- Clicking blank space **inside a visual's plot area** clears the selection.
- A visual never highlights itself into a dimmed state — the source visual shows its own selection with full opacity on the selected element and 0.3 on the others.
- Slicer selections persist across chart selections; they're independent layers.
- `Esc` clears everything.

## Render loop

One `render()` that redraws every visual from current state. No incremental DOM patching — at this data size a full redraw is instant and it eliminates a whole class of stale-visual bugs.

```js
function render(){
  const rows = filtered();
  renderCards(rows);
  renderTrend(rows);
  renderRegionBar(rows);
  renderSegmentDonut(rows);
  renderDetailTable(rows);
  renderSlicers();
}

function setHighlight(field, value, additive){
  const cur = state.highlight;
  if (cur && cur.field === field && cur.values.has(value) && cur.values.size === 1 && !additive){
    state.highlight = null;                       // toggle off
  } else if (additive && cur && cur.field === field){
    cur.values.has(value) ? cur.values.delete(value) : cur.values.add(value);
    if (!cur.values.size) state.highlight = null;
  } else {
    state.highlight = { field, values: new Set([value]) };
  }
  render();
}
```

Build SVG by assembling a string and assigning `innerHTML`, then attach listeners with delegation on the container. It's far less code than `createElementNS` for every node, and readable when the user opens the file.

## Number formatting

Power BI's abbreviations are distinctive — `bn` rather than `B` is a common giveaway when it's wrong.

```js
const fmt = (n, opts={}) => {
  const {decimals=1, prefix="", suffix=""} = opts;
  const a = Math.abs(n);
  let v, u;
  if (a >= 1e12)      { v = n/1e12; u = "T";  }
  else if (a >= 1e9)  { v = n/1e9;  u = "bn"; }
  else if (a >= 1e6)  { v = n/1e6;  u = "M";  }
  else if (a >= 1e3)  { v = n/1e3;  u = "K";  }
  else                { v = n;      u = "";   }
  return prefix + v.toFixed(u ? decimals : 0).replace(/\.0$/,"") + u + suffix;
};
const pct = n => (n*100).toFixed(1) + "%";
```

- Currency: symbol leads with no space — `SAR 4.8M`, `$1.2bn`.
- Percentages: one decimal by default.
- Variance: always signed — `+12.3%`, `−4.1%` (use the proper minus sign U+2212 in labels).
- Whole counts: thousands separators, no abbreviation, under 100,000.
- Dates on axes: `MMM` for monthly, `MMM yy` when the range crosses a year, `d MMM` for daily.

## Tooltips

Power BI's tooltip is a white card, not a dark pill and never a `title` attribute.

```css
.pbi-tooltip{
  position:fixed; pointer-events:none; z-index:100;
  background:#fff; border:1px solid var(--border); border-radius:4px;
  box-shadow:0 2px 8px rgba(0,0,0,.12); padding:8px 10px;
  font-size:12px; color:var(--text-primary); min-width:140px;
}
```

Content order: category name in 600 weight on the first line, then one line per series — an 8px colour swatch, the series name in `#605E5C`, and the formatted value right-aligned in `#252423`. Offset 12px right and 12px below the cursor, and flip to the other side when within 200px of the viewport edge.

## Drill

Only for visuals with a hierarchy (date, or geography, or an explicit level set).

- Drill icons live in the visual header: `↓` drill mode toggle, `⇅` expand all one level, `↑` drill up.
- With drill mode on, clicking a category descends a level instead of highlighting.
- Show the current level path as a breadcrumb subtitle under the title: `2026 › Q2 › May`.
- The matrix uses `+`/`−` per row header instead of header icons.
- Track level in `state.drill` keyed by hierarchy name, and derive the grouping field from the level index.
