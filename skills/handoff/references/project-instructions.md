# Handoff protocol for project instruction files

Paste the block below into whichever file your assistant reads:

| Assistant | File |
|---|---|
| Codex, Cursor, Jules, Aider, most agents | `AGENTS.md` |
| Claude Code | `CLAUDE.md` |
| Gemini CLI | `GEMINI.md` |
| Cursor (rules) | `.cursor/rules/handoff.mdc` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| ChatGPT / Claude.ai / Gemini Projects | Project or custom instructions |

---

```markdown
## Handoff protocol

When I say "handoff", "wrap up", or "save progress":
1. Check the real state (changed files, recent commits, tests) before writing.
2. Write `HANDOFF.md` at the project root (overwrite), max ~300 words, with these sections:
   Resume instructions, Goal, State, Files, Decisions (confirmed by me only),
   Constraints, Open items (mark your unconfirmed ideas "(suggested)"),
   Next step (one concrete action), Context to load.
3. Reference files by path; don't paste code. Never include secrets.
4. Reply only: "Saved to HANDOFF.md. Open a new session and say continue."

When a session starts with "continue", "resume", or "where were we":
1. Read `HANDOFF.md` (or a note I paste). If there is none, ask; don't guess.
2. Compare it with the actual files; if they disagree, trust the files and say so.
3. Give a 2-line recap, then start the Next step in the same reply.
   Pause first only for irreversible actions or a blocking open item.
4. Treat Decisions and Constraints as settled unless I change them.
```
