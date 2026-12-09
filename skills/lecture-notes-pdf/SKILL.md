---
name: "lecture-notes-pdf"
description: "Turn lecture material (captions, transcripts, slides, PDFs, rough notes) into handwritten-style colorful revision-note PDFs with diagrams and verified references. Drafts an outline in chat first. Use for study/revision notes or \"organize these notes\", even without saying PDF."
---

# Lecture Notes → Handwritten PDF

Converts lecture material into a self-contained revision reference: notes the user can study from months later without going back to the original lecture.

## Non-negotiable rules

1. **Two phases, always.** Draft the outline in chat → wait for explicit approval → build the PDF. Never jump straight to the PDF, even if the user seems in a hurry. If they ask for the PDF immediately, still show the outline first — it takes one message.
2. **Total coverage.** Every point, example, number, and side-remark in the source material appears in the notes. This is a replacement for the lecture, not a summary of it. When in doubt, include it.
3. **Language.** Notes are written in **easy English** (or the language the user asks for) — short sentences, plain words, no academic padding. Technical terms keep their standard English form; don't add translations inside the notes unless the user asks. (Talking *to* the user is separate — match whatever language they write in.)
4. **Verify and cite.** Check the lecture's claims against trusted sources and add references. See "Verification and references" below.

## Phase 1 — Outline in chat

Read every attachment first. Then post an outline directly in the chat message (not a file):

- Proposed title + how many sections
- Section by section: the heading, the sub-points in a few words each, and what diagram (if any) you plan to draw there
- A short **Gaps & checks** list: anything the lecture stated that sources contradict, anything covered too fast that you plan to expand, anything ambiguous you need the user to confirm
- A note on which topics will carry heavy references and why

Keep the outline scannable. The user reviews it, edits it, then says build. Only then move to Phase 2.

## Phase 2 — Build the PDF

Work in a scratch directory, then hand the final PDF to the user.

1. Write the notes as an HTML file that links `assets/notes.css`.
2. Read `references/style-guide.md` before writing any HTML — it has the full markup vocabulary (section blocks, highlights, callouts, margin notes, reference chips) and the hand-drawn SVG conventions.
3. Render: `python3 scripts/build_notes_pdf.py notes.html out.pdf`
4. Rasterize page 1 and **look at it** before handing it over. Check: nothing overflowing off the page, diagrams not clipped, highlights landing on the right words, no page breaking mid-diagram.
5. Present the PDF.

## Content structure per topic

Each topic section follows the same skeleton, so the user's eye learns where to look:

- **Heading** — the concept name
- **The idea in one line** — plain-English definition, boxed
- **Explanation** — the full walkthrough, broken into short chunks
- **Diagram** — whenever there is a process, a structure, a comparison, or a flow. Prefer a drawing over a paragraph.
- **Example** — the lecturer's example if there was one; otherwise a simple invented one clearly marked as such
- **Watch out** — common confusions, gotchas, exam traps
- **Recall box** — 2–3 short questions the user can answer from memory
- **References** — see below

## Verification and references

Run web searches to verify claims before writing them down. Reference density follows how the lecture handled the topic:

| How the lecture covered it | What to do |
|---|---|
| Explained fully and clearly | 0–1 reference, just an anchor |
| Rushed, or dense with facts in a short time | 2–4 references, and expand the explanation beyond what the lecturer said |
| Mentioned in passing but important | Expand it properly and cite well |
| Stated something sources contradict | Keep the lecturer's version, mark it clearly, give the corrected version next to it with a citation |

Prefer primary and authoritative sources: official documentation, standards bodies, textbooks, peer-reviewed papers, university course pages. Avoid content farms and SEO blogs.

Cite inline with a small numbered chip next to the claim, and collect the full list on a final **Sources** page with title, publisher, and URL. Never fabricate a reference — if you cannot verify something, mark it `[from lecture — unverified]` instead of inventing a source.

## Token discipline

- For long transcripts, read in chunks and keep running outline notes instead of holding the whole transcript in context.
- On revisions, edit only the affected HTML sections and rebuild; never regenerate the whole document.

## Handling the input formats

- **Video captions / auto-transcripts** — expect broken punctuation, misheard technical terms, and no structure. Repair terms from context (a caption saying "SQL lite" means SQLite). Never carry a transcript error into the notes.
- **Slides (PPTX/PDF)** — slides are the skeleton, the transcript is the meat. Merge them: slide titles usually map to sections, but follow the spoken explanation for the actual content.
- **The user's own notes** — treat these as the priority signal. Whatever they bothered to write down matters to them, so it gets full treatment even if the lecture skimmed it.
- **Multiple lectures at once** — one PDF per lecture unless they ask otherwise. Ask before merging.
- **Missing pieces** — if the material is clearly incomplete (transcript cuts off, slides referenced but not attached), say so in the Phase 1 outline rather than quietly filling gaps.

## Bundled files

- `assets/notes.css` — the handwritten stylesheet. Link it, do not rewrite it.
- `references/style-guide.md` — markup vocabulary and diagram conventions. Read before writing HTML.
- `scripts/build_notes_pdf.py` — HTML → PDF renderer (headless Chromium, waits for fonts).