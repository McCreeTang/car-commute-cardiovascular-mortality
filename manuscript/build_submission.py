# build_submission.py -- builds Manuscript_JTH.docx/.pdf and Supplementary_Material.docx/.pdf from manuscript markdown
import re, os, json, sys
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

AUTHOR = "McCree Tang"; AFFIL = "Innovative Genomics Institute, University of California, Berkeley, 2151 Berkeley Way, Berkeley, CA 94720, USA"; EMAIL = "jiaqitang0422@berkeley.edu; mccree.tang@gladstone.ucsf.edu"
def add_runs(par, text, size=11):
    # bold **x**, italic *x*, links [t](url)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\)]+)\)', lambda m: f"{m.group(1)} ({m.group(2)})" if not m.group(2).startswith('https://doi.org') else m.group(2), text)
    for tok in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if not tok: continue
        if re.fullmatch(r'\*\*[^*]+\*\*', tok): r = par.add_run(tok[2:-2]); r.bold = True
        elif re.fullmatch(r'\*[^*]+\*', tok): r = par.add_run(tok[1:-1]); r.italic = True
        else: r = par.add_run(tok)
        r.font.size = Pt(size)
def md_table(doc, lines, size=9):
    rows = [l for l in lines if l.strip().startswith('|') and not re.match(r'^\|[\s\-|:]+\|$', l.strip())]
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
    ncol = max(len(c) for c in cells); t = doc.add_table(rows=len(cells), cols=ncol); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(cells):
        for j in range(ncol):
            cell = t.cell(i, j); cell.text = ''; p = cell.paragraphs[0]; add_runs(p, row[j] if j < len(row) else '', size)
            if i == 0:
                for r in p.runs: r.bold = True
    return t
def body(doc, block, size=11):
    for para in [p for p in re.split(r'\n\s*\n', block) if p.strip()]:
        if para.strip().startswith('|'): md_table(doc, para.splitlines()); doc.add_paragraph(); continue
        if para.strip().startswith('- '):
            for l in para.splitlines(): p = doc.add_paragraph(style='List Bullet'); add_runs(p, l[2:].strip(), size)
            continue
        if para.strip().startswith('!['): continue
        p = doc.add_paragraph(); add_runs(p, para.strip().replace('\n', ' '), size); p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.5

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether
from reportlab.lib.enums import TA_LEFT
from xml.sax.saxutils import escape
from PIL import Image as PILImage
ss = getSampleStyleSheet()
S = {'title': ParagraphStyle('t', parent=ss['Title'], fontName='Helvetica-Bold', fontSize=15, leading=19, alignment=TA_LEFT, spaceAfter=10),
     'h1': ParagraphStyle('h1', parent=ss['Heading1'], fontName='Helvetica-Bold', fontSize=13, leading=16, spaceBefore=12, spaceAfter=6),
     'h2': ParagraphStyle('h2', parent=ss['Heading2'], fontName='Helvetica-Bold', fontSize=11, leading=14, spaceBefore=8, spaceAfter=4),
     'body': ParagraphStyle('b', parent=ss['Normal'], fontName='Helvetica', fontSize=10, leading=15, spaceAfter=6),
     'small': ParagraphStyle('s', parent=ss['Normal'], fontName='Helvetica', fontSize=8.5, leading=11, spaceAfter=4),
     'ref': ParagraphStyle('r', parent=ss['Normal'], fontName='Helvetica', fontSize=9, leading=11.5, leftIndent=18, firstLineIndent=-18, spaceAfter=3),
     'cell': ParagraphStyle('c', parent=ss['Normal'], fontName='Helvetica', fontSize=7.5, leading=9),
     'cellb': ParagraphStyle('cb', parent=ss['Normal'], fontName='Helvetica-Bold', fontSize=7.5, leading=9)}
def md2rl(text):
    text = escape(text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\)]+)\)', lambda m: m.group(2) if m.group(2).startswith('https://doi.org') else f"{m.group(1)} ({m.group(2)})", text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text); text = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', text)
    return text.replace('\n', ' ')
