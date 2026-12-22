# Generate next steps

After a review is fully decided, or whenever the user asks what to do next, the main session plans the next work from the brief. It does not wait to be asked after a completed review, and it does not leave **Next Steps** empty while open research questions remain.

## When to run this

Run it in the same reply, without waiting for a second prompt, when any of these is true:

1. Applying the user's decisions leaves `awaiting review: 0`. That includes a pasted review-page sentence, chat `"approve all"` / `"decline …"` that clears the queue, and `"process these decisions"`.
2. The user asks for next steps in any language: "what's next", "next steps", "what should we do next", "我想知道下一步", "下一步是什么", "接下来做什么".
3. The user comes back to a brief that already has Approved content, nothing waiting for review, and an empty or stale **Next Steps** field.

If For review rows are still pending and the user asked for next steps anyway: name the pending FR ids, generate next steps from **Approved** content only, and say the pending rows still need a decision.

Do not generate a new batch while a previous next-step batch is still waiting in For review, unless the user asked to replace it.

## What to read first

Read the whole brief. Rank work by how much the answer would change **the decision this brief informs**.

Split every gap into one of two lists:

| Kind | Who answers it | What you do |
|---|---|---|
| **User-only** | Only the user knows it: a first age range, which situation is in scope, the product form, the decision this brief informs, a preference | Ask in the grill round. Do not turn it into a research subsession. |
| **Researchable** | A source can answer it: competitors, market, literature, community posts, public docs, a concept the user can react to | Propose it as a next step that can become a subsession. |

Facts are the agent's job. Do not ask the user to go do a market scan, a literature review, or a community search.

Typical researchable next steps, picked from the open research questions and the chosen route:

- **Market research / competitor scan** — existing products, prices, ages covered, gaps (for example RQ1–RQ2 on a parent-facing product).
- **Literature review** — papers, guidelines, practitioner sources on the claim the product rests on.
- **Community voices** — what people already say in public threads, with counts and links.
- **Desk research** — regulations, privacy rules, age bands, public datasets.
- **Specific question** — one focused unknown that would pull the main conversation off course.
- **Concept or prototype** — only when the user needs something to react to, tied to a named hypothesis or RQ.

User research that needs real interviews cannot be faked. Propose an interview guide or a recruiting ask as a next step the **user** owns, or a desk pass on public substitutes, and say which one it is.

## Write the next steps into the brief

Propose **2–3** next steps, never more than 3. One FR row per next step, targeting `Next Steps → Next steps · add`. Source: `next-steps <YYYY-MM-DD>`.

Each proposed line names:

```
NS1 · <action, one sentence> · answers <RQ or open question> · route: <market research / competitor scan / literature / community voices / desk research / concept / user-owned> · owner: agent subsession | user · cost: quick pass | deeper pass
```

Write them into **Next Steps → For review**, never straight into Approved. Bump `next FR`, update `awaiting review`, snapshot, `--check`, rebuild the page.

If **Next Steps → Approved → Next steps** already lists an unfinished item, keep it and do not propose the same work again.

## Ask in chat

In the same message as the Processed summary (or as the reply to "what's next"):

1. Short **Next steps** list, numbered, matching the FR rows. For each: the action, the question it answers, the route, and what would change if we learn X.
2. Any **user-only** grill questions, numbered, each with a recommended answer (`references/interview-and-intake.md` §Grilling rounds).
3. One permission question: which of these should I start as new subsessions?

Example shape:

```
Next steps (also on the review page as FR-28–FR-30):
1. Market research — competitor scan of parent-facing conversation products (RQ1, RQ2). Route: competitor scan. Quick pass.
2. Literature review — what SEL research says about everyday conversation practices by age (RQ3, RQ4). Route: literature. Deeper pass.
3. Community voices — what parents actually ask, and which questions get more than a one-word answer (RQ5). Route: community voices. Quick pass.

Only you can answer: how old is the child you picture first?
→ Recommended: pick one first age range for v1.

Which of 1–3 should I start as subsessions? I will not start any until you say so.
```

Approving the Next Steps FR rows writes the plan into the brief and starts nothing. Starting a subsession needs a separate explicit yes: "start 1 and 2", "yes, run the literature review", "开 1 和 3". A bare "yes" after this message starts only the next steps you numbered in that message; echo which ones you started.

If the user approves the Next Steps rows on the page and pastes the sentence, apply those rows, then ask once whether to start the approved items as subsessions. Do not start them from the brief approval alone.

## After the user answers

- **Start some.** Apply the matching Next Steps FR rows to Approved if they are still pending (the user just chose those actions). Spawn one clean subsession per started item (`references/subsession-protocol.md`). Leave unchosen FR rows in For review unless the user declined them.
- **Decline some.** Delete those FR rows. Record each declined item in **Open Questions → Approved → Open questions** as a closed item with a note that the user declined it.
- **Edit a next step.** Rewrite the FR row (or the Approved line, if already approved) as the user worded it, then ask again before starting.
- **Hold.** Leave the FR rows pending and do not spawn.

When a subsession returns, merge as usual (SKILL.md step 6). After that review is fully decided, generate the next batch of next steps again.

## How a research subsession should work

The packet names one question and a primary route. The subsession then uses every available means that can answer that question: web search, product and pricing pages, app stores, papers and guidelines, public docs, community threads. It tries another route when the first is thin, and it records what it tried. It never invents a user, a number, or a quote. User research that needs real people returns an interview plan and the remaining unknown, not synthetic interview quotes.
