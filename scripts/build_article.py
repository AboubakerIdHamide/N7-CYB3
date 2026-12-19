"""Build the French two-column article from prose and audited table assets.

Run with the documented bundled Python containing python-docx. The Markdown
companion, bibliography and Word document share one source to reduce drift.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from docx import Document
from docx.shared import Mm, Pt
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'article'
STEM='SDIA2026_CYB3_Groupe1_article'
TABLE_NUMBERS={'01_conditions':1,'03_seed_outcomes':2,'02_aggregate':3,'04_reliability':4,'06_failures':5,'05_pair_efficiency':6,'07_resources':7}


def add_link(paragraph, label, url):
    """Append an external hyperlink that survives Word and PDF export."""
    relationship_id = paragraph.part.relate_to(
        url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True
    )
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), relationship_id)
    run = paragraph.add_run(label)
    run.underline = True
    hyperlink.append(run._element)
    paragraph._element.append(hyperlink)


def references():
    """Extract the reviewed register, preserving its verified source links."""
    entries=[]
    for line in (ROOT/'docs/LITERATURE_REVIEW.md').read_text().splitlines():
        if not re.match(r'\| R\d\d \|',line):continue
        cells=line.split('|')
        rid=int(cells[1].strip()[1:]);description=cells[2].strip()
        match=re.search(r'\*\*(.*?)\*\*',description)
        title=match.group(1);authors=description[:match.start()].strip().rstrip('.')
        year=re.search(r'20\d\d',description[match.end():]).group()
        link=re.search(r'\]\((https?://[^)]+)\)',cells[3]).group(1)
        entries.append(dict(id=rid,title=title,authors=authors,year=year,url=link))
    entries.extend([
        dict(id=21,title='Qwen3.5-4B Model card',authors='Qwen Team',year='2026',url='https://huggingface.co/Qwen/Qwen3.5-4B'),
        dict(id=22,title='Generate a chat message API documentation',authors='Ollama',year='2026',url='https://docs.ollama.com/api/chat'),
        dict(id=23,title='picoCTF Cybersecurity education',authors='Carnegie Mellon University',year='2026',url='https://picoctf.org/'),
    ])
    if len(entries)!=23:raise ValueError('Expected 20 papers and 3 software/education references')
    return entries


def columns(section,count):
    """Set actual Word columns, rather than simulating them with text boxes."""
    cols=section._sectPr.find(qn('w:cols'))
    if cols is None:cols=OxmlElement('w:cols');section._sectPr.append(cols)
    cols.set(qn('w:num'),str(count));cols.set(qn('w:space'),'340')


def no_split(row):
    """Keep each small numeric table row intact across column boundaries."""
    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))


def scientific_borders(table):
    """Use restrained horizontal rules so numeric tables remain easy to scan."""
    borders=OxmlElement('w:tblBorders')
    for side in ('top','bottom','left','right','insideH','insideV'):
        line=OxmlElement('w:'+side)
        line.set(qn('w:val'),'single' if side in ('top','bottom') else 'nil')
        line.set(qn('w:sz'),'6');line.set(qn('w:color'),'333333')
        borders.append(line)
    table._tbl.tblPr.append(borders)
    for cell in table.rows[0].cells:
        cell_borders=OxmlElement('w:tcBorders');bottom=OxmlElement('w:bottom')
        bottom.set(qn('w:val'),'single');bottom.set(qn('w:sz'),'4')
        bottom.set(qn('w:color'),'777777');cell_borders.append(bottom)
        cell._tc.get_or_add_tcPr().append(cell_borders)


def set_style(style,size,bold=False):
    style.font.name='Times New Roman';style.font.size=Pt(size);style.font.bold=bold
    style.font.color.rgb=None
    for fonts in style.element.findall('.//' + qn('w:rFonts')):
        for key in list(fonts.attrib):
            if 'theme' in key.lower():
                del fonts.attrib[key]
    style.paragraph_format.space_after=Pt(5)


def main():
    """Write editable Word, readable source, references, and the draft status."""
    content=json.loads((OUT/'content.json').read_text())
    refs=references();doc=Document();sec=doc.sections[0]
    sec.page_width=Mm(210);sec.page_height=Mm(297)
    sec.top_margin=Mm(20);sec.bottom_margin=Mm(20);sec.left_margin=Mm(18);sec.right_margin=Mm(18)
    sec.header_distance=Mm(6);sec.footer_distance=Mm(7)
    normal=doc.styles['Normal'];set_style(normal,11)
    normal.paragraph_format.line_spacing=1.08
    normal.paragraph_format.widow_control=True
    normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for name,size in [('Title',18),('Subtitle',11),('Heading 1',12),('Heading 2',11)]:
        set_style(doc.styles[name],size,name.startswith('Heading'))
    doc.styles['Title'].paragraph_format.space_after=Pt(5)
    for border in doc.styles['Title'].element.findall('.//' + qn('w:pBdr')):
        border.getparent().remove(border)
    for name in ['Heading 1','Heading 2']:
        doc.styles[name].paragraph_format.space_before=Pt(7)
        doc.styles[name].paragraph_format.space_after=Pt(4)
        doc.styles[name].paragraph_format.keep_with_next=True
    for name in ['Caption','Table Text','Reference']:
        if name not in doc.styles:doc.styles.add_style(name,1)
        set_style(doc.styles[name],8.2 if name!='Reference' else 9)
        doc.styles[name].paragraph_format.line_spacing=1.0
        doc.styles[name].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
    footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=footer.add_run('CYB-3 · ');run.font.size=Pt(8)
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    doc.core_properties.author=content['author'];doc.core_properties.title=content['title'];doc.core_properties.subject='CYB-3 · étude exploratoire · article scientifique'
    for key,sty in [('title','Title'),('subtitle','Subtitle')]:
        p=doc.add_paragraph(content[key],sty);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p=doc.add_paragraph(content['author']);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(2)
    p=doc.add_paragraph(content['affiliation']);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs:r.font.size=Pt(9)
    p=doc.add_paragraph();r=p.add_run('Résumé. ');r.bold=True;p.add_run(content['abstract'])
    p=doc.add_paragraph();p.add_run('Mots-clés : ').bold=True;p.add_run(content['keywords'])
    for r in p.runs:r.font.size=Pt(9)
    body=doc.add_section(WD_SECTION_START.CONTINUOUS);columns(body,2)
    markdown=['# '+content['title'],'',content['subtitle'],'',content['author']+' — '+content['affiliation'],'','## Résumé','',content['abstract'],'','**Mots-clés :** '+content['keywords'],'']
    for page in content['pages']:
        # Sections flow continuously; only references begin on a separate page.
        for block in page['blocks']:
            if 'h' in block:
                doc.add_paragraph(block['h'],'Heading 1');markdown+=['## '+block['h'],'']
            elif 'h2' in block:
                doc.add_paragraph(block['h2'],'Heading 2');markdown+=['### '+block['h2'],'']
            elif 'p' in block:
                text=block['p'].replace('Le tableau 2 distingue','Le tableau 3 distingue')
                if 'link' in block:
                    label = block['link']['label']
                    url = block['link']['url']
                    if not text.startswith(label):
                        raise ValueError(f'Paragraph must start with link label {label!r}')
                    paragraph = doc.add_paragraph()
                    add_link(paragraph, label, url)
                    paragraph.add_run(text[len(label):])
                    markdown += [f'[{label}]({url}){text[len(label):]}', '']
                else:
                    doc.add_paragraph(text)
                    markdown += [text, '']
            elif 'table' in block:
                name=block['table'];obj=json.loads((OUT/'tables'/f'{name}.json').read_text())
                title=re.sub(r'Tableau \d+',f'Tableau {TABLE_NUMBERS[name]}',obj['title'])
                p=doc.add_paragraph(title,'Caption');p.paragraph_format.keep_with_next=True
                table=doc.add_table(rows=1,cols=len(obj['headers']));table.style='Table Grid'
                table.autofit=False
                # Word's default grid spans a full page even inside two columns.
                # Set both the grid and cell widths to the actual column width.
                widths={
                    '01_conditions':[12,40,28],
                    '03_seed_outcomes':[27,17,12,12,12],
                    '02_aggregate':[9,13,20,22,16],
                    '04_reliability':[10,19,20,31],
                    '05_pair_efficiency':[22,10,28,20],
                    '06_failures':[30,10,40],
                    '07_resources':[9,14,11,16,15,15],
                }[name]
                for column,width in zip(table.columns,widths):column.width=Mm(width)
                table._tbl.tblPr.find(qn('w:tblW')).set(qn('w:w'),str(round(80/25.4*1440)))
                table._tbl.tblPr.find(qn('w:tblW')).set(qn('w:type'),'dxa')
                headers=list(obj['headers'])
                if name=='02_aggregate':headers[2]='Taux (%)\nmoy. ± ET'
                headers=[{'Cond.':'C.','Nombre':'n'}.get(header,header) for header in headers]
                if name=='07_resources':headers[2]='Act.'
                for cell,header in zip(table.rows[0].cells,headers):cell.text=header
                for row in obj['rows']:
                    values=list(row)
                    if name=='04_reliability':values[-1]=values[-1].replace('/',' / ')
                    for cell,value in zip(table.add_row().cells,values):cell.text=str(value)
                scientific_borders(table)
                for i,row in enumerate(table.rows):
                    no_split(row)
                    for column_index,(cell,width) in enumerate(zip(row.cells,widths)):
                        cell.width=Mm(width)
                        for p in cell.paragraphs:
                            p.style=doc.styles['Table Text'];p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2)
                            p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
                            if i and ((name in ('02_aggregate','07_resources') and column_index>0) or (name=='05_pair_efficiency' and column_index>1)):
                                p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.RIGHT
                            p.paragraph_format.keep_with_next=i < len(table.rows)-1
                            for r in p.runs:r.font.size=Pt(8);r.bold=i==0
                p=doc.add_paragraph(obj['note'],'Caption');p.paragraph_format.space_after=Pt(5)
                markdown += [f'**{title}**','','| '+' | '.join(obj['headers'])+' |','| '+' | '.join('---' for _ in obj['headers'])+' |']
                markdown += ['| '+' | '.join(map(str,row))+' |' for row in obj['rows']]
                markdown += ['',obj['note'],'']
            elif 'figure' in block:
                p=doc.add_paragraph();p.paragraph_format.space_after=Pt(1);p.paragraph_format.keep_with_next=True
                p.add_run().add_picture(str(OUT/'figures'/f"{block['figure']}.png"),width=Mm(81))
                caption=block['caption'].replace('Le tableau 3 donne','Le tableau 2 donne')
                doc.add_paragraph(caption,'Caption')
                markdown += [f"![{caption}](figures/{block['figure']}.png)",'',caption,'']
    # A new page makes the required body-page count measurable independently of references.
    doc.add_page_break();doc.add_paragraph('Références','Heading 1');markdown+=['## Références','']
    bib=[]
    for ref in refs:
        suffix=' Consulté le 17 décembre 2026.' if ref['id']>20 else ''
        text=f"[{ref['id']}] {ref['authors']}. {ref['title']}. {ref['year']}. {ref['url']}.{suffix}"
        p=doc.add_paragraph(text,'Reference');p.paragraph_format.space_after=Pt(6)
        p.paragraph_format.keep_together=True
        markdown += [text,'']
        bib_authors=ref['authors'].replace(' et al',' and others').replace(', ',' and ')
        bib.append('@misc{cyb3r'+str(ref['id'])+',\n  author = {'+bib_authors+'},\n  title = {'+ref['title']+'},\n  year = {'+ref['year']+'},\n  url = {'+ref['url']+'}\n}')
    (OUT/'references.bib').write_text('\n\n'.join(bib)+'\n')
    (OUT/f'{STEM}.md').write_text('\n'.join(markdown).rstrip()+'\n')
    # A continuous closing section balances the final reference-page columns.
    end=doc.add_section(WD_SECTION_START.CONTINUOUS);columns(end,1)
    doc.save(OUT/f'{STEM}.docx')
    abstract_words=len(content['abstract'].split());prose_words=sum(len(b.get('p','').split()) for page in content['pages'] for b in page['blocks'])
    if not 150<=abstract_words<=250:raise ValueError(f'Abstract word count {abstract_words} outside required range')
    (OUT/'build'/'content-check.json').write_text(json.dumps({'abstract_words':abstract_words,'body_prose_words':prose_words,'research_references':20,'other_references':3,'references_total':len(refs),'author':content['author'],'body_sections':len(content['pages'])},indent=2)+'\n')
    print(f'Built article: abstract {abstract_words} words; body prose {prose_words}; references {len(refs)}.')


if __name__=='__main__':main()