def rl_table(lines, widths=None):
    rows = [l for l in lines if l.strip().startswith('|') and not re.match(r'^\|[\s\-|:]+\|$', l.strip())]
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]; ncol = max(len(c) for c in cells)
    data = [[Paragraph(md2rl(row[j] if j < len(row) else ''), S['cellb'] if i == 0 else S['cell']) for j in range(ncol)] for i, row in enumerate(cells)]
    avail = A4[0] - 4*cm; w = widths or [avail/ncol]*ncol
    t = Table(data, colWidths=w, repeatRows=1); t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.3,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.Color(0.92,0.92,0.92)),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3)]))
    return t
def rl_body(story, block, style='body'):
    for para in [p for p in re.split(r'\n\s*\n', block) if p.strip()]:
        if para.strip().startswith('|'): story.append(rl_table(para.splitlines())); story.append(Spacer(1, 8)); continue
        if para.strip().startswith('!['): continue
        if para.strip().startswith('- '):
            for l in para.splitlines(): story.append(Paragraph('• ' + md2rl(l[2:].strip()), S[style]))
            continue
        story.append(Paragraph(md2rl(para.strip()), S[style]))
def fig_flow(path, maxw=A4[0]-4*cm, maxh=A4[1]-6*cm):
    im = PILImage.open(path); w, h = im.size; sc = min(maxw/w, maxh/h); return Image(path, width=w*sc, height=h*sc)
def footer(canvas, doc_):
    canvas.saveState(); canvas.setFont('Helvetica', 8); canvas.drawRightString(A4[0]-2*cm, 1.2*cm, str(doc_.page)); canvas.restoreState()

SUPP_NOTE = "Full specifications, every estimate, validity checks and limitations for each analysis component are in the following reports deposited with the code and data: methods_results_ecological.md (Bay Area trends, tract and county-panel models, sensitivity analyses), methods_results_burden.md (comparative risk assessment and post-2020 scenario), methods_results_national.md and national_prespecified_plan.md (national county comparison), data_dictionary.md and national_data_dictionary.md (variables, sources, vintages), and the STROBE checklist."

def parse(md_path):
    md = open(md_path, encoding='utf-8').read()
    sections = re.split(r'(?m)^(?=#{1,3} )', md)
    secs = {s.split('\n',1)[0].strip(): (s.split('\n',1)[1] if '\n' in s else '') for s in sections if s.strip()}
    title = [k for k in secs if k.startswith('# ')][0][2:]
    main_keys = [k for k in secs if re.match(r'^##+ \d', k)]
    kw = re.search(r'\*\*Keywords:\*\*(.*)', secs['## Abstract']).group(1).strip()
    caps = re.findall(r'\*\*Fig\. (\d)\.\*\*([^\n]*)', secs['## Figures'])
    scaps = re.findall(r'\*\*Fig\. (S\d)\.\*\*([^\n]*)', secs['## Supplementary figures'])
    txt = ' '.join(secs[k] for k in main_keys)
    txt = re.sub(r'\|.*\|', ' ', txt); txt = re.sub(r'[*#_`>]', '', txt)
    main_wc = len(txt.split())
    return dict(secs=secs, title=title, main_keys=main_keys, kw=kw, caps=caps, scaps=scaps, main_wc=main_wc)

