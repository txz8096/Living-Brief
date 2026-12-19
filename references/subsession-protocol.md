# Subsession protocol

A subsession is a clean, one-shot research thread. It gets one question and the minimum context to answer it. It returns one finding block. It never sees the conversation, the full brief, or another subsession's work.

## When to spawn one

Only after the user has explicitly approved the proposed subtask. One approved task = one subsession. Never bundle two questions into one subsession; never spawn one without approval.

## Input packet

The packet is the subsession's entire world. Build it from the brief, not from the conversation.

```markdown
# Task: <RQ id> — <question, one sentence>

## What we already know (from the brief)
- <3–6 bullets copied verbatim from the brief, each with its label fact/assumption/guess and source>

## What we believe (to test, not to confirm)
- <the hypothesis or hypotheses this question bears on, with id>

## What would change the decision
- <the specific decision or belief this answer informs>

## Route
<desk research / competitor scan / literature / community voices / user research>

## Constraints
- Sources: <where to look; where not to look>
- Recency: <e.g. last 18 months, or no limit>
- Time box: <quick pass / deeper pass>
- Do not: ask the user questions, edit any document, assume facts not sourced

## Output format
Return exactly one finding block (below). 5–10 findings max. Every finding has a source link.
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

Rules for the subsession:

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
