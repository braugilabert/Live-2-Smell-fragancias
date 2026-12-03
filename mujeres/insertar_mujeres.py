from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import re

root=Path(__file__).parent
source=root/'Live2Smell_Catalogo_Hombreymujer.pptx.pptx'
out=root/'Live2Smell_mujer_en_progreso.pptx'
files={int(p.name[3:5]):p for p in (root/'nuevas colonias').glob('13-?? *.png')}
with ZipFile(source) as z: data={i.filename:z.read(i) for i in z.infolist()}
slide=minidom.parseString(data['ppt/slides/slide13.xml'])
rels=minidom.parseString(data['ppt/slides/_rels/slide13.xml.rels'])
placed=[]
for group in slide.getElementsByTagName('p:grpSp'):
    props=[c for c in group.childNodes if c.nodeType==c.ELEMENT_NODE and c.tagName=='p:grpSpPr']
    if not props: continue
    b=[x for x in group.getElementsByTagName('a:blip') if x.getAttribute('r:embed')=='rId8']
    if len(b)!=1: continue
    off=props[0].getElementsByTagName('a:off')[0];x,y=int(off.getAttribute('x')),int(off.getAttribute('y'))
    num=round((y-764505)/2670000)*2+(2 if x>3000000 else 1)
    if num not in files: continue
    b[0].setAttribute('r:embed',f'rIdMujer13_{num}')
    fill=group.getElementsByTagName('a:fillRect')[0]
    for k,v in {'l':'0','r':'0','t':'-7000','b':'-7000'}.items(): fill.setAttribute(k,v)
    rel=rels.createElementNS('http://schemas.openxmlformats.org/package/2006/relationships','Relationship')
    rel.setAttribute('Id',f'rIdMujer13_{num}');rel.setAttribute('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image');rel.setAttribute('Target',f'../media/mujer13_{num}.png');rels.documentElement.appendChild(rel)
    data[f'ppt/media/mujer13_{num}.png']=files[num].read_bytes();placed.append(num)
if set(placed)!=set(files): raise ValueError(f'Sin colocar: {set(files)-set(placed)}')
data['ppt/slides/slide13.xml']=slide.toxml(encoding='UTF-8');data['ppt/slides/_rels/slide13.xml.rels']=rels.toxml(encoding='UTF-8')
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
    for n,v in data.items():z.writestr(n,v)
print('Imágenes colocadas en página 13:',sorted(placed))
