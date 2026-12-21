# Living Brief

A skill that interviews you, writes the answers into one brief, and keeps that brief current as you learn more — reviewed in a clean HTML page, no accounts or connectors.

![How Living Brief works: you drop in with an idea, note or link; the agent catches up from the brief and asks only what it can't answer; you approve sub-tasks; the agent writes results back and you review what changed.](living-brief-workflow.png)

**[Open the live example →](https://txz8096.github.io/Living-Brief/examples/parent-child-conversation.html)** — a parent–child conversation app, from one dictation to a brief awaiting review.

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

1. **Drop in with anything.** Type `living brief` with a rough idea, a note, a link or a call transcript. The first time, just talk for a few minutes. What your material answers becomes a sourced fact (no source, no fact). What it doesn't answer becomes an open question. Your raw words stay in the chat; the brief gets the digested version.
2. **The agent catches up, then interviews you.** It reads the brief first, then asks one question at a time, only what the brief can't answer. It pushes back on vague answers: "busy professionals" isn't a user until you say what they do differently.
3. **You approve sub-tasks.** Work that would pull the interview off course runs in its own thread: research, a concept or prototype, a brainstorm if you ask for one, or a specific side question. The agent proposes up to three. Nothing runs without your yes.
4. **Results come back into the brief.** Findings arrive with their sources. Each concept or prototype gets a link and a version, so you can find it again and see which one is current.

Come back whenever you have something new. Each visit starts with the agent catching up from the brief.

Every section of the brief has two buckets: **Approved** (what you have decided) and **For review** (new agent content waiting for your decision). The agent never changes Approved without your approval, and nothing is silently overwritten — old wording moves to History.

The brief is plain markdown at `.living-brief/brief.md`, rendered as one self-contained HTML page, `living-brief.html`. On the page, each For review item is a card: edit it in place, then **Approve** or **Decline**. Approved content works like a doc: click to edit in place, clear a field, add or delete table rows, rename or delete fields, and add, rename or delete sections. Copy the decision sentence into chat and the agent applies it, rebuilds the page, then grills you on what the decision opens up and proposes 2–3 next tasks.

Three rules:

- **"Yes" approves the brief, never the build.** Answering a question or approving a For review item writes to the brief and starts nothing.
- **Nothing is silently overwritten.** Agent-proposed changes to an approved item arrive as a For review proposal. Your own edits on the review page (or in `brief.md`) land in Approved as written. Either way, the old wording moves to History.
- **Nothing invented is presented as fact.** Every claim is marked fact, assumption or guess. A gap becomes an open question.

## What you get

One markdown brief and its review page, that you, a teammate or a fresh agent session can read cold — every section split into Approved and For review:

- Who it's for: user archetypes, and what each does differently
- Research questions, open and answered
- Hypotheses, with status, evidence and the work that rests on each
- Success criteria for each archetype, edge users included
- Links to the concepts and prototypes made for it, by version
- History: old wording, kept with what replaced it and why

Shape it to your project by asking: "add a Brand section with Tone of voice and a Quotes table", "drop the Market section for now", "use our brand colours". The agent writes `.living-brief/schema.json` (sections and fields) and `.living-brief/theme.css` (page styling); the generated `living-brief.html` is never hand-edited, so every customisation survives rebuilds.

A made-up example. You believe people abandon setup because it's long. Three calls later, it turns out they don't trust the import step. Living Brief puts a For review proposal in Design Goals: the hypothesis goes from supported to contested, with the evidence against it and the work resting on it. You accept or edit; the old wording moves to History, and the new version lands in Approved.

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

Paste this into your AI assistant:

> Install the skill at https://github.com/txz8096/Living-Brief

It clones the repo into your agent's skills folder (`~/.agents/skills/living-brief`) and handles the rest. No connector setup, no accounts — Python 3 and a browser are all it needs.

Then type `living brief` in a conversation. On the first run the agent says what a living brief helps with and asks for a brain dump. After you dump, it creates `.living-brief/brief.md` from the template, builds `living-brief.html`, and opens it in your browser.

Details: `references/brief-protocol.md` (brief format, buckets, marker, snapshots, review page) and `references/subsession-protocol.md`.
