# Review Scorecard

Use to self-check a blueprint before delivering it, and to review someone's existing report, page list, screenshot or BRD.

Score each dimension 1–5. Anything below 3 is a must-fix. Weighting reflects what actually decides whether BI gets used.

| # | Dimension (weight) | 5 = excellent | 1 = poor |
|---|---|---|---|
| 1 | Decision clarity (×3) | Each page tied to a named audience, question and decision | No stated purpose; "everything about X" |
| 2 | Tier fit (×2) | Content, grain, cadence and interactivity match strategic/tactical/operational | Tiers mixed on one page |
| 3 | KPI definition quality (×3) | Every KPI has a complete definition card, owner, target source, thresholds | Ambiguous names, no targets, no owners |
| 4 | Comparisons and context (×2) | Every number has a target/prior/benchmark comparison and n where relevant | Lone numbers |
| 5 | Analytical soundness (×3) | Right method per question; correct aggregation; median for skew; no causal overclaims | Average of averages; mean cycle times; correlation sold as cause |
| 6 | Data fitness (×2) | Sources of record named; quality tested; grain declared; gaps owned | Unknown sources, untested quality |
| 7 | Model design (×1) | Star schema, conformed dimensions, unknown members, fits Pro envelope | Flat tables, mixed grains |
| 8 | Visual encoding (×2) | Visual matches question type; perception-ranked encodings; no misleading charts | Pies, gauges, 3D, truncated bars |
| 9 | Layout and narrative (×2) | Inverted pyramid; insight titles; metric-tree navigation; ≤ 8 visuals/page | Visual soup; field-name titles |
| 10 | Colour and accessibility (×1) | Colour carries meaning; RAG reserved; colour-blind safe; alt text | Rainbow; colour-only status |
| 11 | Action path (×2) | Diagnostic drill and an actionable detail/exception list | Dead-end summary |
| 12 | Trust and governance (×2) | Freshness shown; definitions visible; endorsed model; RLS; sensitivity label | No freshness; no owner |
| 13 | Delivery and adoption plan (×1) | Release on Pro, UAT with reconciliation, launch in meeting rhythm, usage review | "Publish and email the link" |

**Total** = Σ(score × weight) ÷ (5 × Σweights) × 100 → percentage.
- ≥ 85% Outstanding · 70–84% Solid · 50–69% Needs work · < 50% Redesign

## Review output format

```
Scorecard: <n>% (<band>)

| Dimension | Score | Evidence (what you saw) |
...

Top fixes (ranked by impact on decisions)
1. <Fix> — <why it matters> — <concrete change>
2. ...

Quick wins (< 1 hour)
- ...
```

Be specific: name the visual, page or KPI. "Page 2's donut of 9 categories → sorted bar chart" beats "improve charts". When you can only see part of the solution (e.g. a screenshot), score only what's visible and say what you couldn't assess.
