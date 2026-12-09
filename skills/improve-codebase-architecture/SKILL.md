---
name: "improve-codebase-architecture"
description: "Review a data platform codebase (Fabric notebooks, pipelines, SQL, semantic models, scripts) for structural friction, present ranked refactoring candidates as a visual report, then interview the user through the one they pick."
---

# Improve Codebase Architecture (data platform edition)

Find places where the structure makes changes slow, testing hard, or the code hard for an agent to navigate, and propose **deepening** refactors: fewer, deeper modules with simple interfaces hiding more logic.

## 1. Scope before scanning

- If the user names an area (a layer, a pipeline, a model, a pain point), start there.
- Otherwise look at recent change history (git log, recently modified notebooks/files) and focus on the hot spots: what keeps changing is where better structure pays off.

Read any glossary, README, or decision records first, and don't re-propose decisions that were already made for a good reason.

## 2. Explore and note friction

Look for:
- One business concept spread across many notebooks or files (e.g. the same KPI logic copied in silver, gold, and DAX).
- Shallow modules: helpers whose interface is as complex as what they do.
- Duplicated logic across bronze/silver/gold or across reports.
- Hard-coded paths, workspace names, dates, or environment values.
- Tight coupling: a notebook that only works if another one ran with specific side effects.
- Logic that can't be tested without running the whole pipeline.
- Semantic-model issues: calculated columns that belong upstream, near-duplicate measures, snowflaked dimensions, bidirectional relationships.

Apply the **deletion test** to suspicious modules: would deleting it concentrate the complexity in one place (good candidate to merge) or just move it around?

## 3. Present candidates as a visual report

Build one self-contained HTML report. For each candidate, a card with:
- **Where**: files, notebooks, tables, or measures involved
- **Problem**: why the current structure causes friction
- **Proposal**: plain-language description of the change
- **Benefits**: what gets easier to change, test, or reuse
- **Before / after diagram**
- **Strength badge**: Strong / Worth exploring / Speculative

End with a **Top recommendation**: which one to do first and why.

Don't design interfaces yet. Ask: "Which of these would you like to explore?"

## 4. Grill the chosen candidate

Interview the user one question at a time about the chosen candidate: constraints, dependencies, downstream consumers (reports, other pipelines), migration order, how to validate nothing changed (row counts, reconciliation totals, measure values before vs after). If a question can be answered by reading the code, read the code instead of asking.

If the user rejects a candidate for a lasting reason, offer to record it as a short decision note so future reviews don't re-suggest it.