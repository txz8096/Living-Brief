#!/usr/bin/env python3
"""Generate the Living Brief template assets: styled HTML (for Google Docs import) and .docx."""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets')
os.makedirs(OUT, exist_ok=True)

# Original Design Brief Template CSS (extracted from the Google Doc's published HTML).
ORIG_CSS = open(os.path.join(HERE, 'template-base.css'), encoding='utf-8').read()

# ---------------------------------------------------------------- content model
CALLOUT = [
    ("Project: ", "— Not decided yet"),
    ("Owner / date / status: ", "— Not decided yet"),
    ("Decision this brief informs: ", "— Not decided yet"),
    ("Final approver: ", "— Not decided yet"),
    ("Last synced: ", "[YYYY-MM-DD] · brief v1 · awaiting review: 0 · next FR: 1"),
]
SUBTITLE = "A designer's brief, not a spec. Written before design starts, kept alive while the work happens."
HOWTO = "How to use: fill only what you can back up. Label every claim as a fact (with a source link), assumption, or guess. Anything you can't answer becomes a research question, not plausible text."
CLOSING = "Nothing is silently overwritten — approved changes move old wording to History. Reread this brief at every major decision."
REVIEW_HEADERS = ["#", "Proposed content or change", "Field", "Source", "Decision"]
REVIEW_WIDTHS = [40, 190, 115, 80, 57]
REVIEW_ROW = ["—", "Nothing waiting for review", "—", "—", "—"]

