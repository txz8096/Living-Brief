# Interview and intake

## Dictation intake

The first engagement starts with the user talking, not with a form.

1. Open with the first-run message — five lines or fewer. Say what a living brief helps with, then ask for a brain dump: what they're building, who it's for, what triggered it now, and any links or material they already have. Do not explain the folder, `brief.md`, For review rows, or the review page in the opening; those come after the user has dumped.

   > A living brief helps you get clear on who you're building for, what problem they have, what you believe, and how you'll know — then keeps that current as you learn.
   >
   > What are you working on? Give me a brain dump: talk for 2–4 minutes, or paste notes, links and resources. What you're building, who it's for, what triggered it now. Talk, don't structure; I'll do the structuring.
2. Do not interrupt. Take notes. If the user stops early, ask one open follow-up ("what made you start on this now?"), not a list.
3. Do **not** paste the raw transcript into the brief. The raw words stay in the chat history. Digest them into structured statements, in the user's language:
   - **The ask, in one sentence** and **the problem, in one sentence** — Background
   - **Why now** and **seed facts / links** (each with one line on why it matters) — Background
   - **Candidate archetypes** — who they named or implied, described by behavior, not demographics — Users
   - **Research questions** — 8–15, open and directional. Questions, not answers. Include the ones that feel unanswerable yet — Design Goals
   - **Candidate hypotheses** — beliefs worth testing, worded so they can be proven wrong — Design Goals
4. Write the digested items into the matching sections' **For review** tables as FR rows — never directly into Approved (`references/brief-protocol.md` §The two buckets). Rows are `# | Proposed content or change | Field | Source | Decision`. The first 8–15 research questions may be one FR row listing them as `RQ1: …（route: …）` lines (`<br>`-separated in the cell); on approval each becomes its own row in the Research questions table. Candidate hypotheses likewise: one FR row with `H1 (open): …` lines. If this is the first write of the engagement, build, serve and open the review page (`tools/build_review.py --project <project> --serve --open`) before replying.
5. In chat, list the FR ids with a one-line summary each, and point at the page. Ask: "Approve all, approve some, edit, or decline? Anything I got wrong, declined, or put in the wrong place?" The user answers on the page (edit in place if needed, then Approve / Decline, then Copy and paste the sentence) or in chat. Apply their response: approved items move from For review into the matching field or table in Approved per the row's `Field` action; edits are applied as the user gave them; declined rows are deleted; undecided rows stay in For review. Echo the ids applied, update the marker, snapshot, `--check`, rebuild the page.

Do not fetch and summarize links at intake unless asked; that is a subtask for later.

## Re-engagement intake

When the user comes back with new material between engagements:

1. Digest the new material first; don't paste it raw. It stays in chat history.
2. Classify each digested item and write it as an FR row in the matching section's **For review** table:
   - **New research question** — Design Goals → For review (Field: `Design Goals → Research questions · add`)
   - **Answers an open question** — Design Goals → For review (Field: `Design Goals → Research questions · status change`)
   - **Contradicts or supports an approved hypothesis** — Design Goals → For review (Field: `Design Goals → Hypotheses · status change`, old → new with the evidence)
   - **New archetype or edge user** — Users → For review (Field: `Users → Archetypes · add`)
   - **New constraint or scope change** — Constraints & Risks → For review (Field: `Constraints & Risks → Constraints · add`), or Product → For review (Field: `Product → Scope & non-goals · add`)
   - **Context only** — Background → For review (Field: `Background → Why now · add` or `Background → Seed material · add`)
3. Show the classification in chat with the FR ids, then wait for the user's approval or edits. Follow `references/brief-protocol.md` §The two buckets. After the write batch, rebuild the page (open it if this is the engagement's first write) and save a snapshot.

## Interview rules

- One question at a time. Never a questionnaire — except in a grilling round after the user has processed a review (see below), where the whole frontier is asked in one round.
- Ask only what the brief does not already answer and what would change the work. Before asking, check the brief and say what you already know ("you wrote X — is that still true?").
- Push back on vague answers. "Busy professionals" is not an archetype until you can say what they do differently. Ask for one concrete moment: who is doing what, while what else is happening.
- Match the mode to the brief: grill when a lot is unknown; get out of the way when the user is flowing and volunteering direction or references.
- Separate fact from belief in the user's own answers. "I saw 40% drop off" is a fact with a source; "users probably abandon because setup is long" is an assumption. Label it as you write it.
- Digest answers into For review rows in batches (every few answers), not one write per sentence, and approve on the user's yes as in intake.
- Stop interviewing when the next question would not change the brief or the decision.

## Grilling rounds (after a review is processed)

When the user has made their review-page decisions and pasted the sentence into chat, or has approved or declined every remaining item in chat, the conversation moves from "review" to "what now". After applying the decisions (SKILL.md step 7), run **Generate next steps** (`references/next-steps.md`) and, in the same message, a grilling round on the **user-only frontier**: decisions only the user can make — a first age range, a vague archetype, a missing success criterion they must set, a contradiction with an approved belief, the decision this brief informs. Do not grill the user on facts a source can answer; those become next steps (market research, literature review, competitor scan, community voices). Ask the user-only frontier in one round, numbered, each with a recommended answer, worded so "yes" accepts the recommendation:

```
1. <question title>: <question body, with options where they help>
   → Recommended: <your recommended answer>
2. <question title>: ...
   → Recommended: <your recommended answer>
```

Wait for the user's answers before recomputing the frontier. A question that depends on another still open in this round belongs to the next round, not this one. Facts are your job, never the user's: if a frontier question needs a fact a source can answer, turn it into a next step instead of asking. Digest the answers into For review rows as usual (never straight into Approved). In the same message, write the next 2–3 next steps into Next Steps for review and ask which of them to start as subsessions (SKILL.md §Generate next steps) — each item the user explicitly starts is then triaged and dispatched to its own subsession (step 5). A finished review with an empty Next Steps field is a miss: generate the next steps before you stop.

## Question bank

Use these as prompts, not a script.

**Who**
- Who is the one person you picture using this first? What are they doing right before they open it?
- What does that person do differently from someone who would not need this?
- Who is explicitly not the user?
- What happens today when this person hits the problem? Walk me through the last time.

**Problem**
- What breaks if this doesn't exist? For whom, and how badly?
- Is this a problem people already pay to solve, or work around?
- What have you tried before, and why did it stop?

**Beliefs**
- What are you most sure of that you haven't tested?
- What would have to be true for this to work? Which of those is least likely?
- What would convince you you're wrong?

**Scope and success**
- What decision is this brief meant to inform?
- What does "solved" look like for the hero user? For the edge user?
- What are you deliberately not solving now?

## Wording hypotheses

Write each as:

> We believe **[user]** will **[observable behavior / benefit]** if **[condition or design move]**, because **[reason]**.

Statuses: `open` → `supported` / `contested` / `wrong`. Every status change records the evidence link and what depended on the old belief.
