from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from PIL import Image
import io,json,re

root=Path(__file__).resolve().parent
project=root.parent/'hombres'
dist=root/'dist'; assets=dist/'img'; assets.mkdir(parents=True,exist_ok=True)
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
source=project/'Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx'
photos={int(p.name[:3]):p for p in (project/'nuevas colonias').glob('*.png') if re.match(r'^\d{3} ',p.name)}
products=[]
with ZipFile(source) as z:
    for slide in range(1,14):
        xml=ET.fromstring(z.read(f'ppt/slides/slide{slide}.xml'))
        cards={}
        for shape in xml.findall('.//p:sp',ns):
            off=shape.find('./p:spPr/a:xfrm/a:off',ns)
            if off is None: continue
            text=''.join(t.text or '' for t in shape.findall('.//a:t',ns)).strip()
            if not text or text.isdigit() or 'AÑADE TU FOTO' in text or 'escribe aquí' in text.lower(): continue
            x,y=int(off.get('x')),int(off.get('y'))
            if x<1800000 or y<700000: continue
            row=(y-700000)//2670000
            if row not in range(4): continue
            number=(slide-1)*8+row*2+(2 if x>7000000 else 1)
            if number in range(60,65) or number>99: continue
            cards.setdefault(number,[]).append((y,text))
        for number,entries in sorted(cards.items()):
            entries.sort(); ref=next((t for _,t in entries if 'inspirado en' in t.lower() or t.lower().startswith('acqua di gio profondo')),None)
            if not ref: continue
            title=next((t for _,t in entries if t!=ref and 'familia' not in t.lower() and 'notas' not in t.lower() and 'salida' not in t.lower() and len(t)<95),None)
            if not title: continue
            details=[t for _,t in entries if t!=title and t!=ref]
            image=Image.open(io.BytesIO(z.read(f'ppt/media/image{number}.png'))) if number<=4 else Image.open(photos[number])
            image.thumbnail((540,810)); image.convert('RGB').save(assets/f'{number:03}.webp','WEBP',quality=80,method=5)
            products.append({'id':f'{number:03}','name':title,'inspiration':ref,'details':details,'range':'Gama media' if number<=59 else ('Gama alta' if number<=96 else 'Gama premium'),'image':f'img/{number:03}.webp'})
products.sort(key=lambda p:p['id'])
expected=set(range(1,60))|set(range(65,100))
found={int(p['id']) for p in products}
if found!=expected: raise ValueError(f'Faltan: {sorted(expected-found)}; sobran: {sorted(found-expected)}')
(dist/'catalogo.js').write_text('window.CATALOGO = '+json.dumps(products,ensure_ascii=False)+';',encoding='utf-8')
print('Productos preparados:',len(products))
