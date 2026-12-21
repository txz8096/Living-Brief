# Living Brief

An agent skill that interviews you about who you're building for, writes the answers into one brief, and keeps that brief current as you learn more. You review what the agent proposes on a local HTML page. No accounts, no connectors.

![How Living Brief works: you drop in with an idea, note or link; the agent catches up from the brief and asks only what it can't answer; you approve sub-tasks; the agent writes results back and you review what changed.](living-brief-workflow.png)

**[Open the live example](https://txz8096.github.io/Living-Brief/examples/parent-child-conversation.html)**: a parent-child conversation app, from one dictation to a brief awaiting review.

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

1. **Drop in with anything.** Type `living brief` with an idea, a note or a link. The agent reads the brief, then asks only what it can't answer.
2. **Approve sub-tasks.** The agent proposes up to three: research, a concept or prototype, a specific question, or a brainstorm if you ask or are stuck. Nothing runs without your yes.
3. **Review what changed.** Results come back as **For review** cards on the page. Edit a card, then **Approve** or **Decline**. What you approve moves to **Approved**, and the old wording moves to History.

Come back whenever you have something new.

Three rules:

- **"Yes" approves the brief, never the build.**
- **Nothing is silently overwritten.**
- **Nothing invented is presented as fact.** Every claim is marked fact, assumption or guess.

## What you get

One plain markdown brief, `.living-brief/brief.md`, and its review page, `living-brief.html`. You, a teammate or a fresh agent session can read it cold. It holds:

- Who it's for: user archetypes, and what each does differently
- Research questions, open and answered
- Hypotheses, with status, evidence and the work that rests on each
- Success criteria for each archetype, edge users included
- Links to the concepts and prototypes made for it, by version
- History: old wording, kept with what replaced it and why

Shape it to your project by asking: "add a Brand section with Tone of voice and a Quotes table", "drop the Market section for now", "use our brand colours". The agent writes `.living-brief/schema.json` (sections and fields) and `.living-brief/theme.css` (page styling); the generated `living-brief.html` is never hand-edited, so every customisation survives rebuilds.

A made-up example. You believe people abandon setup because it's long. Three calls later, it turns out they don't trust the import step. Living Brief proposes a change in For review: the hypothesis goes from supported to contested, with the evidence against it and the work resting on it. You approve or edit, and the old wording moves to History.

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

1. Paste into your AI assistant: `Install the skill at https://github.com/txz8096/Living-Brief`
2. Type `living brief` in a conversation.

Needs Python 3 and a browser. Details: [brief format and review page](references/brief-protocol.md), [sub-tasks](references/subsession-protocol.md).
