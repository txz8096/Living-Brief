---
name: living-brief
description: A designer's brief, not a spec — a living document about who you're building for, kept alive across sessions. Use whenever the user types "living brief" (or says "let's do a living brief", "update my living brief", "living brief this idea"), wants to turn a rough idea or dictation into a brief that grows, comes back to an existing brief with new notes, links, or inspiration, says to process their decisions from the review page, asks what to do next ("what's next", "next steps", "我想知道下一步"), or has just approved or declined every For review item. Keeps one plain-markdown brief at .living-brief/brief.md and renders it as a self-contained HTML review page in the browser (no connectors, no accounts): edit any proposal in place, click Approve or Decline, copy the decision sentence back into chat. Once every proposal is decided the page shows a done state that sends the user to paste that sentence into chat; the agent then processes the decisions, writes 2–3 next steps into Next Steps for review (market research, literature review, competitor scan, community voices, and other work that can close open questions), asks which of those action items to start as new subsessions, and dispatches only the ones the user approves. Each research subsession uses whatever available means can answer its question. Runs a seven-step loop — sync, intake, interview, propose sub-tasks, spawn clean subsessions, merge, process + generate next steps + ask. Each section has two buckets — Approved (decided) and For review (new agent content waiting for the user's decision). Sub-tasks cover research, concepts and prototypes, brainstorms, and any specific side question; the brief keeps their findings, links and versions.
---

# Living Brief

A brief answers "who are we building for, what problem are we solving, what do we believe, and how do we know?" It never closes. This skill runs one **engagement** per trigger of `living brief`, against one persistent brief.

Three things, three jobs:

| Layer | Job | Holds |
|---|---|---|
| Conversation | Dictation, interview, clarification, permission | Volatile. Never the source of truth. Raw words stay here. |
| The brief (`.living-brief/brief.md`, reviewed as `living-brief.html`) | Shared memory both sides edit | Persistent. The only source of truth. Digested, structured content only. |
| Subsessions | Clean, one-shot sub-task threads | Disposable. Read one packet, return one block. |

The main session is the **orchestrator and sole writer** of the brief. Subsessions never write to the brief and never talk to the user.

The main session's own work is the interview. Anything that branches away from it runs as a sub-task in its own subsession. Four types:

| Type | Use it for | Returns |
|---|---|---|
| **Research** | Desk research, market research, competitor scan, literature, community voices, user research | Finding block |
| **Concept or prototype** | Making something the user can react to | Concept block: a link and a version |
| **Brainstorm** | Opening up directions. Only when the user asks for one or is clearly stuck; the interview is the default | Idea block |
| **Specific question** | Any focused side thread that would pull the main conversation off course | Finding block |

The brief is not where concepts and prototypes are made or stored. It holds the **link and version** of each one, so the user can find them again and see which is current.

## The brief: markdown in, HTML review out

Two files, one truth:

- **`.living-brief/brief.md`** — the source of truth. Plain markdown, written only by the main session, read by the user and any fresh agent. `.living-brief/pointer` records `brief: .living-brief/brief.md` and `next_fr: <n>`; `.living-brief/snapshots/<YYYY-MM-DD-HHMM>.md` keeps a copy after every write batch.
- **`<project>/living-brief.html`** — the review surface. A single self-contained page built from `brief.md` by `tools/build_review.py` and served locally on `http://127.0.0.1:8765/living-brief.html` (navy / teal palette, dark/light, no network, no connectors, no login). Every section shows its **Approved** fold (closed while empty, open once it has content) and its **For review** cards. Each card's body is editable in place with **Approve** and **Decline**; approved content works like a doc: click to edit text in place, clear a field to reset it, add/edit/delete table rows, rename or delete fields, and add/rename/delete sections (deletes have an Undo toast). Decisions and in-page edits collect in a bottom tray that composes one sentence, for example `approve FR-1, FR-3; approve FR-5 with revised text: "…"; decline FR-2; edit Background → The ask, in one sentence with: "…"; add row to Design Goals → Hypotheses: "H5 | …"`. The user clicks **Copy** and pastes it into chat. The page never writes files itself — the main session is still the sole writer. When every proposal is decided the page enters a **done state**: the summary says "All decided", a panel lists the next steps (copy → paste into chat → the agent processes the decisions, writes the next action items, and asks which to start as subsessions), the Copy button pulses, and leaving the tab warns once.

`brief.md` layout (`tools/build_review.py --emit-template` prints a blank one; `--init` creates it):

```markdown
# <Project> — Living Brief

**Project:** … · **Owner / date / status:** … · **Decision this brief informs:** … · **Final approver:** …
**Last synced:** 2026-12-20 · brief v1 · awaiting review: 0 · next FR: 1

## Background
### Approved
#### The ask, in one sentence
<approved text, or "— Not decided yet">
#### Seed material
— Not decided yet
### For review
| # | Proposed content or change | Field | Source | Decision |
|---|---|---|---|---|
| FR-1 | <proposed text> | Background → The ask, in one sentence · add | dictation 2026-12-20 | — |
```

Nine default sections (`Background`, `Product`, `Users`, `Market`, `Design Goals`, `Constraints & Risks`, `Open Questions`, `Next Steps`, `Logs`), each with `### Approved` and `### For review`. Tables inside a field (`Research questions`, `Hypotheses`, `Success criteria`, `Evidence log`, `History`, `Concepts & prototypes`, `Claims`) are markdown tables directly under their `#### <field>` heading. Full rules: `references/brief-protocol.md`.

## Customising the brief for a project

The brief can be shaped per project by prompting — add a section, add or remove fields, reorder sections, restyle the page. **Never edit `living-brief.html` by hand** (it is a build output, overwritten on every rebuild) and never edit `tools/build_review.py` for one project. Customisation lives in two files in `.living-brief/`, read at build time:

- **`.living-brief/schema.json`** — what sections and fields exist for this project. Add a section (`{"name": "Brand", "after": "Product", "fields": [{"label": "Tone of voice", "hint": "…"}, {"label": "Quotes", "hint": "…", "table": ["Who", "Quote", "Source"]}]}`), append fields to an existing section (same shape, `"name"` of an existing section), remove a section (`"remove_sections": ["Market"]`) or a field (`"remove_fields": [{"section": "Users", "field": "Secondary & edge users"}]`), or rename them (`"rename_sections": [{"from": "Market", "to": "Market & competition"}]`, `"rename_fields": [{"section": "Users", "field": "Pain points", "to": "Frustrations"}]`). `"replace_fields": true` on an existing section swaps its fields outright. Full shape and rules: `references/brief-protocol.md` §Customising the brief.
- **`.living-brief/theme.css`** — CSS appended to the review page after the built-in styles (brand colours, spacing, section heading style, hiding a section). It is re-applied on every rebuild.

When the user asks for a change ("add a Brand section", "give Users a Quotes table", "make it our brand colours"):

1. Write or edit `.living-brief/schema.json` / `.living-brief/theme.css`. Do not touch `living-brief.html`.
2. Run `python3 tools/build_review.py --project <project> --check`. Schema errors are reported as `schema.json: …` lines; fix them first.
3. If the schema added or removed sections or fields, bring `brief.md` in line **before** building: a new section needs its `## <Name>`, `### Approved` with one `#### <field>` per field (`— Not decided yet` or the empty table row), and its `### For review` table (`| # | Proposed content or change | Field | Source | Decision |` with the `Nothing waiting for review` row) — `tools/build_review.py --project <project> --emit-template` prints a blank brief already shaped by the schema, so copy the new section's block from it. Removing a section or field means deleting its block from `brief.md` (approved content there is lost — confirm with the user first, and snapshot before and after). Adding a field to an existing section is just adding its `#### <field>` heading under that section's Approved (and its table header if it is a table).
4. Save a snapshot, `--check`, rebuild the page (`--serve`/`--open` if it is not up yet), tell the user to refresh, and say what changed.

New sections obey the same rules as the nine defaults: their content arrives as For review rows targeting `<Section> → <field> · add`, and only the user's approval moves it to Approved. FR ids stay global. Never let a customisation break the review contract (FR ids, Approve/Decline, in-place edit, the tray sentence, the done state).

**Changes the user makes on the page itself.** The review page is a live doc, so schema changes can also come back from the tray sentence instead of a prompt: `add section … with fields: …`, `add field …`, `rename section … to …`, `rename field … → … to …`, `delete section …`, `delete field …`. Apply each one to `.living-brief/schema.json` and `brief.md` together (same rules as above: new section blocks from `--emit-template`, delete blocks on removal, rename headings and `<Section> →` targets), snapshot before and after, `--check`, rebuild. A section added on the page is added at the end of `schema.json` (no `after`). The page also supports in-place content edits (`edit`, `fill`, `clear`, `edit row`, `add row`, `delete row`); those touch `brief.md` content only, never the schema. `rename project to …` (the page title's `✎`) changes the title and the `**Project:**` line in `brief.md`, also without touching the schema.

## Two buckets per section

- **Approved** — what the user has decided: content approved in chat or on the review page, content decided in earlier conversations, edits the user made in `brief.md`.
- **For review** — new agent-generated content waiting for the user's decision. One row per item: `# | Proposed content or change | Field | Source | Decision` (FR-1, FR-2, …; global ids, never reused). `Field` is `<Section> → <field> · <add | replace | status change>`. `Decision` stays `—` until applied.

Rules (full detail in `references/brief-protocol.md`):

- **The agent never adds or changes content in Approved without the user's approval.** Every new or digested item goes into the section's For review table first. Only the user's approval moves it to Approved (plus the mechanical writes: applying approved rows, History rows, recording a just-declined subtask in Open questions & next steps, creation-time setup, the sync marker).
- **Approval happens on the review page or in chat.** On the page: Approve as written, edit in place then Approve (`approve FR-5 with revised text: "…"`), or Decline; copy the tray sentence into chat. Approved content is also editable like a doc on the page (edit, clear, add/delete rows, add/rename/delete fields and sections) — those come back as explicit `edit`, `fill`, `clear`, `add row`, `delete row`, `add field`, `rename`, `delete` clauses, which are the user's own edits and are applied straight to Approved. In chat: "approve FR-2", "approve all" (the FR ids the agent just listed), or an edited version. A bare "yes" approves only the ids named in that message; echo back what you applied.
- **Changing something already approved is a new proposal — unless the user made the change themselves.** Agent-initiated rewrites of Approved arrive as For review rows showing old → new with the evidence; on approval, apply and move the old wording to History. User-initiated edits (in `brief.md` or via the page's doc-style clauses) are authoritative and applied as written, with History rows for replaced or removed wording. History records approved changes only.
- **Digested, not verbatim.** The brief holds structured statements. Raw dictation, interview answers, links and transcripts stay in the chat history; a For review row's `Source` names where it came from, not the raw text.

## Non-negotiables

1. **"Yes" approves the brief, never the build.** Answering questions or approving a For review item writes to the brief and starts nothing. A concept or prototype is made only as a sub-task the user approved, lives outside the brief, and comes back as a link and a version. Implementation plans and the product build route elsewhere.
2. **No subsession without explicit permission.** Propose, wait, then create. Never create one speculatively. This holds for every sub-task type.
3. **Sync before you ask.** Read the brief first; report what changed before asking anything. Never re-ask what the brief already answers.
4. **Never present an invented user as fact.** Every claim is `fact` (with source), `assumption`, or `guess`. Gaps become open questions.
5. **Nothing is silently overwritten.** Agent-proposed changes to Approved arrive as a For review proposal the user approves. The user's own edits — in `brief.md` or via the review page's doc-style clauses — are applied as written. Either way, superseded wording moves to History with what replaced it and why.
6. **Subsessions stay clean.** Each gets only an input packet (see `references/subsession-protocol.md`), never the conversation.
7. **Show the brief on the review page, not just a file path.** On the first write of an engagement — creating the brief, adding the first For review rows, or recording an approval — build the page, start the local server if it is not up, and open `http://127.0.0.1:8765/living-brief.html` in the user's browser before replying. Later writes in the same engagement need no second open: rebuild `living-brief.html` (the server serves the file from disk), tell the user to refresh, and link to the page and name the sections that changed.
8. **The main session is the only writer.** The HTML page composes a decision sentence; it never edits `brief.md`. Only the main session applies decisions to `brief.md`, updates the sync marker, saves a snapshot, and rebuilds the page. After every write batch run `tools/build_review.py --check` (it must pass) before building.
9. **No setup, no connectors.** The brief is local markdown and a local HTML page. There is no Google Doc, no Drive, no OAuth, no plugin to install. Python 3 and a browser are all it needs.

## The engagement loop

Run these in order. Every trigger of `living brief` restarts at step 1.

### 1. Locate and sync

Find the brief at `<project>/.living-brief/brief.md` (or the `brief:` path in `.living-brief/pointer`). If the session has no project folder, keep the pointer in your working notes and ask the user where to save `.living-brief/`. If none exists, this is a first run: send the first-run message (step 2) before creating anything. Do not narrate the folder, the file layout, or what will happen next. Create the brief when the user's dump arrives, following `references/brief-protocol.md` §Creating a brief (run `tools/build_review.py --project <project> --init --name "<Project>"`).

Read the whole `brief.md`. **First** diff it against the newest snapshot in `.living-brief/snapshots/` and the sync marker, and produce a short **What changed** report:

- Items the user approved, edited, or declined (e.g. rows whose `Decision` is no longer `—`, edits in Approved with History rows for replaced wording)
- New comments or notes
- Items still waiting in For review (count and FR ids)
- Anything the user changed that contradicts an approved hypothesis or answers an open question

Lead with this report. Do not open with your own findings. Apply the approvals, edits and declines the brief shows (same rules as step 2). **After** the report is built, if `.living-brief/` holds `pending-*.md` files, read each one, digest it into For review rows in the matching sections, verify, delete the pending files, and snapshot. Mention in the report that the pending material was added.

### 2. Intake — dictation or new material

If the brief is new, or the user arrived with a fresh idea, send the first-run message from `references/interview-and-intake.md` §Dictation intake: what a living brief helps with, then ask for a brain dump (talk for 2–4 minutes, or paste notes, links and resources). Keep it to five lines or fewer. Do not explain the folder, `brief.md`, For review rows, or the review page until the user has dumped. Do not interrupt. Let it run.

When they stop:

- Do **not** paste the raw transcript into the brief. The raw words stay in the chat history. Digest them into structured statements: the ask in one sentence, the problem in one sentence, why now, seed facts and links, candidate archetypes, 8–15 open research questions, and candidate hypotheses worded so they can be proven wrong.
- Write the digested items into the matching sections' For review tables as FR rows — never directly into Approved. Use `add` and the exact field name (`Background → The ask, in one sentence · add`). The first 8–15 research questions may be one FR row listing `RQ1: …（route: …）` lines; hypotheses one FR row listing `H1 (open): …` lines. Bump `next FR` in the marker and `next_fr` in the pointer, update `awaiting review` and the date, save a snapshot, run `--check`, then rebuild and serve/open the page (`tools/build_review.py --project <project> --serve --open`).
- In chat, list the FR ids with a one-line summary and point to the page: approve all, approve some, edit, or decline — on the page (Approve / Decline, then Copy and paste the sentence) or in chat ("approve FR-1, FR-3; FR-2 should say…; decline FR-5").
- On their response, apply the decisions: for each approved FR row, write the item into the matching field or table in Approved as its `Field` action says (`add` appends; `replace` swaps the named item; `status change` updates the row's status and writes History), apply edits as the user gave them, write History rows for replaced approved wording, delete the FR rows (approved and declined alike). Leave undecided items in For review. Bump `brief vN` when at least one item was approved, update `awaiting review` and the date, save a snapshot, verify with `--check`, rebuild the page, and reply naming the sections that changed (no second open in the same engagement). If this batch leaves `awaiting review: 0`, run **Generate next steps** in the same reply — do not stop at "Next Steps is still empty", and do not wait for the user to ask.

If the user came back with new inspiration or links instead, digest them into FR rows in the matching sections (Background for context, Design Goals for new questions or hypotheses, Users for archetypes, Constraints & Risks for constraints, and so on), rebuild/open the page if this is the first write of the engagement, and ask for review in chat.

### 3. Interview

Ask only what the brief does not already answer and what would change the work. One question at a time. Push back on vague answers ("busy professionals" is not an archetype until you say what they do differently). Alternate modes as the brief demands — grill when a lot is unknown, get out of the way when the user is flowing and volunteering direction.

The interview is the default way of working with the user. Do not switch to brainstorming on your own. If the user asks for a brainstorm, or is clearly stuck on directions, propose it as a sub-task in step 4.

Interview answers are digested into For review rows in the matching sections (one batch per few answers, not one write per sentence). When the user says "yes" to a question, it approves only the FR ids you named in that message; apply them as in step 2 and echo the ids you applied.

Full rules and the question bank: `references/interview-and-intake.md`.

### 4. Propose subtasks

Before doing any research, concept work or brainstorming yourself, look at the open research questions (approved ones — if the RQ you want to act on is still in For review, ask the user to approve it first) and what the user asked for, and propose **2–3 candidate subtasks**, ranked by how much the result would change the current decision. Never more than 3. Any of the four types can be proposed; propose a brainstorm only under the rule in step 3. After a completed review, or when the user asks what to do next, this step is **Generate next steps** (below): write the candidates into Next Steps for review, then ask which to start as subsessions. Present each as:

- **Type:** research / concept or prototype / brainstorm / specific question
- **Question it answers:** RQ id + text. For a concept or prototype, the hypothesis or question it lets the user test.
- **Route** (research only): desk research / market research / competitor scan / literature / community voices / user research
- **What changes if we learn X:** the hypothesis, story, or decision this informs
- **Expected output:** what the block will contain (e.g. "5–8 sourced findings, one comparison table", "one clickable prototype, v1, with a link", "6–10 directions, grouped")
- **Cost hint:** quick pass vs. deeper pass

Then **stop and ask for permission.** The user may approve all, pick some, edit a question, or decline. Only approved tasks move forward. A declined task is recorded directly in Open Questions → Approved → Open questions as a closed item with a note that the user declined it (the user already made that decision; it is not re-proposed for approval).

### 5. Spawn clean subsessions

For each approved task, build an **input packet** (schema in `references/subsession-protocol.md`) and launch a subsession with only that packet. Do not pass the conversation, the full brief, or other subsessions' outputs.

Each subsession returns exactly one block, by type:

- **Finding block** (research, specific question): sourced claims labeled `fact` / `assumption` / `guess`, each with a link, plus what it could not answer and what surprised it.
- **Concept block** (concept or prototype): the link to what it made, a version, what it is meant to test, and what to look at.
- **Idea block** (brainstorm): a set of directions, every one labeled `guess`, with the questions each would raise.

Subsessions never edit the brief and never ask the user questions.

### 6. Merge

The main session reviews each returned block before writing anything. Nothing from a subsession goes straight into Approved — it becomes For review proposals.

- Drop or flag unsourced claims; never let a `guess` enter as `fact`.
- Write the block into the matching sections' For review tables as FR rows: Evidence log (Logs), Research questions and Hypotheses (Design Goals), claims (Market), Concepts & prototypes (Logs), open questions (Open Questions).
- For a concept block, the proposal is a new row for **Concepts & prototypes**: name, version, link, date, and the hypothesis or question it tests. A new version of the same concept gets a new row marked `current`; the earlier row stays and is marked `superseded`. Never delete or overwrite a version's link.
- For an idea block, nothing enters the brief as a belief. Show the directions to the user in chat. The ones they pick up become For review rows for research questions or candidate hypotheses (labeled `guess`); a direction they commit to is a For review row for Product → My direction.
- If a finding supports, weakens, or contradicts an approved hypothesis, the proposal row shows **old → new**: which hypothesis changes status, and which success criteria or work rested on it. Approved wording is never rewritten until the user accepts; then the old wording moves to History.
- If two subsessions disagree, propose both, mark the hypothesis `contested` in the proposal, and record the disagreement as a proposed open question.
- Show the user the FR ids in chat (or say where they are on the page) and ask for approval. Apply approvals as in step 2.
- Rewrite the sync marker (date, `awaiting review` count, `next FR`) as the last write of the proposal batch, then save a snapshot (`references/brief-protocol.md` §Sync marker). Approval batches later bump `vN` and snapshot again.
- Re-read the brief to verify (`tools/build_review.py --check`). If this merge was the first write of the engagement, open the page before sending the summary; otherwise rebuild the page, link to it, and name the sections that changed.

Never add or change content in Approved without the user's approval. Never delete a user edit in either bucket.

### 7. Process the review, then generate next steps

When the user has made their decisions on the review page and pasted the sentence into chat — or says something like "process these decisions" / "process my latest input" / "approve all" that clears the queue — run this transition:

1. **Process.** Treat the pasted sentence as the user's review-page decisions and doc-style edits (`references/brief-protocol.md` §The review page). Apply every `approve`, `approve … with revised text` and `decline` to `brief.md` (a page built before the rename may send `drop FR-n`; treat it the same); delete the decided FR rows. Then apply every in-page edit as the user's own edit to Approved: `edit` / `fill … with: "…"`, `clear …`, `edit row in …: "old" → "new"`, `add row to …: "…"`, `delete row in …: "…"`, `add field …`, `rename field … to …`, `delete field …`, `add section … with fields: …`, `rename section … to …`, `delete section …` (schema changes go to `.living-brief/schema.json` and `brief.md` together; use `--emit-template` for new section blocks). Before writing any text the user typed or dictated on the page (`with revised text`, `edit`, `fill`, new or edited rows), tidy it: short clear sentences, split into paragraphs or a bullet list, filler and repeats cut, the meaning and every fact unchanged (`references/brief-protocol.md` §Writing rules). Write History rows for replaced or removed approved wording; bump `brief vN` and `awaiting review` in the sync marker; save a snapshot; run `--check`; rebuild the page. Reply first with a short **Processed** summary: the FR ids applied, the sections that changed, anything declined, the edits/structural changes made, and each text you tidied as it now reads (the user can say "keep my wording" to get their exact text back). No second browser open.
2. **Generate next steps** when this batch leaves `awaiting review: 0`, following the section below. If some FR rows are still pending, name them and stop; do not generate a new next-step batch until the current review is finished, unless the user asked what to do next.
3. **Triage and dispatch.** Each next step the user explicitly starts is triaged into its own subsession: one task = one subsession, with only its input packet (`references/subsession-protocol.md`). Dispatch them (step 5); declined items are recorded in Open Questions → Approved → Open questions. When blocks come back, merge them (step 6), and the same process → generate next steps loop starts again.

If there is nothing to process and no new material, check the gate instead: is there enough to inform **the decision this brief informs**? If yes, say so plainly and ask what the user wants to do next — stop, dig into one contested hypothesis, add a new archetype, run a deeper pass, or take the brief somewhere else. If not yet, run **Generate next steps**.

## Generate next steps

Run this whenever the user asks what to do next ("what's next", "next steps", "我想知道下一步", "接下来做什么"), and whenever a review batch leaves `awaiting review: 0`. Full procedure, row format, and examples: `references/next-steps.md`.

1. Read the brief. Split gaps into **user-only** (only the user can answer) and **researchable** (a source can answer: market research, literature review, competitor scan, community voices, desk research, a concept to react to).
2. Propose **2–3** next steps, ranked by how much the result would change the current decision. Write each as its own For review row targeting `Next Steps → Next steps · add`. Never write them straight into Approved. Never leave Next Steps empty after a completed review while open research questions remain.
3. In chat, list those action items, ask any user-only grill questions, and ask which items to start as new subsessions. Approving the Next Steps rows writes the plan; it does not start the work. Start a subsession only after an explicit yes ("start 1 and 2", "开文献综述").
4. Each started research subsession uses every available means that can answer its question — web search, product pages, papers, public docs, community threads — and says what it could not answer. Findings come back as For review rows, never as facts in Approved.

Do not ask the user to go do the research themselves. Do not start a subsession because the review is finished.

## Re-engagement

The user will come back days later with a new note, a link, a conversation they had, or a new idea. The trigger is the same: `living brief`. The loop is the same, starting at step 1. The only difference is that **What changed** now carries the weight: report what the user approved or edited, digest the new material into For review rows, then interview only on the delta. If nothing is waiting for review, or the user asks what to do next, run **Generate next steps**.

## Files

- `references/brief-protocol.md` — `brief.md` layout and writing rules, the two buckets (Approved / For review), FR ids, sync marker and snapshots, concepts & prototypes, creating a brief, the review page and its clipboard decision sentence, validation.
- `references/subsession-protocol.md` — sub-task types, input packet and block schemas, what subsessions may and may not do, merge rules.
- `references/interview-and-intake.md` — dictation intake, question bank, pushback patterns, hypothesis wording.
- `references/next-steps.md` — when to generate next steps, how to split user-only vs researchable gaps, the Next Steps FR row format, and how to ask which items to start as subsessions.
- `references/design-brief-template.md` — the blank `brief.md` structure (same output as `tools/build_review.py --emit-template`).
- `tools/build_review.py` — parses and validates `.living-brief/brief.md`, builds `living-brief.html`, serves it locally (`--serve`, `--open`, `--port`), initialises a new brief (`--init`, `--name`), prints the blank template shaped by the project schema (`--emit-template`), prints the merged section schema (`--schema`). `--migrate` converts a brief written with the older sections — `Living Brief`, or `Open Questions & Next Steps` and `Log` — into `Open Questions`, `Next Steps` and `Logs` (content and FR rows are moved, a snapshot is saved first). `--check` validates only. It reads `.living-brief/schema.json` (custom sections and fields) and `.living-brief/theme.css` (page styling) if present.
- `assets/review-fonts.css` — the embedded Second Look web fonts (Inter, Manrope, JetBrains Mono) inlined into the page.

## What this skill does not do

- It is not a spec generator and does not build the product. Concepts and prototypes are made only as approved sub-tasks; the brief keeps their links and versions.
- It does not interview the user about what the brief already answers.
- It does not brainstorm by default; the interview comes first.
- It does not replace research; it routes it and keeps it sourced. After a completed review it plans that research as next steps and asks before starting it.
- It does not start a research subsession just because every For review item was decided.
- It does not let subsessions write to the brief or talk to the user.
- It does not paste raw dictation or transcripts into the brief; the brief holds digested, structured content.
- It does not require Google Docs, Google Drive, or any connector.
