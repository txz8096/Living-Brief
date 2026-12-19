# Living Brief

A skill for coding agents. It interviews you about who you're building for, writes the answers into one document, and keeps that document current as you learn more.

![How Living Brief works: you drop in with an idea, note or link; the agent catches up from the brief and asks only what it can't answer; you approve sub-tasks; the agent writes results back and you review what changed.](living-brief-workflow.png)

## The problem

AI made building cheap. Deciding what to build, and for whom, is as hard as it was. The usual failure is the wrong thing, built fast, for a user nobody defined.

## How it differs

| Existing tools | What they do | Where they stop |
|---|---|---|
| `grill-me`, superpowers brainstorming, Spec Kit `/clarify` | Interview you about a plan | The answers stay in chat, or in a spec that goes stale. They test the plan. They don't check whether you know who the user is. |
| PRD templates, brief generators | Write a document once | The document doesn't change when you learn something |
| Synthetic-user tools | Generate personas | The personas look researched and aren't |

Living Brief interviews you about the user, keeps one brief that never closes, and shows you which work rested on a belief when new evidence contradicts it.

## How it works

1. **Drop in with anything.** Type `living brief` with a rough idea, a note, a link or a call transcript. The first time, just talk for a few minutes. What your material answers goes in as fact. What it doesn't answer becomes an open question.
2. **The agent catches up, then interviews you.** It reads the brief first, then asks one question at a time, only what the brief can't answer. It pushes back on vague answers: "busy professionals" isn't a user until you say what they do differently.
3. **You approve sub-tasks.** Work that would pull the interview off course runs in its own thread: research, a concept or prototype, a brainstorm if you ask for one, or a specific side question. The agent proposes up to three. Nothing runs without your yes.
4. **Results come back into the brief.** Findings arrive with their sources. Each concept or prototype gets a link and a version, so you can find it again and see which one is current.

Come back whenever you have something new. Each visit starts with the agent catching up from the brief.

Under the hood, the main conversation is the only writer of the brief. Each sub-task runs in a separate session that sees a short packet copied from the brief and nothing else, so side work stays out of the interview. You write your part of the brief (seed, inbox, direction, decisions). The agent writes the research and hypotheses and never rewrites yours.

Two rules:

- **"Yes" approves the brief, never the build.** Answering a question writes to the document and starts nothing.
- **Nothing invented is presented as fact.** Every claim is marked fact, assumption or guess. A gap becomes an open question.

## What you get

One document, in markdown or a Google Doc, that you, a teammate or a fresh agent session can read cold:

- Who it's for: user archetypes, and what each does differently
- Research questions, open and answered
- Hypotheses, with status, evidence and the work that rests on each
- Success criteria for each archetype, edge users included
- Links to the concepts and prototypes made for it, by version
- History: old wording, kept with what replaced it and why

A made-up example. You believe people abandon setup because it's long. Three calls later, it turns out they don't trust the import step. Living Brief shows you the hypothesis, the evidence against it and the work that rested on it, and asks you to accept or edit each change. The old wording moves to history.

## What it doesn't do

- Write a spec or build the product. Take implementation plans to `grill-me`, Spec Kit or your planner.
- Brainstorm by default. It interviews first.
- Ask what the brief already answers.
- Replace research. It routes research and keeps the sources.

## Who it's for

- Solo builders starting from a vague idea
- PMs and designers who are the whole research team
- Non-technical founders building with agents. The brief is plain language and needs no Git.
- Anyone whose spec went stale

## Install

Clone the repo into your agent's skills folder:

```bash
git clone https://github.com/txz8096/Living-Brief ~/.agents/skills/living-brief
```

Then type `living brief` in a conversation to start or resume a brief.

## Status

Early draft. It comes out of three research passes from October to December 2026: community research on X, Reddit, HN, GitHub and Bluesky, a competitor scan of 25+ skills and tools, and an analysis of workflow camps. It has not been tested against a real brief yet.
