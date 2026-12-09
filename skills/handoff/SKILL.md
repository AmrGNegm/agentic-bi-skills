---
name: handoff
description: Write a compact handoff note so any AI assistant (Claude, ChatGPT, Gemini, Cursor, Copilot, Codex, etc.) can pick up the work in a fresh chat or session, and resume from that note when the user just says "continue". Use whenever the user says handoff, wrap up, save progress, new chat, continue later, pick this up tomorrow, or the thread is getting long; and whenever a session opens with "continue", "resume", "where were we", or a pasted note that starts with "# HANDOFF".
---

# Handoff

Long threads get slow, expensive and forgetful. This skill moves the work into a fresh session through one small note: the old session writes it, the new session reads it and keeps going. The note is plain Markdown with no tool-specific syntax, and it carries its own resume instructions, so it works even in an assistant that has never seen this skill.

The skill has two modes:

- **Write**: the user wants to stop, switch chats, or clear context. Produce the note.
- **Resume**: the user says "continue" (or similar) and a handoff note is available. Read it and carry on.

---

## Mode 1: Write the handoff

### 1. Check the real state first

The note is only useful if it is true. Before writing, look at what actually exists rather than what the conversation says should exist: in a project, check changed files and recent commits (`git status`, `git log -5 --oneline`) and whether tests pass if that is cheap; in a chat, check which files and links were actually produced. If something was planned but not done, it goes under Next step or Open items, not State.

### 2. Fill the template

Use `templates/HANDOFF.md` (copied below). Keep the section headings exactly as written, in English, so any assistant can parse the note; write the content in the language of the conversation. Omit sections that would be empty, except **Resume instructions**, **Goal** and **Next step**, which are always present.

```markdown
# HANDOFF: <task name>
Updated: <YYYY-MM-DD>

## Resume instructions
You are continuing work from an earlier session. Read this whole note first.
If the user says "continue": give a 2-line recap (state + next step), then start the Next step in the same reply.
Otherwise: give the recap and ask whether to continue.
Treat Decisions and Constraints as settled. Do not reopen them unless the user asks.
If a file marked (attach) is missing, ask for it before relying on it.

## Goal
<one line: what is being built or decided, and for whom>

## State
<1-3 lines: what is done, current version, what works>

## Files
- `<path, link, or file name>` - <what it is> <add "(attach)" if the user must attach it to the new chat>

## Decisions (confirmed by the user)
- <decision>

## Constraints
- <hard rule: versions, tools allowed or banned, style, language, deadlines>

## Open items
- <question or blocker> - <owner>
- (suggested) <idea the assistant proposed but the user did not confirm>

## Next step
<one concrete action, specific enough to start without asking>

## Context to load
- <skills, docs, conventions, or a command to run first, e.g. `npm install && npm test`>
```

### 3. Rules for the content

- **Size**: about 300 words or 30 lines. A new session reads it in seconds; anything longer starts to recreate the problem the note is solving.
- **Decisions are the user's, not yours.** List only what the user confirmed. Your own proposals that were not explicitly accepted go under Open items, prefixed "(suggested)". A new assistant will treat Decisions as settled, so a wrong entry there silently locks in a choice nobody made.
- **Reference, don't paste.** Point to files, paths, links, commit hashes and artifact URLs. Don't copy code, queries, HTML or long text into the note; the next session can open the file. A single command line under Context to load is fine.
- **Keep only what the next session needs.** Drop history, dead ends and rejected options, unless the rejection is itself a rule ("no area charts", "don't use library X"), in which case it goes under Constraints.
- **No secrets.** Never put API keys, passwords, tokens, connection strings or personal data in the note, because it gets pasted into other tools and often committed. Say where the secret lives instead ("token in `.env`, key `API_TOKEN`").
- **Files that won't survive.** Files that exist only in this session's sandbox or temporary workspace won't be visible to the next session. Give them to the user now (download, send, or save to their project) and mark them "(attach)" in Files. Repo files, cloud docs and shared links only need their path or URL.
- **One next step.** Pick the single most useful action. If there are several, the rest go under Open items. "Continue working on X" is not a next step; "Add the date filter to `report.py` and rerun `test_report.py`" is.

### 4. Deliver it

Pick the delivery that fits where you are running:

- **You can write files in the user's project** (Claude Code, Codex, Cursor, Copilot agent, Gemini CLI, Aider, etc.): write the note to `HANDOFF.md` at the project root, overwriting any older one. If the project already keeps it elsewhere (e.g. `docs/HANDOFF.md`), use that path. Don't commit it unless the user asks. Then end with one line: "Saved to HANDOFF.md. Clear the context or open a new session and say **continue**." (In Claude Code, suggest `/clear`.)
- **Chat app without project files** (Claude.ai, ChatGPT, Gemini, etc.): output the note in a single fenced code block so it copies cleanly. Then end with one line: "Open a new chat, paste this, attach the files marked (attach), and say **continue**."

Add no other commentary after the note. The user is closing the thread; they want the note, not a summary of it.

---

## Mode 2: Resume

Triggers: the session opens with "continue", "resume", "carry on", "pick up where we left off", "where were we", or the user pastes or attaches a note starting with `# HANDOFF`.

1. **Find the note.** In this order: pasted in the message, an attached file, `HANDOFF.md` at the project root, `docs/HANDOFF.md`. If none exists, say so in one line and ask the user to paste it. Don't reconstruct the work from memory or guesswork; a confident wrong resume is worse than a question.
2. **Check it against reality.** If you can see the project, compare State and Files with what is actually there (files exist, recent commits, failing tests). If they disagree, trust what you can see and mention the difference in one line.
3. **Load the context.** Open the files and skills listed under Context to load. If a file marked (attach) is missing, ask for it.
4. **Recap and act in the same reply.** Give a 2-line recap (where things stand, what you're doing next) and start the Next step right away. The user said "continue" so they could skip re-explaining; asking "shall I proceed?" defeats that. Pause first only when the next step is irreversible (deleting data, pushing, sending, paying) or an Open item blocks it.
5. **Respect the note.** Treat Decisions and Constraints as settled. If you think one is wrong, say so once, briefly, and continue unless the user changes it.

When this session ends, the next handoff overwrites the note, so there is no need to update it mid-work.

---

## Projects whose assistant doesn't load skills

Some assistants read project instructions files instead of skills (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/`, `.github/copilot-instructions.md`, ChatGPT custom instructions or project instructions). If the user asks to set handoff up for such a project, add the short protocol in `references/project-instructions.md` to the right file. It gives that assistant the same two behaviours: write `HANDOFF.md` on "handoff", read it and continue on "continue".
