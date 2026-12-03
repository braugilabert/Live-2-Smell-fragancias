from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.dom import minidom
import re
root=Path(__file__).parent
source=root/'Live2Smell_mujer_notas_en_progreso.pptx';out=root/'Live2Smell_mujer_avance_actual.pptx'
files={}
for p in (root/'nuevas colonias').glob('*.png'):
 m=re.match(r'^(\d\d)-(\d\d) ',p.name)
 if m and int(m.group(1))>=14:files[(int(m.group(1)),int(m.group(2)))]=p
with ZipFile(source) as z:data={i.filename:z.read(i) for i in z.infolist()}
placed=[]
for num in sorted({s for s,_ in files}):
 name=f'ppt/slides/slide{num}.xml';relname=f'ppt/slides/_rels/slide{num}.xml.rels'
 doc=minidom.parseString(data[name]);rels=minidom.parseString(data[relname])
 for group in doc.getElementsByTagName('p:grpSp'):
  props=[c for c in group.childNodes if c.nodeType==c.ELEMENT_NODE and c.tagName=='p:grpSpPr']
  if not props:continue
  b=[v for v in group.getElementsByTagName('a:blip') if v.getAttribute('r:embed')=='rId8']
  if len(b)!=1:continue
  off=props[0].getElementsByTagName('a:off')[0];x,y=int(off.getAttribute('x')),int(off.getAttribute('y'))
  i=round((y-764505)/2670000)*2+(2 if x>3000000 else 1);key=(num,i)
  if key not in files:continue
  b[0].setAttribute('r:embed',f'rIdMujer{num}_{i}')
  fill=group.getElementsByTagName('a:fillRect')[0]
  for k,v in {'l':'0','r':'0','t':'-7000','b':'-7000'}.items():fill.setAttribute(k,v)
  rel=rels.createElementNS('http://schemas.openxmlformats.org/package/2006/relationships','Relationship');rel.setAttribute('Id',f'rIdMujer{num}_{i}');rel.setAttribute('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image');rel.setAttribute('Target',f'../media/mujer{num}_{i}.png');rels.documentElement.appendChild(rel)
  data[f'ppt/media/mujer{num}_{i}.png']=files[key].read_bytes();placed.append(key)
 data[name]=doc.toxml(encoding='UTF-8');data[relname]=rels.toxml(encoding='UTF-8')
if set(placed)!=set(files):raise ValueError(f'Sin colocar: {set(files)-set(placed)}')
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
 for n,v in data.items():z.writestr(n,v)
print('Colocadas imágenes adicionales:',len(placed),sorted(placed))
