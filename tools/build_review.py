#!/usr/bin/env python3
"""Build the Living Brief review page (one self-contained HTML file) from .living-brief/brief.md.

The brief is plain markdown (the only source of truth). This script parses it,
checks it, renders <project>/living-brief.html, and can serve it on 127.0.0.1
so the user reviews it in a browser: edit any proposal in place, click Approve
or Decline, copy the decision sentence the page composes, paste it back into chat.

Styled with the Second Look design system: Manrope / Inter / JetBrains Mono
(embedded from assets/review-fonts.css), dark by default with a light mode
switch, hairline cards, one Proof Pink accent. No network, no connectors.

Usage:
  python3 tools/build_review.py [--project DIR] [--init] [--serve] [--port 8765] [--open]
  python3 tools/build_review.py --check [--project DIR]
  python3 tools/build_review.py --emit-template
"""
import argparse
import html
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
FONTS_PATH = SKILL_DIR / "assets" / "review-fonts.css"
STATE_DIR = ".living-brief"
BRIEF_FILE = "brief.md"
POINTER_FILE = "pointer"
PAGE_FILE = "living-brief.html"
EMPTY_FIELD = "— Not decided yet"
EMPTY_REVIEW = "Nothing waiting for review"
EMPTY_DECISIONS = {"", "—", "-", "–"}
DEFAULT_PORT = 8765
SERVER_LABEL = "com.livingbrief.preview"
REVIEW_HEADERS = ["#", "Proposed content or change", "Field", "Source", "Decision"]

# ---------------------------------------------------------------- content model


def F(label, hint, key=None, table=None, aliases=(), display=None):
    """One field of the brief. `label` is the heading in brief.md; `display` overrides the UI label."""
    return {
        "key": key or label,
        "label": display or label,
        "heading": label,
        "hint": hint,
        "table": table,
        "aliases": tuple(aliases),
    }


SECTIONS = [
    {
        "name": "Background", "slug": "background",
        "fields": [
            F("The ask, in one sentence", "what triggered this project, in one sentence", aliases=("The ask",)),
            F("The problem, in one sentence", "who is stuck, on what, and why it matters. No solution language", aliases=("The problem",)),
            F("Why now", "background, history, and what was tried before"),
            F("Seed material", "related links, references, competitors — one line on why each matters"),
        ],
    },
    {
        "name": "Product", "slug": "product",
        "fields": [
            F("Vision", "what the product is and the change it promises"),
            F("Unique value proposition", "what makes this worth choosing over the alternatives"),
            F("My direction", 'digested direction the user has set: references, sketches, "make it feel like…"'),
            F("Scope & non-goals", "2–3 key flows in scope; what is explicitly out of scope"),
            F('What "done" looks like for the user', "the end state after the main action — confirmation, undo, original state restored"),
        ],
    },
    {
        "name": "Users", "slug": "users",
        "fields": [
            F("Archetypes", "one block per archetype. Describe behavior and context, not demographics"),
            F("One concrete moment", "a scene you could describe on a call: who is doing what, while what else is happening"),
            F("Goal / job to be done", "what they are trying to accomplish"),
            F("Current journey & workarounds", "what they do today, step by step"),
            F("Pain points", "where they get stuck, with evidence links"),
            F("Secondary & edge users", "first-time vs. repeat, non-technical, multi-role, accessibility needs, failure states"),
        ],
    },
    {
        "name": "Market", "slug": "market",
        "fields": [
            F("Competitors & references", "links + one line on why each is relevant"),
            F("Market goals", "where we want to differ, and what we refuse to copy"),
            F("What we know, assume, and don't know",
              "label every claim so guesses never turn into requirements",
              key="claims", display="Claims table",
              table=["Claim", "Label", "Source", "Confidence"],
              aliases=("claims", "Claims table")),
        ],
    },
    {
        "name": "Design Goals", "slug": "design-goals",
        "fields": [
            F("Definition of done", "how we know the design work is finished, and where the engagement ends"),
            F("Success criteria", "per archetype, not just the hero journey",
              table=["Archetype", 'What "solved" looks like', "How we'll measure", "Baseline", "Target"]),
            F("Research questions", "open, directional questions — questions are first-class",
              table=["#", "Question", "Route", "Status", "Answer / source"]),
            F("Hypotheses", "a belief written so it can be proven wrong: who, what observable behavior, under what condition, and why",
              table=["ID", "Hypothesis", "Status", "Evidence for", "Evidence against", "What would change our mind", "Work resting on it"]),
            F("Riskiest assumption", "the one that, if wrong, breaks the whole idea"),
        ],
    },
    {
        "name": "Constraints & Risks", "slug": "constraints",
        "fields": [
            F("Constraints", "technical, accessibility (e.g. WCAG 2.2 AA), legal / compliance, time / budget / people"),
            F("Risks & dependencies", "what could go wrong; what sits on the critical path"),
            F("What to avoid", "don'ts — colors, patterns, tone, stock imagery, solutions already rejected"),
            F("Authority (if an agent reads this brief)", "what it may change without asking / what it must escalate to a human / what stays fixed"),
        ],
    },
    {
        "name": "Living Brief", "slug": "living-brief",
        "fields": [
            F("Open questions & next steps", "what is still unanswered — owner, by when, route"),
            F("Evidence log", "one row per evidence item — subsession findings and user reactions to concepts — with its source link",
              table=["ID", "Date", "Finding", "Source", "Bears on (H/RQ)"]),
            F("History", "superseded beliefs and wording, kept with what replaced them and why. Approved changes only",
              table=["Date", "What changed", "Old wording", "New wording", "Why / evidence"]),
            F("Concepts & prototypes", "links to everything made for this brief. The work itself lives elsewhere",
              table=["ID", "Name", "Version", "Link", "Date", "Tests (hypothesis / RQ id)", "Status", "Note"]),
            F("Decisions & stakeholders", "who needs to read this — design, eng, PM, client; where people see the problem differently"),
        ],
    },
]

ACTIONS = {"add", "replace", "status change"}
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")
CALLOUT_RE = re.compile(r"^\*\*(.+?):\*\*\s*(.*)$")
MARKER_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*·\s*brief\s+(v\d+)\s*·\s*awaiting review:\s*(\d+)\s*·\s*next FR:\s*(\d+)\s*$")
ROUTE_RE = re.compile(r"\s*[（(]route:\s*[^）)]+[）)]\s*$")
SEP_CELL_RE = re.compile(r"^:?-+:?$")


def strip_emoji(s):
    return EMOJI_RE.sub("", s).strip()


def norm_label(s):
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", s).strip().rstrip(".").lower()


def find_section(name):
    n = norm_label(strip_emoji(name))
    for s in SECTIONS:
        if norm_label(s["name"]) == n or s["slug"] == n:
            return s
    return None


def field_lookup(section):
    d = {}
    for f in section["fields"]:
        for name in (f["key"], f["label"], f["heading"], *f["aliases"]):
            d[norm_label(name)] = f
    return d


def is_undecided(value):
    v = (value or "").strip()
    return v in ("", EMPTY_FIELD, "- Not decided yet", "– Not decided yet", "Not decided yet")


# ---------------------------------------------------------------- markdown tables

def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, i = [], [], 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] in "|\\":
            cur.append(s[i + 1])
            i += 2
            continue
        if ch == "|":
            cells.append("".join(cur).strip())
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def is_sep_row(cells):
    return bool(cells) and all(SEP_CELL_RE.match(c.replace(" ", "")) for c in cells)


def parse_table(lines):
    table_lines = [l.strip() for l in lines if l.strip().startswith("|")]
    if not table_lines:
        return None, []
    rows = [split_row(l) for l in table_lines]
    header = rows[0]
    body = [r for r in rows[1:] if not is_sep_row(r)]
    return header, body


def is_empty_row(cells):
    return all(c.strip() in ("", "—", "-", "–", EMPTY_REVIEW, "Nothing yet") for c in cells)


def clean_cell(cell):
    return re.sub(r"<br\s*/?>", "\n", cell, flags=re.I).strip()


# ---------------------------------------------------------------- parse & validate

