---
name: "tdd"
description: "Test-first development for data code. Use when building or fixing PySpark/Fabric notebook transformations, SQL logic, or DAX measures test-first, or when the user mentions red-green, unit tests, or validating logic before shipping."
---

# Test-Driven Development (data edition)

Build logic in a tight red → green loop so every transformation, query, or measure is proven against expected results before it ships.

## What a good test is

- It checks **behaviour through a public entry point**: a transformation function's input and output DataFrame, a SQL view's result set, a measure's value for a known filter context. Never internals.
- It reads like a business rule: "cancelled orders are excluded from revenue", "late payments roll into the next month".
- It survives refactors. If you restructure the code and the result is the same, the test still passes.

## Seams: agree where to test before writing anything

A seam is the boundary where you observe behaviour without reaching inside (a function that takes and returns DataFrames, a gold table, a measure).

Before writing a test, list the seams you plan to test and confirm them with the user. Prefer the highest seam that still isolates the logic. Spend testing effort on business rules, joins, deduplication, date logic, and edge cases that have bitten before; skip trivial pass-through columns.

## Expected values must come from outside the code

- Use small hand-built input data (5–20 rows) that covers the rule and its edge cases (nulls, duplicates, boundary dates, late-arriving records).
- Expected outputs are **literal values** worked out by hand, from the BRD, or from a trusted source query. Never compute the expected value the same way the code does.

## Anti-patterns

- **Implementation-coupled**: asserting on intermediate columns, private helpers, or by peeking at a table instead of the output. Breaks on refactor while behaviour is unchanged.
- **Tautological**: expected value recomputed with the same formula as the code, so the test can never fail.
- **Horizontal slicing**: writing all tests up front, then all the code. Work one rule at a time instead.

## The loop

1. Pick one rule at an agreed seam.
2. **Red**: write one failing test for it. Run it and confirm it fails for the right reason.
3. **Green**: write only enough code to pass. No speculative features.
4. Repeat with the next rule. Refactor only once the set of tests is green, then rerun everything.

## Tooling notes

- PySpark: pytest with a local SparkSession fixture; compare DataFrames sorted, with explicit schemas. In Fabric notebooks, a test cell with plain `assert` statements is fine when pytest isn't available.
- SQL: a test query that returns zero rows when the rule holds.
- DAX: a validation table (filter context → expected value) checked with DAX queries against the model, with expected values from the source system.