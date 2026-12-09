---
name: "to-tickets"
description: "Break a spec, plan, or conversation into vertical-slice tickets with blocking dependencies, ready to import into Azure DevOps. Use when the user says to-tickets, break this into tasks, or create work items."
---

# To Tickets

Turn a plan or spec into independently grabbable tickets that a team member can pick up, each declaring which tickets block it.

## 1. Gather context
Work from the conversation, or read the spec or file the user points to in full.

## 2. Draft vertical slices

- Each ticket delivers a thin but **complete** path end to end. For data work: one KPI or entity from source → bronze → silver → gold → semantic model → visual, not "build all silver tables".
- Each finished ticket can be demonstrated or verified on its own.
- Each is small enough for one person in a few days.
- Put any groundwork that makes later tickets easier (shared dimensions, connections, parameters) first.
- Exception: a wide mechanical change (renaming a column used everywhere) goes as expand, migrate in batches, then remove the old form.

Give every ticket its **Blocked by** list. A ticket with no blockers can start immediately.

## 3. Review with the user
Show a numbered list: title, blocked by, what it delivers. Ask whether the size is right, whether the dependencies are real, and whether any should be merged or split. Iterate until approved.

## 4. Output

Produce, in dependency order:

1. A readable list, one block per ticket:
   - **Title**
   - **What to build**: the end-to-end behaviour, from the user's view
   - **Acceptance criteria**: checklist
   - **Blocked by**: ticket numbers, or "None"
2. A CSV file for Azure DevOps work item import with columns: `Work Item Type, Title, Description, Acceptance Criteria, Tags`. Use `User Story` (or the type the user specifies), put "Blocked by: #n" at the end of Description, and tag all tickets with the feature name.

No file paths or code snippets in tickets.