---
name: "power-bi-html-design"
description: "Build self-contained interactive HTML mockups that look and behave like a real Power BI report page (built-in visuals only, slicers, cross-highlight, drill). Use for dashboard layouts, prototypes or \"what would this look like in Power BI\". Not for DAX/M/modelling — use power-bi-expert."
---

# Design as Power BI

Produce a single self-contained HTML file that a Power BI developer would mistake for a screenshot of their own report — except it actually works when you click it.

The goal is not "a dashboard in a browser". It's Power BI specifically: the same canvas ratio, the same visual container chrome, the same type ramp, the same default palette, the same interaction semantics. If someone opens the file next to Power BI Desktop, the differences should be hard to name.

## Hard constraints

**Built-in visuals only.** Everything on the canvas must be a visual that ships in the Power BI Visualizations pane. No AppSource visuals, no Deneb, no Charticulator, no invented chart types. If the data would be best served by something outside the built-in set, say so and pick the closest built-in — the whole point of the mockup is that it can be rebuilt in Power BI afterwards. The permitted set is listed in `references/visuals.md`; treat anything not in that list as out of bounds.

**One file, no dependencies.** No CDN links, no Chart.js, no D3, no build step. Charting libraries have their own visual language and it fights Power BI's — hand-rolled inline SVG is what gets the fidelity. The file must render correctly opened from disk with no network.

**Real interactivity.** Slicers filter, chart elements cross-highlight, tooltips follow the cursor, drill buttons work where a hierarchy exists. A static picture is a fallback, not the deliverable.

## Workflow

1. **Get the data before designing.** Ask for it if it wasn't supplied — a paste, a CSV, a table, or a description precise enough to generate representative rows from. Design decisions (how many categories, whether values are small multiples or long tails, whether dates are dense) depend entirely on the shape of the data. If the user wants a layout study before real data exists, generate plausible data and label it clearly as sample.

2. **Write the design brief and state it back.** This governs every layout decision that follows, so do it before choosing a single visual. Read `references/dashboard-design.md` and fill in four lines:

   ```
   Tier:      Strategic | Tactical | Operational
   Analytics: Descriptive | Diagnostic | Predictive | Prescriptive  (primary + secondary)
   Question:  the single question this page answers
   Decision:  what the reader does differently after reading it
   ```

   Infer the tier from who the user named — "the CTO wants to see" is strategic, "my team tracks" is tactical, "the service desk uses this all day" is operational — and confirm it rather than assuming. If the brief can't be filled in from what the user said, ask once. A page that changes no decision is a report, and it wants a different shape.

3. **Pick visuals from the brief and the data, not from habit.** The brief narrows the field before the data does: diagnostic intent means a bridge and a drill path, prescriptive means the page ends in a ranked action, operational means the table is the point. Then use the visual-selection table in `references/visuals.md` to match each region to a data shape. The most common failure is reaching for a column chart when the data is a part-to-whole over time, or a table when the answer is one number.

4. **Sketch the grid as a narrative, then build.** Pages are read in a Z, so the top-left carries the headline number and the bottom-right carries the detail. The default arrangement is the inverted pyramid — headline, trend, breakdown, detail — with the variance visual placed where the eye lands early rather than tucked in a corner. Slicers go in a left rail (tactical, operational) or a tile row across the top (strategic), never scattered. Lay this out as a grid first, then fill it.

5. **Build from the template.** Start from `assets/template.html` — it already has the canvas, the chrome, the state/render loop and the tooltip layer wired. Add visuals into it rather than writing a page from scratch, so the interaction plumbing is consistent.

6. **Check against the fidelity checklist** at the bottom of this file before delivering.

## Reference files

Read these as you need them — don't load all of them upfront.

