# Subsession protocol

A subsession is a clean, one-shot thread for one sub-task. It gets one question and the minimum context to answer it. It returns one block. It never sees the conversation, the full brief, or another subsession's work.

## Sub-task types

| Type | Use it for | Returns |
|---|---|---|
| Research | Desk research, competitor scan, literature, community voices, user research | Finding block |
| Concept or prototype | Making something the user can react to, tied to a hypothesis or question | Concept block |
| Brainstorm | Opening up directions, only when the user asked for one or is clearly stuck | Idea block |
| Specific question | Any focused side thread that would pull the main conversation off course | Finding block |

## When to spawn one

Only after the user has explicitly approved the proposed subtask. One approved task = one subsession. Never bundle two questions into one subsession; never spawn one without approval. The rule is the same for all four types.

## Input packet

The packet is the subsession's entire world. Build it from the brief, not from the conversation.

```markdown
# Task: <RQ id> — <question, one sentence>

## Type
<research / concept or prototype / brainstorm / specific question>

## What we already know (from the brief)
- <3–6 bullets copied verbatim from the brief, each with its label fact/assumption/guess and source>

## What we believe (to test, not to confirm)
- <the hypothesis or hypotheses this question bears on, with id>

## What would change the decision
- <the specific decision or belief this answer informs>

## Route (research only)
<desk research / competitor scan / literature / community voices / user research>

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

## Merge rules (main session)

1. Review every block before writing. Drop or relabel anything unsourced.
2. Append the block, with its source links, to **Evidence log** (section 12) of the brief.
3. Update the **Research questions** table: `in progress` → `answered` with a link, or leave `open` with a note on what was missing.
4. For each "What this changes": check the hypothesis. If status would change, show the user old → new and which stories or success criteria rest on it. Only write after accept or edit. Move old wording to History.
5. If two blocks disagree, keep both, mark the hypothesis `contested`, and add the disagreement to open questions.
6. Never merge a subsession's opinion about what to build next; that belongs in the "Ask what's next" step with the user.
7. For a concept block: open the link and confirm it works, then add one row to **Concepts & prototypes** (section 14) with its version. A revision gets a new row marked `current`; mark the earlier row `superseded` and keep it. See `doc-protocol.md` §Concepts & prototypes.
8. For an idea block: write nothing into the brief as a belief. Show the directions to the user. The ones they pick up become research questions or candidate hypotheses labeled `guess`; a direction they commit to is theirs to write in My direction or Decisions.
