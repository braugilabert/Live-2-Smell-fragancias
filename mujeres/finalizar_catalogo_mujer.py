from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import json
import re

root = Path(__file__).parent
source = root / 'Live2Smell_mujer_avance_notas_completas.pptx'
destination = root / 'Live2Smell_Catalogo_Completado.pptx'
references = json.loads((root / 'coincidencias_pdf.json').read_text(encoding='utf-8'))
references.sort(key=lambda z: (z['slide'], round((z['y'] - 1340000) / 2670000) * 2 + (2 if z['x'] > 7000000 else 1)))
positions = {}
for number, item in enumerate(references, 1):
    if 18 <= item['slide'] <= 32:
        position = round((item['y'] - 1340000) / 2670000) * 2 + (2 if item['x'] > 7000000 else 1)
        positions[(item['slide'], position)] = number

assets = {}
for path in (root / 'nuevas colonias').glob('*.png'):
    match = re.match(r'^(\d+) ', path.name)
    if match:
        number = int(match.group(1))
        if number in positions.values():
            if number in assets:
                raise ValueError(f'Imagen duplicada para {number}: {assets[number]}, {path}')
            assets[number] = path
missing = set(positions.values()) - set(assets)
if missing:
    raise ValueError(f'Faltan imágenes: {sorted(missing)}')

with ZipFile(source) as archive:
    data = {item.filename: archive.read(item) for item in archive.infolist()}
placed = set()
for slide in range(18, 33):
    slide_name = f'ppt/slides/slide{slide}.xml'
    rels_name = f'ppt/slides/_rels/slide{slide}.xml.rels'
    doc = minidom.parseString(data[slide_name])
    rels = minidom.parseString(data[rels_name])
    for group in doc.getElementsByTagName('p:grpSp'):
        props = [c for c in group.childNodes if c.nodeType == c.ELEMENT_NODE and c.tagName == 'p:grpSpPr']
        blips = [v for v in group.getElementsByTagName('a:blip') if v.getAttribute('r:embed') == 'rId8']
        if not props or len(blips) != 1:
            continue
        off = props[0].getElementsByTagName('a:off')[0]
        x, y = int(off.getAttribute('x')), int(off.getAttribute('y'))
        position = round((y - 764505) / 2670000) * 2 + (2 if x > 3000000 else 1)
        number = positions.get((slide, position))
        if number is None:
            continue
        if number in placed:
            raise ValueError(f'Posición duplicada {number}')
        rid = f'rIdMujerFinal_{number}'
        blips[0].setAttribute('r:embed', rid)
        fill = group.getElementsByTagName('a:fillRect')[0]
        for key, value in {'l': '0', 'r': '0', 't': '-7000', 'b': '-7000'}.items():
            fill.setAttribute(key, value)
        rel = rels.createElementNS('http://schemas.openxmlformats.org/package/2006/relationships', 'Relationship')
        rel.setAttribute('Id', rid)
        rel.setAttribute('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
        rel.setAttribute('Target', f'../media/mujer_final_{number}.png')
        rels.documentElement.appendChild(rel)
        data[f'ppt/media/mujer_final_{number}.png'] = assets[number].read_bytes()
        placed.add(number)
    data[slide_name] = doc.toxml(encoding='UTF-8')
    data[rels_name] = rels.toxml(encoding='UTF-8')
if placed != set(positions.values()):
    raise ValueError(f'No se han colocado: {sorted(set(positions.values()) - placed)}')
with ZipFile(destination, 'w', compression=ZIP_DEFLATED) as archive:
    for name, value in data.items():
        archive.writestr(name, value)
print(f'Insertadas {len(placed)} imágenes: {destination}')
