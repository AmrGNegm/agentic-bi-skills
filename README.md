# Agentic BI Skills

The skills I use with AI assistants for BI, analytics and data engineering work. Each skill is a folder with a `SKILL.md`: plain Markdown instructions that Claude loads natively and that any other assistant (ChatGPT, Gemini, Cursor, GitHub Copilot, Codex) can follow when pointed at the file.

## Skills

### BI and Power BI

| Skill | What it does |
|---|---|
| [expert-bi-analyst](skills/expert-bi-analyst/) | Turns a business request into a BI solution blueprint: decision-first discovery, KPI and metric-tree design, analysis method, star schema, storytelling, delivery and adoption. Also reviews existing dashboards. |
| [power-bi-expert](skills/power-bi-expert/) | DAX, Power Query/M, data modelling, RLS, performance and deployment-context advice at senior-consultant level. |
| [power-bi-html-design](skills/power-bi-html-design/) | Clickable single-file HTML mockups that look and behave like a real Power BI report page, built-in visuals only. |
| [brd-writer-data](skills/brd-writer-data/) | Business Requirements Documents for data projects, with data dictionary, source-to-target mapping, DQ rules and KPI definitions. |

### Data engineering and architecture

| Skill | What it does |
|---|---|
| [fabric-data-engineer](skills/fabric-data-engineer/) | Microsoft Fabric medallion pipelines, PySpark notebook standards, incremental loads, API ingestion, data quality, tests and migration. |
| [data-solution-architect](skills/data-solution-architect/) | Architecture documents (SAD, ADR, risk matrix), diagrams, tool comparisons, roadmaps, proposals and estimates across Azure/Fabric, AWS, GCP, Databricks, Cloudera and on-prem. |
| [tdd](skills/tdd/) | Test-first development for PySpark, SQL and DAX: red-green loop, seams, hand-worked expected values. |
| [improve-codebase-architecture](skills/improve-codebase-architecture/) | Reviews a data-platform codebase for structural friction and walks you through the refactor you pick. |

### Workflow

| Skill | What it does |
|---|---|
| [grill-me](skills/grill-me/) | Interviews you one question at a time until a vague request becomes a clear plan. |
| [to-spec](skills/to-spec/) | Turns the discussion into a structured spec without re-interviewing you. |
| [to-tickets](skills/to-tickets/) | Breaks a spec into vertical-slice tickets with dependencies, plus a CSV for Azure DevOps import. |
| [mom-writer](skills/mom-writer/) | Turns rough meeting notes into formal minutes with an action-items table, wrapped in a ready-to-send email. |
| [handoff](skills/handoff/) | Closes a long session with a short note and resumes in a fresh chat when you say **continue**. |
| [lecture-notes-pdf](skills/lecture-notes-pdf/) | Turns lecture captions, slides and notes into handwritten-style revision PDFs with diagrams and verified references. |

Several skills hand off to each other: **grill-me → to-spec → to-tickets** for planning, and **expert-bi-analyst → power-bi-expert / power-bi-html-design** for BI builds.

## Install

### Claude Code

```bash
git clone https://github.com/AmrGNegm/agentic-bi-skills.git
cp -r agentic-bi-skills/skills/* ~/.claude/skills/          # all of them, all projects
# or one skill, one project:
cp -r agentic-bi-skills/skills/power-bi-expert .claude/skills/
```

### Claude.ai / Claude Desktop

Zip a skill folder (with `SKILL.md` at its top) and upload it where you manage skills in Settings.

### Other assistants

Copy the `skills/` folder into your project and add a line per skill to the file your assistant reads (`AGENTS.md`, `GEMINI.md`, `.cursor/rules/`, `.github/copilot-instructions.md`, or a ChatGPT/Gemini project's instructions):

```markdown
## Skills
Before working on a task below, read the skill file and follow it:
- Power BI, DAX, Power Query or modelling: `skills/power-bi-expert/SKILL.md`
- New dashboard or KPI request: `skills/expert-bi-analyst/SKILL.md`
- Fabric notebook or pipeline: `skills/fabric-data-engineer/SKILL.md`
- "handoff" or "continue": `skills/handoff/SKILL.md`
```

Skill files mention their own `references/`, `assets/` and `scripts/` by relative path; keep each folder intact.

## Layout

```
skills/
  <skill-name>/
    SKILL.md        instructions the assistant follows
    references/     extra docs, read only when needed
    assets/         templates and styles the skill uses
    scripts/        helper scripts
```

## Author

[Amr Negm](https://www.linkedin.com/in/amrgnegm), data and BI lead. Issues and pull requests welcome.

## License

MIT
