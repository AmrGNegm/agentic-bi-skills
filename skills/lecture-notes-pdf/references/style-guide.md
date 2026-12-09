# Style guide — markup vocabulary and diagram conventions

Read this before writing the notes HTML. Everything here is already styled by `assets/notes.css`; do not invent new class names or write inline styles unless a diagram needs them.

## Page skeleton

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <link rel="stylesheet" href="assets/notes.css">
</head>
<body>

<!-- SVG filter that gives diagrams their wobble. Include once, at the top. -->
<svg width="0" height="0" style="position:absolute">
  <filter id="roughen">
    <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="3" seed="7" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</svg>

<section class="page cover">
  <span class="tape"></span>
  <h1>Lecture title</h1>
  <div class="sub">Course / module</div>
  <div class="meta">Source: lecture recording + slides · 12 Aug 2026</div>
</section>

<section class="page">
  ... content ...
  <div class="page-num">2</div>
</section>

</body>
</html>
```

**Page breaks are manual.** Each `.page` is one A4 sheet. Roughly 45–50 lines of body text fit per page. Watch for overflow when a section runs long — split it across two `.page` sections rather than letting content spill.

## Content vocabulary

| Element | Markup | Use for |
|---|---|---|
| Section heading | `<h2><span class="num">3</span>Heading</h2>` | Each major topic |
| Sub-heading | `<h3>…</h3>` | Sub-points inside a topic |
| The one-line idea | `<div class="keyline">…</div>` | The single sentence to remember |
| Definition | `<div class="box def"><span class="label">Definition</span>…</div>` | Formal definitions |
| Example | `<div class="box example"><span class="label">Example</span>…</div>` | Worked examples |
| Warning | `<div class="box warn"><span class="label">Watch out</span>…</div>` | Traps, confusions, corrections |
| Recall questions | `<div class="box recall"><span class="label">Recall</span><ol><li>…</li></ol></div>` | 2–3 questions per topic |
| Margin scribble | `<div class="margin-note">…</div>` | Short aside; place *before* the paragraph it sits next to |
| Reference chip | `…claim<span class="ref">4</span>` | Inline citation, number maps to Sources page |
| Unverified | `<span class="unverified">…[from lecture — unverified]</span>` | Could not confirm from any source |

Highlighters: `.hl` / `.hl-y` yellow (key facts), `.hl-g` green (correct/do this), `.hl-p` pink (dates, names, numbers to memorise), `.hl-b` blue (terminology). Use them on a few words, never a whole paragraph — three or four highlights per page is the right density.

`<strong>` renders as red underlined pen. `<em>` renders as purple. Lists take `class="check"` for ✓ bullets and `class="cross"` for ✗ bullets — good for do/don't pairs.

## Diagrams

Draw one whenever the content has a process, a hierarchy, a comparison, a cycle, or a before/after. A drawing beats three paragraphs.

Rules:
- Inline SVG only, wrapped in `<figure>` with a `<figcaption>`.
- Put the drawn shapes in `<g class="sketch">` to pick up the roughen filter. Keep **text outside** that group — the filter makes letters unreadable.
- Palette: use the CSS variables' hex values — ink `#1c3557`, red `#c0392b`, green `#1e7a4f`, purple `#6b3fa0`, orange `#c2600d`. Fills should be pale washes (`#fff8e8`, `#f2fbf5`, `#eef3fa`), never saturated.
- `stroke-linecap="round"`, `stroke-width` 2–2.5, and a slight `rotate(-0.5)` on boxes sells the hand-drawn look.
- Font inside SVG: `font-family="Patrick Hand"`, size 14–16.
- Width 620–660 so it fits the page's text column.

Skeleton:

```html
<figure>
  <svg viewBox="0 0 640 220" width="640">
    <g class="sketch" fill="none" stroke="#1c3557" stroke-width="2.2" stroke-linecap="round">
      <rect x="20" y="60" width="150" height="70" rx="10" fill="#eef3fa" transform="rotate(-0.6 95 95)"/>
      <path d="M175 95 L 235 95" stroke="#c2600d"/>
      <path d="M225 88 L 237 95 L 225 102" stroke="#c2600d"/>
    </g>
    <text x="95" y="100" text-anchor="middle" font-family="Patrick Hand" font-size="15" fill="#1c3557">Raw data</text>
  </svg>
  <figcaption>How the pipeline moves data</figcaption>
</figure>
```

Common shapes worth reusing: labelled boxes joined by arrows (process), a circle split into arcs (cycle), two stacked columns (comparison), nested rounded rects (hierarchy), a timeline as one long path with tick marks.

## Sources page

Last `.page` of the document:

```html
<h2><span class="num">✦</span>Sources</h2>
<ol class="sources">
  <li><span class="ref">1</span> Title of the page — Publisher.
      <div class="src-url">https://example.com/path</div></li>
</ol>
```

Numbers must match the inline chips exactly. Never list a source that was not actually consulted.

## Quality checklist before delivering

- [ ] Every point from the source material appears somewhere
- [ ] No Arabic anywhere in the PDF; technical terms in English
- [ ] Sentences short and plain — read one aloud, if it needs a second pass it is too complex
- [ ] At least one diagram per major topic that has structure
- [ ] Highlights are sparse and land on the words that matter
- [ ] Every reference chip has a matching entry on the Sources page
- [ ] Rendered page 1 viewed as an image — no overflow, no clipped diagram, no orphaned heading at a page bottom
