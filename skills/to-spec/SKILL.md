---
name: "to-spec"
description: "Turn the current conversation into a structured spec without interviewing the user again. Use after a grilling session or discussion, when the user says to-spec, write the spec, or write this up as a PRD."
---

# To Spec

Synthesise what has already been discussed into a spec. Do NOT interview the user; the questions were already answered. If something essential is missing, list it under Open Questions instead of asking.

For a formal Business Requirements Document on a data project, use the brd-writer-data skill instead.

## Process

1. Review the conversation and any files, data, or code provided. Use the user's own business terms throughout.
2. Identify the validation points: where the output will be checked against a trusted figure (source totals, an existing report, a hand calculation). Prefer as few as possible, at the highest level possible. Confirm these with the user in one short message.
3. Write the spec with the template below as a document.

## Template

### Problem Statement
The problem from the user's or business's perspective.

### Solution
The solution from the user's perspective.

### User Stories
A long, numbered list covering every aspect of the feature, each in the form:
"As a <role>, I want <capability>, so that <benefit>."

### Implementation Decisions
Decisions already made: sources, data model (facts, dimensions, grain), KPI and measure definitions, transformations, refresh schedule, security and RLS, visuals and pages. No file paths or code; they go stale quickly.

### Validation Decisions
What gets tested and how: reconciliation targets, test cases, UAT owners, acceptance criteria.

### Out of Scope
What this spec does not cover.

### Open Questions
Anything not settled in the conversation.