from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import re

root = Path(__file__).parent
source = root / 'Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx'
output = root / 'Live_2_Smell_avance_corregido.pptx'
folder = root / 'nuevas colonias'
images = {}
for p in sorted(folder.glob('*.png')):
    if re.match(r'^\d{3} ', p.name) and int(p.name[:3]) >= 5:
        number = int(p.name[:3])
        if number not in images or ('corregida' in p.name.lower() and 'final' not in images[number].name.lower()) or 'corregida final' in p.name.lower():
            images[number] = p

with ZipFile(source) as src:
    files = {i.filename: src.read(i) for i in src.infolist()}

placed = []
for slide_num in range(1, 14):
    slide_path = f'ppt/slides/slide{slide_num}.xml'
    rel_path = f'ppt/slides/_rels/slide{slide_num}.xml.rels'
    doc = minidom.parseString(files[slide_path])
    rels = minidom.parseString(files[rel_path])
    changed = False
    for shape in list(doc.getElementsByTagName('p:sp')):
        text = ''.join(t.firstChild.data for t in shape.getElementsByTagName('a:t') if t.firstChild)
        if 'AÑADE TU FOTO' not in text or shape.parentNode.tagName != 'p:grpSp':
            continue
        group = shape.parentNode
        prop = next((n for n in group.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == 'p:grpSpPr'), None)
        if not prop:
            continue
        off = prop.getElementsByTagName('a:off')[0]
        x, y = int(off.getAttribute('x')), int(off.getAttribute('y'))
        row = round((y - 759333) / 2670000)
        number = (slide_num - 1) * 8 + row * 2 + (2 if x > 3000000 else 1)
        if number not in images:
            continue
        blips = group.getElementsByTagName('a:blip')
        if not blips:
            background = next(n for n in group.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == 'p:sp')
            sppr = background.getElementsByTagName('p:spPr')[0]
            solid = sppr.getElementsByTagName('a:solidFill')[0]
            a_ns = 'http://schemas.openxmlformats.org/drawingml/2006/main'
            r_ns = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
            replacement = doc.createElementNS(a_ns, 'a:blipFill')
            replacement.setAttribute('xmlns:a', a_ns)
            blip = doc.createElementNS(a_ns, 'a:blip')
            blip.setAttribute('xmlns:r', r_ns)
            replacement.appendChild(blip)
            stretch = doc.createElementNS(a_ns, 'a:stretch')
            fill_rect = doc.createElementNS(a_ns, 'a:fillRect')
            stretch.appendChild(fill_rect)
            replacement.appendChild(stretch)
            sppr.replaceChild(replacement, solid)
            blips = [blip]
        if len(blips) != 1:
            raise ValueError(f'Ficha {number}: {len(blips)} imágenes en el marco')
        blips[0].setAttribute('r:embed', f'rIdGenerated{number:03}')
        fill = group.getElementsByTagName('a:fillRect')[0]
        for key, value in {'l':'0', 'r':'0', 't':'-7000', 'b':'-7000'}.items():
            fill.setAttribute(key, value)
        group.removeChild(shape)
        rel = rels.createElementNS('http://schemas.openxmlformats.org/package/2006/relationships', 'Relationship')
        rel.setAttribute('Id', f'rIdGenerated{number:03}')
        rel.setAttribute('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
        rel.setAttribute('Target', f'../media/colonia_{number:03}.png')
        rels.documentElement.appendChild(rel)
        files[f'ppt/media/colonia_{number:03}.png'] = images[number].read_bytes()
        placed.append(number)
        changed = True
    if changed:
        files[slide_path] = doc.toxml(encoding='UTF-8')
        files[rel_path] = rels.toxml(encoding='UTF-8')

if set(placed) != set(images):
    raise ValueError(f'Imágenes sin colocar: {sorted(set(images)-set(placed))}')
with ZipFile(output, 'w', compression=ZIP_DEFLATED) as dst:
    for name, data in files.items():
        dst.writestr(name, data)
print(f'{len(placed)} imágenes colocadas: {sorted(placed)}')
print(output)
