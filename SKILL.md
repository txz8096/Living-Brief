---
name: living-brief
description: A designer's brief, not a spec — a living document about who you're building for, kept alive across sessions. Use whenever the user types "living brief" (or says "let's do a living brief", "update my living brief", "living brief this idea"), wants to turn a rough idea or dictation into a brief that grows, or comes back to an existing brief with new notes, links, or inspiration. Runs a seven-step loop — sync, intake, interview, propose sub-tasks, spawn clean subsessions, merge, ask what's next — against one persistent document (Google Doc or local markdown). Sub-tasks cover research, concepts and prototypes, brainstorms, and any specific side question; the brief keeps their findings, links and versions.
---

# Living Brief

A brief answers "who are we building for, what problem are we solving, what do we believe, and how do we know?" It never closes. This skill runs one **engagement** per trigger of `living brief`, against one persistent document.

Three things, three jobs:

| Layer | Job | Holds |
|---|---|---|
| Conversation | Dictation, interview, clarification, permission | Volatile. Never the source of truth. |
| The brief (Google Doc / markdown) | Shared memory both sides edit | Persistent. The only source of truth. |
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

## Non-negotiables

1. **"Yes" approves the brief, never the build.** Answering questions writes to the document and starts nothing. A concept or prototype is made only as a sub-task the user approved, lives outside the brief, and comes back as a link and a version. Implementation plans and the product build route elsewhere.
2. **No subsession without explicit permission.** Propose, wait, then create. Never create one speculatively. This holds for every sub-task type.
3. **Sync before you ask.** Read the brief first; report what changed before asking anything. Never re-ask what the brief already answers.
4. **Never present an invented user as fact.** Every claim is `fact` (with source), `assumption`, or `guess`. Gaps become open questions.
5. **Nothing is silently overwritten.** Superseded wording moves to History with what replaced it and why.
6. **Subsessions stay clean.** Each gets only an input packet (see `references/subsession-protocol.md`), never the conversation.

## The engagement loop

Run these in order. Every trigger of `living brief` restarts at step 1.

### 1. Locate and sync

Find the brief: a Google Doc link the user gave, a `brief.md` in the project, or ask which. If none exists, start at `references/doc-protocol.md` §Creating a brief.

Read the whole brief. Compare against the sync marker at the top (last synced revision / date). Produce a short **What changed** report:

- New or edited entries in user-owned zones (Seed, Inbox, My direction, pasted notes)
- New links or comments
- Anything the user changed that contradicts an existing hypothesis or answers an open question

Lead with this report. Do not open with your own findings.

### 2. Intake — dictation or new material

If the brief is new, or the user arrived with a fresh idea, ask them to dictate or dump for 2–4 minutes: what they're building, who it's for, what triggered it, links they already have. Do not interrupt. Let it run.

When they stop:

- Keep the **raw transcript verbatim** under "Original dictation" in the Seed section. It is the user's own words, a primary source.
- Structure it into: seed facts, a first list of **research questions** (8–15, open and directional — questions, not answers), candidate archetypes, and anything that sounds like a belief worth testing as a hypothesis.
- Show the structured version and ask for one confirmation ("anything I got wrong or dropped?"). The user's confirmation is what promotes it into the brief.

If the user came back with new inspiration or links instead, write them into the **Inbox** zone as-is first, then classify each item: new research question, new archetype, contradicts a hypothesis, new constraint, or just context. Show the classification.

### 3. Interview

Ask only what the brief does not already answer and what would change the work. One question at a time. Push back on vague answers ("busy professionals" is not an archetype until you say what they do differently). Alternate modes as the brief demands — grill when a lot is unknown, get out of the way when the user is flowing and volunteering direction.

The interview is the default way of working with the user. Do not switch to brainstorming on your own. If the user asks for a brainstorm, or is clearly stuck on directions, propose it as a sub-task in step 4.

Full rules and the question bank: `references/interview-and-intake.md`.

### 4. Propose subtasks

Before doing any research, concept work or brainstorming yourself, look at the open research questions and what the user asked for, and propose **2–3 candidate subtasks**, ranked by how much the result would change the current decision. Never more than 3. Any of the four types can be proposed; propose a brainstorm only under the rule in step 3. Present each as:

