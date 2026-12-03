from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E
import re
root=Path(__file__).parent
folder=root/'nuevas colonias'
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
names={}
with ZipFile(root/'Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx') as z:
    for i in range(1,14):
        slide=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
        for shape in slide.findall('.//p:sp',ns):
            text=''.join(t.text or '' for t in shape.findall('.//a:t',ns)).strip()
            if not (text.lower().startswith('inspirado en') or text.lower().startswith('acqua di gio profondo')): continue
            off=shape.find('./p:spPr/a:xfrm/a:off',ns)
            if off is None: continue
            x,y=int(off.get('x')),int(off.get('y'))
            number=(i-1)*8+round((y-1100000)/2670000)*2+(2 if x>7000000 else 1)
            name=re.sub(r'^inspirado en\s*','',text,flags=re.I).strip().rstrip('.')
            name=re.sub(r'[\\/:*?"<>|]', '-', name)
            name=re.sub(r'\s+', ' ', name)
            names[number]=name
files=list(folder.glob('*.png'))
for p in files:
    m=re.match(r'^(\d{3}) (?:perfume|corregida(?: final)?)\.png$',p.name,re.I)
    if not m: continue
    number=int(m.group(1))
    if number not in names: raise ValueError(f'No hay referencia para {number}')
    new=p.with_name(f'{number:03} {names[number]}.png')
    if new.exists(): raise FileExistsError(new)
    p.rename(new)
    print(f'{p.name} -> {new.name}')
