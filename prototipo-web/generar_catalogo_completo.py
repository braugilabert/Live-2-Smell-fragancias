from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from PIL import Image
import json, re

root = Path(__file__).resolve().parent
project = root.parent
dist = root / 'dist'
assets = dist / 'img'
products = json.loads((root / 'catalogo-hombres.json').read_text(encoding='utf-8'))
for p in products:
    p['section'] = 'Hombre'
    p['key'] = 'h-' + p['id']

photos = {}
for path in (project / 'mujeres' / 'nuevas colonias').glob('*.png'):
    m = re.match(r'^(\d+) ', path.name)
    if m:
        number = int(m.group(1))
        if number in photos: raise ValueError(f'Imagen duplicada: {number}')
        photos[number] = path
ns = {'p':'http://schemas.openxmlformats.org/presentationml/2006/main', 'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with ZipFile(project / 'mujeres' / 'Live2Smell_Catalogo_Completado.pptx') as presentation:
    for slide in range(13, 33):
        xml = ET.fromstring(presentation.read(f'ppt/slides/slide{slide}.xml'))
        cards = {}
        for shape in xml.findall('.//p:sp', ns):
            off = shape.find('./p:spPr/a:xfrm/a:off', ns)
            if off is None: continue
            text = ''.join(v.text or '' for v in shape.findall('.//a:t', ns)).strip()
            if not text: continue
            x, y = int(off.get('x')), int(off.get('y'))
            if y < 700000: continue
            col = 1 if x > 6000000 else 0
            if text.isdigit() and (x < 1000000 or 6000000 < x < 7000000):
                row = round((y - 859536) / 2670000)
                if 0 <= row <= 3: cards.setdefault((row,col), {})['id'] = int(text)
            elif x > 1800000:
                if text.startswith('Inspirado en') or text.startswith('Perfume Exclusivo'):
                    row = round((y - 1360000) / 2670000); key = 'inspiration'
                elif 'Familia olfativa:' in text or text.startswith('Notas olfativas pendientes'):
                    row = round((y - 1960000) / 2670000); key = 'details'
                else:
                    row = round((y - 930000) / 2670000); key = 'name'
                    if abs(y - (930000 + row * 2670000)) > 240000: continue
                if 0 <= row <= 3: cards.setdefault((row,col), {})[key] = text
        for position, card in sorted(cards.items()):
            if 'id' not in card: continue
            number = card['id']
            if not all(k in card for k in ('name','inspiration','details')) or number not in photos:
                raise ValueError(f'Ficha incompleta: página {slide}, posición {position}: {card}')
            img = Image.open(photos[number]); img.thumbnail((540,810))
            img.convert('RGB').save(assets / f'mujer-{number:03}.webp', 'WEBP', quality=80, method=5)
            details = re.split(r'(?=Notas de (?:Salida|Corazón|Fondo):)', card['details'])
            products.append({'id':f'{number:03}', 'key':f'm-{number:03}', 'section':'Mujer',
                'name':card['name'], 'inspiration':card['inspiration'], 'details':[s.strip() for s in details if s.strip()],
                'range':'Gama media' if slide <= 20 else 'Gama alta' if slide <= 31 else 'Gama premium',
                'image':f'img/mujer-{number:03}.webp'})
women = [p for p in products if p['section'] == 'Mujer']
if {int(p['id']) for p in women} != set(range(1,157)): raise ValueError('Faltan números del catálogo de mujer')
niche_photos = {}
for path in (project / 'nichos' / 'nuevas colonias').glob('*.png'):
    m = re.match(r'^(\d+) ', path.name)
    if m:
        number = int(m.group(1))
        if number in niche_photos: raise ValueError(f'Imagen de nicho duplicada: {number}')
        niche_photos[number] = path
with ZipFile(project / 'nichos' / 'Live2Smell_Catalogo_Nichos_Completado.pptx') as presentation:
    for slide in range(33, 41):
        xml = ET.fromstring(presentation.read(f'ppt/slides/slide{slide}.xml'))
        cards = {}
        for shape in xml.findall('.//p:sp', ns):
            off = shape.find('./p:spPr/a:xfrm/a:off', ns)
            if off is None: continue
            text = ''.join(v.text or '' for v in shape.findall('.//a:t', ns)).strip()
            if not text: continue
            x, y = int(off.get('x')), int(off.get('y'))
            if y < 700000: continue
            col = 1 if x > 6000000 else 0
            if text.isdigit() and (x < 1000000 or 6000000 < x < 7000000):
                row = round((y - 859536) / 2670000)
                if 0 <= row <= 3: cards.setdefault((row,col), {})['id'] = int(text)
            elif x > 1800000:
                if text.startswith('Inspirado en'):
                    row = round((y - 1360000) / 2670000); key = 'inspiration'
                elif 'Familia olfativa:' in text or 'Notas de Salida:' in text:
                    row = round((y - 1960000) / 2670000); key = 'details'
                else:
                    row = round((y - 930000) / 2670000); key = 'name'
                    if abs(y - (930000 + row * 2670000)) > 240000: continue
                if 0 <= row <= 3:
                    card = cards.setdefault((row,col), {})
                    if key == 'details': card.setdefault('detail_parts', []).append((y, text)); card['details'] = True
                    else: card[key] = text
        for position, card in sorted(cards.items()):
            if 'id' not in card: continue
            number = card['id']
            if number > 57: continue
            if not all(k in card for k in ('name','inspiration','details')) or number not in niche_photos:
                raise ValueError(f'Ficha de nicho incompleta: página {slide}, posición {position}: {card}')
            img = Image.open(niche_photos[number]); img.thumbnail((540,810))
            img.convert('RGB').save(assets / f'nicho-{number:03}.webp', 'WEBP', quality=80, method=5)
            details_text = ' '.join(text for _, text in sorted(card['detail_parts']))
            if 'Familia olfativa:' not in details_text:
                details_text = 'Familia olfativa: No especificada en el PDF. ' + details_text
            details = re.split(r'(?=Notas de (?:Salida|Corazón|Fondo):)', details_text)
            products.append({'id':f'{number:03}', 'key':f'n-{number:03}', 'section':'Nicho',
                'name':card['name'], 'inspiration':card['inspiration'], 'details':[s.strip() for s in details if s.strip()],
                'range':'Colección nicho', 'image':f'img/nicho-{number:03}.webp'})
niche = [p for p in products if p['section'] == 'Nicho']
if {int(p['id']) for p in niche} != set(range(1,58)): raise ValueError('Faltan números del catálogo de nicho')
(dist / 'catalogo.js').write_text('window.CATALOGO = ' + json.dumps(products, ensure_ascii=False) + ';', encoding='utf-8')
print(f'Catálogo: {len(products)-len(women)-len(niche)} de hombre, {len(women)} de mujer y {len(niche)} de nicho')