- **Type:** research / concept or prototype / brainstorm / specific question
- **Question it answers:** RQ id + text. For a concept or prototype, the hypothesis or question it lets the user test.
- **Route** (research only): desk research / competitor scan / literature / community voices / user research
- **What changes if we learn X:** the hypothesis, story, or decision this informs
- **Expected output:** what the block will contain (e.g. "5–8 sourced findings, one comparison table", "one clickable prototype, v1, with a link", "6–10 directions, grouped")
- **Cost hint:** quick pass vs. deeper pass

Then **stop and ask for permission.** The user may approve all, pick some, edit a question, or decline. Only approved tasks move forward. A declined task stays in the brief as an open question with a note.

### 5. Spawn clean subsessions

For each approved task, build an **input packet** (schema in `references/subsession-protocol.md`) and launch a subsession with only that packet. Do not pass the conversation, the full brief, or other subsessions' outputs.

Each subsession returns exactly one block, by type:

- **Finding block** (research, specific question): sourced claims labeled `fact` / `assumption` / `guess`, each with a link, plus what it could not answer and what surprised it.
- **Concept block** (concept or prototype): the link to what it made, a version, what it is meant to test, and what to look at.
- **Idea block** (brainstorm): a set of directions, every one labeled `guess`, with the questions each would raise.

Subsessions never edit the brief and never ask the user questions.

### 6. Merge

The main session reviews each returned block before writing anything:

- Drop or flag unsourced claims; never let a `guess` enter as `fact`.
- Write findings into **agent-owned zones** only (Research questions, Hypotheses, Evidence log, What we know / assume / don't know, Concepts & prototypes, History).
- Update the RQ table: status (`open` / `in progress` / `answered`) and the answer link.
- For a concept block, add a row to **Concepts & prototypes**: name, version, link, date, and the hypothesis or question it tests. A new version of the same concept gets a new row marked `current`; the earlier row stays and is marked `superseded`. Never delete or overwrite a version's link.
- For an idea block, nothing enters the brief as a belief. Show the directions to the user. The ones they pick up become new research questions or candidate hypotheses (labeled `guess`); a direction they commit to is theirs to write in My direction or Decisions.
- If a finding supports, weakens, or contradicts a hypothesis, show the **diff**: which hypothesis changed status, and which user stories or success criteria were resting on it. Ask the user to accept or edit before rewriting them. Move old wording to History.
- If two subsessions disagree, keep both, mark the hypothesis `contested`, and record the disagreement as an open question.
- Move the sync marker forward.

Never touch user-owned zones except to add a suggestion or comment.

### 7. Ask what's next

After merging, check the gate: is there enough to inform **the decision this brief informs**? If yes, say so plainly and ask what the user wants to do next — not "shall I keep researching?" The options are theirs: stop, dig into one contested hypothesis, add a new archetype, run a deeper pass, or take the brief somewhere else. If not yet, name the single biggest remaining unknown and offer the next 1–2 candidate subtasks (back to step 4, permission gate again).

## Re-engagement

The user will come back days later with a new note, a link, a conversation they had, or a new idea. The trigger is the same: `living brief`. The loop is the same, starting at step 1. The only difference is that **What changed** now carries the weight: report the user's edits, classify the new material, then interview only on the delta and propose new subtasks only if the delta opened something.

## Files

- `references/doc-protocol.md` — brief structure, ownership zones, sync marker, concept links and versions, writing rules for Google Docs and local markdown.
- `references/subsession-protocol.md` — sub-task types, input packet and block schemas, what subsessions may and may not do, merge rules.
- `references/interview-and-intake.md` — dictation intake, question bank, pushback patterns, hypothesis wording.
- `references/design-brief-template.md` — the blank brief every new project starts from.

## What this skill does not do

- It is not a spec generator and does not build the product. Concepts and prototypes are made only as approved sub-tasks; the brief keeps their links and versions.
- It does not interview the user about what the brief already answers.
- It does not brainstorm by default; the interview comes first.
- It does not replace research; it routes it and keeps it sourced.
- It does not let subsessions write to the brief or talk to the user.