- **`references/dashboard-design.md`** — the design brief, the three management tiers, the four analytics types and the visuals each demands, layout as narrative, encoding rules, cognitive load, accessibility, and the failure checklist. Read this first, before any layout decision.
- **`references/design-system.md`** — canvas dimensions, the grid, visual container chrome, hover header, type ramp, colour tokens, the four theme palettes, page chrome (tab bar, filter pane). Read this before writing any markup.
- **`references/visuals.md`** — the permitted visual list, a selection table mapping data shapes to visuals, and the anatomy plus SVG recipe for each visual. Read the sections for the visuals you're actually using.
- **`references/runtime.md`** — the data contract, the state object, the filter/highlight semantics, the render loop, number formatting, and the tooltip implementation. Read this before wiring interactions.
- **`assets/template.html`** — working starter page. Copy it and extend.

## Page skeleton

Every output follows this structure, because it's what makes the file recognisable as Power BI rather than as a generic web dashboard:

```
report shell (grey #F1F1F1 surround)
└── canvas 1280×720, white, centred
    ├── optional header band (report title, date range, logo slot)
    ├── slicer rail or slicer row
    ├── visual containers on a 12-column grid, 8px gutters
    └── page tab bar (only when there's more than one page)
```

Scale the canvas responsively with a CSS transform on the wrapper rather than reflowing the visuals — Power BI pages are fixed-ratio and "Fit to page" scales them. Reflowing to a mobile stack breaks the illusion and misrepresents what the developer will actually get.

## Design checklist

Run this first — it catches the expensive mistakes. The full list is at the end of `references/dashboard-design.md`.

- The page matches its tier's density: ≤7 visuals strategic, ≤12 tactical, one dominant table operational.
- Every headline number has a reference point — target, prior period, or trend. A bare total is not information.
- Someone seeing the page cold can state the answer in five seconds; the most important number is the largest element.
- If the brief says diagnostic, there is an actual path from the headline to a cause — a bridge, a decomposition, a cross-highlight chain — not just more charts.
- If the brief says prescriptive, the highest-impact action is the top row of something.
- Any forecast is visually separated from actuals and labelled as a projection.
- Rankings are sorted by value, not alphabetically.
- Red and green mean only good and bad; the primary measure has one accent and context is grey.
- The variance visual is somewhere the eye lands early.
- Subtitles read as sentences about the data, and update when slicers change.

## Fidelity checklist

Then run this. Each item is something that, when wrong, immediately reads as "not Power BI":

- Canvas is 16:9 and fixed-ratio; visuals are on a grid with consistent gutters, not free-floating.
- Font is the Segoe UI stack everywhere. Not Inter, not system-ui alone, not Roboto.
- Visual titles are left-aligned at the top-left of the container, 14px/600, not centred.
- The container chrome (radius, shadow or border, white fill, padding) is identical on every visual.
- Card values sit on a common baseline across the strip, and the leading value aligns with the visual title above it — see the alignment rules under New card in `references/visuals.md`.
- Hovering a visual reveals the header icon row; it is invisible otherwise.
- Category colours come from one theme palette in order — no per-visual bespoke colours.
- Numbers are formatted the way Power BI formats them: 12.3K, 4.5M, 1.2bn, percentages to one decimal, currency with the symbol leading.
- Axis labels and legends are 12px #605E5C; gridlines are 1px #E1DFDD and horizontal only on column/line charts.
- Clicking a bar dims the others rather than removing them — that's highlight, not filter, and it's Power BI's default.
- Clicking blank canvas clears the selection.
- Tooltips are the white bordered card, not a browser title attribute and not a dark pill.
- No visual outside the built-in list appears anywhere.

## Token discipline

- Load at most one reference file per step, and only the sections for visuals actually used.
- On revisions, change the existing HTML with targeted edits; never regenerate the full page.
- Screenshot only pages that changed; one verification screenshot per page per round.
- Fonts and logos: link by path/CDN in drafts; embed (base64) only in the final delivered file.
- After a version is approved, suggest continuing the next round in a fresh chat with a short handoff note (file path, decisions, open items).

## Delivering

Save the file and hand it to the user (as a download, attachment, or file in their project). In the accompanying message, keep it short and cover only what the user has to act on: the design brief (tier, analytics type, question, decision), which built-in visual each region maps to, any place the data forced a compromise, and anything that will behave differently once it's rebuilt in Power BI (maps, decomposition trees and forecasts are the usual ones). Don't narrate the build.