def parse_brief(text):
    lines = text.splitlines()
    res = {"title": "", "meta": {}, "sections": [], "marker": None, "problems": []}
    for spec in SECTIONS:
        res["sections"].append({
            "name": spec["name"], "slug": spec["slug"], "spec": spec,
            "fields": {f["key"]: {"text": "", "rows": []} for f in spec["fields"]},
            "pending": [], "raw_review": [],
        })
    by_name = {norm_label(s["name"]): s for s in res["sections"]}

    cur_sec = None
    cur_bucket = None
    cur_field = None
    buf = []

    def flush_field():
        nonlocal buf, cur_field
        if cur_field is None or cur_sec is None:
            buf = []
            return
        f = cur_field
        raw = list(buf)
        buf = []
        store = cur_sec["fields"][f["key"]]
        if f["table"]:
            header, rows = parse_table(raw)
            if header is None:
                body = "\n".join(l.strip() for l in raw if l.strip())
                if body and not is_undecided(body):
                    res["problems"].append(f"table field “{f['heading']}” in {cur_sec['name']} has no markdown table")
                return
            got = [norm_label(h) for h in header[:len(f["table"])]]
            want = [norm_label(h) for h in f["table"]]
            if got != want:
                res["problems"].append(
                    f"table under “{f['heading']}” in {cur_sec['name']} has header {header}; expected {f['table']}")
            out = []
            for r in rows:
                if is_empty_row(r):
                    continue
                r = r[:len(f["table"])] + [""] * max(0, len(f["table"]) - len(r))
                out.append(r)
            store["rows"] = out
        else:
            body = "\n".join(l.rstrip() for l in raw).strip()
            store["text"] = "" if is_undecided(body) else body

    for ln in lines:
        s = ln.rstrip()
        if s.startswith("## "):
            flush_field()
            cur_field = None
            cur_bucket = None
            sec = by_name.get(norm_label(strip_emoji(s[3:])))
            if sec is None:
                res["problems"].append(f"unknown section heading: {s.strip()}")
                cur_sec = None
            else:
                cur_sec = sec
            continue
        if s.startswith("### "):
            flush_field()
            cur_field = None
            h = norm_label(strip_emoji(s[4:]))
            if h == "approved":
                cur_bucket = "approved"
            elif h == "for review":
                cur_bucket = "review"
            else:
                res["problems"].append(f"unknown bucket heading: {s.strip()} (want “### Approved” or “### For review”)")
                cur_bucket = None
            continue
        if s.startswith("#### "):
            flush_field()
            cur_field = None
            if cur_bucket != "approved" or cur_sec is None:
                res["problems"].append(f"field heading outside Approved: {s.strip()}")
                continue
            label = s[5:].strip()
            f = field_lookup(cur_sec["spec"]).get(norm_label(label))
            if f is None:
                res["problems"].append(f"unknown field “{label}” in {cur_sec['name']}")
            else:
                cur_field = f
            continue
        if s.startswith("# ") and not res["title"]:
            res["title"] = s[2:].strip()
            continue
        if cur_sec is None:
            m = CALLOUT_RE.match(s.strip())
            if m:
                res["meta"][m.group(1).strip()] = m.group(2).strip()
            continue
        if cur_bucket == "approved" and cur_field is not None:
            buf.append(s)
        elif cur_bucket == "review":
            cur_sec["raw_review"].append(s)
    flush_field()

    for sec in res["sections"]:
        header, rows = parse_table(sec["raw_review"])
        if header is None:
            res["problems"].append(f"section {sec['name']} has no For review table")
            continue
        got = [norm_label(h) for h in header[:len(REVIEW_HEADERS)]]
        want = [norm_label(h) for h in REVIEW_HEADERS]
        if got != want:
            res["problems"].append(f"For review table in {sec['name']} has header {header}; expected {REVIEW_HEADERS}")
        for r in rows:
            r = r + [""] * (len(REVIEW_HEADERS) - len(r))
            fr, content, fieldcell, source, decision = (c.strip() for c in r[:5])
            if fr in ("", "—", "-", "–", "#") or fr.startswith("—"):
                if content in ("", EMPTY_REVIEW):
                    continue
                res["problems"].append(f"row without FR id in {sec['name']} For review: {content[:40]!r}")
                continue
            if not re.match(r"^FR-\d+$", fr):
                res["problems"].append(f"bad FR id “{fr}” in {sec['name']} For review")
                continue
            p = {
                "fr": fr,
                "content": clean_cell(content),
                "field_raw": fieldcell,
                "source": source,
                "decision": decision,
                "target": "",
                "section": sec["name"],
                "action": "",
            }
            tsec, f, action = resolve_target(fieldcell, res["problems"])
            if tsec is not None and f is not None:
                p["target"] = f"{tsec['slug']}::{f['key']}"
                p["action"] = action
                if action not in ACTIONS:
                    res["problems"].append(f"{fr}: unknown action “{action}” in Field cell (want add, replace or status change)")
            sec["pending"].append(p)
    return res


def resolve_target(field_raw, problems):
    m = re.match(r"^(.*?)\s*(?:→|->)\s*(.*?)\s*·\s*(.+)$", field_raw)
    if not m:
        problems.append(f"bad Field cell {field_raw!r} (want “Section → field · add|replace|status change”)")
        return None, None, ""
    sec_name, fname, action = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
    sec = find_section(sec_name)
    if sec is None:
        problems.append(f"unknown section in Field cell: {sec_name!r}")
        return None, None, action
    f = field_lookup(sec).get(norm_label(fname))
    if f is None:
        problems.append(f"unknown field in Field cell: {fname!r} ({sec['name']})")
        return sec, None, action
    return sec, f, action


def validate(res):
    problems = list(res["problems"])
    pending_all = [p for sec in res["sections"] for p in sec["pending"]]
    ids = [p["fr"] for p in pending_all]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        problems.append(f"duplicate FR ids: {', '.join(dups)}")
    for p in pending_all:
        if p["decision"] not in EMPTY_DECISIONS:
            problems.append(f"{p['fr']} still has Decision “{p['decision']}” in the For review table — apply it and remove the row")
    marker_str = res["meta"].get("Last synced", "")
    m = MARKER_RE.match(marker_str)
    if not m:
        problems.append(f"Last synced marker missing or malformed: {marker_str!r}")
    else:
        date, ver, awaiting, next_fr = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
        res["marker"] = {"date": date, "version": ver, "awaiting": awaiting, "next_fr": next_fr}
        if awaiting != len(pending_all):
            problems.append(f"marker says awaiting review: {awaiting}, but {len(pending_all)} FR rows are pending")
        nums = [int(i.split("-")[1]) for i in ids]
        max_num = max(nums) if nums else 0
        if next_fr <= max_num:
            problems.append(f"marker says next FR: {next_fr}, but FR-{max_num} is already used")
        if next_fr < 1:
            problems.append("next FR must be 1 or more")
    for sec in res["sections"]:
        for f in sec["spec"]["fields"]:
            v = sec["fields"][f["key"]]
            cells = [c for row in v["rows"] for c in row] if f["table"] else [v["text"]]
            for c in cells:
                if "[YYYY-MM-DD]" in c or "[Project]" in c:
                    problems.append(f"placeholder left in {sec['name']} → {f['heading']}")
                    break
    if "[YYYY-MM-DD]" in res["meta"].get("Last synced", ""):
        problems.append("placeholder [YYYY-MM-DD] left in Last synced")
    return problems


def count_filled(sec):
    n = 0
    for f in sec["spec"]["fields"]:
        v = sec["fields"][f["key"]]
        if (v["rows"] if f["table"] else v["text"]):
            n += 1
    return n


# ---------------------------------------------------------------- template markdown

def render_template_md():
    out = []
    out.append("# <Project> — Living Brief")
    out.append("")
    out.append("A designer's brief, not a spec. Written before design starts, kept alive while the work happens.")
    out.append("")
    out.append("**Project:** — Not decided yet")
    out.append("**Owner / date / status:** — Not decided yet")
    out.append("**Decision this brief informs:** — Not decided yet")
    out.append("**Final approver:** — Not decided yet")
    out.append("**Last synced:** [YYYY-MM-DD] · brief v1 · awaiting review: 0 · next FR: 1")
    out.append("")
    out.append("How to use: fill only what you can back up. Label every claim as a fact (with a source link), assumption, or guess. Anything you can't answer becomes a research question, not plausible text.")
    for sec in SECTIONS:
        out.append("")
        out.append(f"## {sec['name']}")
        out.append("")
        out.append("### Approved")
        out.append("")
        for f in sec["fields"]:
            out.append(f"#### {f['heading']}")
            out.append("")
            if f["table"]:
                out.append("| " + " | ".join(f["table"]) + " |")
                out.append("|" + "|".join("---" for _ in f["table"]) + "|")
                out.append("| " + " | ".join(["Nothing yet"] + ["—"] * (len(f["table"]) - 1)) + " |")
            else:
                out.append(EMPTY_FIELD)
            out.append("")
        out.append("### For review")
        out.append("")
        out.append("| " + " | ".join(REVIEW_HEADERS) + " |")
        out.append("|---|---|---|---|---|")
        out.append(f"| — | {EMPTY_REVIEW} | — | — | — |")
        out.append("")
    out.append("---")
    out.append("")
    out.append("Nothing is silently overwritten — approved changes move old wording to History. Reread this brief at every major decision.")
    out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- render helpers

