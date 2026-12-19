# Living Brief

> An agent skill that interviews you about *who you're building for* — and keeps the answer alive.

![How Living Brief works: you drop in with an idea, note or link; the agent catches up from the brief and asks only what it can't answer; you approve sub-tasks; the agent writes results back and you review what changed.](living-brief-workflow.png)

## The problem

AI made building cheap. Deciding what to build, and for whom, didn't get cheaper. The most common failure in AI-assisted building isn't bad code — it's **the wrong thing, built fast, for a user nobody defined**.

The existing tools each fix a slice of it:

- `grill-me`, superpowers brainstorming, Spec Kit `/clarify` — good at *interviewing you* about a plan. But the interview ends in chat, or in a spec that's stale by sprint two. And they test the **plan**, not whether you know who your user is.
- PRD templates and brief generators — produce a document once. It doesn't update when you learn something.
- Synthetic-user tools — invent personas that look researched but aren't.

Nobody connects the three things that matter: a user-anchored interview, a persistent brief, and an update loop where **new evidence shows exactly which work depended on the old belief**.

## What it does

Living Brief turns a rough idea (or an existing half-written brief) into a **living document about the user and the problem** — not a spec, not an implementation plan. It runs in three moves:

**1. Seed.** Dump what you have — notes, links, a client brief, a competitor list, a Figma reference, a call transcript. Anything the material already answers goes in as fact. What it doesn't answer becomes an **open question**, never a plausible-sounding guess.

**2. Route the questions.** Every open question gets a mode, and the interview asks only what isn't already answered:

| Mode | Who answers it |
|---|---|
| Interview | You — one question at a time, with pushback on vague answers ("busy professionals" isn't a user type until you say what they do differently) |
| Your direction | You volunteer it — descriptions, drawings, references, brand material |
| Desk research | The agent — competitor scans, literature, community discussion, cited back into the brief |
| User research | Real people — your call notes and replies, quoted with sources |

**3. Keep it alive.** Beliefs are recorded as **hypotheses** (open / supported / contested) with their evidence. User stories carry the ID of the hypothesis they rest on. When new evidence contradicts a belief, Living Brief shows you the diff — which hypotheses, stories, and success criteria were resting on it — and you accept or edit each change. Old wording moves to history; nothing is silently overwritten. Validated stories then grow outward from the hero user into edge cases and secondary user types, so the unhappy paths get designed instead of discovered.

## Sub-tasks

The interview is the main thread. Anything that branches away from it runs as a **sub-task** in its own clean thread, so the main conversation stays on the brief. The agent proposes up to three at a time and runs only the ones you approve.

| Sub-task | What you get back |
|---|---|
| Research | Sourced findings — competitor scans, literature, community discussion |
| Concept or prototype | Something to react to, tied to the belief it tests |
| Brainstorm | A set of directions, when you ask for one. The interview comes first. |
| A specific question | An answer to any focused side question |

Results come back into the brief. Research lands with its sources. Concepts and prototypes are not stored in the brief: it keeps a **link and a version** for each, so you can find every one again and see which is current.

Two rules hold throughout:

- **"Yes" approves the brief, never the build.** Answering questions writes to the document and starts nothing. A concept or prototype is made only as a sub-task you approved. Building the product stays a separate, explicit step.
- **Never present an invented user as fact.** Every claim about a user is labeled evidence, assumption, or guess. Gaps become open questions, not plausible text.

## What it produces

One artifact (markdown in your repo, or a doc you already live in — Google Docs, Notion), readable at a glance by you, a teammate, or a fresh agent session:

- **Who this is for** — user archetypes with what each does differently
- **The problem** each archetype has, in their words where you have them
- **Hypotheses** with status, confidence, and evidence links
- **User stories** in priority order, each tied to the belief it depends on
- **Success criteria per archetype** — what "good" looks like for each kind of user, beyond the hero journey
- **Open questions** with their route and age — the doc's honest to-do list
- **Concepts & prototypes** — a link to each one, by version, with the belief it was made to test
- **History** — superseded beliefs kept with what replaced them and why

## What it doesn't do

- It isn't a spec generator and it doesn't build the product. It can branch off a concept or prototype you approved and keep track of its versions; route implementation plans to `grill-me`, Spec Kit, or your planner of choice.
- It doesn't brainstorm by default. It interviews first and brainstorms when you ask.
- It doesn't interview you about things your repo already answers. It reads context first and asks only what changes the build.
- It doesn't replace research. It turns what you know, half-know, and don't-yet-know into one trackable structure.

## Who it's for

- **Solo builders starting from a vague idea** — before any plan exists
- **PMs and designers who are the whole research org** — discovery on one person's calendar
- **Non-technical founders** building with agents — the brief is plain language, no jargon, no Git required
- **Anyone whose spec went stale** — the update pass is a feature, not a rewrite

## Install

Copy `SKILL.md` and `references/` into `~/.agents/skills/living-brief/` (or your agent's skills folder):

```bash
git clone https://github.com/txz8096/Living-Brief ~/.agents/skills/living-brief
```

Then type `living brief` in a conversation to start or resume a brief.

## Status

Early draft, built from three research passes (community research on X / Reddit / HN / GitHub / Bluesky, a competitor scan of 25+ skills and tools, and a workflow-camps analysis, Oct–Dec 2026). Not yet tested against a real brief.
