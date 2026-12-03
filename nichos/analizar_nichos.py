from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E
import re,unicodedata,difflib,json
root=Path(__file__).parent
raw=(root/'referencias_nicho.txt').read_text(encoding='cp1252').replace('\f','\n')
starts=list(re.finditer(r'(?m)^\s*(?:NICH\s*)?(\d{1,4})\s*(?:\*+)?\s+([^\n]{4,})$',raw,re.I));blocks=[]
for i,m in enumerate(starts):
 body=raw[m.end():starts[i+1].start() if i+1<len(starts) else len(raw)]
 if len(body)<20:continue
 blocks.append({'title':m.group(2).strip(),'body':re.sub(r'\s+',' ',body).strip()})
def norm(s):
 s=unicodedata.normalize('NFKD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c))
 s=re.sub(r'\b(inspirado|inspirada|en|de|del|the|pour|femme|hombre|mujer|unisex|woman|women|parfum|eau|edt|edp|novedad|proximamente|especial|nicho)\b',' ',s)
 return ' '.join(re.findall(r'[a-z0-9]+',s))
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'};rows=[]
with ZipFile(root/'Live2Smell_Catalogo_Hombre.pptx.pptx') as z:
 for slide in range(33,41):
  doc=E.fromstring(z.read(f'ppt/slides/slide{slide}.xml'))
  for s in doc.findall('.//p:sp',ns):
   t=''.join(x.text or '' for x in s.findall('.//a:t',ns)).strip();o=s.find('./p:spPr/a:xfrm/a:off',ns)
   if not o is None and t.lower().startswith('inspirado en') and len(t)>14:
    best=sorted(((max(difflib.SequenceMatcher(None,norm(t),norm(b['title'])).ratio(),difflib.SequenceMatcher(None,' '.join(sorted(norm(t).split())),' '.join(sorted(norm(b['title']).split()))).ratio()),b) for b in blocks),key=lambda p:p[0],reverse=True)[:3]
    rows.append({'slide':slide,'reference':t,'x':int(o.get('x')),'y':int(o.get('y')),'matches':[{'score':round(s,3),**b} for s,b in best]})
rows.sort(key=lambda x:(x['slide'],round((x['y']-1340000)/2670000)*2+(x['x']>7000000)))
(root/'coincidencias_nicho.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for i,r in enumerate(rows,1):print(i,r['slide'],r['reference'].encode('ascii','replace').decode(),r['matches'][0]['score'],r['matches'][0]['title'].encode('ascii','replace').decode())