def build_docx(P, path, figdir='submission/figures'):
    secs, title, main_keys, kw, caps = P['secs'], P['title'], P['main_keys'], P['kw'], P['caps']
    doc = Document(); st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
    for s_ in doc.sections: s_.left_margin = s_.right_margin = Cm(2.5); s_.top_margin = s_.bottom_margin = Cm(2.5)
    p = doc.add_paragraph(); r = p.add_run(title); r.bold = True; r.font.size = Pt(16)
    for line in (f"{AUTHOR}\u00b9*", f"\u00b9 {AFFIL}", f"* Corresponding author. Email: {EMAIL}"): p = doc.add_paragraph(); add_runs(p, line)
    p = doc.add_paragraph(); add_runs(p, f"Article type: Original research. Prepared for submission to the Journal of Transport & Health. Word count (Introduction to Conclusions): {P['main_wc']:,}.", 10)
    doc.add_paragraph(); doc.add_heading('Highlights', level=1); body(doc, secs['## Highlights'])
    doc.add_page_break(); doc.add_heading('Abstract', level=1); body(doc, secs['## Abstract'].split('**Keywords:**')[0]); p = doc.add_paragraph(); add_runs(p, f"**Keywords:** {kw}"); doc.add_page_break()
    for k in main_keys: doc.add_heading(k.lstrip('# ').strip(), level=1 if k.startswith('## ') else 2); body(doc, secs[k])
    doc.add_heading('Declarations', level=1); body(doc, secs['## Declarations'])
    for hd, key, lvl in (('References', '## References', 1), ('Data sources', '### Data sources', 2)):
        doc.add_heading(hd, level=lvl)
        for ref in [x.strip() for x in secs[key].split('\n\n') if x.strip()]:
            p = doc.add_paragraph(); add_runs(p, ref, 10); p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1); p.paragraph_format.space_after = Pt(4)
    doc.add_page_break(); doc.add_heading('Tables', level=1)
    for tblock in [t for t in re.split(r'(?m)^(?=\*\*Table )', secs['## Tables']) if t.strip()]:
        cap, rest = tblock.split('\n\n', 1); p = doc.add_paragraph(); add_runs(p, cap.strip(), 10); md_table(doc, rest.splitlines(), 8); doc.add_paragraph()
    doc.add_page_break(); doc.add_heading('Figure captions', level=1)
    for n_, cap in caps: p = doc.add_paragraph(); add_runs(p, f"**Fig. {n_}.**{cap}", 10)
    doc.add_heading('Figures', level=1)
    for n_, cap in caps: doc.add_picture(f"{figdir}/Figure_{n_}.png", width=Inches(6.3)); p = doc.add_paragraph(); add_runs(p, f"Fig. {n_}.", 9); doc.add_page_break()
    doc.save(path)

def build_supp_docx(P, path, sdir='submission/supplement'):
    secs, title = P['secs'], P['title']
    sd = Document(); sd.styles['Normal'].font.name = 'Calibri'; sd.styles['Normal'].font.size = Pt(11)
    p = sd.add_paragraph(); r = p.add_run("Supplementary material"); r.bold = True; r.font.size = Pt(16)
    p = sd.add_paragraph(); add_runs(p, title); p = sd.add_paragraph(); add_runs(p, f"{AUTHOR}, {AFFIL}")
    sd.add_heading('Supplementary table', level=1)
    tblock = [t for t in re.split(r'(?m)^(?=\*\*Table )', secs['## Supplementary table']) if t.strip()][0]; cap, rest = tblock.split('\n\n', 1); p = sd.add_paragraph(); add_runs(p, cap.strip(), 10); md_table(sd, rest.splitlines(), 8)
    sd.add_heading('Supplementary figures', level=1)
    for n_, cap in P['scaps']:
        sd.add_picture(f"{sdir}/Figure_{n_}.png", width=Inches(6.3)); p = sd.add_paragraph(); add_runs(p, f"**Fig. {n_}.**{cap}", 10)
    sd.add_heading('Supplementary methods and results', level=1); p = sd.add_paragraph(); add_runs(p, SUPP_NOTE, 10)
    sd.save(path)

