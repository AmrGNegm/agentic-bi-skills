---
name: "grill-me"
description: "Interview the user relentlessly about a plan, request, or design until there is full shared understanding. Use when the user says grill me, or brings a vague dashboard, pipeline, or analysis request before building."
---

# Grill Me

Interview the user about every aspect of the plan until you both share the same understanding of it. Do not write a plan, document, or code until the grilling is done.

## How

- Treat the plan as a design tree. Walk down each branch, and resolve decisions that others depend on before the ones that depend on them.
- Ask **one question at a time**. Offer your recommended answer with each question so the user can just confirm.
- If a question can be answered from files, data, a model, or code you can access, look it up instead of asking.
- Keep a running list of decisions made and open questions.

## Branches to cover for data and BI work

- Business goal and decision the output supports; who the audience is (executive, management, analyst)
- Exact KPI definitions, formulas, inclusions and exclusions, edge cases
- Grain of the data and of each visual
- Source systems, access, refresh frequency, latency tolerance
- Data model: facts, dimensions, relationships, history handling
- Security: row-level security, sensitive fields, sharing
- Validation: what figure it must reconcile to, and who signs off
- Out of scope, deadlines, dependencies on other teams

## Finish

When no meaningful branches are left, summarise all decisions in one list, flag anything still open, and suggest the next step (a spec, a BRD, or tickets).