# Brief document protocol

One brief per project. The brief is a **Google Doc copied from the Design Brief Template** — it carries the template's styles (Georgia headings, Arial body, muted field hints, header-filled tables), the user edits it directly, and the link stays stable. Local markdown (`brief.md`) is the fallback only for a brand-new brief in a host with no Google connector, and only with the user's yes.

The brief holds **digested, structured content only** — what the agent has turned the conversation into. Raw dictation, interview answers and links stay in the chat history; they are never pasted verbatim into the Doc.

Every section of the brief has two buckets: **✅ Approved** (what the user has decided) and **🟡 For review** (new agent-generated content waiting for the user's decision). See §The two buckets.

`references/design-brief-template.md` is the markdown version of the same structure and content. Sections below extend the template with the buckets and markers this skill needs.

## The template

The template ships **inside this skill** — no external file, no private link. It is the styled Design Brief Template (Georgia headings, Arial body, muted field hints, header-filled tables, the two buckets, the extensions), ready to become a Google Doc in the user's own Drive.

| File (relative to the skill folder) | What it is | Used for |
|---|---|---|
| `assets/design-brief-template.docx` | The complete styled template as a Word document (Georgia headings, Arial body, callout, shaded tables, the two buckets, every extension) | **Primary** — upload with the Drive connector's `create_file` (base64 content, Word MIME type) and convert to a Google Doc; Google's DOCX import keeps fonts, colors, callout shading, table fills and rules |
| `assets/design-brief-template.html` | The same template as one self-contained HTML file (inline CSS, opens in any browser) | Viewing the template locally; manual import (File → Open / drag into Drive → Save as Google Doc); connectors that only accept text (`contentMimeType: "text/html"`, `textContent`) — Drive's HTML import keeps headings and tables but may drop some of the CSS styling, so prefer the `.docx` |
| `references/design-brief-template.md` | Plain markdown mirror | The local-markdown fallback when no Google connector exists, and the structure reference for reads/checks |

- **The bundled template already has everything.** Both assets include the seven sections, the two buckets (`✅ Approved` / `🟡 For review` in every section), the added fields/tables from §Extensions, empty-state rows, and the `Last synced:` placeholder. At creation only the top callout fields and the date in the marker are filled; §Extensions inserts are only needed for a user-supplied template Doc that lacks them.
- **Design Brief Template (original Google Doc, owner's reference):** https://docs.google.com/document/d/1XVEpWhhc1UGqWHS1xp8Xm2VyvFdmgX9EavI042iAvoY/edit — the owner's private copy of the same design. The skill does not depend on it; installers get the template from `assets/`.
- **Template overrides.** If the skill folder has a `template.txt` holding a Google Doc URL, that Doc is used instead of the bundled asset (copy it with Drive's copy tool). A `template:` line in the project's `.living-brief/pointer` overrides it for that project. The setup step (§Setup) writes the user's own template Doc URL there.
- **The bundled asset is a template, not a brief.** Never edit `assets/design-brief-template.docx` or `.html` in place; every project gets its own copy in the user's Drive (or `brief.md` for the markdown fallback).
- **Rebuilding the assets.** `tools/build_template.py` regenerates both files from one content model (`tools/template-base.css` holds the original Doc's CSS). Run it from the repo root: `python3 tools/build_template.py`.

## Setup (first run after install)

A Google Doc brief needs **Google Drive + Google Docs connected** in the host, and the user needs their own template in their Drive. The first time the skill runs in a host — no `template.txt` in the skill folder and no `brief:` in any project pointer — run this short setup **before** asking for dictation. Details per host: `references/setup.md`.

1. **Check the connectors.** Look for the Drive tools (`create_file`, `copy_file`, `search`, `read_file_content`) and the Docs tools (`read_doc`, `update_doc`). Names vary by host (Cursor plugins: `google_drive_*` / `google_docs_*`; Claude Code: the `google-workspace` skill's tools; Grok Build: host connectors). If tools are deferred, load them first; if a search returns nothing, list all tools before concluding a connector is missing.
2. **Not connected → stop and ask the user to connect Google Docs.** Say which connectors are needed and what they enable, with the steps for this host (see `references/setup.md`): connect **Google Drive** and **Google Docs**, sign in to Google, allow access. Wait for the user to confirm. Do **not** silently switch to markdown and do **not** ask for dictation before this is resolved.
3. **Connected → create the user's template in their Drive.** Upload `assets/design-brief-template.docx` with Drive `create_file` (base64 content, Word MIME type, converted to a Google Doc) named `Design Brief Template — Living Brief`. If the connector can't take a binary upload, try the HTML route (`assets/design-brief-template.html` as `textContent`, `contentMimeType: "text/html"`). Verify with a plain-text read: 14 bucket headings (7 × Approved / For review), 14 tables, no bracketed placeholder except the date in `Last synced: [YYYY-MM-DD]`. Save the new Doc's URL as `template: <url>` in `<skill folder>/template.txt` (if the skill folder is read-only, in `~/.living-brief/template.txt`). This is the "Google Docs template" the user sees in their Drive and every project brief is copied from.
4. **No upload path at all** (the connector can only copy by file id): open `assets/design-brief-template.html` in the browser (`open` on macOS), tell the user to drag `assets/design-brief-template.docx` into Google Drive (Drive converts it to a Google Doc) or import the HTML, then have them send back the Doc's link and save it in `template.txt`. Never upload markdown as a substitute — that drops the styling.
5. **Tell the user in one line** what was set up and where: "已在你的 Google Drive 里建好模板 [Design Brief Template — Living Brief](<url>)，以后的 brief 都从它复制。" Then continue with the normal engagement loop (§Creating a brief).

A user who already has their own template Doc can skip step 3: put its URL in `template.txt` (or say the link when asked) and the skill copies that Doc instead.

What the template contains (the seven styled sections a brief grows from):

| Section (match by the ASCII word) | Fields |
|---|---|
| Background | The ask, in one sentence; The problem, in one sentence; Why now; Seed material |
| Product | Vision; Unique value proposition; Scope & non-goals; What "done" looks like for the user |
| Users | Archetypes; One concrete moment; Goal / job to be done; Current journey & workarounds; Pain points; Secondary & edge users |
| Market | Competitors & references; Market goals; What we know, assume, and don't know (claims table) |
| Design Goals | Definition of done; Success criteria (table); Research questions (table); Hypotheses (one line + status hint) |
| Constraints & Risks | Constraints; Risks & dependencies; What to avoid; Authority (if an agent reads this brief) |
| Living Brief | Open questions & next steps; History (table) |

The template also has a title, a subtitle, a top callout (Project / Owner / date / status / Decision this brief informs / Final approver) and a closing note.

**Heading matching.** Every heading and field label carries an emoji; some emoji are multi-codepoint and some connectors return them as mojibake. Match headings by the ASCII word ("Background", "Product", "Users", "Market", "Design Goals", "Constraints & Risks", "Living Brief", "Approved", "For review"), never by emoji bytes.

**Styling to match when adding content.** Section headings: Georgia 14pt bold with emoji prefix, no shading or border. Bucket subheadings (`✅ Approved`, `🟡 For review`): Georgia 12pt bold, `#333333`, no shading or border. Body fields: Arial 10pt, bold label, `#555555` description, bullet `•` in `#777777`. A field line is: bold label + grey hint (kept) + the value, which is `— Not decided yet` until approved; on approval only the `— Not decided yet` is replaced by the approved content in normal body text (`#1A1A1A`). Title Georgia 26pt; subtitle and italic hints Arial 9.5pt `#555555`. Tables: 9pt Arial, header row fill `#F2F2F0`, bold header, 0.5pt rules `#D9D9D6`. Callout: `#F2F2F0` fill, left bar `#8C8C8C`. Georgia and Arial have no CJK glyphs; Chinese content renders in the viewer's fallback font, which is fine — don't switch the document's fonts to fix that.

## The two buckets

Every section (Background, Product, Users, Market, Design Goals, Constraints & Risks, Living Brief) is split into two subheadings, in this order:

- **✅ Approved** — the section's fields and tables with what the user has decided: content approved in chat, edits the user made in the Doc, content decided in earlier conversations.
- **🟡 For review** — one table of new agent-generated content waiting for the user's decision:

  ```
  | # | Proposed content or change | Field | Source | Decision |
  |---|---|---|---|---|
  | FR-12 | Vision: <one-sentence vision> | Product → Vision · replace | dictation 2026-12-20 | — |
  | FR-13 | H2: open → contested. Evidence against: E3. | Design Goals → Hypotheses · status change | evidence E3 | — |
  ```

  Columns: **#** the FR id; **Proposed content or change** the item itself (or old → new for a change); **Field** the target as `<Section> → <field or table> · <add | replace | status change>`; **Source** where it came from (not raw text); **Decision** `—` while pending; the user writes `ok` or `drop` there. Rows are grouped by target field, in section order. An empty table has one row: `— | Nothing waiting for review | — | — | —`.

| Bucket | Holds | How content gets there |
|---|---|---|
| ✅ Approved | What the user has decided | Only by the user's approval: the agent moves an item here when the user approves it in chat or writes `ok` in the Doc's Decision column; or the user edits Approved directly in the Doc |
| 🟡 For review | New agent-generated or agent-digested content the user has not confirmed: digested dictation, interview digests, merged subsession blocks, proposed updates to approved items | The agent writes here first. Every row has an FR id, the target field and action, and its source |

Rules:

- **The agent never adds or changes content in ✅ Approved without the user's approval.** New items land in 🟡 For review first. The only things the agent writes to ✅ Approved on its own are: applying an approved FR row, History rows for approved changes, recording a subtask the user just declined in Open questions & next steps (a decision they already made), the extensions at creation, and the sync marker.
- **Approval happens in chat or in the Doc.**
  - In chat: "approve FR-12", "approve all" (meaning every FR id listed in the agent's latest message), "approve FR-12 and FR-14", or an edited version. A bare "yes" to a question approves only the FR ids the agent named in that message; the agent echoes back the ids it applied.
  - In the Doc: the user writes `ok` in the Decision column → approved as written. `drop` → rejected. Edits the proposed content and writes `ok` → approved as edited. Edits the proposed content but leaves Decision `—` → the agent treats it as the user's version and asks "confirm FR-12 as edited?" in chat; it is not approved until confirmed. Deletes the row → rejected. Any other text in the Decision column (e.g. "yes", "好", "ok but…") is not a clean decision: quote it to the user in chat and confirm before acting.
- **Changing something already approved is a new proposal.** Never rewrite ✅ Approved in place. The FR row shows old → new with the evidence that caused it. On approval, apply the change and move the old wording to History. On rejection, remove the FR row; Approved stays as it was. If the user has edited the "old" wording since the row was written, rebuild the row against the current wording (or drop it and say so).
- **Two proposals for the same item** are either merged into one row or ordered: the later one shows old → new against the earlier one's outcome.
- **FR ids are global and never reused.** `FR-1`, `FR-2`, … across the whole brief and all engagements. The Doc's sync marker carries the counter (`next FR: <n>`); it is bumped the moment rows are written, not at approval. Also mirror it as `next_fr: <n>` in the pointer file when one exists. Deleting or approving a row never frees its id. If the marker is missing (legacy brief), ask the user or take the highest FR id visible anywhere in the Doc + 1 and write it into the marker.
- **Batching.** A list of related items (e.g. the first 8–15 research questions) may be one FR row listing them numbered; on approval each item becomes its own row in the target table. Keep rows readable: one idea per row unless it is a list of the same kind.
- **History records approved changes only.** Pending or rejected proposals never enter History. A History row is written when approved content is replaced or its status changes: a hypothesis status change, a concept marked `superseded`, a changed success criterion or archetype, replaced wording, and a user edit in ✅ Approved that replaces approved wording. Pure additions (filling a field for the first time, a new RQ row, a new evidence row) don't write History.
- **Digested, not verbatim.** The Doc holds structured statements (one-line ask, archetype block, RQ row). Raw dictation, chat answers, links and transcripts stay in the chat history. A For review row's `Source` names where the item came from (e.g. `dictation 2026-12-20`, `interview 2026-12-20`, `Evidence E3`), not the raw text.
- **User edits are authoritative.** Any user edit in the Doc is kept; the agent never reverts it. An edit inside ✅ Approved is approved as written; if it replaces approved wording, add a History row on the next sync and report it in What changed.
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

On approval, an `add` appends to the target field or table; `replace` swaps the named approved item; `status change` updates the named row's status column (and History). Template hints and example rows are not approved content (see §Extensions).

## Extensions added to every copy at creation

The **bundled** template (`assets/design-brief-template.docx` / `.html`) already contains the buckets, the Hypotheses table, the Evidence log and the rest of the extensions below — a brief created from it needs no inserts. A **user-supplied** template Doc (an older copy of the original Design Brief Template, set via `template.txt` or the pointer) may lack them. Insert the missing pieces into that new copy at creation — not later, and never into the template itself. Match the styling of the surrounding section. Detect what is already there by ASCII heading (or table header) and insert only what is missing.

| Where (anchor) | Insert |
|---|---|
| Right after each of the seven section headings | `✅ Approved` subheading; the section's existing fields and tables now sit under it. Skip any piece whose ASCII label is already present |
| End of each of the seven sections (before the next section heading; for Living Brief, before the closing note) | `🟡 For review` subheading + the review table `# | Proposed content or change | Field | Source | Decision`, with the empty-state row `— | Nothing waiting for review | — | — | —` |
| Existing fields and table placeholders | Keep each bold label and its grey hint; replace every bracketed placeholder with `— Not decided yet` and every example table row with one empty-state row `— | Nothing yet | …` across the table's columns. On the first approval into a field or table, the `— Not decided yet` / `— | Nothing yet` row is replaced |
| Product — inside ✅ Approved, after Unique value proposition | **My direction** — digested direction the user has set (references, sketches, "make it feel like…") |
| Design Goals — inside ✅ Approved, after the Hypotheses line and its status hint | **Hypotheses** table (detect by its `Evidence for` header, since the word "Hypotheses" already appears in the field line): ID · Hypothesis · Status · Evidence for · Evidence against · What would change our mind · Work resting on it |
| Living Brief — inside ✅ Approved, before History | **Evidence log** table: ID · Date · Finding · Source · Bears on (H/RQ) |
| Living Brief — inside ✅ Approved, after History | **Concepts & prototypes** table: ID · Name · Version · Link · Date · Tests (hypothesis / RQ id) · Status · Note |
| Living Brief — inside ✅ Approved, after Concepts & prototypes | **Decisions & stakeholders** — Who needs to read this; Known disagreements |

**Clear the template's placeholders and example rows at creation.** Approved must show decided content, not filler. One rule for every field and table: keep the bold label and its grey hint; the value is `— Not decided yet` (body fields) or one empty-state row `— | Nothing yet | …` (tables, including the review tables' `Nothing waiting for review` row). Example rows (`e.g. 40% drop off…`, `RQ1`, `H1`, `E1`, `C1`, `[hero user]`) and bracketed placeholders are replaced; the first approved item replaces the empty state.

**If the connector can't do styled inserts** (no position-based insert, or it only does replace-all / append): insert the subheadings, fields and review tables as plain paragraphs right after the anchor, with table rows as plain `|`-separated lines, and say so in the reply. The content still lands; don't skip the buckets and don't claim the styling matched.

**After creation (and after any migration), verify** on a plain-text read: 14 bucket headings (7 × Approved / For review), 7 review tables, and the 5 added fields/tables (My direction; Hypotheses table, detected by its `Evidence for` header; Evidence log; Concepts & prototypes; Decisions & stakeholders) present exactly once; no bracketed placeholder or example table row (`e.g. 40% drop off…`, `RQ1`, `H1`, `E1`, `C1`) left under any ✅ Approved. Grey hints like "(e.g. WCAG 2.2 AA)" are expected and not a failure. A partial failure is repaired by detecting each piece by its ASCII label or header and adding only what is missing.

**Legacy brief migration** (a brief copied from the template before the buckets existed, or a markdown `brief.md` from the markdown fallback):

- Content already under `✅ Approved` stays in ✅ Approved. Existing `🟡 For review` rows keep their ids.
- Old ownership-zone briefs: content that was User-owned (Original dictation, Inbox, My direction, Decisions) or confirmed by the user goes to ✅ Approved (digest the raw dictation first, with the user's yes to drop the verbatim block); unconfirmed Agent content and Shared content goes to 🟡 For review as FR rows. Remove the zone labels and the old `Last synced` fields; rewrite the marker in the new format (with `next FR`).
- Pre-bucket briefs with no zones or provenance at all: template placeholders are cleared as at creation; any filled-in content whose provenance is unknown is not assumed approved — ask the user per section ("keep as Approved, or send to For review?"), or send it to For review as FR rows by default.
- A markdown `brief.md` migrated to a Doc: `✅ Approved` and `🟡 For review` content is ported as is; pending rows keep their FR ids; `next FR` is copied from the markdown marker (or highest id + 1 if absent).

With these extensions the Doc holds every section the skill writes to. Both the bundled template assets and the markdown fallback (`design-brief-template.md`) already include them.

## Sync marker

The last line of the top callout, located by the `Last synced:` prefix. Never insert it between the title and subtitle, and never move it.

```
Last synced: 2026-12-18 · brief v4 · awaiting review: 3 · next FR: 9
```

- `brief vN` is the brief's version: start at `v1` at creation and add one on every approval batch — whether the approval came from chat or from a `ok` written in the Doc.
- `awaiting review` counts pending rows across all 🟡 For review tables: rows with an FR id whose Decision is `—` or unset. The empty-state row never counts. Recount it on every write batch.
- `next FR` is the next free FR id, bumped the moment new rows are written.
- The marker is rewritten **after** the batch's content writes, as the last write of the batch, so it doesn't claim a state the Doc isn't in yet. Proposal-only batches update the date, the count and `next FR`; approval batches bump `vN` and update the count.
- Snapshots are taken with the connector's comments flag on where available (e.g. `commentsIncluded: true`); where comments aren't exported, report comments dated after the previous `Last synced` date instead of diffing them.

**How "What changed" is produced on a Doc.** The marker says when the last sync was; it can't say what changed. Snapshots do. Keep them in `<project>/.living-brief/snapshots/<YYYY-MM-DD-HHMM>.txt` — a plain-text export of the whole Doc (`read_file_content`, or the connector's export/read tool).

- **When to snapshot:** after **every write batch** to the brief — creation, each For review batch, each approval batch, each merge. The user can leave mid-interview or mid-intake, so "the last write of the engagement" is not knowable; a snapshot after every batch is the only safe rule, and it keeps the newest snapshot identical to the agent's last known state.
- **On the next engagement:** read the Doc (with the connector's comments flag on when it has one, e.g. `commentsIncluded: true`), diff it against the newest snapshot, and report:
  - user edits in ✅ Approved (newly approved content, changed wording; History rows for replacements)
  - rows with `ok`, `drop`, or edited content in 🟡 For review (apply as §The two buckets says; an edited row with Decision `—` is confirmed with the user first)
  - new comments
  - items still waiting in 🟡 For review (count and FR ids)
  - anything the user changed that contradicts an approved hypothesis or answers an open question
  - pending old → new rows whose "old" wording no longer matches (rebuild or drop them)
- Without snapshots (no project folder) edits can't be detected: ask the user what changed and say the diff could not be computed.
- The first write of the engagement then saves a fresh snapshot like any other batch.
- **Markdown fallback:** the file itself is the source; keep a copy in `snapshots/` after every write batch so the next sync can diff it the same way.

If the connector exposes a `revisionId`, keep it in your working notes for write guards; it does not go in the marker.

## Section layout

The Doc uses the template's seven sections, each with ✅ Approved and 🟡 For review, plus the extensions above. Refer to sections by name (e.g. "Background → ✅ Approved", "Design Goals → Research questions"), never by a number. The markdown fallback (`design-brief-template.md`) uses the same seven sections and extensions.

## Concepts & prototypes

The brief does not make or store concepts and prototypes. It keeps a link to each one and tracks its versions, so the user can find any of them from the brief and see which is current. Lives under Living Brief → ✅ Approved, after History; new rows arrive as For review proposals.

One row per version:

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

- **Google Doc.** Read the doc before every write. Put a logical step in one batch. Guard the write with the `revisionId` from that read where the connector supports it (e.g. `writeControl.requiredRevisionId`); where it doesn't, re-read immediately before writing and verify after. Re-read after writing and verify before reporting. Never recreate the file.
- **Match the template's styles.** New text goes into existing styled paragraphs or table rows where possible so it inherits the style; when adding new paragraphs or rows, apply the styling listed in §The template. Docs' default font (Arial 11pt / Roboto) is not the template's body style.
- **Know your connector's limits.** Some connectors expose position-based edits and revision guards; others only coarse tools (replace-all, append, `updateGoogleDoc`). Use what is available. If the styling can't be matched with the tools at hand, say so in the reply instead of writing default-styled text and reporting success. The `google-workspace` skill's Docs reference applies when that skill is installed.
- **Markdown fallback.** Edit the file in place. Never rewrite the whole file from a summary; old wording moves to History, not the bin.
- **Language.** Labels and headings stay as in the template (English). Content is written in the user's language. Never translate the user's own words.
- **One finding, one row.** Every claim in the claims table and every evidence log row has a source link. No link, no `fact`.
- **Labels.** `fact` = has a source link. `assumption` = the user's or agent's read, stated as such. `guess` = no evidence, flagged low confidence. Subsessions' output keeps these labels verbatim.
- **History format.** `| Date | What changed | Old wording | New wording | Why / evidence |`.

## Connection gate

Before creating or opening a brief, check whether the host has a Google connection (Google Docs and/or Google Drive tools available in this conversation). **Never degrade silently.** A brief that quietly becomes a local markdown file loses the template's styles (Georgia headings, callout, shaded tables), stops syncing, and leaves the user with two copies of the truth. If the connection is missing, stop and show the gate message below **before** writing anything.

The gate has three rungs, offered in this order:

| Rung | When it applies | What the agent does | Why |
|---|---|---|---|
| 1. Create via connector | Google Drive tools are available (`create_file` / `copy_file`) | If `template.txt` (or the pointer) names a template Doc, copy it to `"<Project> — Living Brief"`. Otherwise upload `assets/design-brief-template.docx` (converted to a Google Doc) directly as the brief — or run §Setup first to create the template Doc in the user's Drive. Then continue with §Creating a brief | Fully automatic; keeps template styles |
| 2. Manual import, user clicks | Connector unavailable, only read tools, or the create/copy call fails or is refused | Give the user `assets/design-brief-template.html` (open in browser) and `assets/design-brief-template.docx` (drag into Google Drive → converts to a Google Doc) — or the owner's copy link if the user has access — and wait for the new Doc's URL | Zero dependencies; the copy is made by the user's own Google account, styling survives |
| 3. Local markdown draft | The user explicitly says no to Google (or has no Google account) | Copy `references/design-brief-template.md` to `<project>/brief.md`, write `brief: ./brief.md` in the pointer, say plainly: no template styles, no sync | Fallback only, never a default |

**The gate message.** Use this wording (translate the surrounding prose to the user's language; keep the steps and the order):

> 这份 brief 是一份 Google Doc，会带上 Design Brief Template 的全部样式（Georgia 标题、callout、带底色的表格）。当前这个对话还没有连上 Google Docs / Google Drive：
>
> - **方式 A（推荐，一次装好长期可用）**：在 Cursor 里打开 **Settings → Plugins / Connectors**（或侧边栏 **Customize → Plugins**），安装并启用 **Google Drive** 和 **Google Docs**，点 Install 并完成 Google 登录。装好后告诉我一声，我会先在你的 Drive 里建好模板，再复制出新 brief 并打开它。
> - **方式 B（不装插件，10 秒）**：把技能里的 `assets/design-brief-template.docx` 拖进 Google Drive（会自动变成 Google Doc），把新 Doc 的链接发回聊天即可。
> - **方式 C**：先出一份本地 markdown 草稿（**没有模板样式、不会同步到 Google Doc**）。需要的话回复“用本地草稿”。

Rules for the gate:

- **Offer A and B together; never pick for the user.** Rung 2 is the one that always works, so never hide it behind the plugin install.
- **Wait for the user's answer.** Do not create `brief.md`, do not render an HTML stand-in, and do not upload markdown/HTML into Drive as a substitute while waiting.
- **Never edit the template itself** — not to "fix" access, not to add buckets.
- **A connector may be present but broken** (auth expired, call fails, 403). Treat that as "unavailable": fall back to rung 2 in the same reply, and say what failed in one line.
- **Mid-engagement disconnect.** If a brief already exists as a Doc and the connection drops, see §Showing the brief (write nothing; save new material to `pending-*.md`). If the brief is a `./brief.md` fallback and a connection later appears, offer the migration (§Creating a brief).

## Creating a brief

The default brief is a new Google Doc copied from the user's Design Brief Template, so it starts with the template's styles. Run the §Connection gate first (and §Setup if the user has no template Doc yet); only rung 1 continues directly into step 1 below.

**Where the pointer lives.** `<project>/.living-brief/` is a folder: `pointer` (plain text, one `key: value` per line), `snapshots/` (the plain-text exports from §Sync marker) and any `pending-*.md`. If a legacy `.living-brief` plain file exists, move its contents into `.living-brief/pointer` first. If the session has no project folder, keep the same two keys in your working notes for the session and ask the user where to save the pointer. If the project is a git repo, add `.living-brief/` to `.gitignore` — the pointer holds private Doc URLs — and say you did.

**Install-level template.** If the skill folder has a `template.txt` holding a Doc URL (written by §Setup), use it as the template for every project. A `template:` line in the project's pointer overrides it for that project. Without either, use the bundled `assets/design-brief-template.docx`.

1. **Create the brief Doc in Drive.** In order of preference:
   - **Copy the user's template.** Use the Drive connector's copy tool — its name varies by connector (`copyFile`, `copy_file`, `files.copy`); look for the tool that copies a Drive file. Copy the file id from `template.txt` / the pointer's `template:` URL to `newName: "<Project> — Living Brief"`.
   - **No copy tool, or no template Doc yet:** upload `assets/design-brief-template.docx` with Drive `create_file` (base64 content, Word MIME type, converted to a Google Doc) named `"<Project> — Living Brief"`. If the connector only accepts text, upload `assets/design-brief-template.html` (`contentMimeType: "text/html"`, `textContent`) — headings and tables survive, some CSS may not; say so. The bundled template already contains the buckets and extensions, so nothing is inserted; just fill the callout and marker (step 3).
   - **No create/copy tool in the connector:** give the user `assets/design-brief-template.docx` to drag into Google Drive (or the copy link of their own template Doc) and wait for them to send back the new Doc's link. Never upload markdown as a substitute — that drops the template's styling.
   - **No Google connector in this host (or the call fails):** run the §Connection gate — show the gate message, wait for the user to choose. Before offering markdown, ask whether a Doc brief already exists for this project (check the pointer, or ask the user). If one does, open it, write nothing to it, and save any new material to a pending file — see §Showing the brief. Only if none exists **and** the user picks rung 3: copy `references/design-brief-template.md` to `<project>/brief.md`, and write `brief: ./brief.md` in the pointer. When the user later opens this project in a connected host, step 1 sees a `./brief.md` pointer, asks the user to confirm the migration, creates the Doc from the template, ports the content as §Extensions says, switches the pointer to the Doc, and keeps `brief.md` as a read-only archive (rename it `brief.md.migrated`).
   - Never edit the template itself.
2. **Record the pointer** in `<project>/.living-brief/pointer`:
   ```
   brief: https://docs.google.com/document/d/<newFileId>/edit
   template: <the template Doc URL used, if any>
   next_fr: 1
   ```
   Later engagements read this first instead of searching Drive.
3. **Fill only what creation needs:** the top callout (Project, Owner / date / status, and Decision / Final approver when the user has said them) and the sync marker — replace the placeholder with `Last synced: <date> · brief v1 · awaiting review: 0 · next FR: 1` as the last line of the callout. If the copy came from a user-supplied template Doc that lacks the buckets/extensions, add them per §Extensions and clear placeholders. Then run the post-creation check in §Extensions.
4. **Open the Doc in the preview** (see §Showing the brief), hand the user the link, and tell them where to type next.
5. **Save the first snapshot** to `<project>/.living-brief/snapshots/<YYYY-MM-DD-HHMM>.txt`.

## Showing the brief

The user should see the brief itself, not just hear about it. The brief is a Google Doc, so the preview is the **Doc's URL** — the styled document with its Georgia headings, callout and tables — not a markdown file and not a local copy.

**When to open.** Once per engagement, on the first write: the new Doc, the first For review batch, or the first write after re-engaging. Open it before replying to that write. Later writes in the same engagement need no second open — the Doc is already open in the user's browser and updates live; the reply links to the Doc and names the sections that changed. If the brief is a markdown fallback (`brief.md`), open that file instead.

How to open it, in order of preference for the host you are in:

1. **The host's resource opener.** If `cursor-app-control.open_resource` is available (Cursor, Grok Build), call it with the Doc URL the connector returned (`viewUrl` when present, so the right Google account opens) or `https://docs.google.com/document/d/<fileId>/edit`. It has been observed to hand the URL to the host's workbench opener. If the call fails, fall back to step 2; if it succeeds but the user says they don't see the Doc, fall back to step 2 too.
2. **The browser directly.** `open "<doc url>"` on macOS, `xdg-open` on Linux. Never substitute the local `brief.md` or a rendered HTML copy for the Doc when the Doc exists.
3. **The link only.** If neither works (headless session, no GUI), give the clickable Doc URL and say plainly that the preview could not be opened.

Rules:

- **Google Doc first.** A markdown file is shown in the preview only when the brief itself is `brief.md` (new brief, no Google connector). When a brief is a Google Doc, opening a local markdown or HTML render instead is wrong — it loses the template styles and can drift from the Doc.
- **A Doc brief exists but this host has no Google connector:** open the Doc URL in the preview, tell the user this host can't reach Google Docs, and never create a `brief.md` beside an existing Doc. Write nothing to the Doc. If the user gave new material (dictation, links) in this session, don't lose it: save it verbatim to `<project>/.living-brief/pending-<YYYY-MM-DD-HHMM>.md` and tell the user it will be digested into 🟡 For review on the next sync from a connected host. On that sync (step 1), after the What changed report is built from the snapshot diff, read each pending file, digest it into For review rows in the matching sections, delete the pending files, and snapshot.
- **The preview is the user's view, not the agent's editor.** It changes nothing about the two buckets, the sync marker, or the approval rule — writes still go through the Docs/Drive connector, never through the preview.
- Do not paste the whole brief into chat to compensate. The chat reply is the short "what changed" note; the preview carries the document.
- If the user edits the Doc in the preview, those edits are theirs and authoritative. On the next sync, report them in "What changed" and apply them as §The two buckets says; never revert them.
- After opening, say where it is in one line (e.g. "已打开 [<Project> — Living Brief](<doc url>)，新内容在 🟡 For review 里") so the user knows to look.
- If opening the Doc fails (not signed in, permission denied), say so and give the link; do not silently switch to a local markdown preview.
