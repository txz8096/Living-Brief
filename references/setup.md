# Setup — connecting Google Docs and creating your template

Living Brief keeps every brief as a **Google Doc** copied from a styled **Design Brief Template**. Two things must be true before the first brief can be created:

1. The host (Cursor, Claude Code, Grok Build, …) has **Google Drive + Google Docs** connected, signed in as the user.
2. The user has a template Doc in their own Drive — created once from the skill's bundled `assets/design-brief-template.docx` (or supplied by the user).

The skill's first run checks both. This file says exactly how, per host. `doc-protocol.md` §Setup has the protocol rules; this file is the how-to.

## What the agent checks

Look for the Drive tools and the Docs tools in the conversation:

| Capability | Tool names you may see | Needed for |
|---|---|---|
| Create / upload / copy | Drive `create_file`, `copy_file`, `files.copy`; Cursor `google_drive_create_file`, `google_drive_copy_file`; Claude Code `google-workspace` skill tools | Creating the template Doc and each brief |
| Read | Drive `read_file_content`, Docs `read_doc`, Cursor `google_drive_read_file`, `google_docs_read_document` | Syncing, verifying, diffing snapshots |
| Edit | Docs `update_doc`, Cursor `google_docs_*` tools | Writing For review rows and approvals |
| Search | Drive `search`, Cursor `google_drive_search` | Finding an existing brief |

- Tools may be **deferred**: search/load them first ("google drive create file", "google docs update") before concluding they are missing.
- If a search returns nothing, list all available tools once; tool names differ by host.
- A connector that is installed but **turned off in this chat** is different from one that is not installed: if the host shows connectors, say which case it is.
- Drive-only is enough to create the Doc; Docs tools are needed to edit it in place. Without Docs tools, say edits will need the Google Docs connector.

## Step 1 — connect Google (host-specific)

Use the wording for the host the user is in. Wait for the user to confirm before continuing.

### Cursor

1. Open **Settings → Plugins** (or the sidebar **Customize → Plugins**), or type `/add-plugin google-drive` and `/add-plugin google-docs` in the chat input.
2. Install **Google Drive** and **Google Docs**.
3. Click **Install / Connect** and finish Google sign-in; allow access.
4. Tell the agent "connected" — it re-checks the tools and continues.

### Claude Code

1. The `google-workspace` skill's connectors (Google Drive, Google Docs) must be enabled for the session, signed in with the user's Google account.
2. If they are not present, say: "Turn on the Google Drive and Google Docs connectors for this session (claude.ai connectors / `/mcp`), then say `living brief` again."

### Grok Build / other MCP hosts

1. Open the host's **Connectors / Integrations** settings and enable Google Drive and Google Docs (MCP).
2. Authorize with the user's Google account.
3. Return to the chat and say `living brief`.

### No connector possible (headless, no Google account, user refuses)

Offer the two non-connector paths from the gate message:
- **Manual import:** open `assets/design-brief-template.html` in a browser (or drag `assets/design-brief-template.docx` into Google Drive → it becomes a Google Doc), then send the Doc link back. The agent records it in `template.txt` and works with the Doc on hosts that do have a connector; on a host with no connector at all it can only open the link and save pending notes.
- **Local markdown draft:** only if the user explicitly chooses it — `references/design-brief-template.md` copied to `<project>/brief.md`. No template styles, no sync to Google Docs.

## Step 2 — create the user's template Doc

Once connected, create the template **in the user's Drive** (not in a shared folder, not the owner's Doc):

1. Read `assets/design-brief-template.docx` from the skill folder (base64).
2. Drive `create_file`:
   - name: `Design Brief Template — Living Brief`
   - content: the base64 of `assets/design-brief-template.docx`
   - content MIME type: `application/vnd.openxmlformats-officedocument.wordprocessingml.document`
   - target: `application/vnd.google-apps.document` (convert)
   - If the connector's parameter names differ (e.g. `name` vs `title`, `contentBase64` vs `fileContent`), read the tool schema and map them. If the connector only accepts text, upload `assets/design-brief-template.html` with `contentMimeType: "text/html"` and `textContent` — Drive converts it to a Google Doc; headings and tables survive, some CSS styling may be dropped. Say so if you had to use this route.
3. Verify with a plain-text read of the new Doc:
   - 14 bucket headings: `✅ Approved` × 7 and `🟡 For review` × 7 (ASCII: "Approved", "For review")
   - 14 tables (7 review tables + claims, success criteria, research questions, hypotheses, evidence log, history, concepts)
   - the added fields/tables present once: My direction, Hypotheses table (`Evidence for` header), Evidence log, Concepts & prototypes, Decisions & stakeholders
   - no leftover example rows (`e.g. 40% drop off…`, `RQ1`, `H1`, `E1`, `C1`, `[hero user]`); the only bracketed placeholder left is `[YYYY-MM-DD]` in `Last synced:`
4. Save the new Doc's URL as the install-level template:
   ```
   template: https://docs.google.com/document/d/<templateFileId>/edit
   ```
   in `<skill folder>/template.txt` (or `~/.living-brief/template.txt` if the skill folder is read-only).
5. Tell the user in one line: "已在你的 Google Drive 里建好模板 [Design Brief Template — Living Brief](<url>)，以后的 brief 都从它复制。"

### The user already has a template

If the user already has their own Design Brief Template Doc (e.g. the owner's copy, or one they built), ask for its link and save it in `template.txt` (or `template: <url>` in the project's `.living-brief/pointer`). The skill copies that Doc instead of uploading the bundled asset. If that Doc is an older version without the buckets, the copy gets the extensions inserted per `doc-protocol.md` §Extensions.

## Step 3 — continue

With `template.txt` written, return to the engagement loop: create the brief by copying the template (`doc-protocol.md` §Creating a brief), open it in the preview, and start intake.

## Troubleshooting

| Symptom | What to say / do |
|---|---|
| "No such tool available" | Tools are deferred or named differently — search/load them, or list all tools once. |
| `create_file` fails on a binary upload | Fall back to the HTML route (`text/html` + `textContent`), then to manual import. |
| 403 / permission denied | Drive's `drive.file` grant only touches files this app created; the template created by the skill is fine. For a user-supplied template Doc, ask them to share it with the agent's Google account or use the copy link. |
| Drive refuses to move/rename a file it didn't create | Expected under `drive.file`. Don't retry; create the brief from the bundled asset instead. |
| Google sign-in expired mid-session | Treat as "unavailable": re-run the gate, don't silently switch to markdown. |
| Skill folder is read-only | Save `template.txt` in `~/.living-brief/template.txt` and read that path as the fallback. |
