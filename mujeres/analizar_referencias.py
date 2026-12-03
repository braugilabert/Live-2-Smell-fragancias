from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E
import re,unicodedata,difflib,json
root=Path(__file__).parent
raw=(root/'referencias_pdf.txt').read_text(encoding='utf-8').replace('\f','\n')
starts=list(re.finditer(r'(?m)^\s*(\d{1,3})\s+([^\n]{4,})$',raw))
blocks=[]
for i,m in enumerate(starts):
    body=raw[m.end():starts[i+1].start() if i+1<len(starts) else len(raw)]
    if 'familia olfativa' not in body.lower():continue
    blocks.append({'title':m.group(2).strip(),'body':re.sub(r'\s+',' ',body).strip()})
def norm(s):
    s=unicodedata.normalize('NFKD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'\b(inspirado|inspirada|en|de|del|the|pour|femme|hombre|mujer|woman|women|parfum|eau|edt|edp)\b',' ',s)
    return ' '.join(re.findall(r'[a-z0-9]+',s))
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
rows=[]
with ZipFile(root/'Live2Smell_mujer_en_progreso.pptx') as z:
 for slide in range(13,33):
    doc=E.fromstring(z.read(f'ppt/slides/slide{slide}.xml'));shapes=[]
    for s in doc.findall('.//p:sp',ns):
      t=''.join(x.text or '' for x in s.findall('.//a:t',ns)).strip();o=s.find('./p:spPr/a:xfrm/a:off',ns)
      if t and o is not None:shapes.append((int(o.get('x')),int(o.get('y')),t))
    for x,y,t in shapes:
      if 'inspirado en' not in t.lower():continue
      candidates=[(dx,dy,dt) for dx,dy,dt in shapes if abs(dx-x)<400000 and y<dy<y+1900000 and 'familia olfativa' in dt.lower()]
      detail=min(candidates,key=lambda v:v[1],default=None)
      best=sorted(((difflib.SequenceMatcher(None,norm(t),norm(b['title'])).ratio(),b) for b in blocks),key=lambda p:p[0],reverse=True)[:3]
      rows.append({'slide':slide,'reference':t,'detail':detail[2] if detail else '', 'x':x,'y':y,'matches':[{'score':round(s,3),'title':b['title'],'body':b['body']} for s,b in best]})
(root/'coincidencias_pdf.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('Referencias en PDF:',len(blocks),'Fichas analizadas:',len(rows))
for r in rows:
 if r['slide']>=20 and r['matches'][0]['score']>=0.85:print(r['slide'],r['reference'],r['matches'][0]['score'],r['matches'][0]['title'])
