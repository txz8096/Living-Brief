# Living Brief

A skill that interviews you, writes the answers into one document, and keeps that document current as you learn more.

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

Every section of the brief has two buckets: **✅ Approved** (what you have decided, including edits you made directly in the Doc) and **🟡 For review** (new agent-generated content waiting for your decision, one numbered row per item, with a Decision column where you write `ok` or `drop`). The agent never adds or changes content in ✅ Approved without your approval: new content and proposed changes land in For review first, and only your approval moves them across.

The brief is a Google Doc copied from your Design Brief Template (created in your Drive on first run), so it keeps the template's styling. On the first write of each engagement the agent opens the Doc in your preview, so you see the brief itself, not just a file path. A local markdown file is used only for a brand-new brief when the host has no Google Docs connection, and only if you say yes.

Three rules:

- **"Yes" approves the brief, never the build.** Answering a question or approving a For review item writes to the document and starts nothing.
- **Nothing is silently overwritten.** An approved item changes only through a For review proposal you accept; the old wording moves to History.
- **Nothing invented is presented as fact.** Every claim is marked fact, assumption or guess. A gap becomes an open question.

## What you get

One Google Doc, copied from the Design Brief Template (markdown fallback only when no Google connector is available), that you, a teammate or a fresh agent session can read cold — every section split into ✅ Approved and 🟡 For review:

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

**Connect Google Docs.** Living Brief keeps every brief as a Google Doc, so it needs **Google Drive + Google Docs** connected in your agent host:

- **Cursor:** Settings → Plugins (or type `/add-plugin google-drive` and `/add-plugin google-docs` in chat), install both, then sign in to Google.
- **Claude Code:** enable the Google Drive and Google Docs connectors (the `google-workspace` skill's tools) for the session.
- **Other MCP hosts:** enable the Google Drive and Google Docs connectors in Connectors / Integrations and authorize.

Then type `living brief` in a conversation. On the first run the agent checks the connectors, asks you to connect them if they're missing, and creates **your own template Doc** — `Design Brief Template — Living Brief` — in your Google Drive from the skill's bundled `assets/design-brief-template.docx` (styled: Georgia headings, callout, shaded tables, both buckets in every section). Its URL is saved in `template.txt` in the skill folder, and every project brief is copied from it.

You can also preview the template locally: open `assets/design-brief-template.html` in a browser, or drag `assets/design-brief-template.docx` into Google Drive and it becomes a Google Doc.

If you already have your own template Doc (for example the [original Design Brief Template](https://docs.google.com/document/d/1XVEpWhhc1UGqWHS1xp8Xm2VyvFdmgX9EavI042iAvoY/edit) or one you made from `references/design-brief-template.md`), put its URL as `template: <url>` in `template.txt` in the skill folder (or in the project's `.living-brief/pointer` for one project) and the skill copies that instead. If you can't or won't connect Google, the agent offers manual import or a local markdown fallback — never silently.

Detailed first-run steps and troubleshooting: `references/setup.md`.
