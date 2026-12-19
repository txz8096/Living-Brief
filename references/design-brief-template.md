# Design Brief Template

> A designer's brief, not a spec. Written before design starts, kept alive while the work happens.
> A spec answers "what are we building and how?" A brief answers "who are we building for, what problem are we solving, what do we believe, and how do we know?"
>
> How to use: fill only what you can back up. Every claim is labeled **fact** (with a source link), **assumption**, or **guess**. Anything you can't answer becomes a research question, not plausible text. Nothing is silently overwritten — superseded entries move to History.

---

## 0. At a glance (one screen)

- **Project:** [name]
- **Owner / date / status:** [who keeps this, last updated, draft / in discovery / in design]
- **The ask, in one sentence:** [what triggered this project, in the requester's words]
- **The problem, in one sentence:** [who is stuck, on what, and why it matters — no solution language]
- **Who this is for:** [primary archetype(s)]
- **What "done" looks like for the user:** [the end state after the main action — confirmation, undo, original state restored]
- **Biggest unknown right now:** [the one open question that most changes the work]
- **The decision this brief informs:** [what will be decided when the brief is "ready enough"]
- **How we'll know it helped:** [one signal — a metric, before/after calls, watching users]

---

## 1. Seed: what we already have

Everything known on day one, before any questioning.

- **Original ask / client brief:** [paste or link the raw request]
- **Background & context:** [why now, history, what was tried before]
- **Related links:** [docs, Figma, analytics, prior conversations, tickets]
- **Competitors & references:** [links + one line on *why* each is relevant]
- **People & constraints already named:** [stakeholders, deadline, platform, budget]

---

## 2. Problem statement

- **Who is affected:** [user groups — and internal teams if relevant]
- **What the problem is:** [observed behavior or unmet need, not a missing feature]
- **Where / when it happens:** [context, touchpoint, frequency]
- **Why it matters:** [impact on users, and on the business]
- **Evidence it exists:** [links to research, data, support tickets, quotes]
- **What we don't know about the cause:** [→ goes to Research Questions]

Avoid: naming a solution ("needs a new dashboard") or listing unrelated problems.

---

## 3. Users

One block per archetype. Describe behavior and context, not demographics.

### Archetype: [name / short tagline]

- **What they do differently:** [the behavior that separates them from other users]
- **One concrete moment:** [a scene you could describe on a call — who is doing what, while what else is happening. Not a demographic label]
- **Goal / job to be done:** [what they're trying to accomplish]
- **Current journey & workarounds:** [what they do today, step by step]
- **Pain points:** [where they get stuck — with evidence links]
- **What "good" looks like for them:** [their definition of success]
- **How we know they exist:** [fact / assumption / guess + source]

### Secondary / edge users (grow outward from the hero user)

- [first-time vs. repeat, non-technical, multi-role, accessibility needs, failure states]

---

## 4. What we know, assume, and don't know

| Claim | Label | Source | Confidence |
|---|---|---|---|
| [e.g. "40% drop off at step 2"] | fact | [analytics link] | high |
| [e.g. "users abandon because setup is too long"] | assumption | [my read of 3 interviews] | medium |
| [e.g. "mobile users behave the same"] | guess | — | low |

---

## 5. Research questions

A deliberately long, open list. Questions are first-class. Each one gets a **route** and a **status**.

| # | Question | Route | Status | Answer / source |
|---|---|---|---|---|
| RQ1 | [open, directional question] | Interview / My direction / Desk research / User research | open / in progress / answered | [link to note or finding] |
| RQ2 | | | | |

Routes: **Interview** (the AI or a teammate grills me), **My direction** (I volunteer ideas, sketches, references), **Desk research** (competitors, literature, community), **User research** (real people).

---

## 6. Hypotheses

Beliefs about the user or problem, written so they can be proven wrong.

> We believe **[user]** will **[observable behavior / benefit]** if **[condition or design move]**, because **[reason]**.

| ID | Hypothesis | Status | Evidence for | Evidence against | What would change our mind | Work resting on it |
|---|---|---|---|---|---|---|
| H1 | | open / supported / contested / wrong | [link] | [link] | [evidence that would reject it] | [stories, flows, success criteria] |

- **Riskiest assumption:** [the one that, if wrong, breaks the whole idea]
- When a hypothesis changes status, list what depended on it and revise those items.

---

## 7. Success criteria

Per archetype, not just the hero journey.

| Archetype | What "solved" looks like | How we'll measure | Baseline | Target |
|---|---|---|---|---|
| [hero] | | | | |
| [edge user] | | | | |

- **Post-action behavior:** [what happens after the main action — confirmation, notification, undo, what the original state becomes]
- **One way to tell it helped:** [before/after calls, watching users, a single number you can observe in week one]

---

## 8. Scope & non-goals

- **In scope:** [surfaces, key flows — 2–3 flows, not 30 screens]
- **Out of scope:** [explicitly not solving now]
- **What to avoid:** [don'ts — colors, patterns, tone, stock imagery, solutions already rejected]
- **Platforms:** [web / iOS / Android / admin ...]
- **Deliverables:** [what exists at the end: prototype, flows, spec, audit ...]
- **Where the engagement ends:** [design only, prototype, or build; who reviews and maintains it]
- **Definition of done:** [how we know the design work is finished]
- **Authority (if an agent reads this brief):** [what it may change without asking / what it must escalate to a human / what stays fixed]

---

## 9. Constraints & risks

- **Technical:** [stack, legacy dependencies, fixed logic]
- **Accessibility:** [e.g. WCAG 2.2 AA]
- **Legal / compliance:** [rules that fix parts of the experience]
- **Time / budget / people:** [deadline, team, sign-off]
- **Risks & dependencies:** [what could go wrong, what's on the critical path]

---

## 10. Decisions & stakeholders

- **Decision this brief informs:** [the specific call to make]
- **Decision-maker / sign-off:** [who approves]
- **Who needs to read this:** [design, eng, PM, client]
- **Known disagreements:** [where people see the problem differently]

---

## 11. Open questions & next steps

- [ ] [Question still unanswered] — owner, by when, route
- [ ] [Next pass: "what did we learn this week?"]

---

## 12. History

Superseded beliefs and wording, kept with what replaced them and why.

| Date | What changed | Old wording | New wording | Why / evidence |
|---|---|---|---|---|
| | | | | |

---

## 13. Concepts & prototypes

Links to everything made for this brief. The work itself lives elsewhere; this table is how you find it again and see which version is current.

| ID | Name | Version | Link | Date | Tests (hypothesis / RQ) | Status | Note |
|---|---|---|---|---|---|---|---|
| C1 | [short name] | v1 | [link] | | [H1 / RQ3] | current / superseded | [what changed since the last version] |

- One row per version. A new version keeps its ID and gets a new row; the earlier row stays, marked superseded.
- Never delete a row or overwrite a link.
- Every row names the hypothesis or research question it was made to test.