# block kinds: ("field", emoji, label, hint) | ("hint", text) | ("table", headers, widths, empty_row)
#              ("sub", emoji, title) | ("bullets", [texts])
SECTIONS = [
    ("🗯️", "Background", [
        ("field", "🤔", "The ask, in one sentence", "what triggered this project, in one sentence."),
        ("field", "🧩", "The problem, in one sentence", "who is stuck, on what, and why it matters. No solution language."),
        ("field", "🕰️", "Why now", "background, history, and what was tried before."),
        ("field", "🔗", "Seed material", "related links, references, competitors — one line on why each matters."),
    ]),
    ("💎", "Product", [
        ("field", "🌅", "Vision", "what the product is and the change it promises."),
        ("field", "💎", "Unique value proposition", "what makes this worth choosing over the alternatives."),
        ("field", "🧭", "My direction", 'digested direction the user has set: references, sketches, "make it feel like…".'),
        ("field", "🗺️", "Scope & non-goals", "2–3 key flows in scope; what is explicitly out of scope."),
        ("field", "✅", "What \u201cdone\u201d looks like for the user", "the end state after the main action — confirmation, undo, original state restored."),
    ]),
    ("👤", "Users", [
        ("field", "👥", "Archetypes", "one block per archetype. Describe behavior and context, not demographics."),
        ("field", "🎬", "One concrete moment", "a scene you could describe on a call: who is doing what, while what else is happening."),
        ("field", "🎯", "Goal / job to be done", "what they are trying to accomplish."),
        ("field", "🛠️", "Current journey & workarounds", "what they do today, step by step."),
        ("field", "🚧", "Pain points", "where they get stuck, with evidence links."),
        ("field", "🌱", "Secondary & edge users", "first-time vs. repeat, non-technical, multi-role, accessibility needs, failure states."),
    ]),
    ("💸", "Market", [
        ("field", "🥊", "Competitors & references", "links + one line on why each is relevant."),
        ("field", "📈", "Market goals", "where we want to differ, and what we refuse to copy."),
        ("field", "🧾", "What we know, assume, and don't know", "label every claim so guesses never turn into requirements."),
        ("table", ["Claim", "Label", "Source", "Confidence"], [183, 77, 115, 72], ["—", "Nothing yet", "—", "—"]),
    ]),
    ("🎯", "Design Goals", [
        ("field", "🏆", "Definition of done", "how we know the design work is finished, and where the engagement ends."),
        ("field", "📚", "Success criteria", "per archetype, not just the hero journey."),
        ("table", ["Archetype", "What \u201csolved\u201d looks like", "How we'll measure", "Baseline", "Target"], [85, 131, 108, 60, 58], ["—", "Nothing yet", "—", "—", "—"]),
        ("field", "🧪", "Research questions", "open, directional questions — questions are first-class."),
        ("table", ["#", "Question", "Route", "Status", "Answer / source"], [39, 133, 115, 55, 99], ["—", "Nothing yet", "—", "—", "—"]),
        ("field", "💡", "Hypotheses", "a belief written so it can be proven wrong: who, what observable behavior, under what condition, and why."),
        ("hint", "Status: open / supported / contested / wrong · Riskiest assumption: — Not decided yet"),
        ("table", ["ID", "Hypothesis", "Status", "Evidence for", "Evidence against", "What would change our mind", "Work resting on it"], [30, 120, 52, 70, 70, 70, 70], ["—", "Nothing yet", "—", "—", "—", "—", "—"]),
    ]),
    ("🚫", "Constraints & Risks", [
        ("field", "🔒", "Constraints", "technical, accessibility (e.g. WCAG 2.2 AA), legal / compliance, time / budget / people."),
        ("field", "⚠️", "Risks & dependencies", "what could go wrong; what sits on the critical path."),
        ("field", "🚫", "What to avoid", "don'ts — colors, patterns, tone, stock imagery, solutions already rejected."),
        ("field", "🤖", "Authority (if an agent reads this brief)", "what it may change without asking / what it must escalate to a human / what stays fixed."),
    ]),
    ("🔄", "Living Brief", [
        ("field", "📝", "Open questions & next steps", "what is still unanswered — owner, by when, route."),
        ("sub", "🗂️", "Evidence log"),
        ("hint", "One row per evidence item — subsession findings and user reactions to concepts — with its source link."),
        ("table", ["ID", "Date", "Finding", "Source", "Bears on (H/RQ)"], [30, 55, 215, 100, 82], ["—", "Nothing yet", "—", "—", "—"]),
        ("sub", "🕘", "History"),
        ("hint", "Superseded beliefs and wording, kept with what replaced them and why. Approved changes only."),
        ("table", ["Date", "What changed", "Old wording", "New wording", "Why / evidence"], [55, 97, 103, 103, 96], ["—", "Nothing yet", "—", "—", "—"]),
        ("sub", "🎨", "Concepts & prototypes"),
        ("hint", "Links to everything made for this brief. The work itself lives elsewhere; this table is how you find it again and see which version is current."),
        ("table", ["ID", "Name", "Version", "Link", "Date", "Tests (hypothesis / RQ id)", "Status", "Note"], [28, 78, 42, 78, 55, 62, 62, 77], ["—", "Nothing yet", "—", "—", "—", "—", "—", "—"]),
        ("bullets", [
            "One row per version. A new version keeps its ID and gets a new row; the earlier row stays, marked superseded.",
            "Never delete a row or overwrite a link.",
            "Every row names the hypothesis or research question it was made to test.",
        ]),
        ("sub", "🤝", "Decisions & stakeholders"),
        ("field", "👥", "Who needs to read this", "design, eng, PM, client."),
        ("field", "⚡", "Known disagreements", "where people see the problem differently."),
        ("hint", "(Final approver / sign-off lives in the top callout.)"),
    ]),
]

# ---------------------------------------------------------------- HTML
def esc(s):
    return html.escape(s, quote=False)

extra_css = """
.c70 { padding-top:12pt;padding-bottom:4pt;line-height:1.1;orphans:2;widows:2;text-align:left }
.c71 { color:#333333;font-weight:700;text-decoration:none;vertical-align:baseline;font-size:12pt;font-family:"Georgia" }
.c72 { padding-top:12pt;padding-bottom:2pt;line-height:1.1;orphans:2;widows:2;text-align:left }
.c73 { color:#1f1f1f;font-weight:700;text-decoration:none;vertical-align:baseline;font-size:11pt;font-family:"Georgia" }
.c74 { padding-top:0pt;padding-bottom:4pt;line-height:1.2;orphans:2;widows:2;text-align:left }
.c75 { color:#1f1f1f;font-weight:400;text-decoration:none;vertical-align:baseline;font-size:9pt;font-family:"Arial" }
.c76 { color:#555555;font-weight:400;text-decoration:none;vertical-align:baseline;font-size:9pt;font-family:"Arial" }
.c77 { color:#1f1f1f;font-weight:400;text-decoration:none;vertical-align:baseline;font-size:10pt;font-family:"Arial";font-style:normal }
"""
widths = set()
for e, t, blocks in SECTIONS:
    for b in blocks:
        if b[0] == "table":
            widths.update(b[2])
