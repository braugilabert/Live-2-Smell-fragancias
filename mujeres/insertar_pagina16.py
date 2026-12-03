from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.dom import minidom
import re
root=Path(__file__).parent
with ZipFile(root/'Live2Smell_mujer_notas_confirmadas.pptx') as z:data={i.filename:z.read(i) for i in z.infolist()}
files={int(p.name[:2])-24:p for p in (root/'nuevas colonias').glob('*.png') if re.match(r'^(2[5-9]|3[0-2]) ',p.name)}
name='ppt/slides/slide16.xml';rn='ppt/slides/_rels/slide16.xml.rels';doc=minidom.parseString(data[name]);rels=minidom.parseString(data[rn]);placed=[]
for group in doc.getElementsByTagName('p:grpSp'):
 props=[c for c in group.childNodes if c.nodeType==c.ELEMENT_NODE and c.tagName=='p:grpSpPr']
 if not props:continue
 b=[v for v in group.getElementsByTagName('a:blip') if v.getAttribute('r:embed')=='rId8']
 if len(b)!=1:continue
 off=props[0].getElementsByTagName('a:off')[0];x,y=int(off.getAttribute('x')),int(off.getAttribute('y'));i=round((y-764505)/2670000)*2+(2 if x>3000000 else 1)
 if i not in files:continue
 b[0].setAttribute('r:embed',f'rIdMujer16_{i}');fill=group.getElementsByTagName('a:fillRect')[0]
 for k,v in {'l':'0','r':'0','t':'-7000','b':'-7000'}.items():fill.setAttribute(k,v)
 rel=rels.createElementNS('http://schemas.openxmlformats.org/package/2006/relationships','Relationship');rel.setAttribute('Id',f'rIdMujer16_{i}');rel.setAttribute('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image');rel.setAttribute('Target',f'../media/mujer16_{i}.png');rels.documentElement.appendChild(rel)
 data[f'ppt/media/mujer16_{i}.png']=files[i].read_bytes();placed.append(i)
if set(placed)!=set(files):raise ValueError(f'Sin colocar {set(files)-set(placed)}')
data[name]=doc.toxml(encoding='UTF-8');data[rn]=rels.toxml(encoding='UTF-8')
with ZipFile(root/'Live2Smell_mujer_ultimo_avance.pptx','w',compression=ZIP_DEFLATED) as z:
 for n,v in data.items():z.writestr(n,v)
print('Página 16:',sorted(placed))