def esc(s):
    return html.escape(s, quote=True)


def inline_md(s):
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s


def render_text_blocks(raw):
    blocks = [b.strip() for b in re.split(r"\n\s*\n", raw.strip()) if b.strip()]
    out = []
    for b in blocks:
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        if all(re.match(r"^[-*]\s+", l) for l in lines):
            items = "".join("<li>" + inline_md(re.sub(r"^[-*]\s+", "", l)) + "</li>" for l in lines)
            out.append(f"<ul>{items}</ul>")
        else:
            out.append("<p>" + "<br>".join(inline_md(l) for l in lines) + "</p>")
    return "".join(out)


def cell_html(c):
    c = (c or "").strip()
    if c in ("", "—", "-", "–"):
        return "—"
    if re.match(r"^https?://\S+$", c):
        u = esc(c)
        return f'<a href="{u}" target="_blank" rel="noopener">{esc(c)}</a>'
    return "<br>".join(inline_md(l) for l in c.split("\n"))


def cjk_present(text):
    return bool(re.search(r"[\u4e00-\u9fff]", text or ""))


def join_hypotheses(bodies):
    """Chinese hypotheses read as one run with ； and 。; English ones with ; and ."""
    bodies = [b.strip().rstrip("。；;. ") for b in bodies]
    if cjk_present("".join(bodies)):
        return "；".join(bodies) + "。"
    return "; ".join(bodies) + "."


def render_content(text):
    """Pretty-print a proposal body. RQ / H lists become one clean paragraph each."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if len(lines) > 1 and all(re.match(r"^RQ\d+:", l) for l in lines):
        items = []
        for i, l in enumerate(lines, 1):
            m = re.match(r"^RQ\d+:\s*(.*)$", l)
            body = ROUTE_RE.sub("", m.group(1)).strip()
            items.append(f"{i}. {html.escape(body)}")
        return f'<p class="rq-run">{"<br>".join(items)}</p>'
    if len(lines) > 1 and all(re.match(r"^H\d+ \(", l) for l in lines):
        bodies = []
        for l in lines:
            m = re.match(r"^(H\d+) \((.*?)\):\s*(.*)$", l)
            bodies.append(m.group(3).strip())
        return f'<p class="h-run">{html.escape(join_hypotheses(bodies))}</p>'
    return "".join(f"<p>{html.escape(l)}</p>" for l in lines)


def plain_text(text):
    """The text a reader sees, used to tell whether a card was edited in place."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) > 1 and all(re.match(r"^RQ\d+:", l) for l in lines):
        out = []
        for i, l in enumerate(lines, 1):
            m = re.match(r"^RQ\d+:\s*(.*)$", l)
            body = ROUTE_RE.sub("", m.group(1)).strip()
            out.append(f"{i}. {body}")
        return "\n".join(out)
    if len(lines) > 1 and all(re.match(r"^H\d+ \(", l) for l in lines):
        bodies = []
        for l in lines:
            m = re.match(r"^(H\d+) \([^)]*\):\s*(.*)$", l)
            bodies.append(m.group(2).strip())
        return join_hypotheses(bodies)
    return "\n".join(lines)


def field_html(sec, f, state):
    fid = f"{sec['slug']}::{f['key']}"
    filled = bool(state["rows"]) if f["table"] else bool(state["text"])
    out = [f'<div class="field{" filled" if filled else ""}" data-field="{esc(fid)}">',
           f'<div class="field-head"><div class="flabel">{esc(f["label"])}</div><div class="def">{esc(f["hint"])}</div></div>',
           '<div class="field-body">']
    if f["table"]:
        headers = f["table"]
        th = "".join(f"<th>{esc(h)}</th>" for h in headers)
        if filled:
            trs = "".join("<tr>" + "".join(f"<td>{cell_html(c)}</td>" for c in row) + "</tr>" for row in state["rows"])
            out.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
        else:
            out.append(f'<div class="field-value empty">{EMPTY_FIELD}</div>')
            empty_cells = ["Nothing yet"] + ["—"] * (len(headers) - 1)
            td = "".join(f"<td>{esc(c)}</td>" for c in empty_cells)
            out.append(f'<div class="tbl field-empty-table"><table><thead><tr>{th}</tr></thead>'
                       f'<tbody><tr class="empty-row">{td}</tr></tbody></table></div>')
    elif filled:
        out.append(f'<div class="field-value">{render_text_blocks(state["text"])}</div>')
    else:
        out.append(f'<div class="field-value empty">{EMPTY_FIELD}</div>')
    out.append('<div class="field-approved"></div></div></div>')
    return "".join(out)


def load_fonts():
    if FONTS_PATH.exists():
        return FONTS_PATH.read_text(encoding="utf-8").strip()
    return ""


def build_page(res):
    marker = res["marker"] or {"date": "—", "version": "v1", "awaiting": 0, "next_fr": 1}
    meta = res["meta"]
    title_project = re.sub(r"\s*—\s*Living Brief\s*$", "", res["title"]).strip()
    project = meta.get("Project", "").strip()
    if is_undecided(project):
        project = title_project or "Living Brief"
    owner_line = meta.get("Owner / date / status", EMPTY_FIELD).strip() or EMPTY_FIELD
    decision = meta.get("Decision this brief informs", EMPTY_FIELD).strip() or EMPTY_FIELD
    approver = meta.get("Final approver", EMPTY_FIELD).strip() or EMPTY_FIELD

    status = None
    parts = [p.strip() for p in owner_line.split("·")]
    if len(parts) >= 3 and parts[-1] and not parts[-1].startswith("—"):
        status = parts[-1]

    pending_total = sum(len(s["pending"]) for s in res["sections"])
    lead = (f'<strong>This brief is {esc(status)}.</strong> ' if status
            else '<strong>This brief.</strong> ')
    if pending_total:
        plural = "" if pending_total == 1 else "s"
        verb = "is" if pending_total == 1 else "are"
        body = f'{pending_total} proposal{plural} {verb} waiting for your review. Edit any wording in place, then Approve or Decline.'
    else:
        body = 'Nothing is waiting for review. New proposals from the agent will appear here.'
    summary = f'<p class="summary" id="summary">{lead}<span id="summary-body">{body}</span></p>'

    toc_html = "\n".join(f'<a href="#{s["slug"]}"><span>{esc(s["name"])}</span></a>' for s in SECTIONS)

    sections_html = []
    for sec in res["sections"]:
        spec = sec["spec"]
        fields_html = "".join(field_html(sec, f, sec["fields"][f["key"]]) for f in spec["fields"])

        cards_html = []
        for p in sec["pending"]:
            body = render_content(p["content"])
            raw = esc(plain_text(p["content"]))
            first = p["content"].splitlines()[0] if p["content"] else ""
            title = first[:46] + ("…" if len(first) > 46 else "")
            target_label = next((f["label"] for f in spec["fields"] if f"{sec['slug']}::{f['key']}" == p["target"]), p["target"])
            cards_html.append(
                f'<article class="icard card" data-fr="{esc(p["fr"])}" data-target="{esc(p["target"])}" data-raw="{raw}">'
                f'<div class="ic-head"><span class="rank">{esc(p["fr"].replace("FR-", ""))}</span>'
                f'<div class="ic-title"><h3>{esc(title)}</h3>'
                f'<p class="ic-tags"><span class="pill conf">{esc(p["action"])}</span>'
                f'<span class="target">{esc(sec["name"])} → {esc(target_label)}</span>'
                f'<span class="source">{esc(p["source"])}</span></p></div></div>'
                f'<div class="content ic-summary editable" contenteditable="true" spellcheck="false" role="textbox" aria-multiline="true" aria-label="Proposal {esc(p["fr"])}, editable">{body}</div>'
                f'<div class="fix-actions card-actions">'
                f'<button class="fix-approve" data-act="approve">Approve</button>'
                f'<button data-act="decline">Decline</button>'
                f'</div></article>'
            )
        if not cards_html:
            cards_html.append('<p class="def review-empty">Nothing waiting for review</p>')
        n_pending = len(sec["pending"])
        sec_count = (f'<span class="sec-count" data-sec-count="{sec["slug"]}">{n_pending} pending</span>' if n_pending
                     else f'<span class="sec-count" data-sec-count="{sec["slug"]}">Nothing pending</span>')
        n_appr = count_filled(sec)
        open_attr = " open" if n_appr else ""
        sum_meta = f"{n_appr} approved" if n_appr else "Nothing approved yet"

        sections_html.append(
            f'<section class="part section" id="{sec["slug"]}">'
            f'<div class="part-head"><h2>{esc(sec["name"])}</h2>{sec_count}</div>'
            f'<details class="approved" data-slug="{sec["slug"]}"{open_attr}>'
            f'<summary class="sec-head"><svg class="chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 3l5 5-5 5"/></svg><h3>Approved</h3><span class="sum-meta">{sum_meta}</span></summary>'
            f'<div class="fields">{fields_html}</div>'
            f'</details>'
            f'<section class="review">'
            f'<div class="sec-head"><h3>For review</h3></div>'
            f'<div class="cards">{"".join(cards_html)}</div>'
            f'</section>'
            f'</section>'
        )

    page = TEMPLATE
    replacements = {
        "__FONTS__": load_fonts(),
        "__TOC__": toc_html,
        "__MAIN__": "\n".join(sections_html),
        "__SUMMARY__": summary,
        "__PENDING__": str(pending_total),
        "__PROJECT__": esc(project),
        "__OWNER__": esc(owner_line),
        "__DECISION__": esc(decision),
        "__DECISION_CLASS__": "undecided" if is_undecided(decision) else "",
        "__APPROVER__": esc(approver),
        "__APPROVER_CLASS__": "undecided" if is_undecided(approver) else "",
        "__DATE__": esc(marker["date"]),
        "__VERSION__": esc(marker["version"]),
        "__NEXTFR__": esc(str(marker["next_fr"])),
        "__TRAY_HIDDEN__": " hidden" if pending_total == 0 else "",
        "__LANG__": "zh-CN" if cjk_present(res["title"] + " ".join(sec["name"] for sec in res["sections"])) else "en",
        "__REVIEW_ONLY_LABEL__": "只看待审阅" if cjk_present(res["title"]) else "Review only",
        "__REVIEW_ONLY_TITLE__": "只显示 For review 的提案" if cjk_present(res["title"]) else "Show only proposals waiting for review",
    }
    for k, v in replacements.items():
        page = page.replace(k, v)
    return page


