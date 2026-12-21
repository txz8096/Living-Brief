---
name: living-brief
description: A designer's brief, not a spec — a living document about who you're building for, kept alive across sessions. Use whenever the user types "living brief" (or says "let's do a living brief", "update my living brief", "living brief this idea"), wants to turn a rough idea or dictation into a brief that grows, or comes back to an existing brief with new notes, links, or inspiration. On first use it checks that Google Drive + Google Docs are connected, creates the user's own styled Google Docs Design Brief Template from the bundled asset in their Drive, then runs a seven-step loop — sync, intake, interview, propose sub-tasks, spawn clean subsessions, merge, ask what's next — against one persistent Google Doc copied from that template, opened in the preview on the first write of each engagement. Each section of the brief has two buckets — ✅ Approved (decided) and 🟡 For review (new agent content waiting for the user's decision). Local markdown only for a brand-new brief in a host with no Google connector, with the user's yes. Sub-tasks cover research, concepts and prototypes, brainstorms, and any specific side question; the brief keeps their findings, links and versions.
---

# Living Brief

A brief answers "who are we building for, what problem are we solving, what do we believe, and how do we know?" It never closes. This skill runs one **engagement** per trigger of `living brief`, against one persistent document.

Three things, three jobs:

| Layer | Job | Holds |
|---|---|---|
| Conversation | Dictation, interview, clarification, permission | Volatile. Never the source of truth. Raw words stay here. |
| The brief (Google Doc copied from the Design Brief Template; markdown only as fallback) | Shared memory both sides edit | Persistent. The only source of truth. Digested, structured content only. |
| Subsessions | Clean, one-shot sub-task threads | Disposable. Read one packet, return one block. |

The main session is the **orchestrator and sole writer** of the brief. Subsessions never write to the brief and never talk to the user.

The main session's own work is the interview. Anything that branches away from it runs as a sub-task in its own subsession. Four types:

| Type | Use it for | Returns |
|---|---|---|
| **Research** | Desk research, competitor scan, literature, community voices, user research | Finding block |
| **Concept or prototype** | Making something the user can react to | Concept block: a link and a version |
| **Brainstorm** | Opening up directions. Only when the user asks for one or is clearly stuck; the interview is the default | Idea block |
| **Specific question** | Any focused side thread that would pull the main conversation off course | Finding block |

The brief is not where concepts and prototypes are made or stored. It holds the **link and version** of each one, so the user can find them again and see which is current.

## How the brief is organised: two buckets per section

Every section of the brief (Background, Product, Users, Market, Design Goals, Constraints & Risks, Living Brief) has two subheadings:

- **✅ Approved** — what the user has decided: content they approved in chat, content decided in earlier conversations, content they edited or moved here in the Doc.
- **🟡 For review** — new agent-generated content waiting for the user's decision. One row per item: `# | Proposed content or change | Field | Source | Decision` (FR-1, FR-2, …; global ids, never reused). The user writes `ok` or `drop` in the Decision column.

So the user can always see, inside any section: what was decided before, and what the agent has newly generated and wants them to review.

Rules (full detail in `references/doc-protocol.md` §The two buckets):

- **The agent never adds or changes content in ✅ Approved without the user's approval.** Every new or digested item goes into the section's 🟡 For review table first. Only the user's approval moves it to ✅ Approved (plus the mechanical writes: applying approved rows, History rows, recording a just-declined subtask in Open questions & next steps, creation-time setup, the sync marker).
- **Approval happens in chat or in the Doc.** In chat: "approve FR-2", "approve all" (the FR ids the agent just listed), or an edited version. A bare "yes" approves only the ids named in that message; echo back what you applied. In the Doc: the user writes `ok` (approve as written or as edited) or `drop` in the Decision column; editing a row without `ok` is the user's version, confirmed with them first. A user edit in the Doc is authoritative; the agent never reverts it.
- **Changing something already approved is a new proposal.** Never rewrite ✅ Approved in place. A For review row shows old → new with the evidence. On approval, apply it and move the old wording to History. History records approved changes only.
- **Digested, not verbatim.** The Doc holds structured statements. Raw dictation, interview answers, links and transcripts stay in the chat history; a For review row's `Source` names where it came from, not the raw text.

## Non-negotiables

1. **"Yes" approves the brief, never the build.** Answering questions or approving a For review item writes to the document and starts nothing. A concept or prototype is made only as a sub-task the user approved, lives outside the brief, and comes back as a link and a version. Implementation plans and the product build route elsewhere.
2. **No subsession without explicit permission.** Propose, wait, then create. Never create one speculatively. This holds for every sub-task type.
3. **Sync before you ask.** Read the brief first; report what changed before asking anything. Never re-ask what the brief already answers.
4. **Never present an invented user as fact.** Every claim is `fact` (with source), `assumption`, or `guess`. Gaps become open questions.
5. **Nothing is silently overwritten.** ✅ Approved changes only through a For review proposal the user approved. Superseded wording moves to History with what replaced it and why.
6. **Subsessions stay clean.** Each gets only an input packet (see `references/subsession-protocol.md`), never the conversation.
7. **Open the brief in the preview on the first write of every engagement.** The brief is the shared memory, so the user must see it, not just be told its path. When the main session first writes to the brief in an engagement — creating it, adding the first For review rows, or recording an approval — open the brief itself in the user's preview before replying (see `references/doc-protocol.md` §Showing the brief). The brief is a Google Doc copied from the Design Brief Template, so the preview is that Doc's URL with its styles, not a markdown file. Later writes in the same engagement need no second open: the Doc is already open and updates live; link to it and name the sections that changed. The chat reply points at what changed; it does not replace the document.
8. **The brief is a Google Doc, not a markdown file.** The styled Design Brief Template ships inside this skill (`assets/design-brief-template.docx`, plus `.html` for viewing/manual import; see `references/doc-protocol.md` §The template). Every new brief is a Google Doc created from it — copied from the user's own template Doc when one exists (`template.txt` or the pointer), otherwise uploaded from the bundled asset — so the user gets the template's styling. Never edit the template or the bundled asset in place. **When the host has no Google connection, stop and show the connection gate** (`references/doc-protocol.md` §Connection gate): offer the plugin install (rung 1) and manual import of the bundled template (rung 2), wait for the user's answer, and never degrade silently. Local markdown is allowed only for a brand-new brief, only if the user explicitly picks the markdown fallback (rung 3), and never as a rendered HTML stand-in. If a Doc brief already exists but this host can't reach Google Docs, open the Doc, write nothing to it, say so, and save any new material to a pending file for the next connected sync (`references/doc-protocol.md` §Showing the brief) — never create a `brief.md` beside an existing Doc.
9. **Connect Google Docs before the first brief.** On the first run in a host — no `template.txt` in the skill folder and no `brief:` in any pointer — run **Setup** (`references/setup.md`): check for the Google Drive + Google Docs tools, ask the user to connect them if missing, then create their template Doc `Design Brief Template — Living Brief` in their Drive from `assets/design-brief-template.docx` and save its URL in `template.txt`. Do not ask for dictation before this is resolved (or the user explicitly chooses manual import or the markdown fallback).

## Setup — first run after install

When the skill has no `template.txt` and no project pointer names a brief, do this **before** step 1. Per-host steps and troubleshooting: `references/setup.md`.

1. **Check the connectors.** Look for Drive tools (`create_file`, `copy_file`, `search`, `read_file_content`) and Docs tools (`read_doc`, `update_doc`). Tool names vary by host; load deferred tools first.
2. **Not connected → ask the user to connect Google Drive and Google Docs**, with this host's steps (Cursor: Settings → Plugins / `/add-plugin google-drive` + `/add-plugin google-docs`; Claude Code: the `google-workspace` connectors; other hosts: Connectors/Integrations). Wait for confirmation. Do not silently switch to markdown.
3. **Connected → create the user's template Doc** in their Drive: Drive `create_file` with `assets/design-brief-template.docx` (base64, Word MIME type) converted to a Google Doc, named `Design Brief Template — Living Brief`. If the connector only accepts text, use `assets/design-brief-template.html` (`textContent`, `contentMimeType: "text/html"`) and say styling may be lighter. Verify with a plain-text read: 14 bucket headings, 14 tables, the added fields/tables once, no example rows, only `[YYYY-MM-DD]` left as a placeholder. Save its URL as `template: <url>` in `<skill folder>/template.txt` (or `~/.living-brief/template.txt` if read-only). Tell the user in one line that their template is in Drive and every brief will be copied from it.
4. **No upload path:** have the user drag `assets/design-brief-template.docx` into Google Drive (or open `assets/design-brief-template.html` and import it), send back the Doc link, and save it in `template.txt`. A user who already has a template Doc gives its link instead.
5. Continue to step 1.

## The engagement loop

Run these in order. Every trigger of `living brief` restarts at step 1 (after Setup on the first run in a host).

### 1. Locate and sync

The brief is a Google Doc copied from the user's Design Brief Template (`references/doc-protocol.md` §The template). Find it, in order: the URL in `<project>/.living-brief/pointer`; the Google Doc link the user gave; a Drive search for `<Project> — Living Brief`, confirming the match with the user when more than one result fits (never pick the template itself). If this is the first run in the host, run **Setup** above first. A brand-new brief with no Google connector in the host **runs the connection gate first** (`references/doc-protocol.md` §Connection gate): offer the plugin install and manual import of the bundled template, and only fall back to markdown if the user explicitly picks it — never silently. If none exists, start at `references/doc-protocol.md` §Creating a brief.

If the pointer says `brief: ./brief.md` and this host has Google Docs connected, offer the migration (`references/doc-protocol.md` §Creating a brief).

Read the whole brief (with the connector's comments flag on when it has one). **First** diff it against the last snapshot and the sync marker and produce a short **What changed** report (how, in `references/doc-protocol.md` §Sync marker):

- Items the user approved in the Doc (`ok`), edited, or dropped (`drop`); edits in ✅ Approved (with History rows for replaced wording)
- Rows edited in 🟡 For review without a Decision: confirm with the user before approving
- New comments
- Items still waiting in 🟡 For review (count and FR ids)
- Anything the user changed that contradicts an approved hypothesis or answers an open question

Lead with this report. Do not open with your own findings. Apply the approvals, edits and drops the Doc shows (same rules as step 2). **After** the report is built — so pending writes can't hide the user's edits from the diff — if `<project>/.living-brief/` holds `pending-*.md` files, read each one, digest it into For review rows in the matching sections, verify, delete the pending files, and snapshot. Mention in the report that the pending material was added.

### 2. Intake — dictation or new material

If the brief is new, or the user arrived with a fresh idea, ask them to dictate or dump for 2–4 minutes: what they're building, who it's for, what triggered it, links they already have. Do not interrupt. Let it run.

When they stop:

- Do **not** paste the raw transcript into the brief. The raw words stay in the chat history. Digest them into structured statements: the ask in one sentence, the problem in one sentence, why now, seed facts and links, candidate archetypes, 8–15 open research questions, and candidate hypotheses worded so they can be proven wrong.
- Write the digested items into the matching sections' 🟡 For review tables as FR rows — never directly into ✅ Approved. If this is the first write of the engagement, open the brief in the preview (`references/doc-protocol.md` §Showing the brief) — the Doc's URL — before replying, so the user sees the proposals land in the styled Doc.
- In chat, list the FR ids with a one-line summary and ask the user to review: approve all, approve some, edit, or reject ("approve FR-1, FR-3; FR-2 should say…; drop FR-5"). The user may also review directly in the Doc.
- On their response, apply the approvals: for each approved FR row, write the item into the matching field or table in ✅ Approved as its `Field` action says (`add` appends; `replace` swaps the named item; `status change` updates the row's status and writes History), apply edits as the user gave them, write History rows for replaced approved wording, delete the FR rows (approved and rejected alike). Leave undecided items in 🟡 For review. `next FR` in the sync marker was already bumped when the rows were written (mirror it in the pointer); update the marker (`vN`, count), verify, snapshot, and link to the Doc naming the sections that changed (no second open in the same engagement).

If the user came back with new inspiration or links instead, digest them into FR rows in the matching sections (Background for context, Design Goals for new questions or hypotheses, Users for archetypes, Constraints & Risks for constraints, and so on), open the preview if this is the first write of the engagement, and ask for review in chat. Save a snapshot after the write batch — `references/doc-protocol.md` §Sync marker.

### 3. Interview

Ask only what the brief does not already answer and what would change the work. One question at a time. Push back on vague answers ("busy professionals" is not an archetype until you say what they do differently). Alternate modes as the brief demands — grill when a lot is unknown, get out of the way when the user is flowing and volunteering direction.

The interview is the default way of working with the user. Do not switch to brainstorming on your own. If the user asks for a brainstorm, or is clearly stuck on directions, propose it as a sub-task in step 4.

Interview answers are digested into For review rows in the matching sections (one batch per few answers, not one write per sentence). When the user says "yes" to a question, it approves only the FR ids you named in that message; apply them as in step 2 and echo the ids you applied.

Full rules and the question bank: `references/interview-and-intake.md`.

### 4. Propose subtasks

Before doing any research, concept work or brainstorming yourself, look at the open research questions (approved ones — if the RQ you want to act on is still in For review, ask the user to approve it first) and what the user asked for, and propose **2–3 candidate subtasks**, ranked by how much the result would change the current decision. Never more than 3. Any of the four types can be proposed; propose a brainstorm only under the rule in step 3. Present each as:

- **Type:** research / concept or prototype / brainstorm / specific question
- **Question it answers:** RQ id + text. For a concept or prototype, the hypothesis or question it lets the user test.
- **Route** (research only): desk research / competitor scan / literature / community voices / user research
- **What changes if we learn X:** the hypothesis, story, or decision this informs
- **Expected output:** what the block will contain (e.g. "5–8 sourced findings, one comparison table", "one clickable prototype, v1, with a link", "6–10 directions, grouped")
- **Cost hint:** quick pass vs. deeper pass

Then **stop and ask for permission.** The user may approve all, pick some, edit a question, or decline. Only approved tasks move forward. A declined task is recorded directly in Living Brief → ✅ Approved → Open questions & next steps as a closed item with a note that the user declined it (the user already made that decision; it is not re-proposed for approval).

### 5. Spawn clean subsessions

For each approved task, build an **input packet** (schema in `references/subsession-protocol.md`) and launch a subsession with only that packet. Do not pass the conversation, the full brief, or other subsessions' outputs.

Each subsession returns exactly one block, by type:

- **Finding block** (research, specific question): sourced claims labeled `fact` / `assumption` / `guess`, each with a link, plus what it could not answer and what surprised it.
- **Concept block** (concept or prototype): the link to what it made, a version, what it is meant to test, and what to look at.
- **Idea block** (brainstorm): a set of directions, every one labeled `guess`, with the questions each would raise.

Subsessions never edit the brief and never ask the user questions.

### 6. Merge

The main session reviews each returned block before writing anything. Nothing from a subsession goes straight into ✅ Approved — it becomes For review proposals.

- Drop or flag unsourced claims; never let a `guess` enter as `fact`.
- Write the block into the matching sections' 🟡 For review tables as FR rows: Evidence log (Living Brief), Research questions and Hypotheses (Design Goals), claims (Market), Concepts & prototypes (Living Brief), open questions (Living Brief).
- For a concept block, the proposal is a new row for **Concepts & prototypes**: name, version, link, date, and the hypothesis or question it tests. A new version of the same concept gets a new row marked `current`; the earlier row stays and is marked `superseded`. Never delete or overwrite a version's link.
- For an idea block, nothing enters the brief as a belief. Show the directions to the user in chat. The ones they pick up become For review rows for research questions or candidate hypotheses (labeled `guess`); a direction they commit to is a For review row for Product → My direction.
- If a finding supports, weakens, or contradicts an approved hypothesis, the proposal row shows **old → new**: which hypothesis changes status, and which success criteria or work rested on it. Approved wording is never rewritten until the user accepts; then the old wording moves to History.
- If two subsessions disagree, propose both, mark the hypothesis `contested` in the proposal, and record the disagreement as a proposed open question.
- Show the user the FR ids in chat (or say where they are in the Doc) and ask for approval. Apply approvals as in step 2.
- Rewrite the sync marker (date, `awaiting review` count, `next FR`) as the last write of the proposal batch, then save a snapshot (`references/doc-protocol.md` §Sync marker). Approval batches later bump `vN` and snapshot again.
- Re-read the brief to verify. If this merge was the first write of the engagement, open the preview (`references/doc-protocol.md` §Showing the brief) before sending the summary; otherwise link to the Doc and name the sections that changed.

Never add or change content in ✅ Approved without the user's approval. Never delete a user edit in either bucket.

### 7. Ask what's next

After merging, check the gate: is there enough to inform **the decision this brief informs**? If yes, say so plainly and ask what the user wants to do next — not "shall I keep researching?" The options are theirs: stop, dig into one contested hypothesis, add a new archetype, run a deeper pass, or take the brief somewhere else. If not yet, name the single biggest remaining unknown and offer the next 1–2 candidate subtasks (back to step 4, permission gate again).

## Re-engagement

The user will come back days later with a new note, a link, a conversation they had, or a new idea. The trigger is the same: `living brief`. The loop is the same, starting at step 1. The only difference is that **What changed** now carries the weight: report what the user approved or edited, digest the new material into For review rows, then interview only on the delta and propose new subtasks only if the delta opened something.

## Files

- `references/doc-protocol.md` — the template and bundled assets, setup, the connection gate (three rungs when Google is not connected), the two buckets (✅ Approved / 🟡 For review), the extensions added at creation, sync marker and snapshots, concept links and versions, writing rules for Google Docs and local markdown, creating a brief, and how to show the brief in the preview.
- `references/setup.md` — first-run setup: checking for Google Drive/Docs connectors per host, asking the user to connect them, creating their template Doc in Drive, and troubleshooting.
- `references/subsession-protocol.md` — sub-task types, input packet and block schemas, what subsessions may and may not do, merge rules.
- `references/interview-and-intake.md` — dictation intake, question bank, pushback patterns, hypothesis wording.
- `references/design-brief-template.md` — the markdown fallback and structure reference for the Design Brief Template.
- `assets/design-brief-template.docx` — the styled Design Brief Template (Word file; Drive converts it to a Google Doc). `assets/design-brief-template.html` — the same template as self-contained HTML for viewing or manual import. `tools/build_template.py` rebuilds both.

## What this skill does not do

- It is not a spec generator and does not build the product. Concepts and prototypes are made only as approved sub-tasks; the brief keeps their links and versions.
- It does not interview the user about what the brief already answers.
- It does not brainstorm by default; the interview comes first.
- It does not replace research; it routes it and keeps it sourced.
- It does not let subsessions write to the brief or talk to the user.
- It does not paste raw dictation or transcripts into the brief; the Doc holds digested, structured content.