def build_pdf(P, path, figdir='submission/figures'):
    secs, title, main_keys, kw, caps = P['secs'], P['title'], P['main_keys'], P['kw'], P['caps']
    story = [Paragraph(escape(title), S['title']), Paragraph(md2rl(f"{AUTHOR}\u00b9*"), S['body']), Paragraph(md2rl(f"\u00b9 {AFFIL}"), S['body']), Paragraph(md2rl(f"* Corresponding author. Email: {EMAIL}"), S['body']),
             Paragraph(md2rl(f"Article type: Original research. Prepared for submission to the Journal of Transport & Health. Word count (Introduction to Conclusions): {P['main_wc']:,}."), S['small']), Spacer(1, 12), Paragraph('Highlights', S['h1'])]
    rl_body(story, secs['## Highlights']); story += [PageBreak(), Paragraph('Abstract', S['h1'])]; rl_body(story, secs['## Abstract'].split('**Keywords:**')[0]); story += [Paragraph(md2rl(f"**Keywords:** {kw}"), S['body']), PageBreak()]
    for k in main_keys: story.append(Paragraph(escape(k.lstrip('# ').strip()), S['h1'] if k.startswith('## ') else S['h2'])); rl_body(story, secs[k])
    story.append(Paragraph('Declarations', S['h1'])); rl_body(story, secs['## Declarations'])
    for hd, key, st_ in (('References', '## References', 'h1'), ('Data sources', '### Data sources', 'h2')):
        story.append(Paragraph(hd, S[st_]))
        for ref in [x.strip() for x in secs[key].split('\n\n') if x.strip()]: story.append(Paragraph(md2rl(ref), S['ref']))
    story += [PageBreak(), Paragraph('Tables', S['h1'])]
    for tblock in [t for t in re.split(r'(?m)^(?=\*\*Table )', secs['## Tables']) if t.strip()]:
        cap, rest = tblock.split('\n\n', 1); story += [Paragraph(md2rl(cap.strip()), S['small']), rl_table(rest.splitlines()), Spacer(1, 14)]
    story += [PageBreak(), Paragraph('Figures', S['h1'])]
    for n_, cap in caps: story += [KeepTogether([fig_flow(f"{figdir}/Figure_{n_}.png"), Spacer(1, 6), Paragraph(md2rl(f"**Fig. {n_}.**{cap}"), S['small'])]), PageBreak()]
    SimpleDocTemplate(path, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm, title=title, author=AUTHOR).build(story, onFirstPage=footer, onLaterPages=footer)

def build_supp_pdf(P, path, sdir='submission/supplement'):
    secs, title = P['secs'], P['title']
    tb = [t for t in re.split(r'(?m)^(?=\*\*Table )', secs['## Supplementary table']) if t.strip()][0]
    story2 = [Paragraph('Supplementary material', S['title']), Paragraph(escape(title), S['body']), Paragraph(md2rl(f"{AUTHOR}, {AFFIL}"), S['body']), Paragraph('Supplementary table', S['h1']),
              Paragraph(md2rl(tb.split('\n\n',1)[0]), S['small']), rl_table(tb.split('\n\n',1)[1].splitlines()), Spacer(1,12), Paragraph('Supplementary figures', S['h1'])]
    for n_, cap in P['scaps']: story2.append(KeepTogether([fig_flow(f"{sdir}/Figure_{n_}.png", maxh=A4[1]-8*cm), Spacer(1, 6), Paragraph(md2rl(f"**Fig. {n_}.**{cap}"), S['small'])])); story2.append(Spacer(1, 14))
    story2 += [Paragraph('Supplementary methods and results', S['h1']), Paragraph(md2rl(SUPP_NOTE), S['body'])]
    SimpleDocTemplate(path, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm, title="Supplementary material").build(story2, onFirstPage=footer, onLaterPages=footer)

def build_all(md_path):
    from pypdf import PdfReader
    P = parse(md_path)
    os.makedirs('submission/figures', exist_ok=True); os.makedirs('submission/supplement', exist_ok=True)
    build_docx(P, 'submission/Manuscript_JTH.docx'); build_pdf(P, 'submission/Manuscript_JTH.pdf')
    build_supp_docx(P, 'submission/supplement/Supplementary_Material.docx'); build_supp_pdf(P, 'submission/supplement/Supplementary_Material.pdf')
    return P['main_wc'], len(PdfReader('submission/Manuscript_JTH.pdf').pages)

if __name__ == '__main__':
    print(build_all(sys.argv[1] if len(sys.argv) > 1 else 'manuscript_draft.md'))
