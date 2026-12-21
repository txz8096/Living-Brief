# Living Brief

A skill that interviews you, writes the answers into one brief, and keeps that brief current as you learn more — reviewed in a clean HTML page, no accounts or connectors.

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

1. **Drop in with anything.** Type `living brief` with a rough idea, a note, a link or a call transcript. The first time, just talk for a few minutes. What your material answers becomes a sourced fact (no source, no fact). What it doesn't answer becomes an open question. Your raw words stay in the chat; the brief gets the digested version.
2. **The agent catches up, then interviews you.** It reads the brief first, then asks one question at a time, only what the brief can't answer. It pushes back on vague answers: "busy professionals" isn't a user until you say what they do differently.
3. **You approve sub-tasks.** Work that would pull the interview off course runs in its own thread: research, a concept or prototype, a brainstorm if you ask for one, or a specific side question. The agent proposes up to three. Nothing runs without your yes.
4. **Results come back into the brief.** Findings arrive with their sources. Each concept or prototype gets a link and a version, so you can find it again and see which one is current.

Come back whenever you have something new. Each visit starts with the agent catching up from the brief.

Under the hood, the main conversation is the only writer of the brief. Each sub-task runs in a separate session that sees a short packet copied from the brief and nothing else, so side work stays out of the interview. The brief holds digested, structured content only; your raw words stay in the chat.

Every section of the brief has two buckets: **Approved** (what you have decided, including edits you made yourself) and **For review** (new agent-generated content waiting for your decision, one numbered proposal per item). The agent never adds or changes content in Approved without your approval: new content and proposed changes land in For review first, and only your approval moves them across.

### Reviewing in the browser

The brief is plain markdown at `.living-brief/brief.md` (the source of truth), rendered by `tools/build_review.py` into one self-contained HTML page, `living-brief.html`, served locally at `http://127.0.0.1:8765/living-brief.html`. No Google Docs, no Drive, no OAuth, no plugin to install — Python 3 and a browser.

Each For review proposal is a card whose text you can edit in place. There are only two actions: **Approve** and **Drop**. Approved items move into the section's Approved fold (closed while empty, open once it has content). The bottom tray turns your decisions into one sentence, e.g. `approve FR-1, FR-3; approve FR-5 with revised text: "…"; drop FR-2`; click **Copy** and paste it into chat. The page never writes files — the agent applies the sentence to `brief.md`, updates the sync marker, saves a snapshot, and rebuilds the page.

When every proposal is decided, the page switches to a done state: the summary reads "All decided", a panel appears with the three next steps, the tray's Copy button pulses, and leaving the tab warns you first. Paste the sentence into chat and the agent:

1. **Processes** your decisions — applies every approve, revised text and drop to `brief.md`, snapshots, and rebuilds the page.
2. **Grills** you on the frontier — numbered questions about what the just-approved content unblocks or leaves open, each with a recommended answer.
3. **Proposes 2–3 tasks** — research, a concept or prototype, a brainstorm, or a specific question. Each task you approve is triaged and dispatched as its own clean subsession.

Three rules:

- **"Yes" approves the brief, never the build.** Answering a question or approving a For review item writes to the brief and starts nothing.
- **Nothing is silently overwritten.** An approved item changes only through a For review proposal you accept; the old wording moves to History.
- **Nothing invented is presented as fact.** Every claim is marked fact, assumption or guess. A gap becomes an open question.

## What you get

One markdown brief and its review page, that you, a teammate or a fresh agent session can read cold — every section split into Approved and For review:

- Who it's for: user archetypes, and what each does differently
- Research questions, open and answered
- Hypotheses, with status, evidence and the work that rests on each
- Success criteria for each archetype, edge users included
- Links to the concepts and prototypes made for it, by version
- History: old wording, kept with what replaced it and why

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

Clone the repo into your agent's skills folder:

```bash
git clone https://github.com/txz8096/Living-Brief ~/.agents/skills/living-brief
```

No connector setup. Then type `living brief` in a conversation. On the first run the agent creates `.living-brief/brief.md` from the template, builds `living-brief.html`, serves it on `http://127.0.0.1:8765/living-brief.html`, and opens it in your browser.

You can also use the page builder by hand:

```bash
# start a new brief in the current folder
python3 ~/.agents/skills/living-brief/tools/build_review.py --init --name "My Project"

# validate brief.md, build living-brief.html, serve and open it
python3 ~/.agents/skills/living-brief/tools/build_review.py --check
python3 ~/.agents/skills/living-brief/tools/build_review.py --serve --open
```

Details: `references/brief-protocol.md` (brief format, buckets, marker, snapshots, review page) and `references/subsession-protocol.md`.
