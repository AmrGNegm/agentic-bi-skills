# Agentic BI Skills

Skills I use with AI assistants for BI, analytics and data engineering work. Each skill is a folder with a `SKILL.md`, written in plain Markdown so it works in Claude and can be adapted to ChatGPT, Gemini, Cursor, GitHub Copilot, Codex and other agents.

## Skills

| Skill | What it does |
|---|---|
| [handoff](skills/handoff/) | Closes a long session with a short note, then resumes in a fresh chat when you say **continue**. Works across assistants. |

More skills will be added here over time.

## Using a skill

**Claude Code**: copy a skill folder into `~/.claude/skills/` (all projects) or `.claude/skills/` (one project).

```bash
git clone https://github.com/AmrGNegm/agentic-bi-skills.git
cp -r agentic-bi-skills/skills/handoff ~/.claude/skills/
```

**Claude.ai / Claude Desktop**: zip the skill folder and upload it where you manage skills in Settings.

**Other assistants**: each skill's README explains how to use it through `AGENTS.md`, `.cursor/rules`, `.github/copilot-instructions.md`, `GEMINI.md`, or project instructions.

## Layout

```
skills/
  <skill-name>/
    SKILL.md        instructions the assistant follows
    README.md       what it does and how to install it
    templates/      files the skill fills in
    references/     extra docs loaded only when needed
    examples/       sample outputs
```

## Author

[Amr Negm](https://www.linkedin.com/in/amrgnegm), data and BI lead. Feedback and pull requests welcome.

## License

MIT
