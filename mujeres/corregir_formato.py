from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.dom import minidom
import re
root=Path(__file__).parent
with ZipFile(root/'Live2Smell_mujer_numerado_en_progreso.pptx') as z:data={i.filename:z.read(i) for i in z.infolist()}
changes=0
for page in range(13,33):
 path=f'ppt/slides/slide{page}.xml';doc=minidom.parseString(data[path])
 for shape in doc.getElementsByTagName('p:sp'):
  txt=''.join(t.firstChild.data for t in shape.getElementsByTagName('a:t') if t.firstChild)
  if 'Familia olfativa' not in txt:continue
  for para in shape.getElementsByTagName('a:p'):
   runs=[r for r in para.childNodes if r.nodeType==r.ELEMENT_NODE and r.tagName=='a:r']; label=False
   for run in runs:
    ts=run.getElementsByTagName('a:t'); text=''.join(t.firstChild.data for t in ts if t.firstChild)
    props=run.getElementsByTagName('a:rPr')
    if re.search(r'(familia olfativa|notas? de (salida|coraz[oó]n|fondo))\s*:',text,re.I):
     label=True
     if props:props[0].setAttribute('b','true')
     if ts and ts[-1].firstChild and text.endswith(':'):ts[-1].firstChild.data+=' '
    elif label and props:
     if props[0].hasAttribute('b'):props[0].removeAttribute('b')
     for tag in ('a:latin','a:ea','a:cs','a:sym'):
      for node in props[0].getElementsByTagName(tag):
       if 'bold' in node.getAttribute('typeface').lower():node.setAttribute('typeface','Montserrat')
     changes+=1
 data[path]=doc.toxml(encoding='UTF-8')
out=root/'Live2Smell_mujer_formato_en_progreso.pptx'
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
 for n,v in data.items():z.writestr(n,v)
print('Fragmentos de descripción revisados:',changes)
