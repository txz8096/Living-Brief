#!/usr/bin/env python3
"""Build the Living Brief review page (one self-contained HTML file) from .living-brief/brief.md.

The brief is plain markdown (the only source of truth). This script parses it,
checks it, renders <project>/living-brief.html, and can serve it on 127.0.0.1
so the user reviews it in a browser: edit any proposal in place, click Approve
or Decline, copy the decision sentence the page composes, paste it back into chat.

Styled with the Second Look type system: Manrope / Inter / JetBrains Mono
(embedded from assets/review-fonts.css), light by default with a dark mode
switch, hairline cards, and the navy / teal palette
(colorhunt.co/palette/071b2b167d8db9e4e8eeeeee). No network, no connectors.

Usage:
  python3 tools/build_review.py [--project DIR] [--init] [--serve] [--port 8765] [--open]
  python3 tools/build_review.py --check [--project DIR]
  python3 tools/build_review.py --emit-template
"""
import argparse
import html
import json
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
SCHEMA_FILE = "schema.json"
THEME_FILE = "theme.css"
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
        "name": "Open Questions", "slug": "open-questions",
        "fields": [
            F("Open questions", "what is still unanswered — owner, by when, route",
              aliases=("Open questions & next steps",)),
        ],
    },
    {
        "name": "Next Steps", "slug": "next-steps",
        "fields": [
            F("Next steps", "action items after a review — research that can close an open question, or a decision only you can make; owner; route"),
        ],
    },
    {
        "name": "Logs", "slug": "logs",
        "fields": [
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


# ---------------------------------------------------------------- project schema & theme
#
# The eight sections above are the defaults. A project can customise them for itself,
# without touching this script or the generated HTML, with two files in .living-brief/:
#
#   schema.json   add sections, add/remove fields, reorder sections, drop a section
#   theme.css     CSS appended to the review page after the built-in styles
#
# schema.json shape:
#   {
#     "sections": [
#       {"name": "Brand", "slug": "brand", "after": "Product",
#        "fields": [
#          {"label": "Tone of voice", "hint": "three words, and one line on what it rules out"},
#          {"label": "Quotes", "hint": "verbatim from users, with a source", "table": ["Who", "Quote", "Source"]}
#        ]}
#     ],
#     "remove_sections": ["Market"],
#     "remove_fields": [{"section": "Users", "field": "Secondary & edge users"}]
#   }
# A section whose name/slug matches an existing one has its fields appended (or replaced
# when "replace_fields": true). Every field: {"label", "hint"?, "key"?, "display"?, "aliases"?, "table"?}.

def slugify(name):
    s = re.sub(r"[^\w]+", "-", strip_emoji(name).lower(), flags=re.UNICODE).strip("-_")
    return s or "section"


def default_sections():
    return [dict(s, fields=[dict(f) for f in s["fields"]]) for s in SECTIONS]


def _build_field(spec, where, problems):
    if not isinstance(spec, dict) or not str(spec.get("label", "")).strip():
        problems.append(f"schema.json: field in {where} needs a non-empty \"label\"")
        return None
    label = str(spec["label"]).strip()
    table = spec.get("table")
    if table is not None:
        if not isinstance(table, list) or not table or not all(isinstance(c, str) and c.strip() for c in table):
            problems.append(f"schema.json: field “{label}” in {where}: \"table\" must be a non-empty list of column names")
            return None
        table = [c.strip() for c in table]
    aliases = spec.get("aliases") or ()
    if isinstance(aliases, str):
        aliases = (aliases,)
    return F(label, str(spec.get("hint", "")).strip(), key=spec.get("key") or None, table=table,
             aliases=tuple(str(a) for a in aliases), display=spec.get("display") or None)


def load_schema(project):
    """Return (sections, problems): the built-in eight merged with `.living-brief/schema.json`."""
    sections = default_sections()
    path = project / STATE_DIR / SCHEMA_FILE
    problems = []
    if not path.exists():
        return sections, problems
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return sections, [f"schema.json is not valid JSON: {e}"]
    if not isinstance(data, dict):
        return sections, ["schema.json must be a JSON object with \"sections\", \"remove_sections\" or \"remove_fields\""]

    def locate(name):
        n = norm_label(strip_emoji(str(name)))
        for s in sections:
            if norm_label(s["name"]) == n or s["slug"] == n:
                return s
        return None

    for name in data.get("remove_sections") or []:
        s = locate(name)
        if s is None:
            problems.append(f"schema.json: remove_sections names unknown section {name!r}")
        elif len(sections) <= 1:
            problems.append("schema.json: cannot remove the last remaining section")
        else:
            sections.remove(s)

    for item in data.get("rename_sections") or []:
        if not isinstance(item, dict) or not item.get("from") or not item.get("to"):
            problems.append("schema.json: each rename_sections entry needs {\"from\": …, \"to\": …}")
            continue
        s = locate(item["from"])
        new_name = str(item["to"]).strip()
        if s is None:
            problems.append(f"schema.json: rename_sections names unknown section {item['from']!r}")
        elif not new_name:
            problems.append(f"schema.json: rename_sections needs a non-empty \"to\" for {item['from']!r}")
        elif any(norm_label(x["name"]) == norm_label(new_name) and x is not s for x in sections):
            problems.append(f"schema.json: rename_sections would clash with existing section {new_name!r}")
        else:
            s["name"] = new_name

    for item in data.get("remove_fields") or []:
        if not isinstance(item, dict) or not item.get("section") or not item.get("field"):
            problems.append("schema.json: each remove_fields entry needs {\"section\": …, \"field\": …}")
            continue
        s = locate(item["section"])
        if s is None:
            problems.append(f"schema.json: remove_fields names unknown section {item['section']!r}")
            continue
        f = field_lookup(s).get(norm_label(str(item["field"])))
        if f is None:
            problems.append(f"schema.json: remove_fields names unknown field {item['field']!r} in {s['name']}")
        elif len(s["fields"]) <= 1:
            problems.append(f"schema.json: cannot remove the last field of {s['name']}")
        else:
            s["fields"] = [x for x in s["fields"] if x is not f]

    for item in data.get("rename_fields") or []:
        if not isinstance(item, dict) or not item.get("section") or not item.get("field") or not item.get("to"):
            problems.append("schema.json: each rename_fields entry needs {\"section\": …, \"field\": …, \"to\": …}")
            continue
        s = locate(item["section"])
        if s is None:
            problems.append(f"schema.json: rename_fields names unknown section {item['section']!r}")
            continue
        f = field_lookup(s).get(norm_label(str(item["field"])))
        new_label = str(item["to"]).strip()
        if f is None:
            problems.append(f"schema.json: rename_fields names unknown field {item['field']!r} in {s['name']}")
        elif not new_label:
            problems.append(f"schema.json: rename_fields needs a non-empty \"to\" for {item['field']!r}")
        else:
            f["label"] = new_label
            f["heading"] = new_label

    for spec in data.get("sections") or []:
        if not isinstance(spec, dict) or not str(spec.get("name", "")).strip():
            problems.append("schema.json: each section needs a non-empty \"name\"")
            continue
        name = str(spec["name"]).strip()
        existing = locate(name)
        fields_spec = spec.get("fields")
        if fields_spec is not None and not isinstance(fields_spec, list):
            problems.append(f"schema.json: section “{name}”: \"fields\" must be a list")
            continue
        built = []
        for fs in fields_spec or []:
            f = _build_field(fs, f"section “{name}”", problems)
            if f is not None:
                built.append(f)

        if existing is not None:
            if spec.get("replace_fields"):
                if not built:
                    problems.append(f"schema.json: section “{name}” has replace_fields but no valid fields")
                    continue
                existing["fields"] = built
                continue
            seen = field_lookup(existing)
            for f in built:
                names = (f["key"], f["label"], f["heading"], *f["aliases"])
                clash = next((seen[norm_label(n)] for n in names if norm_label(n) in seen), None)
                if clash is not None:
                    problems.append(f"schema.json: field “{f['label']}” already exists in {existing['name']}")
                    continue
                existing["fields"].append(f)
                for n in names:
                    seen[norm_label(n)] = f
            continue

        if not built:
            problems.append(f"schema.json: new section “{name}” needs at least one field with a \"label\"")
            continue
        slug = str(spec.get("slug") or slugify(name)).strip()
        if any(s["slug"] == slug for s in sections):
            problems.append(f"schema.json: section “{name}” slug {slug!r} is already used")
            continue
        sec = {"name": name, "slug": slug, "fields": built, "custom": True}
        after = spec.get("after")
        if after:
            idx = next((i for i, s in enumerate(sections)
                        if norm_label(s["name"]) == norm_label(strip_emoji(str(after))) or s["slug"] == after), None)
            if idx is None:
                problems.append(f"schema.json: section “{name}” says after {after!r}, which is not a section — appended at the end")
                sections.append(sec)
            else:
                sections.insert(idx + 1, sec)
        else:
            sections.append(sec)
    return sections, problems


def load_theme(project):
    path = project / STATE_DIR / THEME_FILE
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8").replace("</style", "<\\/style").strip()
    except Exception:
        return ""
CALLOUT_RE = re.compile(r"^\*\*(.+?):\*\*\s*(.*)$")
MARKER_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*·\s*brief\s+(v\d+)\s*·\s*awaiting review:\s*(\d+)\s*·\s*next FR:\s*(\d+)\s*$")
ROUTE_RE = re.compile(r"\s*[（(]route:\s*[^）)]+[）)]\s*$")
SEP_CELL_RE = re.compile(r"^:?-+:?$")


def strip_emoji(s):
    return EMOJI_RE.sub("", s).strip()


def norm_label(s):
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", s).strip().rstrip(".").lower()


def find_section(name, sections=None):
    n = norm_label(strip_emoji(name))
    for s in (SECTIONS if sections is None else sections):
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

def parse_brief(text, sections=None):
    sections = SECTIONS if sections is None else sections
    lines = text.splitlines()
    res = {"title": "", "meta": {}, "sections": [], "marker": None, "problems": []}
    for spec in sections:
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
            tsec, f, action = resolve_target(fieldcell, res["problems"], sections)
            if tsec is not None and f is not None:
                p["target"] = f"{tsec['slug']}::{f['key']}"
                p["action"] = action
                if action not in ACTIONS:
                    res["problems"].append(f"{fr}: unknown action “{action}” in Field cell (want add, replace or status change)")
            sec["pending"].append(p)
    return res


def resolve_target(field_raw, problems, sections=None):
    m = re.match(r"^(.*?)\s*(?:→|->)\s*(.*?)\s*·\s*(.+)$", field_raw)
    if not m:
        problems.append(f"bad Field cell {field_raw!r} (want “Section → field · add|replace|status change”)")
        return None, None, ""
    sec_name, fname, action = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
    sec = find_section(sec_name, sections)
    if sec is None:
        problems.append(f"unknown section in Field cell: {sec_name!r}")
        return None, None, action
    f = field_lookup(sec).get(norm_label(fname))
    if f is None:
        problems.append(f"unknown field in Field cell: {fname!r} ({sec['name']})")
        return sec, None, action
    return sec, f, action


def validate(res):
    problems = list(res.get("schema_problems") or []) + list(res["problems"])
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

def render_template_md(sections=None):
    sections = SECTIONS if sections is None else sections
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
    for sec in sections:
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
    out = [f'<div class="field{" filled" if filled else ""}" data-field="{esc(fid)}" data-kind="{"table" if f["table"] else "text"}">',
           f'<div class="field-head"><div class="flabel" title="Double-click to rename">{esc(f["label"])}</div><div class="def">{esc(f["hint"])}</div>'
           f'<div class="field-tools"><button type="button" class="mini" data-act="rename-field" title="Rename this field" aria-label="Rename field">✎</button>'
           f'<button type="button" class="mini danger" data-act="del-field" title="Delete this field" aria-label="Delete field">✕</button></div></div>',
           '<div class="field-body">']
    if f["table"]:
        headers = f["table"]
        th = "".join(f"<th>{esc(h)}</th>" for h in headers) + '<th class="row-act-h" aria-label="Row actions"></th>'
        if filled:
            trs = []
            for row in state["rows"]:
                cells = list(row) + [""] * max(0, len(headers) - len(row))
                tds = "".join(f'<td contenteditable="true" spellcheck="false">{cell_html(c)}</td>' for c in cells[:len(headers)])
                row_raw = " | ".join(c.strip() for c in cells[:len(headers)])
                trs.append(f'<tr data-row="{esc(row_raw)}">{tds}<td class="row-act"><button type="button" class="mini danger" data-act="del-row" title="Delete this row" aria-label="Delete row">✕</button></td></tr>')
            out.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')
        else:
            out.append(f'<div class="field-value empty">{EMPTY_FIELD}</div>')
            empty_cells = ["Nothing yet"] + ["—"] * (len(headers) - 1)
            td = "".join(f'<td contenteditable="true" spellcheck="false">{esc(c)}</td>' for c in empty_cells) + '<td class="row-act"></td>'
            out.append(f'<div class="tbl field-empty-table"><table><thead><tr>{th}</tr></thead>'
                       f'<tbody><tr class="empty-row">{td}</tr></tbody></table></div>')
        out.append('<button type="button" class="tbl-add" data-act="add-row">＋ Add row</button>')
    elif filled:
        out.append(f'<div class="field-value editable" contenteditable="true" spellcheck="false" role="textbox" aria-multiline="true" '
                   f'aria-label="Approved content for {esc(f["label"])}, editable">{render_text_blocks(state["text"])}</div>')
    else:
        out.append(f'<div class="field-value empty">{EMPTY_FIELD}</div>')
        out.append('<button type="button" class="field-add" data-act="add-field">＋ Add</button>')
    out.append('<div class="field-approved"></div></div></div>')
    return "".join(out)


def load_fonts():
    if FONTS_PATH.exists():
        return FONTS_PATH.read_text(encoding="utf-8").strip()
    return ""


def build_page(res, theme=""):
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

    toc_html = "\n".join(f'<a href="#{sec["slug"]}"><span>{esc(sec["name"])}</span></a>' for sec in res["sections"])
    toc_html += '\n<a href="#new-section" class="toc-add" id="add-section-link"><span>＋ Add section</span></a>'

    add_section_html = (
        '<form class="add-section" id="add-section-form" hidden>'
        '<h3>Add a section to this brief</h3>'
        '<p class="def">It is saved to your brief when you paste the decision sentence into chat. The agent adds the section and its fields to this page and to <code>brief.md</code>.</p>'
        '<label>Section name<input name="name" type="text" placeholder="e.g. Brand" autocomplete="off" required></label>'
        '<label>Fields <span class="def">(comma-separated; add <code>: table</code> after a name for a table field)</span>'
        '<input name="fields" type="text" placeholder="Tone of voice, Quotes: table" autocomplete="off"></label>'
        '<div class="add-section-actions"><button type="submit" class="fix-approve">Add section</button>'
        '<button type="button" id="add-section-cancel">Cancel</button></div>'
        '</form>'
    )

    sections_html = []
    for sec in res["sections"]:
        spec = sec["spec"]
        fields_html = "".join(field_html(sec, f, sec["fields"][f["key"]]) for f in spec["fields"])

        cards_html = []
        for p in sec["pending"]:
            body = render_content(p["content"])
            raw = esc(plain_text(p["content"]))
            target_label = next((f["label"] for f in spec["fields"] if f"{sec['slug']}::{f['key']}" == p["target"]), p["target"])
            title = re.sub(r",\s*in one sentence$", "", target_label)
            action_pill = "" if p["action"] in ("", "add") else f'<span class="pill conf">{esc(p["action"])}</span>'
            cards_html.append(
                f'<article class="icard card" data-fr="{esc(p["fr"])}" data-target="{esc(p["target"])}" data-raw="{raw}">'
                f'<div class="ic-head"><span class="rank">{esc(p["fr"].replace("FR-", ""))}</span>'
                f'<div class="ic-title"><h3>{esc(title)}</h3>'
                f'<p class="ic-tags">{action_pill}'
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
            f'<div class="part-head"><h2 title="Double-click to rename">{esc(sec["name"])}</h2>'
            f'<span class="part-tools"><button type="button" class="mini" data-act="rename-section" title="Rename this section" aria-label="Rename section">✎</button>'
            f'<button type="button" class="mini danger" data-act="del-section" title="Delete this section" aria-label="Delete section">✕</button></span>'
            f'{sec_count}</div>'
            f'<details class="approved" data-slug="{sec["slug"]}"{open_attr}>'
            f'<summary class="sec-head"><svg class="chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 3l5 5-5 5"/></svg><h3>Approved</h3><span class="sum-meta">{sum_meta}</span></summary>'
            f'<div class="fields">{fields_html}</div>'
            f'<button type="button" class="field-add sect-add-field" data-act="add-field-to-section">＋ Add a field to {esc(sec["name"])}</button>'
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
        "__ADDSECTION__": add_section_html,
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
        "__THEME__": theme or "",
    }
    for k, v in replacements.items():
        page = page.replace(k, v)
    return page


TEMPLATE = r"""<!doctype html>
<html lang="__LANG__" data-mode="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>__PROJECT__ — Living Brief</title>
<style>
__FONTS__
/* ---- palette tokens: colorhunt.co/palette/071b2b167d8db9e4e8eeeeee ---- */
:root {
  --bg: #071B2B; --surface: #0C2738; --surface-2: #13384B; --fg: #EEEEEE; --muted: #9DBCC6; --faint: #7E9FAB; --term-quiet: #6E8F9B;
  --line: rgb(185 228 232 / .12); --line-strong: rgb(185 228 232 / .22); --primary: #B9E4E8; --on-primary: #071B2B;
  --accent: #B9E4E8; --accent-fill: #B9E4E8; --accent-strong: #D6F0F2; --on-accent: #071B2B;
  --accent-soft: rgb(185 228 232 / .09); --accent-soft-2: rgb(185 228 232 / .30);
  --p1: #FF6568; --code-bg: #071B2B; --term-code: rgb(0 0 0 / .14); --drawer-shadow: rgb(2 10 17 / .5);
  --display: "Manrope", "PingFang SC", ui-sans-serif, system-ui, sans-serif;
  --sans: "Inter", "PingFang SC", ui-sans-serif, system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
  --r-4: 4px; --r-6: 6px; --r-8: 8px; --r-10: 10px; --r-14: 14px; --r-pill: 9999px;
  color-scheme: dark;
}
:root[data-mode="light"] {
  --bg: #FFFFFF; --surface: #F6FAFB; --surface-2: #E4EEF0; --fg: #071B2B; --muted: #3A5D6A; --faint: #4F7380; --term-quiet: #7A98A3;
  --line: rgb(7 27 43 / .12); --line-strong: rgb(7 27 43 / .22); --primary: #071B2B; --on-primary: #EEEEEE;
  --accent: #0E6674; --accent-fill: #167D8D; --accent-strong: #0A4F5C; --on-accent: #FFFFFF;
  --accent-soft: rgb(22 125 141 / .09); --accent-soft-2: rgb(22 125 141 / .30);
  --p1: #C81E2B; --code-bg: #E4EEF0; --term-code: rgb(7 27 43 / .08); --drawer-shadow: rgb(7 27 43 / .16);
  color-scheme: light;
}
::selection { background: rgb(185 228 232 / .28); color: var(--fg); }
:root[data-mode="light"] ::selection { background: rgb(22 125 141 / .22); }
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
.opening-head { display: flex; align-items: center; gap: 12px; }
.opening-head h1 { min-width: 0; }
.opening-head h1:has(.rename-input) { flex: 1 1 auto; }
.opening-head h1 .rename-input { width: 100%; height: auto; padding: 2px 8px; font: inherit; letter-spacing: inherit; }
.title-tools { flex: none; opacity: 0; transition: opacity .15s; }
.opening-head:hover .title-tools, .opening-head:focus-within .title-tools { opacity: 1; }
@media (hover: none) { .title-tools { opacity: 1; } }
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
.ic-head { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 4px 12px; align-items: center; }
.rank { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); font: 700 15px/1 var(--display); font-variant-numeric: tabular-nums; }
.ic-title { min-width: 0; display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 12px; }
.ic-title h3 { flex: 1 1 auto; min-width: 0; }
.ic-head h3 { font-size: 18px; line-height: 1.45; font-weight: 600; letter-spacing: -0.01em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ic-tags { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; font-size: 13px; line-height: 1.4; color: var(--muted); }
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

/* ---- editing approved content in place ---- */
.field-value.editable { margin: -6px -8px; padding: 6px 8px; border-radius: var(--r-8); outline: 0; cursor: text; transition: background-color .15s, box-shadow .15s; }
.field-value.editable:hover { background: var(--accent-soft); }
.field-value.editable:focus-visible, .field-value.editable:focus { background: var(--bg); box-shadow: 0 0 0 2px var(--accent); }
.field-value.editable[contenteditable="true"]:empty::before { content: "Write here…"; color: var(--faint); }
.tbl td[contenteditable="true"] { outline: 0; border-radius: var(--r-4); cursor: text; transition: background-color .15s; }
.tbl td[contenteditable="true"]:hover, .tbl td[contenteditable="true"]:hover { background: var(--accent-soft); }
.tbl td[contenteditable="true"]:focus-visible, .tbl td[contenteditable="true"]:focus { background: var(--accent-soft); box-shadow: inset 0 0 0 2px var(--accent); }
.tbl-add, .field-add { margin-top: 10px; height: 30px; padding: 0 12px; font-size: 12px; color: var(--muted); background: transparent; border: 1px dashed var(--line-strong); }
.tbl-add:hover, .field-add:hover { color: var(--accent); border-color: var(--accent-soft-2); background: transparent; }
.field-add { margin-top: 0; }
/* doc-style field / section tools: visible on hover or focus, quiet until then */
.field-head { position: relative; }
.field-tools, .part-tools { display: inline-flex; gap: 4px; margin-top: 6px; opacity: 0; transition: opacity .15s; }
.field:hover > .field-head .field-tools, .field:focus-within > .field-head .field-tools,
.section:hover > .part-head .part-tools, .section:focus-within > .part-head .part-tools { opacity: 1; }
.part-head { position: relative; }
.part-tools { align-self: center; margin-top: 0; margin-right: auto; }
button.mini { display: inline-grid; place-items: center; width: 26px; height: 26px; min-height: 0; padding: 0; border-radius: var(--r-6); font-size: 12px; line-height: 1; color: var(--muted); background: transparent; border-color: var(--line); }
button.mini:hover { color: var(--fg); background: var(--surface-2); border-color: var(--line-strong); }
button.mini.danger:hover { color: #fff; background: var(--p1); border-color: var(--p1); }
.field.removing, .section.removing, tr.removing { opacity: .35; text-decoration: line-through; }
.field.removing .field-tools, .field.removing .field-body, .section.removing .part-head h2 { text-decoration: line-through; }
.field-tools .undo, .part-tools .undo { font-size: 11px; padding: 0 8px; height: 26px; }
.sect-add-field { margin: 12px 20px 16px; }
.sect-add-field:hover { color: var(--accent); border-color: var(--accent-soft-2); }
.field-dirty > .field-head .flabel::after { content: " · edited"; color: var(--accent); font-weight: 500; }
tr.row-dirty td { background: var(--accent-soft); }
.tbl th.row-act-h, .tbl td.row-act { width: 36px; padding-left: 0; padding-right: 8px; text-align: right; }
.tbl td.row-act button { opacity: 0; }
.tbl tr:hover td.row-act button, .tbl td.row-act button:focus-visible { opacity: 1; }
.field-renaming .flabel, .part-renaming h2 { display: none; }
.rename-input { height: 30px; padding: 0 8px; border: 1px solid var(--accent-soft-2); border-radius: var(--r-6); background: var(--bg); color: var(--fg); font: 600 14px/1.3 var(--sans); min-width: 180px; }
.rename-input:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.lb-toast { position: fixed; left: 50%; transform: translateX(-50%); bottom: 86px; z-index: 60; display: flex; align-items: center; gap: 10px; padding: 10px 12px 10px 16px; background: var(--surface); color: var(--fg); border: 1px solid var(--line-strong); border-radius: var(--r-10); box-shadow: 0 10px 30px rgb(0 0 0 / .35); font-size: 13px; }
.lb-toast[hidden] { display: none; }
.lb-toast button { height: 28px; padding: 0 10px; font-size: 12px; }
.lb-toast #toast-undo { color: var(--accent); border-color: var(--accent-soft-2); background: var(--accent-soft); }
.lb-toast #toast-x { background: transparent; border-color: transparent; color: var(--muted); padding: 0 6px; }
.field-edited-mark { display: inline-flex; align-items: center; height: 20px; padding: 0 8px; margin-top: 8px; border-radius: var(--r-pill); background: var(--accent-soft); color: var(--accent); font-family: var(--mono); font-size: 11px; }
.toc-add { color: var(--accent) !important; }
.toc-add:hover { background: var(--accent-soft); }
.add-section { display: grid; gap: 14px; padding: 20px; background: var(--surface); border: 1px solid var(--line-strong); border-radius: var(--r-14); scroll-margin-top: 24px; }
.add-section[hidden] { display: none; }
.add-section h3 { font-size: 18px; line-height: 1.3; }
.add-section label { display: grid; gap: 6px; font-size: 13px; font-weight: 500; color: var(--muted); }
.add-section input { height: 40px; padding: 0 12px; border: 1px solid var(--line-strong); border-radius: var(--r-8); background: var(--bg); color: var(--fg); font: 14px/1.4 var(--sans); }
.add-section input:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.add-section-actions { display: flex; gap: 8px; }
.add-section-actions .fix-approve { min-height: 36px; }

/* ---- done state: all proposals decided ---- */
.done-panel { display: grid; gap: 12px; padding: 20px; background: var(--accent-soft); border: 1px solid var(--accent-soft-2); border-radius: var(--r-14); }
.done-panel[hidden] { display: none; }
.done-panel h2 { font-size: 20px; line-height: 1.3; color: var(--accent); }
.done-steps { margin: 0; padding-left: 20px; display: grid; gap: 8px; font-size: 14px; line-height: 1.6; color: var(--fg); }
.done-steps b { font-weight: 600; }
.tray.done { border-color: var(--accent-soft-2); }
.tray.done .tbtn.copy { animation: copy-pulse 1.8s ease-in-out infinite; }
@keyframes copy-pulse { 0%, 100% { box-shadow: 0 0 0 0 rgb(185 228 232 / .5); } 50% { box-shadow: 0 0 0 7px rgb(185 228 232 / 0); } }
@keyframes copy-pulse-light { 0%, 100% { box-shadow: 0 0 0 0 rgb(22 125 141 / .45); } 50% { box-shadow: 0 0 0 7px rgb(22 125 141 / 0); } }
:root[data-mode="light"] .tray.done .tbtn.copy { animation-name: copy-pulse-light; }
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
/* ---- project theme: .living-brief/theme.css (appended at build time) ---- */
__THEME__
</style>
<script>try { if (localStorage.getItem("living-brief-theme") === "dark") document.documentElement.removeAttribute("data-mode"); } catch (e) {}</script>
</head>
<body>

<header class="appbar">
  <div class="bar-brand">
    <a class="brand" href="#main" aria-label="Living Brief">
      <span class="brand-mark" aria-hidden="true"></span>
      <span class="brand-name">Living Brief</span>
    </a>
  </div>
  <div class="bar-actions">
    <span class="bar-stat">Pending <b id="pending-count">__PENDING__</b></span>
    <span class="bar-stat">Decided <b id="decided-count">0</b></span>
    <button type="button" class="toggle" id="review-toggle" title="__REVIEW_ONLY_TITLE__"><span class="sw"></span>__REVIEW_ONLY_LABEL__</button>
    <button type="button" class="theme-btn" id="theme-btn" role="switch" aria-checked="true" aria-label="Light mode" title="Switch to dark mode"><svg class="sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="moon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
  </div>
</header>
<div class="progress"><i id="progress-bar"></i></div>

<div class="shell">
  <aside class="side" id="side">
    <nav class="side-nav" aria-label="Brief sections">
      __TOC__
    </nav>
    <div class="side-about">
      <div><span>synced</span><b>__DATE__</b></div>
      <div class="side-foot">This brief stays open. Come back anytime to continue.</div>
    </div>
  </aside>

  <main class="wrap" id="main" tabindex="-1">
    <div class="opening">
      <div class="opening-head">
        <h1>__PROJECT__</h1>
        <span class="title-tools"><button type="button" class="mini" data-act="rename-project" title="Rename this project" aria-label="Rename project">✎</button></span>
      </div>
      __SUMMARY__

      <dl class="meta">
        <div><dt>Project</dt><dd data-project-name>__PROJECT__</dd></div>
        <div><dt>Owner / date / status</dt><dd>__OWNER__</dd></div>
        <div><dt>Decision this brief informs</dt><dd class="__DECISION_CLASS__">__DECISION__</dd></div>
        <div><dt>Final approver</dt><dd class="__APPROVER_CLASS__">__APPROVER__</dd></div>
      </dl>

      <p class="def">Write only what you can back up. Mark each claim as a fact, assumption or guess; what you can't answer becomes a research question. Your changes collect in the tray below, ready to paste into chat.</p>
    </div>

    __ADDSECTION__

    <section class="done-panel" id="done-panel" hidden aria-live="polite">
      <h2>All __PENDING__ proposals decided</h2>
      <ol class="done-steps">
        <li><b>Copy the decision sentence</b> from the tray below (the button is pulsing).</li>
        <li><b>Paste it into your chat with the agent.</b> It applies every approve, revised text, decline and in-page edit to <code>.living-brief/brief.md</code>, updates the sync marker, snapshots the brief and rebuilds this page.</li>
        <li><b>Then the conversation continues.</b> The agent reads your updated brief, writes the next 2–3 action items into Next Steps, asks any question only you can answer, and asks which items to start as subsessions. Nothing starts until you say yes.</li>
      </ol>
      <p class="def">Nothing is written to disk until you paste. Refreshing or closing this tab discards the decisions below.</p>
    </section>

    __MAIN__
  </main>
</div>

<div class="tray" id="tray"__TRAY_HIDDEN__>
  <div class="tray-label"><b>Your decisions</b><span id="tray-count">0 / __PENDING__</span></div>
  <div class="msg placeholder" id="msg">Approve, decline or edit something — the sentence to paste into chat appears here.</div>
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
  const INITIAL_TITLE = document.title;
  const INITIAL_COUNTS = [...document.querySelectorAll('[data-sec-count]')].map(el => el.outerHTML);

  const msgEl = document.getElementById('msg');
  const copyBtn = document.getElementById('copy-btn');
  const pendingEl = document.getElementById('pending-count');
  const decidedEl = document.getElementById('decided-count');
  const trayCount = document.getElementById('tray-count');
  const progress = document.getElementById('progress-bar');
  const trayEl = document.getElementById('tray');
  const summaryBodyEl = document.getElementById('summary-body');
  const donePanel = document.getElementById('done-panel');
  const INITIAL_SUMMARY = summaryBodyEl ? summaryBodyEl.textContent : '';
  const SENTENCE_PLACEHOLDER = () => 'Approve, decline or edit something — the sentence to paste into chat appears here.';
  const ALL_DONE_EMPTY = 'All decided — copy the sentence from the tray and paste it into your chat.';

  function frNum(fr){ return parseInt(fr.replace('FR-',''),10); }
  function normText(s){ return (s || '').replace(/\s+/g,' ').trim(); }

  // ---- direct edits to approved content, like a doc: edit in place, add / delete / rename fields, rows and sections
  const edits = { fields: {}, cleared: {}, rows: {}, fieldsAdded: {}, sections: [], removedFields: [], renamedFields: [], removedSections: [], renamedSections: [], addedFields: [], project: null };
  let ridSeed = 0;
  let lastUndo = null;
  let pruning = false;

  function textOf(el){ return (el.innerText || '').replace(/\u00a0/g,' ').replace(/\n{3,}/g,'\n\n').trim(); }
  function fieldLabel(fieldEl){ const l = fieldEl.querySelector('.flabel'); return l ? l.textContent.trim() : ''; }
  function secOf(el){ const s = el.closest('.section'); return s ? ((s.querySelector('.part-head h2') || {}).textContent || '').trim() : ''; }
  function slugOf(el){ const s = el.closest('.section'); return s ? s.id : ''; }
  function editCount(){
    let n = Object.keys(edits.fields).length + Object.keys(edits.cleared).length;
    Object.values(edits.rows).forEach(r=>{ n += Object.keys(r.changed).length + r.added.length + (r.removed ? r.removed.length : 0); });
    n += Object.values(edits.fieldsAdded).filter(v=>v.text.trim()).length;
    if (edits.project) n += 1;
    n += edits.sections.length + edits.removedFields.length + edits.renamedFields.length + edits.removedSections.length + edits.renamedSections.length +
      edits.addedFields.filter(x=>!edits.sections.some(s=>s.name === x.section)).length;
    return n;
  }
  function fieldSpecText(f){ return f.kind === 'table' ? f.field + ' (table: ' + f.columns.join(', ') + ')' : f.field; }

  function commitFieldEdit(fieldEl){
    if (pruning) return;
    const fid = fieldEl.dataset.field;
    if (!fieldEl.isConnected) return;
    const body = fieldEl.querySelector('.field-value.editable');
    if (!body) return;
    const now = textOf(body);
    if (edits.fieldsAdded[fid]){
      edits.fieldsAdded[fid].text = now;
      fieldEl.classList.toggle('field-dirty', !!now);
      refresh();
      return;
    }
    const orig = fieldEl._origText || '';
    if (now && now !== orig){
      edits.fields[fid] = { text: now, orig: orig, field: fieldLabel(fieldEl), section: secOf(fieldEl) };
      delete edits.cleared[fid];
      fieldEl.classList.add('field-dirty');
    } else if (!now && orig){
      // emptying an approved field clears it back to "Not decided yet"
      delete edits.fields[fid];
      edits.cleared[fid] = { field: fieldLabel(fieldEl), section: secOf(fieldEl) };
      fieldEl.classList.add('field-dirty');
    } else {
      delete edits.fields[fid];
      delete edits.cleared[fid];
      fieldEl.classList.remove('field-dirty');
    }
    refresh();
  }

  function rowCells(tr){
    return [...tr.querySelectorAll('td')]
      .filter(td => !td.classList.contains('row-act'))
      .map(td => (td.innerText || '').replace(/\u00a0/g,' ').trim());
  }
  function isEmptyCell(c){ return !c || c === '—' || c === '-' || c === '–' || c === 'Nothing yet'; }

  function ensureRows(fid, tbl){
    if (!edits.rows[fid]) edits.rows[fid] = { changed: {}, added: [], removed: [], section: secOf(tbl), field: fieldLabel(tbl) };
    return edits.rows[fid];
  }

  function commitRowEdit(tr){
    if (pruning) return;
    const tbl = tr.closest('.field');
    if (!tbl || !tr.isConnected) return;
    const fid = tbl.dataset.field;
    const cells = rowCells(tr);
    const orig = (tr.dataset.row || '').split(' | ').map(s=>s.trim());
    // "Nothing yet" placeholder row on an empty table becomes a real new row once typed into
    if (tr.classList.contains('empty-row')){
      if (cells.every(c=>!c || c === '—' || c === 'Nothing yet')) return;
      tr.classList.remove('empty-row'); tr.dataset.isNew = '1'; delete tr.dataset.row;
      tbl.classList.add('filled');
      const tw0 = tbl.querySelector('.tbl'); if (tw0) tw0.classList.remove('field-empty-table');
      const fv = tbl.querySelector('.field-value.empty'); if (fv) fv.hidden = true;
      const ra = tr.querySelector('td.row-act');
      if (ra && !ra.querySelector('button')) ra.innerHTML = '<button type="button" class="mini danger" data-act="del-row" title="Delete this row">✕</button>';
    }
    const r = ensureRows(fid, tbl);
    if (tr.dataset.isNew){
      const i = r.added.indexOf(tr);
      if (cells.every(isEmptyCell)){ if (i >= 0) r.added.splice(i,1); tr.classList.remove('row-dirty'); }
      else { if (i < 0) r.added.push(tr); tr.classList.add('row-dirty'); }
    } else {
      const rid = tr.dataset.rid || (tr.dataset.rid = String(++ridSeed));
      const same = cells.length === orig.length && cells.every((c,i)=>c === orig[i]);
      if (same){ delete r.changed[rid]; tr.classList.remove('row-dirty'); }
      else { r.changed[rid] = { orig: orig, cells: cells }; tr.classList.add('row-dirty'); }
    }
    refresh();
  }

  // The paste-back sentence: FR decisions first, then doc-style edits, then new fields/sections.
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

    // structural additions first, so edits and rows in the same sentence can target them
    for (const s of edits.sections){
      const fs = edits.addedFields.filter(x=>x.section === s.name).map(fieldSpecText);
      parts.push('add section ' + s.name + (fs.length ? ' with fields: ' + fs.join(', ') : ''));
    }
    for (const x of edits.addedFields){
      if (edits.sections.some(s=>s.name === x.section)) continue;
      const fa = Object.values(edits.fieldsAdded).find(v=>v.added && v.section === x.section && v.field === x.field);
      const content = fa ? (fa.text || '').trim() : '';
      parts.push('add field ' + x.section + ' → ' + x.field + (x.kind === 'table' ? ' (table: ' + x.columns.join(', ') + ')' : '') +
        (content ? ' with: “' + (full ? content.replace(/\s+/g,' ').trim() : preview(content)) + '”' : ''));
    }

    // in-place edits to approved text fields
    for (const [fid,e] of Object.entries(edits.fields)){
      parts.push('edit ' + e.section + ' → ' + e.field + ' with: “' + (full ? e.text.replace(/\s+/g,' ').trim() : preview(e.text)) + '”');
    }
    for (const [fid,c] of Object.entries(edits.cleared)){
      parts.push('clear ' + c.section + ' → ' + c.field);
    }
    // approved table rows: changed, added, removed
    for (const [fid,r] of Object.entries(edits.rows)){
      for (const [rid,ch] of Object.entries(r.changed)){
        const oldTxt = ch.orig.filter(Boolean).join(' | ');
        parts.push('edit row in ' + r.section + ' → ' + r.field + ': “' + (full ? oldTxt : preview(oldTxt)) + '” → “' + (full ? ch.cells.filter(Boolean).join(' | ') : preview(ch.cells.filter(Boolean).join(' | '))) + '”');
      }
      for (const tr of r.added){
        const cs = rowCells(tr);
        if (cs.every(isEmptyCell)) continue;
        const t = cs.filter(c=>!isEmptyCell(c)).join(' | ');
        parts.push('add row to ' + r.section + ' → ' + r.field + ': “' + (full ? t : preview(t)) + '”');
      }
      for (const row of (r.removed || [])){
        const t = row.filter(Boolean).join(' | ');
        if (t) parts.push('delete row in ' + r.section + ' → ' + r.field + ': “' + (full ? t : preview(t)) + '”');
      }
    }
    // fields the user filled in a previously empty field (or in a section added above)
    for (const [fid,v] of Object.entries(edits.fieldsAdded)){
      const t = (v.text || '').trim();
      if (!t) continue;
      const inAddedSec = edits.sections.some(s=>s.name === v.section);
      if (v.added && !inAddedSec) continue; // already inlined in the add field clause
      parts.push('fill ' + v.section + ' → ' + v.field + ' with: “' + (full ? t.replace(/\s+/g,' ').trim() : preview(t)) + '”');
    }
    for (const x of edits.removedFields) parts.push('delete field ' + x.section + ' → ' + x.field);
    for (const x of edits.renamedFields) parts.push('rename field ' + x.section + ' → ' + x.from + ' to ' + x.to);
    for (const x of edits.removedSections) parts.push('delete section ' + x);
    for (const x of edits.renamedSections) parts.push('rename section ' + x.from + ' to ' + x.to);
    if (edits.project) parts.push('rename project to ' + edits.project.to);
    return parts.join('; ');
  }
  function preview(s){ s = (s||'').replace(/\s+/g,' ').trim(); return s.length>90 ? s.slice(0,90)+'…' : s; }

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
    const eN = editCount();
    const remaining = TOTAL - n;
    const allDone = TOTAL > 0 && remaining === 0;
    const m = message(false);
    if (m){ msgEl.textContent = m; msgEl.classList.remove('placeholder'); }
    else { msgEl.textContent = SENTENCE_PLACEHOLDER(); msgEl.classList.add('placeholder'); }
    pendingEl.textContent = remaining;
    decidedEl.textContent = n;
    trayCount.textContent = eN ? (n + ' / ' + TOTAL + ' · ' + eN + (eN === 1 ? ' edit' : ' edits')) : (n + ' / ' + TOTAL);
    progress.style.width = (TOTAL ? (n/TOTAL*100) : 0) + '%';
    trayEl.classList.toggle('done', allDone && !eN);
    trayEl.classList.toggle('has-edits', eN > 0);
    trayEl.hidden = !(TOTAL > 0 || eN > 0);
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
    main.querySelectorAll('.field').forEach(f=>{
      const body = f.querySelector('.field-value.editable');
      if (body) f._origText = textOf(body);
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
    if (editable){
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
      return;
    }
    const fv = e.target.closest('.field-value.editable');
    if (fv){
      const fieldEl = fv.closest('.field');
      if (fieldEl) { copied = false; commitFieldEdit(fieldEl); }
      return;
    }
    const td = e.target.closest('.tbl td[contenteditable="true"]');
    if (td){
      const tr = td.closest('tr');
      if (tr) { copied = false; commitRowEdit(tr); }
      return;
    }
  });

  main.addEventListener('focusin', (e)=>{
    // placeholder text in an empty table row clears on first click, like a doc
    const td = e.target.closest && e.target.closest('tr.empty-row td[contenteditable="true"]');
    if (td && (td.innerText.trim() === 'Nothing yet' || td.innerText.trim() === '—')){ td.innerText = ''; }
  });

  main.addEventListener('focusout', (e)=>{
    const fv = e.target.closest('.field-value.editable');
    if (fv){ const f = fv.closest('.field'); if (f) commitFieldEdit(f); return; }
    const td = e.target.closest('.tbl td[contenteditable="true"]');
    if (td){ const tr = td.closest('tr'); if (tr) commitRowEdit(tr); }
  });

  // ---- doc-style actions: add / delete / rename rows, fields and sections, with an undo bar
  const toastEl = document.createElement('div');
  toastEl.className = 'lb-toast'; toastEl.hidden = true; toastEl.setAttribute('role','status');
  toastEl.innerHTML = '<span id="toast-msg"></span><button type="button" id="toast-undo">Undo</button><button type="button" id="toast-x" aria-label="Dismiss">✕</button>';
  document.body.appendChild(toastEl);
  const toastMsg = document.getElementById('toast-msg');
  function toast(msg, undo){
    toastMsg.textContent = msg;
    lastUndo = undo || null;
    document.getElementById('toast-undo').hidden = !undo;
    toastEl.hidden = false;
    clearTimeout(toast._t);
    toast._t = setTimeout(()=>{ toastEl.hidden = true; lastUndo = null; }, undo ? 6000 : 3500);
  }
  document.getElementById('toast-undo').addEventListener('click', ()=>{ if (lastUndo) lastUndo(); toastEl.hidden = true; lastUndo = null; });
  document.getElementById('toast-x').addEventListener('click', ()=>{ toastEl.hidden = true; lastUndo = null; });

  function openDetails(el){
    const d = el.closest('details.approved'); if (d) d.open = true;
  }
  function addEditableField(sectionEl, label, kind, columns){
    const fieldsWrap = sectionEl.querySelector('.fields');
    const slug = sectionEl.id;
    const fid = slug + '::' + label;
    const fieldEl = document.createElement('div');
    fieldEl.className = 'field field-dirty';
    fieldEl.dataset.field = fid;
    fieldEl.dataset.kind = kind || 'text';
    fieldEl.innerHTML =
      '<div class="field-head"><div class="flabel" title="Double-click to rename"></div><div class="def"></div>' +
      '<div class="field-tools"><button type="button" class="mini" data-act="rename-field" title="Rename this field">✎</button>' +
      '<button type="button" class="mini danger" data-act="del-field" title="Delete this field">✕</button></div></div>' +
      '<div class="field-body"><div class="field-approved"></div></div>';
    fieldEl.querySelector('.flabel').textContent = label;
    const body = fieldEl.querySelector('.field-body');
    if (kind === 'table'){
      const cols = (columns && columns.length) ? columns : ['Column 1', 'Column 2'];
      const th = cols.map(c=>'<th>'+escHtml(c)+'</th>').join('') + '<th class="row-act-h" aria-label="Row actions"></th>';
      const tbl = document.createElement('div'); tbl.className = 'tbl';
      tbl.innerHTML = '<table><thead><tr>'+th+'</tr></thead><tbody></tbody></table>';
      body.insertBefore(tbl, body.firstChild);
      const addBtn = document.createElement('button');
      addBtn.type='button'; addBtn.className='tbl-add'; addBtn.dataset.act='add-row'; addBtn.textContent='＋ Add row';
      body.appendChild(addBtn);
    } else {
      const fv = document.createElement('div');
      fv.className = 'field-value editable';
      fv.setAttribute('contenteditable','true'); fv.setAttribute('spellcheck','false');
      fv.setAttribute('role','textbox'); fv.setAttribute('aria-multiline','true');
      fv.setAttribute('aria-label', 'Write approved content for ' + label);
      body.insertBefore(fv, body.firstChild);
    }
    fieldsWrap.appendChild(fieldEl);
    openDetails(fieldEl);
    const secName = sectionEl.querySelector('.part-head h2').textContent.trim();
    edits.addedFields.push({ section: secName, field: label, kind: kind || 'text', columns: columns || [] });
    edits.fieldsAdded[fid] = { text: '', field: label, section: secName, fieldEl: fieldEl, added: true };
    return fieldEl;
  }
  function pruneSectionEdits(slug, name){
    // dropping a section the user added in this session also drops the edits recorded against it
    [edits.fields, edits.cleared, edits.rows, edits.fieldsAdded].forEach(map=>{
      Object.keys(map).forEach(k=>{ if (k.indexOf(slug + '::') === 0) delete map[k]; });
    });
    edits.addedFields = edits.addedFields.filter(x=>x.section !== name);
    edits.renamedFields = edits.renamedFields.filter(x=>x.section !== name);
    edits.renamedSections = edits.renamedSections.filter(x=>x.slug !== slug);
    // new sections the user added are not in the server's For review tables; after deleting one,
    // any rows added to it must be dropped too (rows keyed on its slug, already handled above)
  }
  function escHtml(s){ const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }

  function renameInline(el, current, onDone){
    const input = document.createElement('input');
    input.type = 'text'; input.className = 'rename-input'; input.value = current;
    el.textContent = ''; el.appendChild(input);
    input.focus(); input.select();
    let done = false;
    const finish = (save) => {
      if (done) return; done = true;
      const v = input.value.trim();
      el.textContent = (save && v) ? v : current;
      if (save && v && v !== current) onDone(v);
    };
    input.addEventListener('keydown', (e)=>{ if (e.key === 'Enter'){ e.preventDefault(); finish(true); } else if (e.key === 'Escape'){ finish(false); } });
    input.addEventListener('blur', ()=>finish(true));
  }

  main.addEventListener('click', (e)=>{
    const btn = e.target.closest('button[data-act]');
    if (!btn) return;
    const act = btn.dataset.act;

    if (act === 'add-row'){
      const fieldEl = btn.closest('.field');
      const tbl = fieldEl && fieldEl.querySelector('.tbl');
      if (!tbl) return;
      const table = tbl.querySelector('table');
      const head = [...table.querySelectorAll('thead th')].filter(th=>!th.classList.contains('row-act-h')).map(th=>th.textContent);
      const emptyRow = table.querySelector('tr.empty-row');
      if (emptyRow) emptyRow.remove();
      tbl.classList.remove('field-empty-table');
      const emptyVal = fieldEl.querySelector('.field-value.empty');
      if (emptyVal) emptyVal.hidden = true;
      const tr = document.createElement('tr');
      tr.dataset.isNew = '1';
      tr.innerHTML = head.map(()=>'<td contenteditable="true" spellcheck="false"></td>').join('') +
        '<td class="row-act"><button type="button" class="mini danger" data-act="del-row" title="Delete this row">✕</button></td>';
      table.querySelector('tbody').appendChild(tr);
      fieldEl.classList.add('filled');
      const cell = tr.querySelector('td');
      if (cell) cell.focus();
      refresh();
      return;
    }
    if (act === 'add-field'){
      const fieldEl = btn.closest('.field');
      if (!fieldEl) return;
      const fid = fieldEl.dataset.field;
      const emptyVal = fieldEl.querySelector('.field-value.empty');
      const body = document.createElement('div');
      body.className = 'field-value editable';
      body.setAttribute('contenteditable','true'); body.setAttribute('spellcheck','false');
      body.setAttribute('role','textbox'); body.setAttribute('aria-multiline','true');
      body.setAttribute('aria-label', 'Write approved content for ' + fieldLabel(fieldEl));
      if (emptyVal) emptyVal.hidden = true;
      fieldEl.querySelector('.field-body').insertBefore(body, btn);
      btn.hidden = true;
      fieldEl.classList.add('filled','field-dirty');
      edits.fieldsAdded[fid] = { text: '', field: fieldLabel(fieldEl), section: secOf(fieldEl), fieldEl: fieldEl, added: false };
      body.focus();
      refresh();
      return;
    }
    if (act === 'add-field-to-section'){
      const sectionEl = btn.closest('.section');
      const label = prompt('Field name (add ": table" for a table field, e.g. Quotes: table):', '');
      if (!label || !label.trim()) return;
      const m = label.trim().match(/^(.+?)\s*:\s*table$/i);
      const name = m ? m[1].trim() : label.trim();
      const kind = m ? 'table' : 'text';
      const cols = kind === 'table' ? prompt('Table columns, comma-separated (e.g. Who, Quote, Source):', 'Who, Quote, Source') : null;
      const columns = cols ? cols.split(',').map(s=>s.trim()).filter(Boolean) : [];
      const fieldEl = addEditableField(sectionEl, name, kind, columns);
      const target = fieldEl.querySelector('[contenteditable]') || fieldEl;
      target.focus();
      copied = false; refresh();
      return;
    }
    if (act === 'del-row'){
      const tr = btn.closest('tr');
      const fieldEl = tr && tr.closest('.field');
      if (!tr || !fieldEl) return;
      const fid = fieldEl.dataset.field;
      const isNew = tr.dataset.isNew === '1';
      const cells = rowCells(tr);
      const orig = (tr.dataset.row || '').split(' | ').map(s=>s.trim());
      const rid = tr.dataset.rid || '';
      let priorChange = null;
      if (isNew){
        const r = edits.rows[fid]; if (r) r.added = r.added.filter(x=>x !== tr);
      } else {
        const r = ensureRows(fid, fieldEl);
        // an edited-then-deleted row is just deleted: drop its pending change, remember it for undo
        if (rid && r.changed[rid]){ priorChange = r.changed[rid]; delete r.changed[rid]; }
        r.removed.push(orig);
      }
      const tbody = tr.parentNode;
      const wasNew = isNew;
      const newCells = cells;
      tr.remove();
      // if no rows remain, restore the empty state
      const tblWrap = fieldEl.querySelector('.tbl');
      if (!tbody.querySelector('tr:not(.empty-row)')){
        fieldEl.classList.remove('filled');
        if (tblWrap) tblWrap.classList.add('field-empty-table');
        const fv = fieldEl.querySelector('.field-value.empty'); if (fv) fv.hidden = false;
        if (!tbody.querySelector('tr.empty-row')){
          const head = [...fieldEl.querySelectorAll('thead th')].filter(th=>!th.classList.contains('row-act-h')).length;
          const tr0 = document.createElement('tr'); tr0.className = 'empty-row';
          tr0.innerHTML = '<td contenteditable="true" spellcheck="false">Nothing yet</td>' + Array(Math.max(0, head-1)).fill('<td contenteditable="true" spellcheck="false">—</td>').join('') + '<td class="row-act"></td>';
          tbody.appendChild(tr0);
        }
      } else if (tblWrap) {
        tblWrap.classList.remove('field-empty-table');
      }
      toast('Row deleted', ()=>{
        // undo: put the row back — a removed existing row drops its removal entry, a new row becomes a new row again
        const r = edits.rows[fid];
        if (!wasNew && r) r.removed.pop();
        const emptyRow = tbody.querySelector('tr.empty-row'); if (emptyRow) emptyRow.remove();
        const tr2 = document.createElement('tr');
        const back = wasNew ? newCells : (priorChange ? priorChange.cells : orig);
        if (wasNew){ tr2.dataset.isNew = '1'; } else { tr2.dataset.row = orig.join(' | '); }
        tr2.innerHTML = back.map(c=>'<td contenteditable="true" spellcheck="false">'+escHtml(c)+'</td>').join('') +
          '<td class="row-act"><button type="button" class="mini danger" data-act="del-row" title="Delete this row">✕</button></td>';
        tbody.appendChild(tr2); fieldEl.classList.add('filled');
        const tw = fieldEl.querySelector('.tbl'); if (tw) tw.classList.remove('field-empty-table');
        const fv = fieldEl.querySelector('.field-value.empty'); if (fv) fv.hidden = true;
        if (wasNew){ const rr = ensureRows(fid, fieldEl); rr.added.push(tr2); tr2.classList.add('row-dirty'); }
        else if (priorChange){
          const rr = ensureRows(fid, fieldEl);
          const rid2 = tr2.dataset.rid = rid || String(++ridSeed);
          rr.changed[rid2] = priorChange; tr2.classList.add('row-dirty');
        }
        refresh();
      });
      copied = false; refresh();
      return;
    }
    if (act === 'del-field'){
      const fieldEl = btn.closest('.field');
      const sectionEl = fieldEl && fieldEl.closest('.section');
      if (!fieldEl || !sectionEl) return;
      const label = fieldLabel(fieldEl);
      const section = secOf(fieldEl);
      // a field renamed then deleted is just deleted: drop the rename entry and delete by its original name
      const ren = edits.renamedFields.find(x=>x.section === section && x.to === label);
      const origLabel = ren ? ren.from : label;
      edits.renamedFields = edits.renamedFields.filter(x=>x !== ren);
      delete edits.fields[fieldEl.dataset.field];
      delete edits.cleared[fieldEl.dataset.field];
      delete edits.fieldsAdded[fieldEl.dataset.field];
      delete edits.rows[fieldEl.dataset.field];
      const addedIdx = edits.addedFields.findIndex(x=>x.section === section && x.field === origLabel);
      if (addedIdx >= 0){
        edits.addedFields.splice(addedIdx, 1);
        pruning = true;
        fieldEl.remove();
        pruning = false;
      } else {
        edits.removedFields.push({ section: section, field: origLabel });
        fieldEl.classList.add('removing');
      }
      toast('Field “' + label + '” deleted', ()=>{
        edits.removedFields = edits.removedFields.filter(x=>!(x.section === section && x.field === origLabel));
        if (ren && !edits.renamedFields.includes(ren)) edits.renamedFields.push(ren);
        fieldEl.classList.remove('removing');
        refresh();
      });
      copied = false; refresh();
      return;
    }
    if (act === 'rename-field'){
      const fieldEl = btn.closest('.field');
      const lab = fieldEl && fieldEl.querySelector('.flabel');
      if (!lab) return;
      const cur = lab.textContent.trim();
      renameInline(lab, cur, (v)=>{
        const section = secOf(fieldEl);
        const prev = edits.renamedFields.find(x=>x.section === section && x.to === cur);
        if (prev) prev.to = v; else edits.renamedFields.push({ section: section, from: cur, to: v });
        fieldEl.classList.add('field-dirty');
        toast('Field renamed to “' + v + '”', ()=>{
          edits.renamedFields = edits.renamedFields.filter(x=>!(x.section === section && x.from === cur && x.to === v));
          lab.textContent = cur; refresh();
        });
        copied = false; refresh();
      });
      return;
    }
    if (act === 'del-section'){
      const sectionEl = btn.closest('.section');
      if (!sectionEl) return;
      const name = secOf(sectionEl);
      const slug = sectionEl.id;
      const added = edits.sections.find(x=>x.slug === slug);
      if (added){
        // remove first so focusout/blur inside the section can't re-record edits, then prune
        pruning = true;
        sectionEl.remove();
        pruning = false;
        edits.sections = edits.sections.filter(x=>x.slug !== slug);
        pruneSectionEdits(slug, added.name);
        if (name !== added.name) pruneSectionEdits(slug, name);
        const navA = document.querySelector('.side-nav a[href="#' + slug + '"]'); if (navA) navA.remove();
        toast('Section “' + name + '” deleted', null);
      } else {
        // a section renamed then deleted is just deleted: drop the rename entry and delete by its original name
        const ren = edits.renamedSections.find(x=>x.slug === slug || x.to === name);
        const origName = ren ? ren.from : name;
        edits.renamedSections = edits.renamedSections.filter(x=>x !== ren);
        edits.removedSections.push(origName);
        sectionEl.classList.add('removing');
        toast('Section “' + name + '” deleted', ()=>{
          edits.removedSections = edits.removedSections.filter(x=>x !== origName);
          if (ren && !edits.renamedSections.includes(ren)) edits.renamedSections.push(ren);
          sectionEl.classList.remove('removing');
          refresh();
        });
      }
      copied = false; refresh();
      return;
    }
    if (act === 'rename-project'){
      const h1 = main.querySelector('.opening-head h1');
      if (!h1) return;
      const cur = h1.textContent.trim();
      const setName = (v)=>{
        h1.textContent = v;
        const dd = main.querySelector('[data-project-name]'); if (dd) dd.textContent = v;
        document.title = v + ' — Living Brief';
      };
      renameInline(h1, cur, (v)=>{
        const from = edits.project ? edits.project.from : cur;
        edits.project = (v === from) ? null : { from, to: v };
        setName(v);
        toast('Project renamed to “' + v + '”', ()=>{
          edits.project = (cur === from) ? null : { from, to: cur };
          setName(cur); refresh();
        });
        copied = false; refresh();
      });
      return;
    }
    if (act === 'rename-section'){
      const sectionEl = btn.closest('.section');
      const h2 = sectionEl && sectionEl.querySelector('.part-head h2');
      if (!h2) return;
      const cur = h2.textContent.trim();
      renameInline(h2, cur, (v)=>{
        const prev = edits.renamedSections.find(x=>x.to === cur);
        if (prev) prev.to = v; else edits.renamedSections.push({ from: cur, to: v, slug: sectionEl.id });
        const link = document.querySelector('.side-nav a[href="#' + sectionEl.id + '"] span');
        if (link) link.textContent = v;
        toast('Section renamed to “' + v + '”', ()=>{
          edits.renamedSections = edits.renamedSections.filter(x=>!(x.from === cur && x.to === v));
          h2.textContent = cur; if (link) link.textContent = cur; refresh();
        });
        copied = false; refresh();
      });
      return;
    }
    const card = btn.closest('.card');
    if (!card) return;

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

  // ---- add a custom section (composed into the sentence; the agent adds it to schema.json + brief.md)
  const addSectionForm = document.getElementById('add-section-form');
  const addSectionLink = document.getElementById('add-section-link');
  if (addSectionLink && addSectionForm){
    addSectionLink.addEventListener('click', (e)=>{
      e.preventDefault();
      addSectionForm.hidden = false;
      const inp = addSectionForm.querySelector('input[name="name"]');
      if (inp) inp.focus();
      addSectionForm.scrollIntoView({behavior:'smooth', block:'center'});
    });
    document.getElementById('add-section-cancel').addEventListener('click', ()=>{ addSectionForm.hidden = true; });
    addSectionForm.addEventListener('submit', (e)=>{
      e.preventDefault();
      const name = addSectionForm.querySelector('input[name="name"]').value.trim();
      const rawFields = addSectionForm.querySelector('input[name="fields"]').value.trim();
      if (!name) return;
      const slug = name.toLowerCase().replace(/[^\w]+/g,'-').replace(/^-|-$/g,'') || 'section';
      const fields = rawFields ? rawFields.split(',').map(s=>s.trim()).filter(Boolean) : [];
      if (!edits.sections.some(s=>s.name.toLowerCase()===name.toLowerCase())){
        edits.sections.push({ name, slug });
        // render the new section right away so the user can fill it in like a doc
        const secEl = document.createElement('section');
        secEl.className = 'part section'; secEl.id = slug;
        secEl.innerHTML =
          '<div class="part-head"><h2 title="Double-click to rename">'+escHtml(name)+'</h2>' +
          '<span class="part-tools"><button type="button" class="mini" data-act="rename-section" title="Rename this section">✎</button>' +
          '<button type="button" class="mini danger" data-act="del-section" title="Delete this section">✕</button></span>' +
          '<span class="sec-count" data-sec-count="'+escHtml(slug)+'">Nothing pending</span></div>' +
          '<details class="approved" data-slug="'+escHtml(slug)+'" open><summary class="sec-head"><svg class="chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 3l5 5-5 5"/></svg><h3>Approved</h3><span class="sum-meta">Nothing approved yet</span></summary>' +
          '<div class="fields"></div>' +
          '<button type="button" class="field-add sect-add-field" data-act="add-field-to-section">＋ Add a field to '+escHtml(name)+'</button></details>' +
          '<section class="review"><div class="sec-head"><h3>For review</h3></div><div class="cards"><p class="def review-empty">Nothing waiting for review</p></div></section>';
        main.appendChild(secEl);
        fields.forEach(f=>{
          const m = f.match(/^(.+?)\s*:\s*table$/i);
          const fname = m ? m[1].trim() : f;
          addEditableField(secEl, fname, m ? 'table' : 'text', m ? ['Column 1','Column 2'] : []);
        });
        const nav = document.querySelector('.side-nav');
        const addLink = document.getElementById('add-section-link');
        const a = document.createElement('a'); a.href = '#'+slug; a.innerHTML = '<span>'+escHtml(name)+'</span>';
        if (nav && addLink) nav.insertBefore(a, addLink); else if (nav) nav.appendChild(a);
        secEl.scrollIntoView({behavior:'smooth', block:'start'});
      }
      addSectionForm.reset();
      addSectionForm.hidden = true;
      copied = false;
      refresh();
    });
  }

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
    if ((Object.keys(state).length || editCount()) && !copied){ e.preventDefault(); e.returnValue = ''; }
  });
  main.addEventListener('input', ()=>{ copied = false; });
  msgEl.addEventListener('click', ()=>{
    if (msgEl.classList.contains('placeholder')) return;
    const range = document.createRange(); range.selectNodeContents(msgEl);
    const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
  });

  document.getElementById('reset-btn').addEventListener('click', ()=>{
    Object.keys(state).forEach(k=>delete state[k]);
    Object.assign(edits, { fields: {}, cleared: {}, rows: {}, fieldsAdded: {}, sections: [], removedFields: [], renamedFields: [], removedSections: [], renamedSections: [], addedFields: [], project: null });
    copied = false;
    main.innerHTML = INITIAL_MAIN;
    document.title = INITIAL_TITLE;
    const nav = document.querySelector('.side-nav');
    if (nav){ // rebuild the TOC from the restored sections
      const addLink = nav.querySelector('.toc-add');
      [...nav.querySelectorAll('a:not(.toc-add)')].forEach(a=>a.remove());
      main.querySelectorAll('.section').forEach(s=>{
        const a = document.createElement('a'); a.href = '#'+s.id; a.innerHTML = '<span>'+escHtml(s.querySelector('.part-head h2').textContent.trim())+'</span>';
        nav.insertBefore(a, addLink);
      });
    }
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


def init_brief(project, name=None, sections=None):
    state = project / STATE_DIR
    state.mkdir(parents=True, exist_ok=True)
    (state / "snapshots").mkdir(exist_ok=True)
    brief = state / BRIEF_FILE
    if not brief.exists():
        md = render_template_md(sections).replace("[YYYY-MM-DD]", time.strftime("%Y-%m-%d"))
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
    sections, schema_problems = load_schema(project)
    res = parse_brief(path.read_text(encoding="utf-8"), sections)
    res["schema_problems"] = schema_problems
    res["theme"] = load_theme(project)
    problems = validate(res)
    old = [n for n in LEGACY_SECTIONS if any(p == f"unknown section heading: ## {n}" for p in problems)]
    if old:
        problems.insert(0, "this brief still has the old " + " and ".join(f"“{n}”" for n in old) + " section(s), now "
                           f"“{OPEN_SECTION}”, “{NEXT_SECTION}” and “{LOG_SECTION}” — run: build_review.py --project <project> --migrate")
    return path, res, problems


# Older layouts: one "Living Brief" section, then "Open Questions & Next Steps" + "Log".
LEGACY_SECTIONS = ("Living Brief", "Open Questions & Next Steps", "Log")
OPEN_SECTION = "Open Questions"
NEXT_SECTION = "Next Steps"
LOG_SECTION = "Logs"
OLD_OPEN_FIELD = "Open questions & next steps"
OPEN_FIELD = "Open questions"
NEXT_FIELD = "Next steps"


def migrate_text(text):
    """Move the old `## Living Brief` section, or the later `## Open Questions & Next Steps` and `## Log` pair,
    into `## Open Questions`, `## Next Steps` and `## Logs`.
    Returns (new_text, changed, problems). Content is moved, never reworded; with problems nothing changes."""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.replace("\r\n", "\n").split("\n")
    legacy = {norm_label(n) for n in LEGACY_SECTIONS}

    def heading(l):
        return norm_label(strip_emoji(l[3:])) if l.startswith("## ") else None

    if not any(heading(l) in legacy for l in lines):
        return text, False, []
    # A half-converted brief may already have some of the new sections: fold those in too, so none is written twice.
    legacy |= {norm_label(n) for n in (OPEN_SECTION, NEXT_SECTION, LOG_SECTION)}
    starts = [i for i, l in enumerate(lines) if heading(l) in legacy]
    blocks = []                                # [(start, end)] — end is exclusive, trailing blanks and rules left out
    for start in starts:
        nxt = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), None)
        if nxt is not None:
            end = nxt
            while end - 1 > start and lines[end - 1].strip() in ("", "---"):
                end -= 1
        else:
            last_table = max((i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("|")), default=start)
            end = next((i for i in range(last_table + 1, len(lines)) if lines[i].strip() == "---"), len(lines))
        blocks.append((start, end))

    def is_open(name):
        return norm_label(name) in (norm_label(OLD_OPEN_FIELD), norm_label(OPEN_FIELD))

    def is_next(name):
        return norm_label(name) == norm_label(NEXT_FIELD)

    def home(name):
        return "open" if is_open(name) else "next" if is_next(name) else "log"

    def retarget(row):
        """Rewrite only the Field cell (third cell) of a For review row."""
        cuts = [m.start() for m in re.finditer(r"(?<!\\)\|", row)]
        if len(cuts) < 4:
            return row, None
        cell = row[cuts[2] + 1:cuts[3]]
        m = re.match(r"^(\s*)(.*?)\s*(?:→|->)\s*(.*?)(\s*·.*)$", cell)
        if not m or norm_label(m.group(2)) not in legacy:
            return row, None
        to = home(m.group(3))
        target = {"open": f"{OPEN_SECTION} → {OPEN_FIELD}", "next": f"{NEXT_SECTION} → {NEXT_FIELD}",
                  "log": f"{LOG_SECTION} → {m.group(3)}"}[to]
        return row[:cuts[2] + 1] + m.group(1) + target + m.group(4) + row[cuts[3]:], to

    fields, data_rows, stray = [], [], []      # fields: [(heading, [body lines])]
    for start, end in blocks:
        bucket, cur = None, None
        for l in lines[start + 1:end]:
            t = l.strip()
            if l.startswith("### "):
                bucket = norm_label(strip_emoji(l[4:])); cur = None
            elif bucket == "approved" and l.startswith("#### "):
                cur = (l[5:].strip(), []); fields.append(cur)
            elif bucket == "approved" and cur is not None:
                cur[1].append(l)
            elif bucket == "for review" and re.match(r"^\|\s*FR-\d+\s*\|", t):
                data_rows.append(l)
            elif bucket == "for review" and t.startswith("|") and (
                    is_sep_row(split_row(t)) or EMPTY_REVIEW in t or norm_label(split_row(t)[0]) == norm_label(REVIEW_HEADERS[0])):
                pass
            elif t:
                stray.append(t)
    if stray:
        return text, False, [f"{len(stray)} line(s) in the old section(s) are not part of a field or of the "
                             f"For review table — move or delete them, then run --migrate again: " + " / ".join(x[:60] for x in stray[:3])]

    rows = {"open": [], "next": [], "log": []}
    for r in data_rows:
        new, to = retarget(r)
        rows[to or "log"].append(new)

    def section(name, flds, rws):
        out = [f"## {name}", "", "### Approved", ""]
        for h, body in flds:
            body = list(body)
            while body and not body[-1].strip():
                body.pop()
            while body and not body[0].strip():
                body.pop(0)
            out += [f"#### {h}", ""] + (body or [EMPTY_FIELD]) + [""]
        out += ["### For review", "", "| " + " | ".join(REVIEW_HEADERS) + " |", "|---|---|---|---|---|"]
        out += rws or [f"| — | {EMPTY_REVIEW} | — | — | — |"]
        return out

    open_fields = [(OPEN_FIELD, body) for name, body in fields if is_open(name)] or [(OPEN_FIELD, [])]
    next_fields = [(NEXT_FIELD, body) for name, body in fields if is_next(name)] or [(NEXT_FIELD, [])]
    log_fields = [f for f in fields if home(f[0]) == "log"]
    new_block = (section(OPEN_SECTION, open_fields, rows["open"]) + ["", ""]
                 + section(NEXT_SECTION, next_fields, rows["next"]) + ["", ""]
                 + section(LOG_SECTION, log_fields, rows["log"]))

    def fix(ls):
        return [retarget(l)[0] if re.match(r"^\|\s*FR-\d+\s*\|", l.strip()) else l for l in ls]

    # The new sections go where the first old one was; later old blocks are dropped with the blank lines before them.
    out = fix(lines[:blocks[0][0]]) + new_block
    for k, (start, end) in enumerate(blocks):
        stop = blocks[k + 1][0] if k + 1 < len(blocks) else len(lines)
        between = fix(lines[end:stop])
        if k + 1 < len(blocks):
            while between and between[-1].strip() in ("", "---"):
                between.pop()
            while between and not between[0].strip():
                between.pop(0)
            if between:
                out += ["", ""] + between
        else:
            if between and between[0].strip():
                out += [""]
            out += between
    return nl.join(out), True, []


def migrate(project):
    path = project / STATE_DIR / BRIEF_FILE
    if not path.exists():
        print(f"error: {path} does not exist", file=sys.stderr)
        return 1
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    schema = project / STATE_DIR / "schema.json"
    # Only where schema.json names a section ("name", "section", "from", "after"), not a field that happens to be called Log.
    named = [n for n in LEGACY_SECTIONS
             if schema.exists() and re.search(r'(?:"(?:name|section|from|after)"\s*:\s*|"remove_sections"\s*:\s*\[[^\]]*)"\s*'
                                              + re.escape(n) + r'\s*"', schema.read_text(encoding="utf-8"), re.I)]
    if named:
        print(f"error: {schema} names the old “{named[0]}” section, so this brief is not converted for you.\n"
              f"  Edit schema.json first: point each entry that names it at “{OPEN_SECTION}”, “{NEXT_SECTION}” or “{LOG_SECTION}” "
              f"(or drop it), then run --migrate again.", file=sys.stderr)
        return 1
    new, changed, problems = migrate_text(text)
    if problems:
        for p in problems:
            print("error: " + p, file=sys.stderr)
        return 1
    if not changed:
        print(f"nothing to migrate in {path}")
        return 0
    snaps = path.parent / "snapshots"
    snaps.mkdir(exist_ok=True)
    snap = snaps / (time.strftime("%Y-%m-%d-%H%M") + "-before-migrate.md")
    with open(snap, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(new)
    print(f"migrated {path}  (now “{OPEN_SECTION}”, “{NEXT_SECTION}” and “{LOG_SECTION}”; snapshot {snap.name})")
    return 0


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
    page = build_page(res, theme=res.get("theme", ""))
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
    ap.add_argument("--migrate", action="store_true", help="move an old “Living Brief” section, or “Open Questions & Next Steps” and “Log”, into “Open Questions”, “Next Steps” and “Logs” in brief.md (snapshot first), then check and build")
    ap.add_argument("--schema", action="store_true", help="print the project's merged section schema (defaults + .living-brief/schema.json) and exit")
    a = ap.parse_args(argv)
    project = project_path(a.project)
    if a.emit_template or a.schema:
        sections, problems = load_schema(project)
        if problems:
            for p in problems:
                print("schema: " + p, file=sys.stderr)
            return 1
        if a.schema:
            print(json.dumps({"sections": [
                {"name": s["name"], "slug": s["slug"],
                 "fields": [{"label": f["heading"], "hint": f["hint"], "key": f["key"], **({"table": f["table"]} if f["table"] else {})} for f in s["fields"]]}
                for s in sections]}, ensure_ascii=False, indent=2))
            return 0
        sys.stdout.write(render_template_md(sections))
        return 0
    if a.init:
        sections, problems = load_schema(project)
        if problems:
            for p in problems:
                print("schema: " + p, file=sys.stderr)
            return 1
        print(f"initialised {init_brief(project, a.name, sections)}")
    if a.migrate:
        rc = migrate(project)
        if rc:
            return rc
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
