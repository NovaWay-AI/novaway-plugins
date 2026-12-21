"""Optional local helpers; unsupported complex structures require host tools."""
from office_native import target

def word_replace(source,destination,old,new):
    from docx import Document
    if not old: raise ValueError('Empty search')
    d=Document(source); count=0; skipped=0
    def visit(paragraphs,tables):
        nonlocal count,skipped
        for p in paragraphs:
            if old in p.text and not any(old in r.text for r in p.runs): skipped+=1
            for r in p.runs:
                count+=r.text.count(old); r.text=r.text.replace(old,new)
        for t in tables:
            for row in t.rows:
                for cell in row.cells: visit(cell.paragraphs,cell.tables)
    visit(d.paragraphs,d.tables)
    d.save(target(destination)); return {'replacements':count,'cross_run_skipped':skipped,'scope':'body and tables only'}

def ppt_chart_update(source,destination,slide,shape,categories,series):
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    p=Presentation(source); c=p.slides[slide].shapes[shape].chart
    data=CategoryChartData(); data.categories=categories
    for name,values in series.items():
        if len(values)!=len(categories): raise ValueError('Series length mismatch')
        data.add_series(name,values)
    c.replace_data(data); p.save(target(destination))

def ppt_flow(destination,nodes,edges):
    from pptx import Presentation
    from pptx.util import Inches
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
    p=Presentation(); p.slide_width=Inches(13.333); p.slide_height=Inches(7.5); s=p.slides.add_slide(p.slide_layouts[6]); shapes={}
    for n in nodes:
        if n['id'] in shapes: raise ValueError('Duplicate node')
        x,y,w,h=[Inches(n[k]) for k in ('x','y','w','h')]
        if min(x,y)<0 or min(w,h)<=0 or x+w>p.slide_width or y+h>p.slide_height: raise ValueError('Node outside slide')
        sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,x,y,w,h); sh.text=n['text']; shapes[n['id']]=sh
    for a,b in edges:
        x,y=shapes[a],shapes[b]; line=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,x.left+x.width,x.top+x.height//2,y.left,y.top+y.height//2); line.begin_connect(x,3); line.end_connect(y,1)
    p.save(target(destination))

def pdf_pages(source,destination,pages):
    import fitz
    with fitz.open(source) as d, fitz.open() as out:
        if d.needs_pass: raise ValueError('Encrypted PDF')
        for i in pages:
            if not 0<=i<len(d): raise IndexError(i)
            out.insert_pdf(d,from_page=i,to_page=i)
        out.save(str(target(destination)))

def pdf_extract(source):
    import fitz
    with fitz.open(source) as d:
        if d.needs_pass: raise ValueError('Encrypted PDF')
        return [{'page':p.number+1,'text':p.get_text()} for p in d]

def pdf_to_editable_ppt(source,destination):
    import fitz
    from pptx import Presentation
    from pptx.util import Pt
    p=Presentation()
    with fitz.open(source) as d:
        if d.needs_pass or not len(d): raise ValueError('Unavailable PDF')
        first=d[0].rect; p.slide_width=Pt(first.width); p.slide_height=Pt(first.height)
        for page in d:
            s=p.slides.add_slide(p.slide_layouts[6]); sx=first.width/page.rect.width; sy=first.height/page.rect.height
            for block in page.get_text('dict')['blocks']:
                if block['type']!=0: continue
                for line in block['lines']:
                    for span in line['spans']:
                        x,y,r,b=span['bbox']; sh=s.shapes.add_textbox(Pt(x*sx),Pt(y*sy),Pt(max(1,(r-x)*sx)),Pt(max(1,(b-y)*sy))); tf=sh.text_frame; tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0; tf.paragraphs[0].text=span['text']; tf.paragraphs[0].font.size=Pt(span['size']*sy)
    p.save(target(destination)); return {'limitations':'Text-only reconstruction; images, tables, vectors, fonts and scanned text not reconstructed; visual review required.'}
