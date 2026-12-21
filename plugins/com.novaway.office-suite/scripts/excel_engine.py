"""Portable optional XLSX engine. Host spreadsheet policy takes precedence."""
from pathlib import Path
from collections import Counter, defaultdict
from office_native import target

def create(destination, sheets):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    w=Workbook(); w.remove(w.active)
    for name, rows in sheets.items():
        s=w.create_sheet(name)
        if not rows or not rows[0]:
            raise ValueError("Missing header")
        for number, row in enumerate(rows, 1):
            for column, value in enumerate(row, 1):
                cell = s.cell(number, column)
                if isinstance(value, dict):
                    formula = value["formula"]
                    if not isinstance(formula, str) or not formula.startswith("="):
                        raise ValueError("Expected formula starting with =")
                    import re
                    if re.search(r"(?i)(?:\b(?:WEBSERVICE|HYPERLINK|RTD|DDE|CALL|REGISTER\.ID|IMAGE)\s*\(|[|\[\]])", formula):
                        raise ValueError("External or unsupported formula reference")
                    cell.value = formula
                    if value.get("format") == "percent":
                        cell.number_format = "0.0%"
                else:
                    cell.value = value
                    if isinstance(value, str):
                        cell.data_type = "s"
        s.freeze_panes='A2'
        for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='24476A')
        for col in s.columns:
            s.column_dimensions[get_column_letter(col[0].column)].width=min(45,max(12,max(len(str(c.value or '')) for c in col)+2))
        s.auto_filter.ref=s.dimensions
    w.save(target(destination))

def edit(source,destination,sheet,updates,chart=None,validation=None):
    from openpyxl import load_workbook
    from openpyxl.chart import BarChart, LineChart, Reference
    from openpyxl.worksheet.datavalidation import DataValidation
    if Path(source).suffix.lower()!='.xlsx': raise ValueError('Only XLSX supported; macro preservation not verified')
    w=load_workbook(source); s=w[sheet]
    for address,value in updates.items(): s[address]=value
    if chart:
        c={'bar':BarChart,'line':LineChart}[chart['type']](); c.title=chart['title']
        c.add_data(Reference(s,range_string=chart['data']),titles_from_data=True)
        c.set_categories(Reference(s,range_string=chart['categories'])); s.add_chart(c,chart['anchor'])
    if validation:
        v=DataValidation(type='list',formula1=validation['formula'],showErrorMessage=True); s.add_data_validation(v); v.add(validation['range'])
    w.save(target(destination))

def reconcile(left,right,key,amount):
    from decimal import Decimal
    def index(rows):
        d={}
        for r in rows:
            k=r[key]
            if k is None or k in d: raise ValueError('Missing or duplicate reconciliation key')
            d[k]=Decimal(str(r[amount]))
        return d
    a,b=index(left),index(right)
    return [{'key':k,'left':str(a[k]) if k in a else None,'right':str(b[k]) if k in b else None,'difference':str(a[k]-b[k]) if k in a and k in b else None,'status':'matched' if k in a and k in b and a[k]==b[k] else 'difference'} for k in dict.fromkeys([*a,*b])]

def clean(rows,keys):
    seen=set(); kept=[]; duplicates=[]
    for i,row in enumerate(rows):
        k=tuple(row[x] for x in keys)
        if any(v is None for v in k): raise ValueError(f'Missing key at row {i}')
        if k in seen: duplicates.append(i)
        else: seen.add(k); kept.append(row)
    return {'rows':kept,'duplicate_indices':duplicates}

def inspect(source):
    from openpyxl import load_workbook
    w=load_workbook(source); cached=load_workbook(source,data_only=True)
    return {'sheets':w.sheetnames,'formulas':[{'sheet':s.title,'cell':c.coordinate,'formula':c.value,'cached':cached[s.title][c.coordinate].value} for s in w for row in s for c in row if c.data_type=='f'],'errors':[{'sheet':s.title,'cell':c.coordinate,'value':c.value} for s in cached for row in s for c in row if c.data_type=='e'],'recalculated':False}