widths.update(REVIEW_WIDTHS)
for w in sorted(widths):
    extra_css += f'.ch{w} {{ border-top:1pt solid #d9d9d6;border-bottom:1pt solid #d9d9d6;padding:3pt 5pt 3pt 5pt;vertical-align:top;background-color:#f2f2f0;width:{w}pt }}\n'
    extra_css += f'.cd{w} {{ border-bottom:1pt solid #d9d9d6;padding:3pt 5pt 3pt 5pt;vertical-align:top;width:{w}pt }}\n'

def html_table(headers, ws, rows):
    out = ['<table class="c12">']
    out.append('<tr class="c45">' + ''.join(f'<td class="ch{w}" colspan="1" rowspan="1"><p class="c0"><span class="c1">{esc(h)}</span></p></td>' for h, w in zip(headers, ws)) + '</tr>')
    for row in rows:
        out.append('<tr class="c45">' + ''.join(f'<td class="cd{w}" colspan="1" rowspan="1"><p class="c0"><span class="c76">{esc(c)}</span></p></td>' for c, w in zip(row, ws)) + '</tr>')
    out.append('</table>')
    return ''.join(out)

def html_field(emoji, label, hint):
    return ('<p class="c8"><span class="c3">&bull; &nbsp;</span><span class="c27">' + esc(emoji) + ' </span>'
            f'<span class="c4">{esc(label)}</span><span class="c3">&nbsp;&mdash; </span><span class="c11">{esc(hint)}</span>'
            '<span class="c77"> &nbsp;&mdash; Not decided yet</span></p>')

def html_bullet(text):
    return f'<p class="c8"><span class="c3">&bull; &nbsp;</span><span class="c11">{esc(text)}</span></p>'

body = []
body.append('<p class="c44"><span class="c4 c60">Design Brief</span></p>')
body.append(f'<p class="c6"><span class="c9">{esc(SUBTITLE)}</span></p>')
for label, val in CALLOUT:
    body.append(f'<p class="c49"><span class="c4">{esc(label)}</span><span class="c11">{esc(val)}</span></p>')
body.append(f'<p class="c47"><span class="c29">{esc(HOWTO)}</span></p>')

for emoji, title, blocks in SECTIONS:
    body.append(f'<p class="c15"><span class="c38">{esc(emoji)} &nbsp;</span><span class="c14 c4">{esc(title)}</span></p>')
    body.append('<p class="c70"><span class="c71">✅ Approved</span></p>')
    for b in blocks:
        if b[0] == "field":
            body.append(html_field(b[1], b[2], b[3]))
        elif b[0] == "hint":
            body.append(f'<p class="c63"><span class="c7 c3 c31">{esc(b[1])}</span></p>')
        elif b[0] == "sub":
            body.append(f'<p class="c72"><span class="c73">{esc(b[1])} {esc(b[2])}</span></p>')
        elif b[0] == "table":
            body.append(html_table(b[1], b[2], [b[3]]))
            body.append('<p class="c44"><span class="c24">&nbsp;</span></p>')
        elif b[0] == "bullets":
            for t in b[1]:
                body.append(html_bullet(t))
    body.append('<p class="c70"><span class="c71">🟡 For review</span></p>')
    body.append(html_table(REVIEW_HEADERS, REVIEW_WIDTHS, [REVIEW_ROW]))
    body.append('<p class="c44"><span class="c24">&nbsp;</span></p>')

body.append(f'<p class="c65"><span class="c29">{esc(CLOSING)}</span></p>')

doc_html = ('<html><head><meta content="text/html; charset=UTF-8" http-equiv="content-type">'
            '<style type="text/css">' + ORIG_CSS + extra_css + '</style></head>'
            '<body class="c67 doc-content">' + ''.join(body) + '</body></html>')

open(os.path.join(OUT, 'design-brief-template.html'), 'w', encoding='utf-8').write(doc_html)
print('html', len(doc_html))

# ---------------------------------------------------------------- DOCX
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

