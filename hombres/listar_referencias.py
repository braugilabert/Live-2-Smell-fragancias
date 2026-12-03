from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E
root=Path(__file__).parent
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with ZipFile(root/'Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx') as z:
 for i in range(1,14):
  s=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
  for shape in s.findall('.//p:sp',ns):
   text=''.join(t.text or '' for t in shape.findall('.//a:t',ns))
   if not any(x in text.lower() for x in ['inspirado en','inspirada en','acqua di gio profondo']): continue
   off=shape.find('./p:spPr/a:xfrm/a:off',ns)
   if off is None: continue
   x,y=int(off.get('x')),int(off.get('y'))
   row=round((y-1100000)/2670000)
   number=(i-1)*8+row*2+(2 if x>7000000 else 1)
   print(f'{number:03} | {text[:180]}')
