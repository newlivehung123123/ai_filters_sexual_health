"""Word files in the house format: Normal style only, Old Standard TT, single spacing, three-line tables, no other line."""
import re
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
FONT = 'Old Standard TT'; TAB = Cm(1.27); _tok = re.compile(r'(\*\*[^*]+\*\*|\*[^*]+\*)')
def fonts(rpr):
    f = rpr.find(qn('w:rFonts'))
    if f is None: f = OxmlElement('w:rFonts'); rpr.insert(0, f)
    for k in list(f.attrib): del f.attrib[k]
    for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'): f.set(qn('w:' + a), FONT)
def new(landscape=False):
    d = Document(); s = d.sections[0]; w, h = Cm(21), Cm(29.7); s.page_width, s.page_height = (h, w) if landscape else (w, h)
    if landscape: s.orientation = WD_ORIENT.LANDSCAPE
    s.top_margin = s.bottom_margin = Cm(2.2); s.left_margin = s.right_margin = Cm(2)
    n = d.styles['Normal']; n.font.size = Pt(11); fonts(n.element.get_or_add_rPr()); p = n.paragraph_format; p.line_spacing = 1.0; p.space_before = p.space_after = Pt(0)
    for st in d.styles.element.iter(qn('w:pBdr')): st.getparent().remove(st)
    return d
def curly(s):
    """Curly marks in place of straight marks."""
    s = re.sub(r"(^|[\s(\[“])'", r'\1‘', s).replace("'", '’'); return re.sub(r'(^|[\s(\[‘])"', r'\1“', s).replace('"', '”')
def runs(p, text, size=11, bold=False, italic=False):
    """*italic* and **bold** inside the text."""
    text = curly(text)
    for part in _tok.split(text):
        if not part: continue
        b = part.startswith('**'); i = part.startswith('*') and not b; r = p.add_run(part.strip('*') if b or i else part); r.bold = bold or b or None; r.italic = italic or i or None; r.font.size = Pt(size); fonts(r._r.get_or_add_rPr())
    return p
def para(d, text='', size=11, align='justify', indent=False, bold=False, italic=False, hanging=False):
    p = d.add_paragraph(); f = p.paragraph_format; f.line_spacing = 1.0; f.space_before = f.space_after = Pt(0); p.alignment = {'justify': AL.JUSTIFY, 'center': AL.CENTER, 'left': AL.LEFT}[align]
    if indent: f.first_line_indent = TAB
    if hanging: f.left_indent = Cm(1); f.first_line_indent = Cm(-1)
    return runs(p, text, size, bold, italic)
def title(d, t): para(d, t, align='center', bold=True); para(d)
def keep(*ps):
    """Keep every paragraph on the same page as the next one."""
    for p in ps: p.paragraph_format.keep_with_next = True
def heading(d, t): para(d); keep(para(d, t, bold=True), para(d))
def subheading(d, t): para(d); keep(para(d, t, italic=True, indent=True), para(d))
def mark(p, size):
    """Font size of the paragraph mark, which sets the height of an empty line."""
    pr = p._p.get_or_add_pPr(); r = pr.find(qn('w:rPr'))
    if r is None: r = OxmlElement('w:rPr'); pr.append(r)
    fonts(r); s = OxmlElement('w:sz'); s.set(qn('w:val'), str(int(size * 2))); r.append(s)
def border(c, **e):
    pr = c._tc.get_or_add_tcPr(); b = OxmlElement('w:tcBorders')
    for k in ('top', 'left', 'bottom', 'right'):
        x = OxmlElement('w:' + k); x.set(qn('w:val'), 'single' if e.get(k) else 'nil')
        if e.get(k): x.set(qn('w:sz'), str(e[k])); x.set(qn('w:space'), '0'); x.set(qn('w:color'), '000000')
        b.append(x)
    pr.append(b)
def table(d, name, head, rows, notes, widths=None, size=8.5):
    """A row with one entry is a panel title in italics. Lines above and below the heading row and below the last row only."""
    keep(para(d, name, size=10, bold=True)); t = d.add_table(rows=1 + len(rows), cols=len(head)); t.autofit = False; total = d.sections[0].page_width - Cm(4); w = widths or [1] * len(head); w = [int(total * v / sum(w)) for v in w]; last = len(rows)
    for g, v in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), w): g.set(qn('w:w'), str(int(v / 635)))
    tw = t._tbl.tblPr.find(qn('w:tblW')); tw.set(qn('w:type'), 'dxa'); tw.set(qn('w:w'), str(int(sum(w) / 635)))
    for i, row in enumerate([head] + list(rows)):
        cells = t.rows[i].cells
        for j, c in enumerate(cells): c.width = w[j]
        if len(row) == 1: cells = [cells[0].merge(cells[-1])]
        for j, c in enumerate(cells):
            p = c.paragraphs[0]; p.alignment = AL.JUSTIFY; p.paragraph_format.line_spacing = 1.0; runs(p, str(row[j]), size, bold=i == 0, italic=len(row) == 1); mark(p, size); p.paragraph_format.keep_with_next = i == 0 or i == len(rows) or None; border(c, top=8 if i == 0 else None, bottom=8 if i in (0, last) else None)
        tr = t.rows[i]._tr.get_or_add_trPr(); x = OxmlElement('w:cantSplit'); tr.append(x)
        if i == 0: tr.append(OxmlElement('w:tblHeader'))
    for n in notes: para(d, n, size=9)
    para(d); return t
def check(d):
    """Problems in the file, which must be an empty list."""
    out = []; ps = list(d.paragraphs) + [p for t in d.tables for r in t.rows for c in r.cells for p in c.paragraphs]
    for p in ps:
        if p.style.name != 'Normal': out.append(('style', p.style.name, p.text[:40]))
        if p._p.find('.//' + qn('w:pBdr')) is not None: out.append(('line', p.text[:40]))
        if re.search('[\'"]', p.text): out.append(('straight mark', p.text[:60]))
        if any(r.font.size is None for r in p.runs): out.append(('size', p.text[:40]))
    return out
