"""Read-only OOXML structural inspection; not a visual or application-open test."""
import sys, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

def inspect(path):
    path=Path(path)
    with zipfile.ZipFile(path) as z:
        if z.testzip(): raise ValueError('CRC failure')
        names=z.namelist()
        for n in names:
            if n.endswith(('.xml','.rels')): ET.fromstring(z.read(n))
        result={'file':str(path),'xml_valid':True,'visual_verified':False}
        if path.suffix.lower()=='.pptx':
            slides=[n for n in names if n.startswith('ppt/slides/slide') and n.endswith('.xml') and '/' not in n[len('ppt/slides/'):]]
            result['slides']=[]
            for n in sorted(slides):
                root=ET.fromstring(z.read(n)); tags=[e.tag.split('}')[-1] for e in root.iter()]
                result['slides'].append({'part':n,**{t:tags.count(t) for t in ['sp','pic','tbl','chart','cxnSp','t']},'review_image_only':tags.count('pic')>0 and tags.count('sp')==0 and tags.count('graphicFrame')==0})
            result['embedded_workbooks']=[n for n in names if n.startswith('ppt/embeddings/') and n.endswith('.xlsx')]
        elif path.suffix.lower()=='.docx':
            root=ET.fromstring(z.read('word/document.xml')); tags=[e.tag.split('}')[-1] for e in root.iter()]; result.update(paragraphs=tags.count('p'),tables=tags.count('tbl'))
        elif path.suffix.lower()=='.xlsx':
            result['sheets']=[n for n in names if n.startswith('xl/worksheets/sheet') and n.endswith('.xml')]; result['formula_count']=sum(sum(e.tag.split('}')[-1]=='f' for e in ET.fromstring(z.read(n)).iter()) for n in result['sheets'])
        else: raise ValueError('Unsupported extension')
        return result
if __name__=='__main__': print(json.dumps(inspect(sys.argv[1]),ensure_ascii=False,indent=2))
