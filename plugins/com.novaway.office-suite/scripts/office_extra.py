"""Additional local operations. No external service calls."""
from office_native import target

def pdf_redact(source,destination,terms):
    import fitz
    if not terms or any(not isinstance(t,str) or not t.strip() for t in terms): raise ValueError('Nonempty terms required')
    with fitz.open(source) as doc:
        if doc.needs_pass: raise ValueError('Encrypted PDF unsupported')
        if doc.embfile_count() or any(p.first_widget or p.first_annot for p in doc): raise ValueError('Attachments, forms or annotations require specialist review')
        count=0
        for page in doc:
            for term in terms:
                for rect in page.search_for(term): page.add_redact_annot(rect,fill=(0,0,0)); count+=1
            page.apply_redactions(images=2,graphics=2,text=0)
        doc.set_metadata({}); doc.del_xml_metadata()
        doc.save(target(destination),garbage=4,deflate=True)
    return {'matches':count,'scope':'searchable page text only','security_verified':False,'manual_review_required':True}

def pdf_to_word(source,destination):
    import fitz
    from docx import Document
    d=Document()
    with fitz.open(source) as pdf:
        for i,p in enumerate(pdf):
            if i: d.add_page_break()
            for line in p.get_text(sort=True).splitlines(): d.add_paragraph(line)
    d.save(target(destination)); return {'fidelity':'text only; no layout or OCR guarantee'}

def pdf_tables(source,destination):
    import fitz
    from openpyxl import Workbook
    w=Workbook(); w.remove(w.active)
    with fitz.open(source) as doc:
        for i,p in enumerate(doc):
            for j,t in enumerate(p.find_tables().tables):
                s=w.create_sheet(f'P{i+1}T{j+1}')
                for row in t.extract():
                    s.append(row)
                    for c in s[s.max_row]:
                        if isinstance(c.value,str): c.data_type='s'
    if not w.sheetnames: raise ValueError('No tables detected; OCR not supported')
    w.save(target(destination)); return {'tables':len(w.sheetnames),'manual_review_required':True}

def word_headers(source,destination,header,footer):
    from docx import Document
    d=Document(source)
    for section in d.sections:
        section.header.is_linked_to_previous=False; section.footer.is_linked_to_previous=False
        section.header.add_paragraph(header); section.footer.add_paragraph(footer)
    d.save(target(destination))

def excel_dashboard(source,destination,sheet,category_col,value_col):
    from openpyxl import load_workbook
    from openpyxl.chart import BarChart,Reference
    from openpyxl.utils import get_column_letter
    w=load_workbook(source); s=w[sheet]
    if s.max_row<2: raise ValueError('No data')
    d=w.create_sheet('Dashboard'); col=get_column_letter(value_col); quoted="'"+sheet.replace("'","''")+"'"
    d.append(['Metric','Value']); d.append(['Total',f'=SUM({quoted}!{col}2:{col}{s.max_row})']); d.append(['Average',f'=AVERAGE({quoted}!{col}2:{col}{s.max_row})'])
    c=BarChart(); c.title='Source data'; c.add_data(Reference(s,min_col=value_col,min_row=1,max_row=s.max_row),titles_from_data=True); c.set_categories(Reference(s,min_col=category_col,min_row=2,max_row=s.max_row)); d.add_chart(c,'D2'); w.save(target(destination)); return {'recalculated':False}
