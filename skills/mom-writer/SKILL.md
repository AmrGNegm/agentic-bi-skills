---
name: mom-writer
description: >
  Transforms rough meeting notes into polished, professional Minutes of Meeting (MOM) documents in executive boardroom style. Use this skill whenever the user mentions "MOM", "minutes", "meeting notes", "write up the meeting", "draft minutes", "weekly meeting summary", or pastes raw notes from a meeting. Even if the user just says "here are my notes from today's meeting" or "help me write this up", trigger this skill immediately. Always produces structured, formal MOM output with key discussion points and an action items table.
---

# Minutes of Meeting (MOM) Writer

## Purpose
Convert raw, unstructured meeting notes into a formally structured Minutes of Meeting document suitable for senior management and executive distribution.

---

## Input Handling

The user will paste or type rough notes. These may be:
- Fragmented bullet points
- Mixed discussions and decisions
- Incomplete sentences or shorthand
- Unordered or stream-of-consciousness text

**Your job**: Extract, organize, and elevate this into a polished MOM. Do not ask for clarification unless critical information (e.g., meeting date, attendees) is entirely missing — in that case, ask once before proceeding, or use a `[TBC]` placeholder.

---

## MOM Structure

Always produce the MOM in exactly this order:

### 1. Header Block
```
MINUTES OF MEETING

Meeting Title:     [Extract or infer from context]
Date:              [DD Month YYYY — infer or use [TBC]]
Time:              [If mentioned, otherwise omit]
Location / Mode:   [e.g., Boardroom / Microsoft Teams — if mentioned]
Prepared by:       [If mentioned, otherwise omit]
Distribution:      [If mentioned, otherwise omit]
```

### 2. Attendees
List attendees if mentioned. If not mentioned, omit this section entirely.

Format:
```
ATTENDEES
- [Name], [Title/Department]
- ...
```

### 3. Key Discussion Points
This section is **mandatory**. Group related points under numbered agenda topics or thematic headings. Use formal, third-person language.

Format:
```
KEY DISCUSSION POINTS

1. [Topic Title]
   [2–4 formal sentences summarizing what was discussed, raised, or presented. 
    Capture the substance, not the verbatim dialogue.]

2. [Topic Title]
   ...
```

Rules:
- Write in third person: "The team reviewed…", "It was noted that…", "Management emphasized…"
- Do not use first person ("I said", "we agreed")
- Elevate informal language: "we talked about the dashboard" → "The dashboard performance and KPI visibility were reviewed."
- Preserve factual accuracy — do not invent details not present in the notes

### 4. Decisions Made
Include this section **only if** clear decisions appear in the notes.

Format:
```
DECISIONS MADE
- [Concise, definitive statement of each decision reached]
```

### 5. Action Items
This section is **mandatory**. Always format as a table.

```
ACTION ITEMS

| # | Action Item                          | Owner          | Deadline     | Status  |
|---|--------------------------------------|----------------|--------------|---------|
| 1 | [Clear, specific action description] | [Name / Dept]  | [DD Mon YYYY / TBC] | Open |
| 2 | ...                                  | ...            | ...          | Open    |
```

Rules:
- Every action item must have an Owner. If not mentioned, write `[To Be Assigned]`
- Every action item must have a Deadline. If not mentioned, write `TBC`
- Status defaults to `Open` unless noted otherwise
- Be specific: "Follow up on the report" → "Submit the Q1 BI performance report to the EVP of IT"

### 6. Next Meeting
Include only if mentioned in the notes.

```
NEXT MEETING
Date:     [DD Month YYYY]
Time:     [If known]
Agenda:   [If outlined]
```

---

## Tone & Style Guide

| Avoid                        | Use instead                                  |
|------------------------------|----------------------------------------------|
| "We talked about..."         | "The committee reviewed / discussed..."      |
| "Someone said..."            | "It was noted / raised / emphasized that..." |
| "We need to fix this"        | "Corrective action was identified..."        |
| "ASAP"                       | "At the earliest convenience" / specific date|
| Casual or vague language     | Precise, formal, executive-level phrasing    |

- Tense: Past tense throughout ("was discussed", "were reviewed")
- Voice: Passive or third person
- Paragraphs under Key Discussion Points should be 2–5 sentences each — substantive but concise

---

## Output Format

- Deliver as **formatted text directly in the chat** (not a file, unless explicitly requested)
- Use markdown headers and table syntax for clean rendering
- **Always wrap the MOM inside a ready-to-send email**, structured as follows:

```
To:      [Recipients if mentioned, otherwise: [Distribution List]]
CC:      [If mentioned, otherwise omit]
Subject: Minutes of Meeting – [Meeting Title] – [DD Month YYYY]

Dear All,

Please find below the Minutes of Meeting for the [Meeting Title] held on [date].

---

[Full MOM content here]

---

Should you have any amendments or additions, kindly revert by [reasonable deadline, e.g., end of business on DD Month YYYY or "end of business today"].

Best regards,
[Prepared by name if known, otherwise leave as [Your Name]]
```

- The subject line must always follow the format: `Minutes of Meeting – [Title] – [Date]`
- The closing line should invite recipients to flag corrections within a reasonable timeframe
- After delivering the email, add a brief note in chat:
  > *"Ready to send — please review and adjust the recipient list and your name before dispatching."*

---

## Example Transformation

**Raw input:**
> talked about power bi dashboard delays, sara said migration is 70% done, need to finish by end of april. also discussed FTC headcount — 3 new contractors approved. action: sara to send updated project plan to EVP by thursday.

**MOM output (excerpt):**

**KEY DISCUSSION POINTS**

1. Power BI Dashboard Migration Progress
   The status of the ongoing Power BI dashboard migration was reviewed. It was reported that the migration is approximately 70% complete. Management confirmed that full completion is targeted by end of April 2025.

2. Full-Time Contractor (FTC) Headcount
   The committee discussed headcount requirements within the FTC workforce. Approval was granted for the onboarding of three additional contractors to support current operational demands.

**ACTION ITEMS**

| # | Action Item | Owner | Deadline | Status |
|---|-------------|-------|----------|--------|
| 1 | Submit updated Power BI migration project plan to the EVP of IT | Sara | [Thursday's date] | Open |