INK = RGBColor(0x1F, 0x1F, 0x1F)
MUTED = RGBColor(0x55, 0x55, 0x55)
BUCKET = RGBColor(0x33, 0x33, 0x33)
BULLET = RGBColor(0x77, 0x77, 0x77)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin = sec.bottom_margin = Pt(54)
sec.left_margin = sec.right_margin = Pt(64.8)

style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(10)
style.font.color.rgb = INK
style.paragraph_format.space_before = Pt(0)
style.paragraph_format.space_after = Pt(0)
style.paragraph_format.line_spacing = 1.15


def set_run(run, font='Arial', size=10, bold=False, italic=False, color=INK):
    run.font.name = font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), font)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


PPR_ORDER = ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr', 'widowControl', 'numPr',
             'suppressLineNumbers', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens', 'kinsoku', 'wordWrap',
             'overflowPunct', 'topLinePunct', 'autoSpaceDE', 'autoSpaceDN', 'bidi', 'adjustRightInd',
             'snapToGrid', 'spacing', 'ind', 'contextualSpacing', 'mirrorIndents', 'suppressOverlap', 'jc',
             'textDirection', 'textAlignment', 'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle', 'rPr',
             'sectPr', 'pPrChange']
TBLPR_ORDER = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize',
               'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook',
               'tblCaption', 'tblDescription']


def insert_ordered(parent, el, order):
    """Insert el into parent at its schema position (OOXML requires child order)."""
    name = el.tag.split('}')[1]
    idx = order.index(name)
    for child in list(parent):
        cname = child.tag.split('}')[1]
        if cname in order and order.index(cname) > idx:
            child.addprevious(el)
            return
    parent.append(el)


def para_border(p, bottom=None, left=None):
    ppr = p._p.get_or_add_pPr()
    pbdr = ppr.find(qn('w:pBdr'))
    if pbdr is None:
        pbdr = OxmlElement('w:pBdr')
        insert_ordered(ppr, pbdr, PPR_ORDER)
    if bottom:
        b = OxmlElement('w:bottom')
        b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), str(bottom[0])); b.set(qn('w:space'), '4'); b.set(qn('w:color'), bottom[1])
        pbdr.append(b)
    if left:
        b = OxmlElement('w:left')
        b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), str(left[0])); b.set(qn('w:space'), '4'); b.set(qn('w:color'), left[1])
        pbdr.append(b)


def para_shading(p, fill):
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    insert_ordered(ppr, shd, PPR_ORDER)


def cell_shading(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    tcpr.append(shd)


def table_borders(table, ws):
    tbl = table._tbl
    tblpr = tbl.tblPr
    for tag in ('w:tblBorders', 'w:tblCellMar'):
        old = tblpr.find(qn(tag))
        if old is not None:
            tblpr.remove(old)
    tblw = tblpr.find(qn('w:tblW'))
    if tblw is not None:
        tblw.set(qn('w:type'), 'dxa')
        tblw.set(qn('w:w'), str(sum(int(round(w * 20)) for w in ws)))
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'bottom', 'insideH'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '4'); el.set(qn('w:space'), '0'); el.set(qn('w:color'), 'D9D9D6')
        borders.append(el)
    for edge in ('left', 'right', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'nil')
        borders.append(el)
    insert_ordered(tblpr, borders, TBLPR_ORDER)
    mar = OxmlElement('w:tblCellMar')
    for edge, w in (('top', 60), ('bottom', 60), ('left', 100), ('right', 100)):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:w'), str(w)); el.set(qn('w:type'), 'dxa')
        mar.append(el)
    insert_ordered(tblpr, mar, TBLPR_ORDER)


def add_table(headers, ws, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.autofit = False
    table_borders(t, ws)
    for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), ws):
        gc.set(qn('w:w'), str(int(round(w * 20))))
    for ri, row in enumerate([headers] + rows):
        for ci, (txt, w) in enumerate(zip(row, ws)):
            cell = t.cell(ri, ci)
            cell.width = Pt(w)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.2
            r = p.add_run(txt)
            if ri == 0:
                set_run(r, 'Arial', 9, bold=True, color=INK)
                cell_shading(cell, 'F2F2F0')
            else:
                set_run(r, 'Arial', 9, color=MUTED)
    return t


