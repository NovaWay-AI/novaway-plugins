"""Optional local native Office helpers. Never overwrite source files."""
from pathlib import Path

def target(path):
    p=Path(path)
    if p.exists(): raise FileExistsError(p)
    p.parent.mkdir(parents=True,exist_ok=True)
    return p

def word_create(path,title,sections):
    from docx import Document
    from docx.shared import Pt
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    d = Document()
    for setting in d.settings.element.iter(qn("w:compatSetting")):
        if setting.get(qn("w:name")) == "compatibilityMode":
            setting.set(qn("w:val"), "15")
    normal = d.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.paragraph_format.line_spacing = 1.35
    d.core_properties.title = title
    d.add_heading(title, 0)
    for heading, body in sections:
        d.add_heading(heading, 1)
        if isinstance(body, str):
            for line in body.splitlines():
                d.add_paragraph(line)
            continue
        if body.get("text"):
            d.add_paragraph(body["text"])
        for point in body.get("bullets", []):
            d.add_paragraph(point, style="List Bullet")
        rows = body.get("table")
        if rows:
            if not rows[0] or any(len(row) != len(rows[0]) for row in rows):
                raise ValueError("Expected rectangular Word table")
            table = d.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = "Light Shading Accent 1"
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
            for row, values in zip(table.rows, rows):
                for cell, value in zip(row.cells, values):
                    cell.text = "" if value is None else str(value)
    d.save(target(path))

def ppt_create(path,title,slides):
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_LABEL_POSITION
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    r=Presentation(); r.slide_width=Inches(13.333); r.slide_height=Inches(7.5)
    for number, item in enumerate(slides, 1):
        if sum(bool(item.get(k)) for k in ("chart", "table", "body")) != 1:
            raise ValueError(f"Slide {number}: supply exactly one non-empty chart, table or body")
        s=r.slides.add_slide(r.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=RGBColor(245,248,252)
        box=s.shapes.add_textbox(Inches(.65), Inches(.45), Inches(12), Inches(.8)); q=box.text_frame.paragraphs[0]; q.text=item.get('title',title); q.font.size=Pt(30); q.font.bold=True; q.font.color.rgb=RGBColor(24,48,76)
        footer = s.shapes.add_textbox(Inches(.8), Inches(6.95), Inches(11.7), Inches(.38))
        line = footer.text_frame.paragraphs[0]
        line.text = f"{number:02d} / {len(slides):02d}    {item.get('source', '')}"
        line.font.size = Pt(11)
        line.font.color.rgb = RGBColor(70, 92, 116)
        if item.get("notes"):
            s.notes_slide.notes_text_frame.text = item["notes"]
        if item.get('chart'):
            c=item['chart']; data=CategoryChartData(); data.categories=c['categories']
            if not c["categories"] or not c["series"]:
                raise ValueError(f"Slide {number}: empty chart")
            for name, values in c["series"].items():
                if len(values) != len(c["categories"]):
                    raise ValueError(f"Slide {number}: chart categories and values differ")
                data.add_series(name, values)
            chart = s.shapes.add_chart(
                XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.8), Inches(1.5), Inches(11.7), Inches(5.3), data
            ).chart
            chart.has_legend = len(c["series"]) > 1
            plot = chart.plots[0]
            plot.vary_by_categories = False
            if len(c["categories"]) * len(c["series"]) <= 16:
                plot.has_data_labels = True
                plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
                plot.data_labels.font.size = Pt(14)
                plot.data_labels.font.bold = True
            for series, color in zip(chart.series, ("225B9B", "158677", "DB842C", "705CAB")):
                series.format.fill.solid()
                series.format.fill.fore_color.rgb = RGBColor.from_string(color)
        elif item.get('table'):
            rows = item["table"]
            if not rows[0] or any(len(row) != len(rows[0]) for row in rows):
                raise ValueError(f"Slide {number}: uneven table")
            t=s.shapes.add_table(len(rows),len(rows[0]),Inches(.8),Inches(1.5),Inches(11.7),Inches(5)).table
            for i,row in enumerate(rows):
                for j,value in enumerate(row): t.cell(i,j).text=str(value)
        else:
            b=s.shapes.add_textbox(Inches(.8), Inches(1.6), Inches(11.7), Inches(5)); b.text_frame.word_wrap=True
            for i,line in enumerate(item.get('body',[])):
                q=b.text_frame.paragraphs[0] if i==0 else b.text_frame.add_paragraph(); q.text=line; q.font.size=Pt(23); q.space_after=Pt(15)
    r.save(target(path))

def ppt_edit_text(source,destination,slide_index,shape_index,text):
    from pptx import Presentation
    r=Presentation(source); shape=r.slides[slide_index].shapes[shape_index]
    if not shape.has_text_frame: raise ValueError('not a text shape')
    # Replacing entire text may change run formatting; use only for explicit whole-shape replacement.
    shape.text=text; r.save(target(destination))

def pdf_merge(sources,destination):
    import fitz
    with fitz.open() as out:
        for source in sources:
            with fitz.open(source) as doc:
                if doc.needs_pass: raise ValueError('encrypted PDF')
                out.insert_pdf(doc)
        out.save(str(target(destination)))
