# Power BI design system

Everything here is the default Power BI look. Deviate only when the user supplies a brand theme, and then swap the palette and accent — never the geometry or the type ramp, because those are what make it read as Power BI.

## Contents
- [Canvas and grid](#canvas-and-grid)
- [Visual container](#visual-container)
- [Visual header](#visual-header)
- [Typography](#typography)
- [Colour tokens](#colour-tokens)
- [Theme palettes](#theme-palettes)
- [Page chrome](#page-chrome)
- [CSS variable block](#css-variable-block)

## Canvas and grid

| Property | Value |
|---|---|
| Default page size | 1280 × 720 (16:9) |
| Alternative | 1600 × 900 (16:9), 960 × 720 (4:3), 816 × 1056 (Letter portrait) |
| Canvas fill | `#FFFFFF` |
| Surround (outside canvas) | `#F1F1F1` |
| Canvas padding | 12px |
| Gutter between visuals | 8px |

Lay visuals on a 12-column grid. With 1280px and 8px gutters, a column is ~98px. Common spans:

- KPI card strip: 4 cards at 3 columns each, height 90–110px
- Hero chart: 8 columns × 260px
- Side breakdown: 4 columns × 260px
- Detail table: 12 columns × 220px
- Left slicer rail: 2 columns full height

Scale for smaller screens with `transform: scale()` on the canvas wrapper plus `transform-origin: top center`. Never reflow into a vertical stack — Power BI pages are fixed-ratio.

## Visual container

Two presets. Use **Modern** unless the user's environment is on an older theme.

**Modern** (current default in Desktop and Service):
```css
background: #FFFFFF;
border-radius: 8px;
box-shadow: 0 1px 3px rgba(0,0,0,.08), 0 1px 2px rgba(0,0,0,.04);
padding: 10px 12px 12px;
```

**Classic**:
```css
background: #FFFFFF;
border: 1px solid #E6E6E6;
border-radius: 0;
padding: 8px 10px 10px;
```

Every container on the page uses the same preset. Mixed chrome is the fastest way to break the illusion.

Inside the container the order is always: title → optional subtitle → plot area. The plot area fills the remaining height; charts should size from the container, not from hardcoded SVG heights, so a resized grid doesn't clip axes.

## Visual header

Power BI shows a row of icons at the top-right of a visual **only on hover**. Reproduce it — its absence is subtle but its presence sells the mockup.

- Icons: filter `▽`, focus mode `⤢`, more options `⋯`. Add drill icons (`↓` drill down, `⇅` expand next level, `↑` drill up) only on visuals that have a hierarchy.
- Size 14px, colour `#605E5C`, gap 8px, hover colour `#252423`.
- `opacity: 0; transition: opacity .15s` on the container, `opacity: 1` on `:hover`.
- The header sits on the same baseline as the title, so the title must not stretch full width.

## Typography

Font stack — use exactly this, in this order:

```css
font-family: "Segoe UI", "Segoe UI Web (West European)", -apple-system,
             BlinkMacSystemFont, system-ui, sans-serif;
```

| Element | Size | Weight | Colour |
|---|---|---|---|
| Report title (header band) | 20px | 600 | `#252423` |
| Visual title | 14px | 600 | `#252423` |
| Visual subtitle | 11px | 400 | `#605E5C` |
| Card value | 40px | 600 | `#252423` |
| Card value (small / multi-row) | 24px | 600 | `#252423` |
| Card category label | 12px | 400 | `#605E5C` |
| KPI goal / variance | 11px | 400 | `#605E5C` |
| Axis labels | 12px | 400 | `#605E5C` |
| Data labels | 11px | 400 | `#605E5C` |
| Legend | 12px | 400 | `#605E5C` |
| Table / matrix header | 12px | 600 | `#252423` |
| Table / matrix cell | 12px | 400 | `#252423` |
| Slicer header | 12px | 600 | `#252423` |
| Slicer item | 12px | 400 | `#252423` |

Numeric columns and data labels are right-aligned. Category columns are left-aligned. Never centre numbers.

## Colour tokens

| Token | Hex | Use |
|---|---|---|
| `--text-primary` | `#252423` | titles, values, table cells |
| `--text-secondary` | `#605E5C` | axes, legends, labels, icons |
| `--text-disabled` | `#A19F9D` | inactive slicer items |
| `--border` | `#E1DFDD` | table rules, slicer boxes, dividers |
| `--border-strong` | `#C8C6C4` | checkbox outlines, input borders |
| `--gridline` | `#E1DFDD` | chart gridlines, 1px |
| `--surface` | `#FFFFFF` | visual containers |
| `--surface-alt` | `#F3F2F1` | matrix subtotal rows, hover rows |
| `--page-bg` | `#F1F1F1` | area around the canvas |
| `--good` | `#1AAB40` | KPI positive, waterfall increase |
| `--bad` | `#D64550` | KPI negative, waterfall decrease |
| `--neutral` | `#605E5C` | waterfall total, reference lines |

Cross-highlight dimming: keep the same fill and drop opacity to `0.3`. Do not switch to grey — Power BI lightens within the hue.

## Theme palettes

Assign series colours by index from a single palette, in order. Do not hand-pick colours per visual.

**Default** (current Power BI default theme):
```
#118DFF  #12239E  #E66C37  #6B007B  #E044A7  #744EC2
#D9B300  #D64550  #197278  #1AAB40  #15C6F4  #4092FF
```

**Classic** (pre-2021 default; still common in older reports):
```
#01B8AA  #374649  #FD625E  #F2C80F  #5F6B6D  #8AD4EB  #FE9666  #A66999
```

**Executive** (muted, good for board decks):
```
#2E5C8A  #6B8FB5  #A8C0D8  #E8B04B  #8C6D3F  #5A5A5A
```

**High contrast / accessible** (colour-blind safe):
```
#0072B2  #E69F00  #009E73  #CC79A7  #56B4E9  #D55E00  #F0E442  #000000
```

Sequential ramps (filled maps, matrix conditional formatting) run from `#DEEBF7` to `#08519C` for blue, or `#E5F5E0` to `#00441B` for green. Diverging ramps run `#D64550` → `#F3F2F1` → `#118DFF`.

When a brand theme is supplied, map the brand's primary to palette slot 1, secondary to slot 2, and generate the rest by rotating hue while holding the brand's lightness — then leave every neutral token untouched.

## Page chrome

**Header band** (optional, 48px): report title left, date-range or last-refresh text right in 12px `#605E5C`, logo slot at far left. Sits inside the canvas, above the grid, on the canvas fill — not in a container.

**Page tab bar** (only for multi-page): 32px strip at the bottom of the canvas, tabs left-aligned, 12px text, active tab `#252423` with a 2px `#118DFF` bottom border, inactive `#605E5C`. Clicking a tab swaps the grid contents without a page reload.

**Filter pane** (optional, right side, 240px): header "Filters" 14px/600, section labels "Filters on this page" / "Filters on all pages" in 11px `#605E5C`, each filter card with the field name and its current selection. Collapsible via a `‹` / `›` toggle. Background `#F6F6F6`, left border 1px `#E1DFDD`. Include it only when the user asks for it or when the report has more filters than fit in a slicer rail.

## CSS variable block

Paste this into every generated file and reference the variables throughout — it makes retheming a one-line change.

```css
:root{
  --font: "Segoe UI","Segoe UI Web (West European)",-apple-system,BlinkMacSystemFont,system-ui,sans-serif;
  --text-primary:#252423; --text-secondary:#605E5C; --text-disabled:#A19F9D;
  --border:#E1DFDD; --border-strong:#C8C6C4; --gridline:#E1DFDD;
  --surface:#FFFFFF; --surface-alt:#F3F2F1; --page-bg:#F1F1F1;
  --good:#1AAB40; --bad:#D64550; --neutral:#605E5C;
  --c1:#118DFF; --c2:#12239E; --c3:#E66C37; --c4:#6B007B;
  --c5:#E044A7; --c6:#744EC2; --c7:#D9B300; --c8:#D64550;
  --radius:8px; --gutter:8px;
  --shadow:0 1px 3px rgba(0,0,0,.08),0 1px 2px rgba(0,0,0,.04);
}
```