def spacer():
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    set_run(p.add_run(' '), 'Arial', 2)


def add_field(emoji, label, hint):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(36); pf.first_line_indent = Pt(-14); pf.space_after = Pt(4); pf.line_spacing = 1.22
    set_run(p.add_run('•  '), 'Arial', 10, color=BULLET)
    set_run(p.add_run(emoji + ' '), 'Arial', 10.5, color=INK)
    set_run(p.add_run(label), 'Arial', 10, bold=True, color=INK)
    set_run(p.add_run(' — '), 'Arial', 10, color=BULLET)
    set_run(p.add_run(hint), 'Arial', 10, color=MUTED)
    set_run(p.add_run('  — Not decided yet'), 'Arial', 10, color=INK)


def add_hint(text, italic=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.15
    set_run(p.add_run(text), 'Arial', 9.5, italic=italic, color=MUTED)


def add_bullet(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(36); pf.first_line_indent = Pt(-14); pf.space_after = Pt(4); pf.line_spacing = 1.22
    set_run(p.add_run('•  '), 'Arial', 10, color=BULLET)
    set_run(p.add_run(text), 'Arial', 10, color=MUTED)


# title
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.0
set_run(p.add_run('Design Brief'), 'Georgia', 26, color=INK)
# subtitle
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.2
set_run(p.add_run(SUBTITLE), 'Arial', 10.5, color=MUTED)
para_border(p, bottom=(6, 'D9D9D6'))
# callout
for label, val in CALLOUT:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(9); pf.right_indent = Pt(6); pf.space_before = Pt(2); pf.space_after = Pt(2); pf.line_spacing = 1.25
    set_run(p.add_run(label), 'Arial', 10, bold=True, color=INK)
    set_run(p.add_run(val), 'Arial', 10, color=MUTED)
    para_shading(p, 'F2F2F0')
    para_border(p, left=(18, '8C8C8C'))
# how to use
p = doc.add_paragraph(); p.paragraph_format.left_indent = Pt(7); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.2
set_run(p.add_run(HOWTO), 'Arial', 9.5, italic=True, color=MUTED)

for emoji, title, blocks in SECTIONS:
    p = doc.add_paragraph(); pf = p.paragraph_format
    pf.space_before = Pt(20); pf.space_after = Pt(6); pf.line_spacing = 1.1; pf.keep_with_next = True
    set_run(p.add_run(emoji + '  '), 'Georgia', 14, bold=True, color=INK)
    set_run(p.add_run(title), 'Georgia', 14, bold=True, color=INK)
    p = doc.add_paragraph(); pf = p.paragraph_format
    pf.space_before = Pt(12); pf.space_after = Pt(4); pf.line_spacing = 1.1; pf.keep_with_next = True
    set_run(p.add_run('✅ Approved'), 'Georgia', 12, bold=True, color=BUCKET)
    for b in blocks:
        if b[0] == 'field':
            add_field(b[1], b[2], b[3])
        elif b[0] == 'hint':
            add_hint(b[1])
        elif b[0] == 'sub':
            p = doc.add_paragraph(); pf = p.paragraph_format
            pf.space_before = Pt(12); pf.space_after = Pt(2); pf.line_spacing = 1.1; pf.keep_with_next = True
            set_run(p.add_run(b[1] + ' ' + b[2]), 'Georgia', 11, bold=True, color=INK)
        elif b[0] == 'table':
            add_table(b[1], b[2], [b[3]])
            spacer()
        elif b[0] == 'bullets':
            for t in b[1]:
                add_bullet(t)
    p = doc.add_paragraph(); pf = p.paragraph_format
    pf.space_before = Pt(12); pf.space_after = Pt(4); pf.line_spacing = 1.1; pf.keep_with_next = True
    set_run(p.add_run('🟡 For review'), 'Georgia', 12, bold=True, color=BUCKET)
    add_table(REVIEW_HEADERS, REVIEW_WIDTHS, [REVIEW_ROW])
    spacer()

p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(4)
set_run(p.add_run(CLOSING), 'Arial', 9.5, italic=True, color=MUTED)

out_docx = os.path.join(OUT, 'design-brief-template.docx')
doc.save(out_docx)
print('docx', os.path.getsize(out_docx))