TEMPLATE = r"""<!doctype html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>__PROJECT__ — Living Brief</title>
<style>
__FONTS__
/* ---- Second Look tokens ---- */
:root {
  --bg: #0A0A0A; --surface: #171717; --surface-2: #262626; --fg: #FAFAFA; --muted: #A1A1A1; --faint: #8A8A8A; --term-quiet: #737373;
  --line: rgb(255 255 255 / .1); --line-strong: rgb(255 255 255 / .15); --primary: #E5E5E5; --on-primary: #171717;
  --accent: #F2A7B8; --accent-fill: #F2A7B8; --accent-strong: #F8C8D3; --on-accent: #0A0A0A;
  --accent-soft: rgb(242 167 184 / .08); --accent-soft-2: rgb(242 167 184 / .28);
  --p1: #FF6568; --code-bg: #0A0A0A; --term-code: rgb(0 0 0 / .08); --drawer-shadow: rgb(0 0 0 / .4);
  --display: "Manrope", "PingFang SC", ui-sans-serif, system-ui, sans-serif;
  --sans: "Inter", "PingFang SC", ui-sans-serif, system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
  --r-4: 4px; --r-6: 6px; --r-8: 8px; --r-10: 10px; --r-14: 14px; --r-pill: 9999px;
  color-scheme: dark;
}
:root[data-mode="light"] {
  --bg: #FAFAFA; --surface: #FFFFFF; --surface-2: #F5F5F5; --fg: #0A0A0A; --muted: #525252; --faint: #6B6B6B; --term-quiet: #A3A3A3;
  --line: rgb(0 0 0 / .1); --line-strong: rgb(0 0 0 / .15); --primary: #171717; --on-primary: #FAFAFA;
  --accent: #B02A55; --accent-strong: #8A1F42;
  --accent-soft: rgb(176 42 85 / .07); --accent-soft-2: rgb(176 42 85 / .28);
  --p1: #C81E2B; --code-bg: #F5F5F5; --term-code: rgb(255 255 255 / .16); --drawer-shadow: rgb(0 0 0 / .14);
  color-scheme: light;
}
html, body { background: var(--bg); }
html { overflow-x: clip; -webkit-text-size-adjust: 100%; text-size-adjust: 100%; scroll-padding-top: 80px; }
body { margin: 0; color: var(--fg); font: 16px/1.55 var(--sans); overflow-wrap: anywhere; -webkit-font-smoothing: antialiased; }
h1, h2, h3, h4 { margin: 0; font-family: var(--display); font-weight: 700; letter-spacing: -0.025em; line-height: 1.2; text-wrap: balance; }
p { margin: 0; }
b, strong { font-weight: 600; color: var(--fg); }
a { color: var(--accent); }
code, pre { font-family: var(--mono); font-size: 0.86em; }
.muted { color: var(--muted); }
.def { font-size: 14px; line-height: 1.5; color: var(--muted); }
table { width: 100%; border-collapse: collapse; font-size: 14px; line-height: 1.35; }
th { font-size: 14px; line-height: 1.4; font-weight: 500; color: var(--muted); }
th, td { overflow-wrap: break-word; text-align: left; vertical-align: top; padding: 12px 8px; border-bottom: 1px solid var(--line); }
th:first-child, td:first-child { padding-left: 20px; }
th:last-child, td:last-child { padding-right: 20px; }
tbody tr:last-child :is(th, td) { border-bottom: 0; }

/* ---- app bar ---- */
.appbar { position: sticky; top: 0; z-index: 50; display: flex; justify-content: space-between; align-items: center; height: 64px; padding-right: 24px; background: var(--surface); border-bottom: 1px solid var(--line); }
.bar-brand { display: flex; flex: none; align-items: center; gap: 14px; box-sizing: border-box; min-width: 256px; padding: 0 24px; }
.brand { display: inline-flex; align-items: center; gap: 10px; line-height: 0; text-decoration: none; }
.brand-mark { width: 10px; height: 10px; border-radius: 50%; background: var(--accent-fill); display: block; flex: none; }
.brand-name { font-family: var(--display); font-weight: 700; font-size: 16px; letter-spacing: -0.02em; color: var(--fg); line-height: 1; }
.early { flex: none; display: inline-flex; align-items: center; height: 20px; box-sizing: border-box; padding: 0 8px; border: 1px solid var(--line-strong); border-radius: var(--r-pill); font-size: 12px; line-height: 1; font-weight: 500; white-space: nowrap; color: var(--fg); overflow: hidden; text-overflow: ellipsis; max-width: 280px; }
.bar-actions { display: flex; align-items: center; gap: 0; }
button.theme-btn { display: flex; flex: none; align-items: center; justify-content: center; width: 40px; height: 44px; padding: 0; border: 0; background: none; color: var(--muted); }
button.theme-btn:hover { border: 0; background: var(--surface-2); color: var(--fg); }
.theme-btn .moon, :root[data-mode="light"] .theme-btn .sun { display: none; }
:root[data-mode="light"] .theme-btn .moon { display: block; }
.bar-stat { display: inline-flex; align-items: baseline; gap: 6px; margin-right: 14px; font-size: 13px; color: var(--muted); white-space: nowrap; }
.bar-stat b { font-family: var(--mono); font-size: 12px; font-weight: 500; color: var(--fg); font-variant-numeric: tabular-nums; }
.toggle { display: inline-flex; align-items: center; gap: 8px; height: 32px; padding: 0 12px; margin-right: 6px; border: 1px solid var(--line); border-radius: var(--r-8); background: var(--surface); color: var(--muted); font: 500 13px/1 var(--sans); }
.toggle:hover { background: var(--surface-2); border-color: var(--line-strong); color: var(--fg); }
.toggle.on { background: var(--accent-soft); border-color: var(--accent-soft-2); color: var(--accent); }
.toggle .sw { width: 24px; height: 14px; border-radius: var(--r-pill); background: var(--surface-2); position: relative; transition: background .15s; }
.toggle .sw::after { content: ""; position: absolute; left: 2px; top: 2px; width: 10px; height: 10px; border-radius: 50%; background: var(--muted); transition: transform .15s, background .15s; }
.toggle.on .sw { background: var(--accent-soft-2); }
.toggle.on .sw::after { transform: translateX(10px); background: var(--accent); }

/* ---- shell ---- */
.progress { position: sticky; top: 64px; z-index: 49; height: 2px; background: transparent; }
.progress i { display: block; height: 100%; width: 0%; background: var(--accent); transition: width .3s ease; }
.shell { display: grid; grid-template-columns: 256px minmax(0, 1fr); min-height: calc(100dvh - 64px); }
.side { position: sticky; top: 64px; height: calc(100dvh - 64px); min-height: 0; display: flex; align-self: start; flex-direction: column; gap: 32px; box-sizing: border-box; overflow: hidden; padding: 20px; background: var(--surface); border-right: 1px solid var(--line); }
.side-nav { display: grid; flex-shrink: 1; min-height: 44px; overflow-y: auto; gap: 4px; }
.side-nav a { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; box-sizing: border-box; padding: 8px 12px; border-radius: var(--r-8); color: var(--muted); font-size: 14px; line-height: 20px; font-weight: 500; text-decoration: none; }
.side-nav a:hover { color: var(--fg); }
.side-nav a.on, .side-nav a.on:hover { background: var(--accent-soft); color: var(--accent); }
.side-about { position: relative; display: grid; flex-shrink: 0; margin-top: auto; padding: 8px 12px 0; border-top: 1px solid var(--line); font-size: 13px; line-height: 20px; color: var(--muted); }
.side-about div { display: flex; justify-content: space-between; gap: 8px; }
.side-about b { font-weight: 500; color: var(--fg); font-family: var(--mono); font-size: 12px; }
.side-about span:first-child { color: var(--muted); }
.side-foot { margin-top: 12px; color: var(--faint); font-size: 12px; line-height: 1.6; }

.wrap { display: grid; align-content: start; gap: 32px; box-sizing: border-box; width: 100%; max-width: 1184px; min-width: 0; margin: 0 auto; padding: 32px 48px; outline: 0; }
.wrap:focus-visible { outline: 0; }

/* ---- opening ---- */
.opening { display: grid; gap: 32px; }
.opening-head { display: grid; gap: 8px; }
.opening h1 { font-size: 32px; line-height: 1.25; }
.report-span { margin: 0; }
.summary { font-size: 20px; line-height: 1.5; text-wrap: pretty; }
.summary strong { font-weight: 600; }
.meta { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-14); overflow: hidden; }
.meta > div { padding: 12px 20px 13px; border-bottom: 1px solid var(--line); }
.meta > div:nth-child(odd) { border-right: 1px solid var(--line); }
.meta > div:nth-last-child(-n+2) { border-bottom: 0; }
.meta dt { font-size: 12px; font-weight: 500; color: var(--muted); margin-bottom: 2px; }
.meta dd { margin: 0; font-size: 14px; line-height: 20px; color: var(--fg); }
.meta dd.undecided { color: var(--faint); }
.sync { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; font-size: 13px; color: var(--muted); }
.sync b { font-weight: 500; font-family: var(--mono); font-size: 12px; color: var(--fg); }
.sync .pill { color: var(--fg); border-color: var(--line-strong); }

/* ---- sections ---- */
.part { display: grid; gap: 20px; scroll-margin-top: 20px; }
.part-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 16px; }
.part-head h2 { font-size: 28px; line-height: 1.25; }
.sec-count { font-size: 14px; color: var(--muted); font-variant-numeric: tabular-nums; }
.approved, .review { display: grid; gap: 12px; }
.sec-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 4px 16px; }
.sec-head h3 { font-size: 20px; line-height: 1.3; }
.review > .sec-head h3 { color: var(--accent); }

/* Approved is a fold: closed while empty, open once something is approved */
details.approved { display: block; }
details.approved > summary.sec-head { display: flex; align-items: center; gap: 8px; min-height: 36px; padding: 0; list-style: none; cursor: pointer; }
details.approved > summary.sec-head::-webkit-details-marker { display: none; }
details.approved > summary.sec-head h3 { font-size: 20px; line-height: 1.3; color: var(--muted); transition: color .15s; }
details.approved > summary.sec-head:hover h3 { color: var(--accent); }
details.approved > summary.sec-head .chev { flex: none; width: 16px; height: 16px; margin-top: 0; color: var(--muted); transition: transform .15s; }
details.approved[open] > summary.sec-head .chev { transform: rotate(90deg); }
.sum-meta { margin-left: auto; font-size: 13px; line-height: 20px; color: var(--muted); font-variant-numeric: tabular-nums; }
details.approved[open] > summary.sec-head .sum-meta { display: none; }
details.approved > .fields { margin-top: 12px; }
details.approved:not([open]) > .fields { display: none; }

/* ---- approved fields ---- */
.fields { display: grid; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-14); overflow: hidden; }
.field { display: grid; grid-template-columns: 236px minmax(0, 1fr); gap: 24px; padding: 16px 20px; border-bottom: 1px solid var(--line); }
.field:last-child { border-bottom: 0; }
.field-head { display: grid; gap: 2px; align-content: start; }
.flabel { font-size: 13px; line-height: 1.3; font-weight: 500; color: var(--muted); }
.field-value { font-size: 14px; line-height: 1.65; color: var(--fg); }
.field-value.empty { color: var(--faint); }
.field-value ul { margin: 0; padding-left: 18px; display: grid; gap: 4px; }
.field-body { min-width: 0; }
.field-approved:empty { display: none; }
.field-approved { display: grid; gap: 8px; margin-top: 8px; }
.approved-item { padding: 12px 14px; background: var(--accent-soft); border: 1px solid var(--accent-soft-2); border-radius: var(--r-10); font-size: 14px; line-height: 1.65; }
.approved-item .from { display: inline-flex; align-items: center; height: 20px; padding: 0 8px; margin-bottom: 8px; border-radius: var(--r-pill); background: var(--surface-2); color: var(--accent); font-family: var(--mono); font-size: 11px; font-weight: 500; }
.approved-item p { margin: 0 0 6px; }
.approved-item p:last-child { margin-bottom: 0; }
.field.filled .field-value.empty { display: none; }
.field.filled .field-empty-table { display: none; }
.field .tbl { margin-top: 10px; }
.field-body > .tbl:first-child { margin-top: 0; }
.tbl { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--r-14); overscroll-behavior-x: contain; background: var(--bg); }
.tbl table { min-width: 520px; }
.empty-row td { color: var(--faint); }

/* ---- review cards ---- */
.cards { display: grid; gap: 16px; }
.icard { display: grid; grid-template-columns: minmax(0, 1fr); gap: 16px; padding: 20px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-14); scroll-margin-top: 24px; transition: opacity .2s ease, transform .2s ease; }
.ic-head { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 4px 12px; align-items: start; }
.rank { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); font: 700 15px/1 var(--display); font-variant-numeric: tabular-nums; }
.ic-title { min-width: 0; }
.ic-head h3 { font-size: 18px; line-height: 1.45; font-weight: 600; letter-spacing: -0.01em; }
.ic-tags { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; margin-top: 6px; font-size: 13px; line-height: 1.4; color: var(--muted); }
.pill { display: inline-flex; align-items: center; height: 20px; box-sizing: border-box; padding: 0 8px; border: 1px solid transparent; border-radius: var(--r-pill); font-size: 12px; line-height: 1; font-weight: 500; white-space: nowrap; }
.conf { color: var(--fg); background: var(--surface-2); }
.target { color: var(--muted); }
.source { margin-left: auto; color: var(--faint); white-space: nowrap; }
.ic-summary { font-size: 14px; line-height: 22px; text-align: left; color: var(--fg); }
.ic-summary p { margin: 0 0 6px; }
.ic-summary p:last-child { margin-bottom: 0; }
.rq-run { margin: 0; }
.h-run { margin: 0; }

/* review actions sit directly on the card: no extra panel */
.fix-actions { display: flex; flex-shrink: 0; align-items: center; gap: 8px; flex-wrap: wrap; }
.card-actions { justify-content: flex-end; padding-top: 4px; }
.fix-actions button { min-height: 36px; }
button.fix-approve { background: var(--primary); color: var(--on-primary); border-color: var(--primary); padding: 0 16px; font-weight: 600; }
button.fix-approve:hover { background: var(--primary); border-color: var(--primary); opacity: .9; }
button.edit-mark { width: 36px; padding: 0; margin-right: auto; color: var(--muted); background: transparent; border-color: var(--line); font-size: 15px; line-height: 1; }
button.edit-mark:hover { color: var(--accent); border-color: var(--accent-soft-2); background: transparent; }
.ic-summary.editable { padding: 12px 14px; background: var(--bg); border: 1px solid var(--line); border-radius: var(--r-8); outline: 0; cursor: text; transition: border-color .15s; }
.ic-summary.editable:hover { border-color: var(--line-strong); }
.ic-summary.editable:focus-visible, .ic-summary.editable:focus { border-color: var(--accent-soft-2); outline: 2px solid var(--accent); outline-offset: 2px; }
.review-empty { padding: 16px 20px; border: 1px dashed var(--line); border-radius: var(--r-14); color: var(--faint); }

/* ---- done state: all proposals decided ---- */
.done-panel { display: grid; gap: 12px; padding: 20px; background: var(--accent-soft); border: 1px solid var(--accent-soft-2); border-radius: var(--r-14); }
.done-panel[hidden] { display: none; }
.done-panel h2 { font-size: 20px; line-height: 1.3; color: var(--accent); }
.done-steps { margin: 0; padding-left: 20px; display: grid; gap: 8px; font-size: 14px; line-height: 1.6; color: var(--fg); }
.done-steps b { font-weight: 600; }
.tray.done { border-color: var(--accent-soft-2); }
.tray.done .tbtn.copy { animation: copy-pulse 1.8s ease-in-out infinite; }
@keyframes copy-pulse { 0%, 100% { box-shadow: 0 0 0 0 rgb(242 167 184 / .5); } 50% { box-shadow: 0 0 0 7px rgb(242 167 184 / 0); } }
@media (prefers-reduced-motion: reduce) { .tray.done .tbtn.copy { animation: none; } }

/* ---- review-only mode ---- */
body.review-only details.approved { display: none; }
body.review-only .section.no-pending { display: none; }

/* ---- decision tray ---- */
.tray { position: fixed; left: 50%; transform: translateX(-50%); bottom: 18px; width: min(880px, calc(100% - 32px)); z-index: 40; display: flex; align-items: center; gap: 12px; padding: 11px 12px 11px 16px; background: var(--surface); color: var(--fg); border: 1px solid var(--line-strong); border-radius: var(--r-14); box-shadow: 0 14px 40px rgb(0 0 0 / .38); }
.tray[hidden] { display: none; }
.tray-label { display: flex; flex-direction: column; flex: none; min-width: 104px; line-height: 1.35; }
.tray-label b { font-size: 13px; font-weight: 600; }
.tray-label span { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; font-family: var(--mono); }
.msg { flex: 1; min-width: 0; max-height: 74px; overflow: auto; padding: 8px 12px; background: var(--bg); border: 1px solid var(--line); border-radius: var(--r-8); font-family: var(--mono); font-size: 12px; line-height: 1.55; white-space: pre-wrap; word-break: break-word; cursor: text; }
.msg.placeholder { font-family: var(--sans); font-size: 13px; color: var(--faint); }
.tray-actions { display: flex; flex: none; gap: 8px; }
.tray .tbtn { height: 36px; padding: 0 14px; font-size: 13px; white-space: nowrap; }
.tbtn.copy { background: var(--accent-fill); color: var(--on-accent); border-color: var(--accent-fill); font-weight: 600; }
.tbtn.copy:hover { background: var(--accent-fill); border-color: var(--accent-fill); opacity: .9; }
.tbtn.copy.ok { background: var(--primary); color: var(--on-primary); border-color: var(--primary); }
.tbtn.reset { background: transparent; color: var(--muted); }
.tbtn.reset:hover { color: var(--fg); }

/* ---- base controls (second-look) ---- */
button { font: 500 14px/1.2 var(--sans); color: var(--fg); background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-8); height: 36px; padding: 0 14px; cursor: pointer; transition: background-color .15s, border-color .15s; }
button:hover { background: var(--surface-2); border-color: var(--line-strong); }
button:focus-visible, summary:focus-visible, a:focus-visible, textarea:focus-visible, [tabindex]:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

/* ---- responsive ---- */
@media (max-width: 900px) {
  .bar-brand { min-width: 0; padding: 0 12px; }
  .shell { grid-template-columns: minmax(0, 1fr); }
  .side { display: none; }
  .wrap { padding: 24px 20px 48px; }
}
@media (max-width: 680px) {
  body { line-height: 1.6; }
  .appbar { padding-right: 8px; }
  .bar-stat { display: none; }
  .early { display: none; }
  .brand-name { font-size: 15px; }
  .opening h1 { font-size: 28px; }
  .summary { font-size: 17px; }
  .part-head h2 { font-size: 24px; }
  .meta { grid-template-columns: 1fr; }
  .meta > div { border-right: 0 !important; border-bottom: 1px solid var(--line); }
  .meta > div:last-child { border-bottom: 0; }
  .field { grid-template-columns: 1fr; gap: 6px; padding: 14px 16px; }
  .icard { padding: 16px; }
  .tray { flex-wrap: wrap; bottom: 10px; }
  .tray-label { display: none; }
  .msg { flex-basis: 100%; }
  .toggle { display: none; }
  .source { margin-left: 0; }
  button, .tray .tbtn { min-height: 44px; }
}
@media print {
  .appbar, .tray, .side { display: none; }
  .shell { display: block; }
  .wrap { padding: 0; max-width: none; }
  .icard { break-inside: avoid; }
}
</style>
<script>try { if (localStorage.getItem("living-brief-theme") === "light") document.documentElement.dataset.mode = "light"; } catch (e) {}</script>
</head>
<body>

<header class="appbar">
  <div class="bar-brand">
    <a class="brand" href="#main" aria-label="Living Brief">
      <span class="brand-mark" aria-hidden="true"></span>
      <span class="brand-name">Living Brief</span>
    </a>
    <span class="early">__PROJECT__</span>
  </div>
  <div class="bar-actions">
    <span class="bar-stat">Pending <b id="pending-count">__PENDING__</b></span>
    <span class="bar-stat">Decided <b id="decided-count">0</b></span>
    <button type="button" class="toggle" id="review-toggle" title="__REVIEW_ONLY_TITLE__"><span class="sw"></span>__REVIEW_ONLY_LABEL__</button>
    <button type="button" class="theme-btn" id="theme-btn" role="switch" aria-checked="false" aria-label="Light mode" title="Switch to light mode"><svg class="sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="moon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
  </div>
</header>
<div class="progress"><i id="progress-bar"></i></div>

<div class="shell">
  <aside class="side" id="side">
    <nav class="side-nav" aria-label="Brief sections">
      __TOC__
    </nav>
    <div class="side-about">
      <div><span>brief</span><b>__VERSION__</b></div>
      <div><span>next FR</span><b>__NEXTFR__</b></div>
      <div><span>synced</span><b>__DATE__</b></div>
      <div class="side-foot">A designer's brief, not a spec. Written before design starts, kept alive while the work happens.</div>
    </div>
  </aside>

  <main class="wrap" id="main" tabindex="-1">
    <div class="opening">
      <div class="opening-head">
        <h1>__PROJECT__</h1>
        <p class="def report-span">A designer's brief, not a spec. Written before design starts, kept alive while the work happens.</p>
      </div>
      __SUMMARY__

      <dl class="meta">
        <div><dt>Project</dt><dd>__PROJECT__</dd></div>
        <div><dt>Owner / date / status</dt><dd>__OWNER__</dd></div>
        <div><dt>Decision this brief informs</dt><dd class="__DECISION_CLASS__">__DECISION__</dd></div>
        <div><dt>Final approver</dt><dd class="__APPROVER_CLASS__">__APPROVER__</dd></div>
      </dl>

      <div class="sync">
        <span>Last synced <b>__DATE__</b></span>
        <span>brief <b>__VERSION__</b></span>
        <span>awaiting review <b id="sync-pending">__PENDING__</b></span>
        <span>next FR <b>__NEXTFR__</b></span>
      </div>
      <p class="def">How to use: fill only what you can back up. Label every claim as a fact (with a source link), assumption, or guess. Anything you can't answer becomes a research question, not plausible text.</p>
    </div>

    <section class="done-panel" id="done-panel" hidden aria-live="polite">
      <h2>All __PENDING__ proposals decided</h2>
      <ol class="done-steps">
        <li><b>Copy the decision sentence</b> from the tray below (the button is pulsing).</li>
        <li><b>Paste it into your chat with the agent.</b> It applies every approve, revised text and decline to <code>.living-brief/brief.md</code>, updates the sync marker, snapshots the brief and rebuilds this page.</li>
        <li><b>Then the conversation continues.</b> The agent reads your updated brief, grills you on the gaps and open hypotheses, and proposes the next 2–3 tasks; each task you approve becomes its own subsession.</li>
      </ol>
      <p class="def">Nothing is written to disk until you paste. Refreshing or closing this tab discards the decisions below.</p>
    </section>

    __MAIN__
  </main>
</div>

<div class="tray" id="tray"__TRAY_HIDDEN__>
  <div class="tray-label"><b>Your decisions</b><span id="tray-count">0 / __PENDING__</span></div>
  <div class="msg placeholder" id="msg">Approve or decline a proposal — the sentence to paste into chat appears here.</div>
  <div class="tray-actions">
    <button class="tbtn copy" id="copy-btn">Copy</button>
    <button class="tbtn reset" id="reset-btn">Reset</button>
  </div>
</div>

<script>
(function(){
  const TOTAL = __PENDING__;
  const state = {};
  const main = document.getElementById('main');
  const INITIAL_MAIN = main.innerHTML;
  const INITIAL_COUNTS = [...document.querySelectorAll('[data-sec-count]')].map(el => el.outerHTML);

  const msgEl = document.getElementById('msg');
  const copyBtn = document.getElementById('copy-btn');
  const pendingEl = document.getElementById('pending-count');
  const decidedEl = document.getElementById('decided-count');
  const syncPendingEl = document.getElementById('sync-pending');
  const trayCount = document.getElementById('tray-count');
  const progress = document.getElementById('progress-bar');
  const trayEl = document.getElementById('tray');
  const summaryBodyEl = document.getElementById('summary-body');
  const donePanel = document.getElementById('done-panel');
  const INITIAL_SUMMARY = summaryBodyEl ? summaryBodyEl.textContent : '';
  const SENTENCE_PLACEHOLDER = 'Approve or decline a proposal — the sentence to paste into chat appears here.';
  const ALL_DONE_EMPTY = 'All decided — copy the sentence from the tray and paste it into your chat.';

  function frNum(fr){ return parseInt(fr.replace('FR-',''),10); }
  function normText(s){ return (s || '').replace(/\s+/g,' ').trim(); }

  // `full` carries the complete revised text to the clipboard; the tray shows a short preview.
  function message(full){
    const items = Object.entries(state).sort((a,b)=>frNum(a[0])-frNum(b[0]));
    const approve = [], revised = [], decline = [];
    for (const [fr,d] of items){
      if (d.kind === 'approve'){
        if (d.revised) revised.push([fr, d.text]); else approve.push(fr);
      } else decline.push(fr);
    }
    const parts = [];
    if (approve.length) parts.push('approve ' + approve.join(', '));
    for (const [fr,text] of revised){
      const short = text.replace(/\s+/g,' ').trim();
      const shown = full ? short : (short.length>90 ? short.slice(0,90)+'…' : short);
      parts.push('approve ' + fr + ' with revised text: “' + shown + '”');
    }
    if (decline.length) parts.push('decline ' + decline.join(', '));
    return parts.join('; ');
  }

  // Approved entries in a section: server-rendered fields plus items approved in this session.
  function approvedCount(sec){
    const d = sec.querySelector('details.approved');
    if (!d) return 0;
    let n = d.querySelectorAll('.approved-item').length;
    d.querySelectorAll('.field.filled').forEach(f=>{
      if (f.querySelector('.field-value:not(.empty)') || f.querySelector('.tbl:not(.field-empty-table)')) n++;
    });
    return n;
  }

  function refresh(){
    const n = Object.keys(state).length;
    const remaining = TOTAL - n;
    const allDone = TOTAL > 0 && remaining === 0;
    const m = message(false);
    if (m){ msgEl.textContent = m; msgEl.classList.remove('placeholder'); }
    else { msgEl.textContent = SENTENCE_PLACEHOLDER; msgEl.classList.add('placeholder'); }
    pendingEl.textContent = remaining;
    decidedEl.textContent = n;
    syncPendingEl.textContent = remaining;
    trayCount.textContent = n + ' / ' + TOTAL;
    progress.style.width = (TOTAL ? (n/TOTAL*100) : 0) + '%';
    trayEl.classList.toggle('done', allDone);
    if (donePanel) donePanel.hidden = !allDone;
    if (summaryBodyEl){
      if (allDone) summaryBodyEl.textContent = ALL_DONE_EMPTY;
      else if (TOTAL === 0) summaryBodyEl.textContent = INITIAL_SUMMARY;
      else summaryBodyEl.textContent = remaining + (remaining === 1 ? ' proposal is' : ' proposals are') + ' waiting for your review. Edit any wording in place, then Approve or Decline.';
    }
    document.querySelectorAll('.section').forEach(sec=>{
      const left = sec.querySelectorAll('.cards .card[data-fr]').length;
      const sc = sec.querySelector('[data-sec-count]');
      if (sc){ sc.textContent = left ? left + ' pending' : 'Nothing pending'; }
      sec.classList.toggle('no-pending', left===0);
      const approved = sec.querySelector('details.approved');
      if (approved){
        const nApproved = approvedCount(sec);
        const meta = approved.querySelector('.sum-meta');
        if (meta) meta.textContent = nApproved ? nApproved + ' approved' : 'Nothing approved yet';
      }
      const cards = sec.querySelector('.review .cards');
      if (cards && left === 0 && !cards.querySelector('.review-empty')){
        const p = document.createElement('p');
        p.className = 'def review-empty';
        p.textContent = allDone ? 'Decided — copy the sentence from the tray and paste it into your chat.' : 'Nothing waiting for review';
        cards.appendChild(p);
      } else if (cards && left > 0){
        const p = cards.querySelector('.review-empty');
        if (p) p.remove();
      }
    });
  }

  function initCards(){
    main.querySelectorAll('.card').forEach(card=>{
      const editable = card.querySelector('.ic-summary');
      if (editable) card._origHTML = editable.innerHTML;
    });
  }
  initCards();

  function applyDecision(card, kind){
    const fr = card.dataset.fr;
    const targetId = card.dataset.target;
    const editable = card.querySelector('.ic-summary');
    const currentText = editable ? editable.innerText.trim() : '';
    const originalText = (card.dataset.raw || '').trim();
    const revised = normText(currentText) !== normText(originalText);

    if (kind === 'approve'){
      state[fr] = { kind: 'approve', revised, text: revised ? currentText : '' };
      const field = main.querySelector('.field[data-field="'+CSS.escape(targetId)+'"]');
      if (field){
        field.classList.add('filled');
        const holder = field.querySelector('.field-approved');
        const item = document.createElement('div');
        item.className = 'approved-item';
        item.innerHTML = '<span class="from">'+fr+(revised?' · approved with revised text':' · approved')+'</span>';
        const body = document.createElement('div');
        if (revised){
          const lines = currentText.split(/\n+/).map(l=>l.trim()).filter(Boolean);
          body.innerHTML = lines.map(()=>'<p></p>').join('');
          body.querySelectorAll('p').forEach((p,i)=>p.textContent = lines[i] || '');
        } else {
          body.innerHTML = editable ? editable.innerHTML : '';
        }
        item.appendChild(body);
        holder.appendChild(item);
        const details = card.closest('.section').querySelector('details.approved');
        if (details) details.open = true;
      }
      card.style.opacity = '0';
      card.style.transform = 'translateX(12px)';
      setTimeout(()=>{ card.remove(); refresh(); }, 220);
    } else {
      state[fr] = { kind: 'decline' };
      card.style.opacity = '0';
      card.style.transform = 'translateX(-12px)';
      setTimeout(()=>{ card.remove(); refresh(); }, 200);
    }
    refresh();
  }

  main.addEventListener('input', (e)=>{
    const editable = e.target.closest('.ic-summary.editable');
    if (!editable) return;
    const card = editable.closest('.card');
    const dirty = normText(editable.innerText) !== normText(card.dataset.raw || '');
    const existing = card.querySelector('.edit-mark');
    if (dirty && !existing){
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'edit-mark'; b.dataset.act = 'reset-edit'; b.title = 'Restore the original wording';
      b.setAttribute('aria-label', 'Restore original wording');
      b.textContent = '↺';
      card.querySelector('.card-actions').prepend(b);
    } else if (!dirty && existing){
      existing.remove();
    }
  });

  main.addEventListener('click', (e)=>{
    const btn = e.target.closest('button[data-act]');
    if (!btn) return;
    const card = btn.closest('.card');
    if (!card) return;
    const act = btn.dataset.act;

    if (act === 'reset-edit'){
      const editable = card.querySelector('.ic-summary');
      if (editable) editable.innerHTML = card._origHTML || '';
      const rb = card.querySelector('.edit-mark');
      if (rb) rb.remove();
      return;
    }
    if (act === 'approve'){ applyDecision(card, 'approve'); return; }
    if (act === 'decline'){ applyDecision(card, 'decline'); return; }
  });

  copyBtn.addEventListener('click', async ()=>{
    const text = message(true);
    if (!text) return;
    let ok = false;
    try { await navigator.clipboard.writeText(text); ok = true; } catch(err){}
    if (!ok){
      try {
        const range = document.createRange(); range.selectNodeContents(msgEl);
        const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
        ok = document.execCommand('copy');
      } catch(err){}
    }
    if (ok) copied = true;
    copyBtn.textContent = ok ? 'Copied ✓' : 'Selected · ⌘C';
    copyBtn.classList.add('ok');
    setTimeout(()=>{ copyBtn.textContent='Copy'; copyBtn.classList.remove('ok'); }, 1600);
  });

  // Warn before losing decisions that were never pasted back into chat.
  let copied = false;
  window.addEventListener('beforeunload', (e)=>{
    if (Object.keys(state).length && !copied){ e.preventDefault(); e.returnValue = ''; }
  });
  main.addEventListener('input', ()=>{ copied = false; });
  msgEl.addEventListener('click', ()=>{
    if (msgEl.classList.contains('placeholder')) return;
    const range = document.createRange(); range.selectNodeContents(msgEl);
    const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
  });

  document.getElementById('reset-btn').addEventListener('click', ()=>{
    Object.keys(state).forEach(k=>delete state[k]);
    copied = false;
    main.innerHTML = INITIAL_MAIN;
    const countEls = document.querySelectorAll('[data-sec-count]');
    countEls.forEach((el,i)=>{ if (INITIAL_COUNTS[i]) el.outerHTML = INITIAL_COUNTS[i]; });
    document.querySelectorAll('.section').forEach(s=>s.classList.remove('no-pending'));
    initCards();
    // a section with approved content starts open; an empty one stays closed
    main.querySelectorAll('details.approved').forEach(d=>{
      d.open = approvedCount(d.closest('.section')) > 0;
    });
    refresh();
  });

  const toggle = document.getElementById('review-toggle');
  toggle.addEventListener('click', ()=>{
    document.body.classList.toggle('review-only');
    toggle.classList.toggle('on');
    refresh();
  });

  const themeBtn = document.getElementById('theme-btn');
  const showMode = () => {
    const light = document.documentElement.dataset.mode === 'light';
    themeBtn.setAttribute('aria-checked', String(light));
    themeBtn.title = light ? 'Switch to dark mode' : 'Switch to light mode';
    return light;
  };
  showMode();
  themeBtn.addEventListener('click', () => {
    const root = document.documentElement;
    if (root.dataset.mode === 'light') delete root.dataset.mode; else root.dataset.mode = 'light';
    try { localStorage.setItem('living-brief-theme', showMode() ? 'light' : 'dark'); } catch (e) { showMode(); }
  });

  // scroll spy
  const links = [...document.querySelectorAll('.side-nav a')];
  const secs = [...document.querySelectorAll('.section')];
  const spy = new IntersectionObserver((entries)=>{
    entries.forEach(en=>{
      if (en.isIntersecting){
        links.forEach(a=>a.classList.toggle('on', a.getAttribute('href') === '#'+en.target.id));
      }
    });
  }, {rootMargin:'-90px 0px -70% 0px'});
  secs.forEach(s=>spy.observe(s));

  refresh();
})();
</script>
</body>
</html>
"""


