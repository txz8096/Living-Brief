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

Living Brief does three things in one place. It interviews you about the user. It keeps one brief that never closes. And when new evidence contradicts something you believed, it shows you which work rested on that belief.

## How it works

1. **Drop in with anything.** Type `living brief` with a rough idea, a note, a link or a call transcript. What your material answers goes in as fact. What it doesn't answer becomes an open question.
2. **The agent catches up, then interviews you.** It reads the brief first, then asks one question at a time, only what the brief can't answer. It pushes back on vague answers: "busy professionals" isn't a user until you say what they do differently.
3. **You approve sub-tasks.** Work that would pull the interview off course runs in its own thread: research, a concept or prototype, a brainstorm if you ask for one, or a specific side question. The agent proposes up to three. Nothing runs without your yes.
4. **Results come back into the brief.** Findings arrive with their sources. Each concept or prototype gets a link and a version, so you can find it again and see which one is current.

Come back whenever you have something new. There is no fixed order and no finish line.

Two rules hold throughout:

- **"Yes" approves the brief, never the build.** Answering a question writes to the document and starts nothing.
- **No invented users.** Every claim is marked fact, assumption or guess. A gap becomes an open question.

## What you get

One document, in markdown or a Google Doc, that you, a teammate or a fresh agent session can read cold:

- Who it's for: user archetypes, and what each does differently
- Hypotheses, with status and evidence
- User stories, each tied to the hypothesis it depends on
- Success criteria for each archetype, edge users included
- Open questions
- A link to every concept and prototype, by version
- History: old wording, kept with what replaced it and why

An example. You believe people abandon setup because it's long. Three calls later, it turns out they don't trust the import step. Living Brief marks the hypothesis contested, lists the stories and success criteria that rested on it, and asks you to accept or edit each change. The old wording moves to history.

## What it doesn't do

- Write a spec or build the product. Take implementation plans to `grill-me`, Spec Kit or your planner.
- Brainstorm by default. It interviews first.
- Ask what your repo or the brief already answers.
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
