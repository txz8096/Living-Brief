# Subsession protocol

A subsession is a clean, one-shot thread for one sub-task. It gets one question and the minimum context to answer it. It returns one block. It never sees the conversation, the full brief, or another subsession's work.

## Sub-task types

| Type | Use it for | Returns |
|---|---|---|
| Research | Desk research, market research, competitor scan, literature, community voices, user research | Finding block |
| Concept or prototype | Making something the user can react to, tied to a hypothesis or question | Concept block |
| Brainstorm | Opening up directions, only when the user asked for one or is clearly stuck | Idea block |
| Specific question | Any focused side thread that would pull the main conversation off course | Finding block |

## When to spawn one

Only after the user has explicitly approved the proposed subtask. One approved task = one subsession. Never bundle two questions into one subsession; never spawn one without approval. The rule is the same for all four types.

## Input packet

The packet is the subsession's entire world. Build it from the brief's Approved content, not from the conversation.

```markdown
# Task: <RQ id> — <question, one sentence>

## Type
<research / concept or prototype / brainstorm / specific question>

## What we already know (from the brief)
- <3–6 bullets copied verbatim from Approved, each with its label fact/assumption/guess and source>

## What we believe (to test, not to confirm)
- <the approved hypothesis or hypotheses this question bears on, with id>

## What would change the decision
- <the specific decision or belief this answer informs>

## Route (research only)
<desk research / competitor scan / market research / literature / community voices / user research>
Use this as the primary route. Also use any other available means that can answer the question (web search, product and pricing pages, app stores, papers, public docs, community threads). If the first route is thin, try another and say what you tried.

## Where to put what you make (concept or prototype only)
<the folder, file or tool to create it in; the version number to use; the earlier version's link if this revises one>

## Constraints
- Sources: <where to look; where not to look>
- Recency: <e.g. last 18 months, or no limit>
- Time box: <quick pass / deeper pass>
- Do not: ask the user questions, edit the brief, assume facts not sourced. A concept or prototype sub-task creates files only in the place named above.

## Output format
Return exactly one block of the kind your type calls for (below). A finding block has 5–10 findings max, each with a source link.
```

## Finding block

```markdown
## <RQ id> — <question>

### Findings
| # | Claim | Label | Source | Confidence | Notes |
|---|---|---|---|---|---|
| 1 | <one sentence> | fact / assumption / guess | <link> | high / medium / low | <one line> |

### What this changes
- Hypothesis <id>: <supports / weakens / contradicts / no effect> — <one sentence why>

### What I could not answer
- <gap or dead end, one line>

### What surprised me
- <one line, optional>
```

## Concept block

```markdown
## <concept id> — <name> — <version>

- Link: <where it lives>
- Tests: <hypothesis or RQ id> — <one sentence on what the user should be able to judge>
- What to look at: <2–4 bullets: the parts that carry the idea>
- What is faked or left out: <one line each>
- Changed since <previous version>: <one line each, or "first version">
```

A concept block makes no claims about users. Anything it assumed about them is listed under "What is faked or left out".

## Idea block

```markdown
## Brainstorm — <prompt, one sentence>

| # | Direction | Why it might work | What we would need to learn first |
|---|---|---|---|
| 1 | <one sentence> | <one line> | <one line> |
```

6–10 directions. Every direction is a `guess`. Do not rank them as recommendations and do not present any as what users want.

Rules for the subsession (finding blocks):

- `fact` requires a working link to the source. No link → `assumption` or `guess`, never `fact`.
- Quote community voices and user words verbatim with a link; do not paraphrase into a generic claim.
- Do not write "users want X" from one post. State the count ("3 of 7 posts"), the context, and the source.
- If the sources are thin or contradictory, say so in "What I could not answer" rather than filling the gap.
- Stop at the time box. A partial block with honest gaps beats a padded one.
- Use every available means that can answer the question. Do not stop at the first source type if another public source would close the gap.
- User research that needs real people: return an interview plan and the remaining unknown. Do not invent interview quotes.

## Merge rules (main session)

Nothing from a subsession goes straight into Approved. Each block becomes For review rows; only the user's approval moves them into Approved (`references/brief-protocol.md` §The two buckets).

1. Review every block before writing. Drop or relabel anything unsourced.
2. Propose the block's findings as rows in **Logs → For review** targeting Evidence log: one row per finding (`FR-n · Evidence E-n: <finding> (<link>, bears on H2) · Logs → Evidence log · add · research block · —`).
3. Propose the **Design Goals → For review** rows: for the research question, a row targeting Research questions with status `open` → `answered` and the answer link (or leave `open` with a note on what was missing); for anything the findings bear on, a row targeting the hypothesis.
4. For each "What this changes": if an approved hypothesis's status would change, the proposal row shows old → new and which success criteria or work rested on it (`FR-n · H2: open → contested. Evidence against: E3. · Design Goals → Hypotheses · status change · evidence E3 · —`). Only on approval is the status rewritten in Approved and the old wording moved to **Logs → Approved → History**.
5. If two blocks disagree, propose both, mark the hypothesis `contested` in the proposal, and propose the disagreement as an open question (Open Questions → For review, targeting Open questions).
6. Never merge a subsession's opinion about what to build next; that belongs in **Generate next steps** with the user (`references/next-steps.md`).
7. For a concept block: open the link and confirm it works, then propose one row for **Logs → For review** targeting Concepts & prototypes, with its version. On approval it is added to Approved: a revision gets a new row marked `current`; the earlier row is marked `superseded` and kept. See `references/brief-protocol.md` §Concepts & prototypes.
8. For an idea block: write nothing into the brief as a belief. Show the directions to the user in chat. The ones they pick up become For review rows for research questions or candidate hypotheses labeled `guess`; a direction they commit to is a For review row for Product → My direction.
9. Writing the For review rows bumps the marker's `next FR` (mirror it in the pointer's `next_fr`). Then rebuild the review page (`tools/build_review.py --project <project>`), show the FR ids in chat and ask for approval; apply approvals as in `SKILL.md` step 2 (move approved items into the matching Approved field or table per each row's `Field` action, delete the FR rows, bump the marker's `vN`). Update the sync marker count, run `--check`, and snapshot.
