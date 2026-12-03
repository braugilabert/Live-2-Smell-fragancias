from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.dom import minidom
import json,re
root=Path(__file__).parent
source=root/'Live2Smell_mujer_ultimo_avance.pptx';out=root/'Live2Smell_mujer_textos_ajustados.pptx'
rows=json.loads((root/'coincidencias_pdf.json').read_text(encoding='utf8'))
with ZipFile(source) as z:data={i.filename:z.read(i) for i in z.infolist()}
counts={'titulos':0,'notas':0,'cabeceras':0}
for page in range(13,33):
 name=f'ppt/slides/slide{page}.xml';doc=minidom.parseString(data[name]);shapes=[]
 for s in doc.getElementsByTagName('p:sp'):
  t=''.join(v.firstChild.data for v in s.getElementsByTagName('a:t') if v.firstChild).strip()
  sp=s.getElementsByTagName('p:spPr');body=s.getElementsByTagName('a:bodyPr')
  if not t or not sp or not body:continue
  off=sp[0].getElementsByTagName('a:off');ext=sp[0].getElementsByTagName('a:ext')
  if off and ext:shapes.append((s,t,off[0],ext[0],body[0]))
 def fit(body):
  for node in list(body.childNodes):
   if node.nodeType==node.ELEMENT_NODE and node.tagName in ('a:spAutoFit','a:noAutofit','a:normAutofit'):body.removeChild(node)
  body.appendChild(doc.createElement('a:normAutofit'))
 for s,t,o,e,b in shapes:
  if re.fullmatch(r'MUJER\s+GAMA\s+(MEDIA|ALTA|PREMIUM)',t,re.I):
   o.setAttribute('x','2180000');e.setAttribute('cx','8000000');b.setAttribute('wrap','none');b.setAttribute('anchor','ctr');fit(b);counts['cabeceras']+=1
  elif re.search('familia olfativa',t,re.I):fit(b);counts['notas']+=1
 for r in (v for v in rows if v['slide']==page):
  x,y=r['x'],r['y'];candidates=[]
  for s,t,o,e,b in shapes:
   sx,sy=int(o.getAttribute('x')),int(o.getAttribute('y'))
   if abs(sx-x)<500000 and y-700000<sy<y-100000 and not re.search('inspirad|familia|notas',t,re.I) and not t.isdigit():candidates.append((sy,s,t,o,e,b))
  if not candidates:continue
  _,s,t,o,e,b=max(candidates,key=lambda v:v[0]);left=int(o.getAttribute('x'));right=12100000 if left>7000000 else 6000000
  if right>left:e.setAttribute('cx',str(right-left))
  b.setAttribute('wrap','none');fit(b);counts['titulos']+=1
 data[name]=doc.toxml(encoding='UTF-8')
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
 for n,v in data.items():z.writestr(n,v)
print(counts)
