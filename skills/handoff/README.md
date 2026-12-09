# handoff

A skill for moving work between AI sessions without losing context.

Long chats get slow, expensive and forgetful. `handoff` closes a session with one short note (about 300 words) and lets a fresh session pick the work back up when you type **continue**. The note is plain Markdown and carries its own resume instructions, so it works with Claude, ChatGPT, Gemini, Cursor, GitHub Copilot, Codex, Aider, or anything else that reads text.

## How it works

```
Session 1                              Session 2 (fresh)
---------                              -----------------
you: handoff                           you: continue
AI:  writes HANDOFF.md        ---->    AI:  reads HANDOFF.md
     (or a note to paste)                   2-line recap
                                            starts the Next step
```

The note has fixed sections: **Resume instructions, Goal, State, Files, Decisions, Constraints, Open items, Next step, Context to load.** See [`examples/`](examples/) for a coding session and a chat session.

Design rules baked in:

- **Only confirmed decisions are "Decisions".** The AI's own unconfirmed ideas go to Open items as "(suggested)", so the next session doesn't treat a guess as settled.
- **Reference, don't paste.** Files are listed by path or link, not copied in.
- **One concrete next step**, specific enough to start without asking.
- **No secrets** in the note, ever.
- **Check reality.** The writer checks actual files and commits before writing; the reader compares the note with what it sees and trusts the files if they differ.

## Install

### Claude (Claude Code, Claude.ai, Claude Desktop)

Claude Code - copy the folder into your skills directory:

```bash
git clone https://github.com/AmrGNegm/agentic-bi-skills.git
cp -r agentic-bi-skills/skills/handoff ~/.claude/skills/        # all projects
# or: cp -r agentic-bi-skills/skills/handoff .claude/skills/   # this project only
```

Claude.ai / Desktop - zip this `handoff/` folder (without `examples/` and `README.md` if you like) and upload it where you manage skills in Settings.

### Any other assistant

Assistants that don't load skills read a project instructions file instead. Paste the block from [`references/project-instructions.md`](references/project-instructions.md) into the right one:

| Assistant | Where |
|---|---|
| Codex, Cursor, Jules, Aider, most agents | `AGENTS.md` |
| Claude Code (without the skill) | `CLAUDE.md` |
| Gemini CLI | `GEMINI.md` |
| Cursor rules | `.cursor/rules/handoff.mdc` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| ChatGPT / Claude / Gemini Projects | Project or custom instructions |

With nothing installed at all, it still works: ask any assistant to fill in [`templates/HANDOFF.md`](templates/HANDOFF.md), paste the result into a new chat, and say **continue**. The note tells the new assistant what to do.

## Usage

| You say | What happens |
|---|---|
| `handoff`, `wrap up`, `save progress`, `new chat` | The AI checks the real state and writes the note. In a project it saves `HANDOFF.md`; in a chat app it gives you a code block to copy. |
| `continue`, `resume`, `where were we` | The AI finds the note (pasted, attached, or `HANDOFF.md`), gives a 2-line recap, and starts the next step. |

Tips:

- In a chat app, attach any file marked **(attach)** in the note when you open the new chat. Files that lived only in the old chat's sandbox are gone otherwise.
- Add `HANDOFF.md` to `.gitignore` if you don't want it in your repo, or commit it if your team hands work to each other.

## Folder layout

```
SKILL.md                         the skill
templates/HANDOFF.md             blank note
references/project-instructions.md   protocol for AGENTS.md and friends
examples/                        two filled-in notes
```

## License

MIT, see the [repo license](../../LICENSE).
