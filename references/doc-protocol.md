# Brief document protocol

One brief per project. Google Doc by default (the user lives in it, edits it directly, and the link stays stable); local markdown (`brief.md`) when the project has no Doc. The structure is the same in both.

Base template: `references/design-brief-template.md` in this skill. Sections below extend it with the zones and markers this skill needs.

## Ownership zones

Two editors touch the same document. Zones keep them from overwriting each other.

| Zone | Sections | Owner | Agent may |
|---|---|---|---|
| **User** | Original dictation, Inbox, Seed (user notes), My direction, Decisions & stakeholders | User | Add a comment or suggestion only. Never rewrite. |
| **Shared** | At a glance, Scope & non-goals, Constraints | Both | Edit after showing the diff and getting a yes. |
| **Agent** | Research questions table, Hypotheses table, What we know / assume / don't know, Evidence log, History | Agent (main session only) | Edit freely. Every row carries a source link. |

If the user edits an agent-owned section, treat their edit as authoritative, don't revert it, and note the change in History.

## Sync marker

At the very top of the doc, one line the main session rewrites on every merge:

```
Last synced: 2026-12-18 · brief v4 · changes since last sync: 3
```

In Google Docs also store the Docs `revisionId` you last read in the merge step, so the next engagement knows what is new. In markdown, commit the file or record the last-synced line count.

On every engagement the main session reads the full doc and compares against this marker. The "What changed" report lists user edits to user zones, new Inbox items, new comments, and any user edit to an agent zone.

## Section layout (extends the design brief template)

```
# <Project> — Living Brief
Last synced: ...

## 0. At a glance              (shared)
## 1. Seed                    (user)   — original dictation verbatim, links, context
   1a. Original dictation     (user)   — raw transcript, never summarized away
   1b. Inbox                  (user)   — new notes, links, inspiration, appended between engagements
## 2. Problem statement       (shared)
## 3. Users / archetypes      (agent, user confirms)
## 4. What we know, assume, don't know   (agent)  — claims table with fact/assumption/guess
## 5. Research questions      (agent)  — id, question, route, status, answer link
## 6. Hypotheses              (agent, user confirms status changes)  — status, evidence for/against, work resting on it
## 7. Success criteria        (agent, user confirms)
## 8. Scope & non-goals        (shared)
## 9. Constraints & risks      (shared)
## 10. Decisions & stakeholders (user)
## 11. Open questions & next steps (agent)
## 12. Evidence log            (agent)  — one block per subsession finding, with source links
## 13. History                 (agent)  — superseded wording, what replaced it, why
```

## Writing rules

- **Google Doc.** Read the doc before every write and send writes with `writeControl.requiredRevisionId` set to the revision from that read. Put a logical step in one batch. Re-read after writing and verify before reporting. Use the Docs connector for edits; never recreate the file. Follow the `google-workspace` skill's Docs reference for positions and tables.
- **Markdown.** Edit the file in place. Never rewrite the whole file from a summary; old wording moves to History, not the bin.
- **One finding, one row.** Every claim in the claims table and every evidence log entry has a source link. No link, no `fact`.
- **Diff before rewrite.** Any change to a hypothesis's status, an archetype, or a success criterion is shown to the user as old → new with the evidence that caused it. Accept or edit, then write.
- **Labels.** `fact` = has a source link. `assumption` = the user's or agent's read, stated as such. `guess` = no evidence, flagged low confidence. Subsessions' output keeps these labels verbatim.
- **History format.** `| Date | What changed | Old wording | New wording | Why / evidence |`.

## Creating a brief

1. Copy `references/design-brief-template.md` into the project as `brief.md`, or upload it to Google Drive converted to a Google Doc (HTML upload converts cleanly; keep the heading structure).
2. Fill only section 0 (At a glance: project name, owner, date) and the sync marker.
3. Leave every other section as the template's placeholders until the user's dictation and confirmation fill them.
4. Hand the user the link and tell them where to type next.