# ---------------------------------------------------------------- CLI


def project_path(arg):
    return Path(arg).expanduser().resolve() if arg else Path.cwd()


def init_brief(project, name=None):
    state = project / STATE_DIR
    state.mkdir(parents=True, exist_ok=True)
    (state / "snapshots").mkdir(exist_ok=True)
    brief = state / BRIEF_FILE
    if not brief.exists():
        md = render_template_md().replace("[YYYY-MM-DD]", time.strftime("%Y-%m-%d"))
        if name:
            md = md.replace("# <Project> — Living Brief", f"# {name} — Living Brief", 1)
            md = md.replace("**Project:** — Not decided yet", f"**Project:** {name}", 1)
        brief.write_text(md, encoding="utf-8")
    pointer = state / POINTER_FILE
    if not pointer.exists():
        pointer.write_text(f"brief: {STATE_DIR}/{BRIEF_FILE}\nnext_fr: 1\n", encoding="utf-8")
    return brief


def load_brief(project):
    path = project / STATE_DIR / BRIEF_FILE
    if not path.exists():
        return path, None, f"{path} does not exist — run with --init to create it from the template"
    res = parse_brief(path.read_text(encoding="utf-8"))
    return path, res, validate(res)


def check(project):
    path, res, problems = load_brief(project)
    if res is None:
        print("FAIL " + problems)
        return 1
    if problems:
        print(f"FAIL {path} — {len(problems)} problem(s):")
        for p in problems:
            print("  - " + p)
        return 1
    m = res["marker"]
    pending = sum(len(s["pending"]) for s in res["sections"])
    approved = sum(count_filled(s) for s in res["sections"])
    print(f"ok  {path}  ·  brief {m['version']}  ·  {pending} pending  ·  {approved} approved  ·  "
          f"next FR {m['next_fr']}  ·  synced {m['date']}")
    return 0


