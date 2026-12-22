# Brief protocol

One brief per project. The brief is **plain markdown** at `<project>/.living-brief/brief.md`, written only by the main session and rendered for the user as a self-contained HTML review page (`<project>/living-brief.html`). No connectors, no accounts, no network.

The brief holds **digested, structured content only** — what the agent has turned the conversation into. Raw dictation, interview answers and links stay in the chat history; they are never pasted verbatim into the brief.

Every section has two buckets: **Approved** (what the user has decided) and **For review** (new agent-generated content waiting for the user's decision).

## Files

```
<project>/
  .living-brief/
    pointer                 # brief: .living-brief/brief.md   next_fr: 29
    brief.md                # the source of truth
    snapshots/
      2026-12-20-1744.md    # copy after every write batch
    pending-*.md            # optional notes saved between syncs
    schema.json             # optional: custom sections and fields for this project
    theme.css               # optional: CSS appended to the review page
  living-brief.html         # built from brief.md; served at http://127.0.0.1:8765/living-brief.html
```

If the session has no project folder, keep the pointer in your working notes and ask the user where to save `.living-brief/`. If the project is a git repo, add `.living-brief/` to `.gitignore` and say you did.

## brief.md layout

The blank template is `tools/build_review.py --emit-template` (also mirrored in `references/design-brief-template.md`). `tools/build_review.py --project <project> --init --name "<Project>"` writes it with today's date.

```markdown
# <Project> — Living Brief

A designer's brief, not a spec. Written before design starts, kept alive while the work happens.

**Project:** <Project>
**Owner / date / status:** <name> · 2026-12-20 · in discovery
**Decision this brief informs:** — Not decided yet
**Final approver:** — Not decided yet
**Last synced:** 2026-12-20 · brief v1 · awaiting review: 0 · next FR: 1

How to use: fill only what you can back up. Label every claim as a fact (with a source link), assumption, or guess. Anything you can't answer becomes a research question, not plausible text.

## Background

### Approved

#### The ask, in one sentence

— Not decided yet

#### The problem, in one sentence

— Not decided yet

...

### For review

| # | Proposed content or change | Field | Source | Decision |
|---|---|---|---|---|
| FR-1 | <proposed text> | Background → The ask, in one sentence · add | dictation 2026-12-20 | — |
```

Rules of the format (the parser in `tools/build_review.py` enforces them):

- `# <Project> — Living Brief` is the title; `**Key:** value` lines at the top are the callout (`Project`, `Owner / date / status`, `Decision this brief informs`, `Final approver`, `Last synced`).
- `## <Section>` for the nine default sections, in order: `Background`, `Product`, `Users`, `Market`, `Design Goals`, `Constraints & Risks`, `Open Questions`, `Next Steps`, `Logs` — plus any custom sections the project added in `.living-brief/schema.json` (see §Customising the brief).
- `### Approved` then one `#### <field heading>` per field, followed by its value: a line of text, `— Not decided yet` while empty, or a markdown table for table fields.
- `### For review` then the review table `| # | Proposed content or change | Field | Source | Decision |`, one row per FR id. Empty table: `| — | Nothing waiting for review | — | — | — |`.
- Inside a table cell, use `<br>` for line breaks and `\|` for a literal pipe. RQ lines (`RQ1: …（route: …）`) and hypothesis lines (`H1 (open): …`) are stored one per `<br>`-separated line in a single FR cell; the page renders questions as a numbered paragraph and hypotheses as one `；`-separated paragraph, without route chips.

### The default nine sections and their fields

| Section | Fields (bold label; table header where it is a table) |
|---|---|
| Background | The ask, in one sentence · The problem, in one sentence · Why now · Seed material |
| Product | Vision · Unique value proposition · My direction · Scope & non-goals · What "done" looks like for the user |
| Users | Archetypes · One concrete moment · Goal / job to be done · Current journey & workarounds · Pain points · Secondary & edge users |
| Market | Competitors & references · Market goals · What we know, assume, and don't know (**Claims table**: Claim · Label · Source · Confidence) |
| Design Goals | Definition of done · Success criteria (Archetype · What "solved" looks like · How we'll measure · Baseline · Target) · Research questions (# · Question · Route · Status · Answer / source) · Hypotheses (ID · Hypothesis · Status · Evidence for · Evidence against · What would change our mind · Work resting on it) · Riskiest assumption |
| Constraints & Risks | Constraints · Risks & dependencies · What to avoid · Authority (if an agent reads this brief) |
| Open Questions | Open questions |
| Next Steps | Next steps (proposed action items after a review — research that can close an open question, or a decision only the user can make; owner; route) |
| Logs | Evidence log (ID · Date · Finding · Source · Bears on (H/RQ)) · History (Date · What changed · Old wording · New wording · Why / evidence) · Concepts & prototypes (ID · Name · Version · Link · Date · Tests (hypothesis / RQ id) · Status · Note) · Decisions & stakeholders |

Field names in `Field` cells must match these headings (case-insensitive; `The ask` / `The problem` are accepted aliases; the claims table is `claims` or `What we know, assume, and don't know`). Use `→` between section and field and `·` before the action.

## The two buckets

- **Approved** — the section's fields and tables with what the user has decided: content approved in chat or on the review page, edits the user made in `brief.md`, content decided in earlier conversations. Empty fields read `— Not decided yet`; empty tables carry one `Nothing yet` row.
- **For review** — one table per section of new agent-generated content waiting for the user's decision:

```markdown
| # | Proposed content or change | Field | Source | Decision |
|---|---|---|---|---|
| FR-12 | Vision: <one-sentence vision> | Product → Vision · replace | dictation 2026-12-20 | — |
| FR-13 | H2: open → contested. Evidence against: E3. | Design Goals → Hypotheses · status change | evidence E3 | — |
```

Columns: **#** the FR id; **Proposed content or change** the item itself (or old → new for a change); **Field** the target as `<Section> → <field> · <add | replace | status change>`; **Source** where it came from (not raw text); **Decision** `—` while pending. The user decides on the review page or in chat; the main session applies it and removes the row.

| Bucket | Holds | How content gets there |
|---|---|---|
| Approved | What the user has decided | Only by the user's approval: the main session moves an item here when the user approves it on the review page or in chat; the user edits Approved directly in `brief.md`; or the user makes a doc-style edit on the review page (`edit`, `fill`, `clear`, row/field/section clauses) |
| For review | New agent-generated or agent-digested content the user has not confirmed: digested dictation, interview digests, merged subsession blocks, proposed updates to approved items | The agent writes here first. Every row has an FR id, the target field and action, and its source |

Rules:

- **The agent never adds or changes content in Approved without the user's approval.** New items land in For review first. The only things the agent writes to Approved on its own are: applying an approved FR row, History rows for approved changes, recording a subtask the user just declined in Open questions & next steps (a decision they already made), the fields at creation, and the sync marker.
- **Approval happens on the review page or in chat.**
  - On the page: **Approve** approves the proposal as written (`approve FR-12`). Editing the body in place, then **Approve**, sends `approve FR-12 with revised text: "<the full text>"`. **Decline** sends `decline FR-12`. The tray composes one sentence; the user clicks **Copy** and pastes it into chat. Applying it is the main session's job.
  - In chat: "approve FR-12", "approve all" (every FR id listed in the agent's latest message), "approve FR-12 and FR-14", or an edited version. A bare "yes" to a question approves only the FR ids the agent named in that message; the agent echoes back the ids it applied.
  - A revised text replaces the proposal's body before it is applied; for a table `add` (RQ, H, claims, evidence, concepts) split the revised text back into rows as the template says (numbered RQ lines → `RQ1…` rows, `；`-separated hypotheses → `H1…` rows). When unsure, confirm the mapping in one line in the reply.
- **Changing something already approved is a new proposal — unless the user made the change themselves.** Agent-initiated rewrites of Approved arrive as For review rows showing old → new with the evidence that caused it. Never rewrite Approved in place on the agent's own initiative. On approval, apply the change and move the old wording to History. On decline, remove the FR row; Approved stays as it was. If the user has edited the "old" wording since the row was written, rebuild the row against the current wording (or decline it and say so). User-initiated edits (in `brief.md` or via the page's doc-style clauses) are authoritative and applied as written, with History rows for replaced or removed wording.
- **Two proposals for the same item** are either merged into one row or ordered: the later one shows old → new against the earlier one's outcome.
- **FR ids are global and never reused.** `FR-1`, `FR-2`, … across the whole brief and all engagements. The sync marker carries the counter (`next FR: <n>`); it is bumped the moment rows are written, not at approval. Mirror it as `next_fr: <n>` in the pointer file. Deleting or approving a row never frees its id.
- **Batching.** A list of related items (e.g. the first 8–15 research questions) may be one FR row listing them numbered; on approval each item becomes its own row in the target table. Keep rows readable: one idea per row unless it is a list of the same kind.
- **History records approved changes only.** Pending or declined proposals never enter History. A History row is written when approved content is replaced or its status changes: a hypothesis status change, a concept marked `superseded`, a changed success criterion or archetype, replaced wording, and a user edit in Approved that replaces approved wording. Pure additions (filling a field for the first time, a new RQ row, a new evidence row) don't write History.
- **Digested, not verbatim.** The brief holds structured statements (one-line ask, archetype block, RQ row). Raw dictation, chat answers, links and transcripts stay in the chat history. A For review row's `Source` names where the item came from (e.g. `dictation 2026-12-20`, `interview 2026-12-20`, `Evidence E3`), not the raw text.
- **User edits are authoritative.** Any user edit in `brief.md`, and any doc-style clause from the review page, is kept; the agent never reverts it. An edit inside Approved is approved as written; if it replaces approved wording, add a History row on the next sync (or when applying the page sentence) and report it in What changed.
- **The top callout is meta, not bucketed.** Project, Owner / date / status, Decision this brief informs and Final approver are filled at creation from what the user said. The agent changes Decision or Final approver only with the user's confirmation; user edits there are authoritative.

What goes where:

| Content | Approved home | Example FR row |
|---|---|---|
| Digested dictation | Background fields (The ask; The problem; Why now; Seed material) | `FR-1 · The ask: <one sentence> · Background → The ask · add · dictation 2026-12-20 · —` |
| Product statements, user direction | Product fields (Vision; UVP; Scope & non-goals; What "done" looks like; My direction) | `FR-2 · Vision: <text> · Product → Vision · add · interview 2026-12-20 · —` |
| Archetypes | Users fields | `FR-3 · Archetype "Ops lead": <block> · Users → Archetypes · add · dictation · —` |
| Competitors, market goals, claims | Market fields; claims table | `FR-4 · Claim C4: <claim> (fact · <link> · high) · Market → claims · add · evidence E2 · —` |
| Success criteria, research questions, hypotheses | Design Goals tables | `FR-5 · RQ7: <question> (route: desk research) · Design Goals → Research questions · add · dictation · —` |
| Constraints, risks, what to avoid | Constraints & Risks fields | `FR-6 · Constraint: <text> · Constraints & Risks → Constraints · add · interview · —` |
| Open questions, evidence, concepts, stakeholders | Open Questions, Next Steps and Logs fields and tables | `FR-7 · Evidence E3: <finding> (<link>, bears on H2) · Logs → Evidence log · add · research block · —` |
| Next steps after a completed review | Next Steps → Next steps | `FR-28 · NS1 · Market research: competitor scan of parent-facing conversation products · answers RQ1, RQ2 · route: competitor scan · owner: agent subsession · cost: quick pass · Next Steps → Next steps · add · next-steps 2026-12-22 · —` |
| A change to an approved item | (applied in place on approval) | `FR-8 · H2: open → contested. Evidence against: E3. · Design Goals → Hypotheses · status change · evidence E3 · —` |
| History | History table | Never proposed — written only when a change to approved content is approved |

On approval, an `add` appends to the target field or table; `replace` swaps the named approved item; `status change` updates the named row's status column (and History). Template hints and example rows are not approved content.

## Sync marker

The `**Last synced:**` line in the top callout. Keep it as the last callout line.

```
**Last synced:** 2026-12-20 · brief v1 · awaiting review: 3 · next FR: 9
```

- `brief vN` is the brief's version: start at `v1` at creation and add one on every approval batch.
- `awaiting review` counts pending FR rows across all For review tables (rows with an FR id; the empty-state row never counts). Recount it on every write batch.
- `next FR` is the next free FR id, bumped the moment new rows are written.
- The marker is rewritten **after** the batch's content writes, as the last write of the batch. Proposal-only batches update the date, the count and `next FR`; approval batches bump `vN` and update the count.
- **Older briefs.** A brief with a `## Living Brief` section, or with `## Open Questions & Next Steps` and `## Log`, predates the current `Open Questions`, `Next Steps` and `Logs` sections. `--check` says so; run `python3 tools/build_review.py --project <project> --migrate` once. It saves a snapshot, moves the fields and FR rows into the three sections, rewrites the `<old section> →` targets, and changes no wording. The old `Open questions & next steps` field becomes `Open questions`; `Next steps` starts empty unless the brief already had that field, so run SKILL.md §Generate next steps and propose the current action items as For review rows. Tell the user it happened. It refuses, and changes nothing, in two cases: loose lines in the old section that belong to no field (move or delete them first), and a `schema.json` that names one of the old sections (point each such entry at `Open Questions`, `Next Steps` or `Logs`, or drop it, then run `--migrate` again).
- `tools/build_review.py --check` fails if `awaiting review` does not equal the number of FR rows, if `next FR` is not above every used id, if a Decision is not `—`, if ids are duplicated, or if the marker is malformed. Fix `brief.md` until `--check` passes, then build.

## Snapshots and "What changed"

Keep a snapshot in `<project>/.living-brief/snapshots/<YYYY-MM-DD-HHMM>.md` — a plain copy of `brief.md` — after **every write batch**: creation, each For review batch, each approval batch, each merge. The user can leave mid-interview or mid-intake, so a snapshot after every batch is the only safe rule.

On the next engagement, read `brief.md`, diff it against the newest snapshot, and report:

- user edits in Approved (newly approved content, changed wording; History rows for replacements)
- rows with a Decision other than `—`, edited content in For review, or rows deleted by the user (the page never edits the file, so any change here was made by hand or by a chat approval already applied)
- items still waiting in For review (count and FR ids)
- anything the user changed that contradicts an approved hypothesis or answers an open question
- pending old → new rows whose "old" wording no longer matches (rebuild or decline them)

Without snapshots (no project folder) edits can't be detected: ask the user what changed and say the diff could not be computed. The first write of the engagement then saves a fresh snapshot like any other batch.

## Section layout

The brief uses the sections above, each with Approved and For review, plus any custom sections from `schema.json`. Refer to sections by name (e.g. "Background → Approved", "Design Goals → Research questions"), never by a number.

## Concepts & prototypes

The brief does not make or store concepts and prototypes. It keeps a link to each one and tracks its versions, so the user can find any of them from the brief and see which is current. Lives under Logs → Approved, in the `Concepts & prototypes` table; new rows arrive as For review proposals.

```
| ID | Name | Version | Link | Date | Tests (hypothesis / RQ id) | Status | Note |
|---|---|---|---|---|---|---|---|
| C1 | Onboarding flow | v2 | <link> | 2026-12-19 | H3 | current | shorter first step after H3 was weakened |
| C1 | Onboarding flow | v1 | <link> | 2026-12-17 | H3 | superseded | |
```

- A new version of the same concept keeps its ID, gets the next version number and a new row marked `current`. The earlier row stays, marked `superseded` (a status change on approved content: History row on approval).
- Never delete a row or overwrite a link. Versions are add-only, like History.
- Every row names the hypothesis or research question the concept was made to test. No row without one; if it tests nothing in the brief, add the open question first.
- Rows come from concept blocks returned by approved sub-tasks, and from links the user shares for something they made themselves.
- When the user reacts to a concept, that reaction is evidence: propose it as an Evidence log row against the hypothesis, with the concept ID and version.

## Writing rules

- **Read the brief before every write.** Put a logical step in one batch: write the rows, then rewrite the marker, then snapshot. Re-read (and run `--check`) after writing and verify before reporting.
- **Edit in place, never recreate.** Never rewrite the whole file from a summary; old wording moves to History, not the bin. Keep user edits.
- **Language.** Labels and headings stay as in the template (English). Content is written in the user's language. Never translate the user's own words.
- **Tidy the user's wording before it goes into Approved.** Text the user typed or dictated on the page (`approve FR-n with revised text`, `edit`, `fill`, `add row`, `edit row`) is often spoken: long, unbroken, with repeats. Before writing it to `brief.md`, rewrite it so it reads easily:
  - short plain sentences, one idea per paragraph, a blank line between paragraphs;
  - a `- ` bullet list when the text lists several parallel points;
  - filler, false starts and repeats cut; in a table cell, one or two sentences.

  Keep the meaning exactly. Every point, number, name, link and `fact` / `assumption` / `guess` label stays, nothing is added, the user's own terms and language are kept. If a part is unclear, keep it as written and ask about it in the grill; never guess. Text that already reads well is left alone. Write For review proposals in the same shape, and re-read a proposal approved as written once before moving it. In the Processed summary, show each tidied text as it now stands in the brief and say it was tidied; if the user says "keep my wording", restore their exact text.
- **One finding, one row.** Every claim in the claims table and every evidence log row has a source link. No link, no `fact`.
- **Labels.** `fact` = has a source link. `assumption` = the user's or agent's read, stated as such. `guess` = no evidence, flagged low confidence. Subsessions' output keeps these labels verbatim.
- **History format.** `| Date | What changed | Old wording | New wording | Why / evidence |`.
- **No emojis.** The page has no emojis; keep headings and cells plain.

## Creating a brief

0. On a first run, send the first-run message (`references/interview-and-intake.md` §Dictation intake) and wait for the user's dump. Do not announce the folder, `brief.md`, the review table, or the review page before the dump; the user does not need them to start talking.
1. Run `python3 tools/build_review.py --project <project> --init --name "<Project>"`. It creates `.living-brief/brief.md` (blank template, today's date, `next FR: 1`, `awaiting review: 0`), `.living-brief/pointer` and `.living-brief/snapshots/`. If you are writing the file by hand, copy `references/design-brief-template.md` and fill the callout.
2. Fill only what creation needs: the top callout (Project, Owner / date / status, and Decision / Final approver when the user has said them). Leave `— Not decided yet` everywhere else.
3. Digest the intake into For review rows in the matching sections (step 2), bump the marker (`awaiting review`, `next FR`, date) and the pointer (`next_fr`).
4. Save the first snapshot to `.living-brief/snapshots/<YYYY-MM-DD-HHMM>.md`.
5. `--check`, then build, serve and open: `python3 tools/build_review.py --project <project> --serve --open`. Tell the user the URL and that they can edit any card in place and press Approve or Decline.

If a Google Doc brief already exists from an earlier version of this skill, leave it alone; write new material to `.living-brief/brief.md` and mention in one line that the local brief is now the source of truth.

## Customising the brief

The default schema is the nine sections and their fields. A project can reshape it by prompting the agent; the customisation lives in `.living-brief/`, never in `living-brief.html` (a build output, overwritten on every rebuild) and never by editing `tools/build_review.py`.

### `.living-brief/schema.json`

Read by `build_review.py` on every `--check`, `--emit-template`, `--schema`, `--init` and build. All keys are optional:

```json
{
  "sections": [
    {"name": "Brand", "after": "Product", "fields": [
      {"label": "Tone of voice", "hint": "three words, and one line on what it rules out"},
      {"label": "Quotes", "hint": "verbatim from users, with a source", "table": ["Who", "Quote", "Source"]}
    ]},
    {"name": "Users", "fields": [
      {"label": "Quotes", "hint": "what users actually said", "table": ["Who", "Quote", "Source"]}
    ]}
  ],
  "remove_sections": ["Market"],
  "remove_fields": [{"section": "Users", "field": "Secondary & edge users"}],
  "rename_sections": [{"from": "Market", "to": "Market & competition"}],
  "rename_fields": [{"section": "Users", "field": "Pain points", "to": "Frustrations"}]
}
```

- A section whose `name` or `slug` matches an existing one **appends** its `fields` to that section; `"replace_fields": true` swaps them instead. A new name **creates** a section: `slug` is derived from the name if omitted; `after` places it right after the named section (otherwise it is appended).
- A field is `{"label", "hint"?, "key"?, "display"?, "aliases"?, "table"?}`. `label` is the `#### <heading>` in `brief.md` and the default UI label; `hint` is the small description under it; `table` is a list of column names (the field becomes a markdown table with that header). Fields and sections cannot be empty, and names must not collide.
- `remove_sections` / `remove_fields` delete blocks from the schema; the matching blocks must then be removed from `brief.md` too (approved content there is deleted — confirm with the user, snapshot before and after).
- `rename_sections` / `rename_fields` change the display name (and the `## <Name>` / `#### <field>` heading) without touching content. The matching heading and any `<Section> →` targets in `brief.md` must be renamed in the same batch.
- `tools/build_review.py --schema` prints the merged schema; `--emit-template` prints a blank brief already shaped by it (copy any new section's block from there into `brief.md`). Schema problems are reported as `schema.json: …` lines and fail `--check`.

Custom sections work exactly like the defaults: `## <Name>`, `### Approved` with one `#### <field>` per field, `### For review` with the standard five-column table. For review rows target them with `<Section> → <field> · add|replace|status change`. FR ids stay global across all sections.

### `.living-brief/theme.css`

Plain CSS appended inside the page's `<style>` after the built-in rules, re-applied on every rebuild. It can override the design tokens (`:root { --accent: …; --bg: …; }`, `:root[data-mode="light"] { … }`) or target any class on the page (`.part-head h2`, `.icard`, `.field`, `.tbl`, `#brand`, …). It must not hide the review controls (Approve, Decline, the tray, the Copy button) or break the decision sentence — customisation never changes the review contract.

## The review page

`living-brief.html` is built from `brief.md` by `tools/build_review.py` (one file, no network). Served locally it lives at `http://127.0.0.1:8765/living-brief.html`; opening the file directly (`file://`) also works — only the Copy button's clipboard permission is more reliable on `127.0.0.1`.

What the user sees and does:

- Sidebar with the sections (names only; the nine defaults plus any custom ones), scroll-spy highlight; top bar with Pending / Decided counts, a "只看待审阅" toggle, and a dark/light switch.
- Each section: **Approved** as a fold (closed while empty; open when it has content) and **For review** as cards.
- Each card: FR number, one-line title, target field, source; the body is editable in place. Editing shows a `↺` restore button. The card actions are **Approve** and **Decline**. Approving moves the item into the section's Approved fold (with `FR-n · approved` or `FR-n · approved with revised text`) and opens the fold; declining removes the card from For review.
- **Approved content behaves like a doc.** Every approved field can be edited directly on the page, not just approved or declined:
  - **Text fields**: click the content to edit it in place (an `edited` marker appears). Clearing the whole field back to empty resets it to `— Not decided yet`. An empty field has `＋ Add` to write the first content.
  - **Table fields**: click any cell to edit the row; `＋ Add row` appends a row; a row's `✕` deletes it (hover or focus to reveal); deleting the last row restores the empty state.
  - **Fields**: each field's `✎` renames it inline; `✕` deletes the field. `＋ Add a field to <Section>` adds a new text or table field (`Name` or `Name: table`).
  - **Project name**: the page title's `✎` (shown on hover) renames the project.
  - **Sections**: `＋ Add section` in the sidebar adds a section with its fields right away; the section header's `✎` renames it, `✕` removes it.
  - Deleting shows a toast with **Undo**. Nothing is saved until the sentence is pasted into chat, like every other action.
- The bottom tray composes the decision sentence from every decision made in the session: `approve FR-1, FR-3; approve FR-5 with revised text: "<text>"; decline FR-2; edit Background → The ask, in one sentence with: "…"; …`. **Copy** puts the full sentence (not the truncated preview) on the clipboard; **Reset** clears the session.
- **Done state.** When every proposal has been approved or declined (`Pending 0`, progress 100%): the opening summary switches to "All decided — copy the sentence from the tray and paste it into your chat."; a **done panel** appears at the top with the three next steps (copy the sentence, paste it into chat so the agent processes it, then continue the conversation: the agent writes the next action items into Next Steps and asks which to start as subsessions); each section's For review shows "Decided — copy the sentence from the tray and paste it into your chat."; the tray's Copy button pulses. Leaving or refreshing with undecided-to-chat state warns once (`beforeunload`); the decisions are not saved anywhere until pasted.

**The page never writes files.** The only way decisions reach the brief is the user pasting that sentence into chat (or telling the agent in words). When a message begins with `approve …` / `decline …` in this format — or the user says to process their decisions / latest input, or `"approve all"` clears the queue — treat it as the user's decision on the review page, then run `SKILL.md` step 7 (process → generate next steps):

- `approve FR-n` → apply FR-n as written.
- `approve FR-n with revised text: "<text>"` → apply FR-n with `<text>` as the approved content instead of the row's body, tidied first (§Writing rules: same meaning, easier to read).
- `decline FR-n` → remove FR-n from For review; nothing else changes.
- `drop FR-n` → same as `decline FR-n`; accept it for sentences copied from a page built before the rename.
- `edit <Section> → <field> with: "<text>"` → replace that approved field's text with `<text>` (it is the user's own direct edit, so it lands straight in Approved; move the replaced wording to History when it replaced approved wording).
- `fill <Section> → <field> with: "<text>"` → same as `edit`, for a field that was empty.
- `clear <Section> → <field>` → reset the field to `— Not decided yet` (History row for the removed approved wording).
- `edit row in <Section> → <field>: "<old>" → "<new>"` → swap that row in the approved table (cells separated by ` | `); History row for the replaced wording.
- `add row to <Section> → <field>: "<cells>"` → append a row (` | `-separated cells, mapped to the field's columns).
- `delete row in <Section> → <field>: "<cells>"` → remove the matching row from the approved table (History row).
- `add field <Section> → <field>` / `add field <Section> → <field> (table: Col A, Col B)` → add the field to `schema.json` and to `brief.md` (the `#### <field>` heading; table header if table). A trailing `with: "<text>"` (or a separate `fill` clause) carries the approved content typed into the new field.
- `rename field <Section> → <from> to <to>` → rename in `schema.json` (`rename_fields`) and the `####` heading in `brief.md`.
- `delete field <Section> → <field>` → remove in `schema.json` (`remove_fields`) and delete its block from `brief.md`.
- `add section <Name> with fields: <field>, <field> (table: …)` → add the section to `schema.json` (after the last section) and its block to `brief.md` (use `--emit-template` to copy the block shape). If the sentence also carries edits for that section's fields, apply them in the same batch.
- `rename project to <name>` → change the `# <Project> — Living Brief` title and the `**Project:**` callout line in `brief.md`. No schema change.
- `rename section <from> to <to>` → `rename_sections` in `schema.json` and the `##` heading + `<Section> →` targets in `brief.md`.
- `delete section <Name>` → remove it from `schema.json` (`remove_sections`) and delete its block from `brief.md` (approved content there is deleted; confirm only if the sentence is ambiguous — the user asked for it explicitly on the page).
- Every doc-style action is the user's own edit: apply it directly to Approved (never a new For review row), write History rows for replaced or removed approved wording, keep user edits authoritative: tidy how the text reads (§Writing rules), never what it says. Echo back the ids applied and the changes made, bump the marker, snapshot, `--check`, rebuild the page, and reply naming the sections that changed.

If the server is not running when the user says the page will not open, start it: `python3 tools/build_review.py --project <project> --serve --open` (macOS uses `launchctl submit` under a per-project label `com.livingbrief.preview.<hash>` so it survives the shell and a second project does not replace the first one's server; elsewhere it runs a detached `http.server`). If port 8765 is taken by another program, pass `--port <n>` and give the new URL.

## Showing the brief

The user should see the brief itself, not just hear about it. The preview is the review page in the browser (`http://127.0.0.1:8765/living-brief.html`).

- **When to open.** Once per engagement, on the first write: creating the brief, the first For review batch, or the first write after re-engaging. Build, serve and open it (`--serve --open`) before replying to that write.
- **Later writes in the same engagement.** Rebuild the page (`python3 tools/build_review.py --project <project>`) — the server serves the file from disk — and tell the user to refresh. No second browser open is needed.
- **Every write batch** ends with: marker updated → snapshot saved → `--check` passes → page rebuilt. If `--check` fails, fix `brief.md` first; the page is never built from an invalid brief.
