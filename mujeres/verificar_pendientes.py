import json,re
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E
p=Path(__file__).parent;a=json.loads((p/'coincidencias_pdf.json').read_text(encoding='utf8'));z=ZipFile(p/'Live2Smell_mujer_notas_confirmadas.pptx');ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
for r in a:
 s=E.fromstring(z.read('ppt/slides/slide%d.xml'%r['slide']));c=[]
 for x in s.findall('.//p:sp',ns):
  t=''.join(v.text or '' for v in x.findall('.//a:t',ns));o=x.find('./p:spPr/a:xfrm/a:off',ns)
  if o is not None and 'Familia olfativa' in t and abs(int(o.get('x'))-r['x'])<400000 and r['y']<int(o.get('y'))<r['y']+1900000:c.append((int(o.get('y')),t))
 if c:
  t=min(c)[1];rest=re.sub(r'familia\s+olfativa|notas?\s+de\s+salida|notas?\s+de\s+coraz[oó]n|notas?\s+de\s+fondo|[\s:.;-]','',t,flags=re.I)
  if not rest:print(r['slide'],r['reference'],'| PDF:',r['matches'][0]['title'])
