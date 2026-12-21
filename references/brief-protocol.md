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
- `## <Section>` for the seven sections, in order: `Background`, `Product`, `Users`, `Market`, `Design Goals`, `Constraints & Risks`, `Living Brief`.
- `### Approved` then one `#### <field heading>` per field, followed by its value: a line of text, `— Not decided yet` while empty, or a markdown table for table fields.
- `### For review` then the review table `| # | Proposed content or change | Field | Source | Decision |`, one row per FR id. Empty table: `| — | Nothing waiting for review | — | — | — |`.
- Inside a table cell, use `<br>` for line breaks and `\|` for a literal pipe. RQ lines (`RQ1: …（route: …）`) and hypothesis lines (`H1 (open): …`) are stored one per `<br>`-separated line in a single FR cell; the page renders questions as a numbered paragraph and hypotheses as one `；`-separated paragraph, without route chips.

### The seven sections and their fields

| Section | Fields (bold label; table header where it is a table) |
|---|---|
| Background | The ask, in one sentence · The problem, in one sentence · Why now · Seed material |
| Product | Vision · Unique value proposition · My direction · Scope & non-goals · What "done" looks like for the user |
| Users | Archetypes · One concrete moment · Goal / job to be done · Current journey & workarounds · Pain points · Secondary & edge users |
| Market | Competitors & references · Market goals · What we know, assume, and don't know (**Claims table**: Claim · Label · Source · Confidence) |
| Design Goals | Definition of done · Success criteria (Archetype · What "solved" looks like · How we'll measure · Baseline · Target) · Research questions (# · Question · Route · Status · Answer / source) · Hypotheses (ID · Hypothesis · Status · Evidence for · Evidence against · What would change our mind · Work resting on it) · Riskiest assumption |
| Constraints & Risks | Constraints · Risks & dependencies · What to avoid · Authority (if an agent reads this brief) |
| Living Brief | Open questions & next steps · Evidence log (ID · Date · Finding · Source · Bears on (H/RQ)) · History (Date · What changed · Old wording · New wording · Why / evidence) · Concepts & prototypes (ID · Name · Version · Link · Date · Tests (hypothesis / RQ id) · Status · Note) · Decisions & stakeholders |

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
| Approved | What the user has decided | Only by the user's approval: the main session moves an item here when the user approves it on the review page or in chat; or the user edits Approved directly in `brief.md` |
| For review | New agent-generated or agent-digested content the user has not confirmed: digested dictation, interview digests, merged subsession blocks, proposed updates to approved items | The agent writes here first. Every row has an FR id, the target field and action, and its source |

Rules:

- **The agent never adds or changes content in Approved without the user's approval.** New items land in For review first. The only things the agent writes to Approved on its own are: applying an approved FR row, History rows for approved changes, recording a subtask the user just declined in Open questions & next steps (a decision they already made), the fields at creation, and the sync marker.
- **Approval happens on the review page or in chat.**
  - On the page: **Approve** approves the proposal as written (`approve FR-12`). Editing the body in place, then **Approve**, sends `approve FR-12 with revised text: "<the full text>"`. **Decline** sends `decline FR-12`. The tray composes one sentence; the user clicks **Copy** and pastes it into chat. Applying it is the main session's job.
  - In chat: "approve FR-12", "approve all" (every FR id listed in the agent's latest message), "approve FR-12 and FR-14", or an edited version. A bare "yes" to a question approves only the FR ids the agent named in that message; the agent echoes back the ids it applied.
  - A revised text replaces the proposal's body before it is applied; for a table `add` (RQ, H, claims, evidence, concepts) split the revised text back into rows as the template says (numbered RQ lines → `RQ1…` rows, `；`-separated hypotheses → `H1…` rows). When unsure, confirm the mapping in one line in the reply.
- **Changing something already approved is a new proposal.** Never rewrite Approved in place. The FR row shows old → new with the evidence that caused it. On approval, apply the change and move the old wording to History. On decline, remove the FR row; Approved stays as it was. If the user has edited the "old" wording since the row was written, rebuild the row against the current wording (or decline it and say so).
- **Two proposals for the same item** are either merged into one row or ordered: the later one shows old → new against the earlier one's outcome.
- **FR ids are global and never reused.** `FR-1`, `FR-2`, … across the whole brief and all engagements. The sync marker carries the counter (`next FR: <n>`); it is bumped the moment rows are written, not at approval. Mirror it as `next_fr: <n>` in the pointer file. Deleting or approving a row never frees its id.
- **Batching.** A list of related items (e.g. the first 8–15 research questions) may be one FR row listing them numbered; on approval each item becomes its own row in the target table. Keep rows readable: one idea per row unless it is a list of the same kind.
- **History records approved changes only.** Pending or declined proposals never enter History. A History row is written when approved content is replaced or its status changes: a hypothesis status change, a concept marked `superseded`, a changed success criterion or archetype, replaced wording, and a user edit in Approved that replaces approved wording. Pure additions (filling a field for the first time, a new RQ row, a new evidence row) don't write History.
- **Digested, not verbatim.** The brief holds structured statements (one-line ask, archetype block, RQ row). Raw dictation, chat answers, links and transcripts stay in the chat history. A For review row's `Source` names where the item came from (e.g. `dictation 2026-12-20`, `interview 2026-12-20`, `Evidence E3`), not the raw text.
- **User edits are authoritative.** Any user edit in `brief.md` is kept; the agent never reverts it. An edit inside Approved is approved as written; if it replaces approved wording, add a History row on the next sync and report it in What changed.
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
| Open questions, evidence, concepts, stakeholders | Living Brief fields and tables | `FR-7 · Evidence E3: <finding> (<link>, bears on H2) · Living Brief → Evidence log · add · research block · —` |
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

The brief uses the seven sections above, each with Approved and For review. Refer to sections by name (e.g. "Background → Approved", "Design Goals → Research questions"), never by a number.

## Concepts & prototypes

The brief does not make or store concepts and prototypes. It keeps a link to each one and tracks its versions, so the user can find any of them from the brief and see which is current. Lives under Living Brief → Approved, in the `Concepts & prototypes` table; new rows arrive as For review proposals.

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

## The review page

`living-brief.html` is built from `brief.md` by `tools/build_review.py` (one file, no network). Served locally it lives at `http://127.0.0.1:8765/living-brief.html`; opening the file directly (`file://`) also works — only the Copy button's clipboard permission is more reliable on `127.0.0.1`.

What the user sees and does:

- Sidebar with the seven sections (names only), scroll-spy highlight; top bar with Pending / Decided counts, a "只看待审阅" toggle, and a dark/light switch.
- Each section: **Approved** as a fold (closed while empty; open when it has content) and **For review** as cards.
- Each card: FR number, one-line title, target field, source; the body is editable in place. Editing shows a `↺` restore button. Only two actions: **Approve** and **Decline**. Approving moves the item into the section's Approved fold (with `FR-n · approved` or `FR-n · approved with revised text`) and opens the fold; declining removes the card from For review.
- The bottom tray composes the decision sentence from every decision made in the session: `approve FR-1, FR-3; approve FR-5 with revised text: "<text>"; decline FR-2`. **Copy** puts the full sentence (not the truncated preview) on the clipboard; **Reset** clears the session.
- **Done state.** When every proposal has been approved or declined (`Pending 0`, progress 100%): the opening summary switches to "All decided — copy the sentence from the tray and paste it into your chat."; a **done panel** appears at the top with the three next steps (copy the sentence, paste it into chat so the agent processes it, then continue the conversation: the agent grills on the gaps and proposes tasks that become subsessions); each section's For review shows "Decided — copy the sentence from the tray and paste it into your chat."; the tray's Copy button pulses. Leaving or refreshing with undecided-to-chat state warns once (`beforeunload`); the decisions are not saved anywhere until pasted.

**The page never writes files.** The only way decisions reach the brief is the user pasting that sentence into chat (or telling the agent in words). When a message begins with `approve …` / `decline …` in this format — or the user says to process their decisions / latest input — treat it as the user's decision on the review page, then run `SKILL.md` step 7 (process → grill → propose tasks):

- `approve FR-n` → apply FR-n as written.
- `approve FR-n with revised text: "<text>"` → apply FR-n with `<text>` as the approved content instead of the row's body.
- `decline FR-n` → remove FR-n from For review; nothing else changes.
- `drop FR-n` → same as `decline FR-n`; accept it for sentences copied from a page built before the rename.
- Echo back the ids applied, bump the marker, snapshot, `--check`, rebuild the page, and reply naming the sections that changed.

If the server is not running when the user says the page will not open, start it: `python3 tools/build_review.py --project <project> --serve --open` (macOS uses `launchctl submit` under a per-project label `com.livingbrief.preview.<hash>` so it survives the shell and a second project does not replace the first one's server; elsewhere it runs a detached `http.server`). If port 8765 is taken by another program, pass `--port <n>` and give the new URL.

## Showing the brief

The user should see the brief itself, not just hear about it. The preview is the review page in the browser (`http://127.0.0.1:8765/living-brief.html`).

- **When to open.** Once per engagement, on the first write: creating the brief, the first For review batch, or the first write after re-engaging. Build, serve and open it (`--serve --open`) before replying to that write.
- **Later writes in the same engagement.** Rebuild the page (`python3 tools/build_review.py --project <project>`) — the server serves the file from disk — and tell the user to refresh. No second browser open is needed.
- **Every write batch** ends with: marker updated → snapshot saved → `--check` passes → page rebuilt. If `--check` fails, fix `brief.md` first; the page is never built from an invalid brief.
