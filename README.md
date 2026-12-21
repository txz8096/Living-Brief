# Living Brief

An agent skill that interviews you about who you're building for, writes the answers into one brief, and keeps that brief current as you learn more. You review what the agent proposes on a local HTML page. No accounts, no connectors.

![How Living Brief works: you drop in with an idea, note or link; the agent catches up from the brief and asks only what it can't answer; you approve sub-tasks; the agent writes results back and you review what changed.](living-brief-workflow.png)

**[Open the live example](https://txz8096.github.io/Living-Brief/examples/parent-child-conversation.html)**: a parent-child conversation app, from one dictation to a brief awaiting review.

## The problem

AI made building cheap. Deciding what to build, and for whom, is as hard as it was. The usual failure is the wrong thing, built fast, for a user nobody defined.

## How it differs

While you define a product, your user research, concept brainstorms and hypotheses sink into agent chats and scattered documents.

| Existing tools | What they do | Where they stop |
|---|---|---|
| `grill-me`, superpowers brainstorming, Spec Kit `/clarify` | Interview you about a plan | The answers stay in chat, or in a spec that goes stale. They test the plan. They don't check whether you know who the user is. |
| PRD templates, brief generators | Write a document once | The document doesn't change when you learn something |
| Synthetic-user tools | Generate personas | The personas look researched and aren't |

Living Brief interviews you about the user and keeps one brief as the single source of truth: a summary of everything you've learned, with links to the research, concepts and prototypes behind it. When new evidence contradicts a belief, it shows you which work rested on it.

It also works from the brief on its own initiative. It proposes the next tasks and, for each one you approve, starts a sub-session to do it: what online communities say about a research question, a competitor analysis, a literature review.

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

One markdown brief, `.living-brief/brief.md`, and its review page, `living-brief.html`. [See a real one](https://txz8096.github.io/Living-Brief/examples/parent-child-conversation.html). It holds:

- User archetypes, and what each does differently
- Research questions, open and answered
- Hypotheses, with their evidence
- Success criteria for each archetype
- Links to concepts and prototypes, by version
- History: what changed and why

Ask the agent to add or drop sections, or to restyle the page.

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