def build(project):
    path, res, problems = load_brief(project)
    if res is None:
        print("error: " + problems, file=sys.stderr)
        return 1
    if problems:
        print(f"{path}: {len(problems)} problem(s) — fix brief.md before building:", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        return 1
    page = build_page(res)
    out = project / PAGE_FILE
    out.write_text(page, encoding="utf-8")
    pending = sum(len(s["pending"]) for s in res["sections"])
    approved = sum(count_filled(s) for s in res["sections"])
    print(f"wrote {out}  ({pending} pending · {approved} approved)")
    return 0


def server_label(project):
    """One server per project folder, so a second project does not replace the first one's server."""
    import hashlib
    digest = hashlib.sha1(str(project).encode("utf-8")).hexdigest()[:8]
    return f"{SERVER_LABEL}.{digest}"


def serve(project, port):
    url = f"http://127.0.0.1:{port}/{PAGE_FILE}"
    label = server_label(project)
    if sys.platform == "darwin" and shutil.which("launchctl"):
        subprocess.run(["launchctl", "remove", label], capture_output=True)
        r = subprocess.run(
            ["launchctl", "submit", "-l", label, "--",
             "/usr/bin/python3", "-m", "http.server", str(port), "--bind", "127.0.0.1",
             "--directory", str(project)],
            capture_output=True, text=True)
        if r.returncode != 0:
            print("warning: launchctl submit failed: " + (r.stderr or r.stdout).strip(), file=sys.stderr)
    else:
        pidfile = project / STATE_DIR / "server.pid"
        try:
            old = int(pidfile.read_text().strip())
            subprocess.run(["kill", str(old)], capture_output=True)
        except Exception:
            pass
        proc = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(project)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        pidfile.write_text(str(proc.pid))
    for _ in range(40):
        try:
            with urllib.request.urlopen(url, timeout=0.5) as resp:
                if resp.status == 200:
                    break
        except Exception:
            time.sleep(0.1)
    else:
        print(f"warning: server did not answer at {url} — try another --port, or open {project / PAGE_FILE} directly",
              file=sys.stderr)
    print(url)
    return url


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the Living Brief review page from .living-brief/brief.md")
    ap.add_argument("--project", default=".", help="project folder (default: current directory)")
    ap.add_argument("--name", help="project name, used with --init when creating brief.md")
    ap.add_argument("--init", action="store_true", help="create .living-brief/brief.md and pointer from the template if missing")
    ap.add_argument("--check", action="store_true", help="validate brief.md and exit (no page written)")
    ap.add_argument("--emit-template", action="store_true", help="print the blank brief template to stdout")
    ap.add_argument("--serve", action="store_true", help="after building, (re)start the local preview server and print its URL")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--open", action="store_true", help="open the page (with --serve, the URL) in the default browser")
    a = ap.parse_args(argv)
    if a.emit_template:
        sys.stdout.write(render_template_md())
        return 0
    project = project_path(a.project)
    if a.init:
        print(f"initialised {init_brief(project, a.name)}")
    if a.check:
        return check(project)
    rc = build(project)
    if rc != 0:
        return rc
    if a.serve:
        url = serve(project, a.port)
        if a.open:
            webbrowser.open(url)
    elif a.open:
        webbrowser.open((project / PAGE_FILE).as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
