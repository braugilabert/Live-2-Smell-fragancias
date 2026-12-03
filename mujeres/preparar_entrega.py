from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import os, re, shutil

root = Path(__file__).parent
folder = root / 'nuevas colonias'
catalog = root / 'Live2Smell_Catalogo_Completado.pptx'
temp = root / 'catalogo_entrega.tmp'
new_images = {
    'ppt/media/image163.png': folder / '_revision_0.png',
    'ppt/media/image269.png': folder / '_revision_1.png',
    'ppt/media/image270.png': folder / '_revision_2.png',
    'ppt/media/image279.png': folder / '_revision_3.png',
}
intocable = folder / '155 Intocable Live 2 Smell.png'
assert all(p.is_file() for p in list(new_images.values()) + [intocable])
count = {'notes': 0, 'removed_empty': 0, 'intocable': 0, 'numbering': 0, 'references': 0}

def content(shape):
    return ''.join(t.firstChild.data for t in shape.getElementsByTagName('a:t') if t.firstChild).strip()

with ZipFile(catalog) as src, ZipFile(temp, 'w', compression=ZIP_DEFLATED, allowZip64=True) as dst:
    for item in src.infolist():
        data = new_images[item.filename].read_bytes() if item.filename in new_images else src.read(item.filename)
        m = re.fullmatch(r'ppt/slides/slide(\d+)\.xml', item.filename)
        if m and 13 <= int(m.group(1)) <= 32:
            slide = int(m.group(1)); doc = minidom.parseString(data)
            for shape in doc.getElementsByTagName('p:sp'):
                t = content(shape); sp = shape.getElementsByTagName('p:spPr'); tx = shape.getElementsByTagName('p:txBody')
                if not t or not sp or not tx: continue
                off = sp[0].getElementsByTagName('a:off'); ext = sp[0].getElementsByTagName('a:ext')
                if not off or not ext: continue
                x, y = int(off[0].getAttribute('x')), int(off[0].getAttribute('y'))
                if slide == 32 and 6000000 < y < 6800000 and x < 1000000 and t == '085':
                    shape.getElementsByTagName('a:t')[0].firstChild.data = '155'; count['numbering'] += 1
                if slide == 32 and 6000000 < y < 6800000 and 6000000 < x < 7000000 and t == '155':
                    shape.getElementsByTagName('a:t')[0].firstChild.data = '156'; count['numbering'] += 1
                if slide == 32 and 7000000 < y < 8500000 and x < 4000000 and 'Familia olfativa' in t:
                    body = tx[0]; paras = [n for n in body.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == 'a:p']
                    para = paras[0]
                    for other in paras[1:]: body.removeChild(other)
                    runs = [n for n in para.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == 'a:r']
                    for extra in runs[1:]: para.removeChild(extra)
                    runs[0].getElementsByTagName('a:t')[0].firstChild.data = 'Notas olfativas pendientes de confirmar.'
                    count['intocable'] += 1
                    t = content(shape)
                if 'Familia olfativa' in t:
                    body = tx[0]
                    for para in list(body.childNodes):
                        if para.nodeType == para.ELEMENT_NODE and para.tagName == 'a:p' and not ''.join(n.firstChild.data for n in para.getElementsByTagName('a:t') if n.firstChild).strip():
                            body.removeChild(para); count['removed_empty'] += 1
                    # Preserve the cell and use its available height up to the next row.
                    row = max(0, min(3, round((y - 1960000) / 2670000)))
                    limit = (930000 + (row + 1) * 2670000 - 120000) if row < 3 else 11390000
                    if limit > y + 700000: ext[0].setAttribute('cy', str(limit - y))
                    right = 12100000 if x > 7000000 else 6000000
                    if x < right: ext[0].setAttribute('cx', str(right - x))
                    for pp in shape.getElementsByTagName('a:pPr'):
                        spacing = pp.getElementsByTagName('a:spcPts')
                        if spacing and int(spacing[0].getAttribute('val') or '0') > 1050: spacing[0].setAttribute('val', '1050')
                    for rp in shape.getElementsByTagName('a:rPr'):
                        if rp.hasAttribute('sz') and int(rp.getAttribute('sz')) < 850: rp.setAttribute('sz', '850')
                    count['notes'] += 1
                elif t.lower().startswith('inspirado en') and 13 <= slide <= 32:
                    right = 12100000 if x > 7000000 else 6000000
                    if x < right: ext[0].setAttribute('cx', str(right - x))
                    count['references'] += 1
            if slide == 32:
                for group in doc.getElementsByTagName('p:grpSp'):
                    props = [n for n in group.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == 'p:grpSpPr']
                    if not props: continue
                    offsets = props[0].getElementsByTagName('a:off')
                    if not offsets: continue
                    x, y = int(offsets[0].getAttribute('x')), int(offsets[0].getAttribute('y'))
                    if x < 1000000 and 6000000 < y < 6500000:
                        blips = group.getElementsByTagName('a:blip')
                        if len(blips) != 1 or blips[0].getAttribute('r:embed') != 'rId14': raise ValueError('Imagen INTOCABLE no localizada')
                        for rect in group.getElementsByTagName('a:fillRect'):
                            for k, v in {'l':'0','r':'0','t':'-7000','b':'-7000'}.items(): rect.setAttribute(k, v)
            data = doc.toxml(encoding='UTF-8')
        if item.filename == 'ppt/slides/_rels/slide32.xml.rels':
            rel = minidom.parseString(data)
            matches = [r for r in rel.getElementsByTagName('Relationship') if r.getAttribute('Id') == 'rId14']
            if len(matches) != 1: raise ValueError('Relación de imagen INTOCABLE no localizada')
            matches[0].setAttribute('Target', '../media/intocable_l2s.png'); data = rel.toxml(encoding='UTF-8')
        dst.writestr(item, data)
    dst.writestr('ppt/media/intocable_l2s.png', intocable.read_bytes())
if count['intocable'] != 1 or count['numbering'] != 2 or count['notes'] < 155:
    raise ValueError(f'No se completaron las modificaciones previstas: {count}')
with ZipFile(temp) as z:
    if z.testzip() is not None: raise ValueError('El archivo generado no ha superado la comprobación ZIP')
os.replace(temp, catalog)
for num, target in enumerate(['09 Gucci Guilty Intense Pour Femme.png', '114 Libre Yves Saint Laurent for Woman.png', '115 Libre Intense Yves Saint Laurent.png', '124 Devotion Intense de Dolce&Gabbana.png']):
    shutil.copyfile(folder / f'_revision_{num}.png', folder / target)
    (folder / f'_revision_{num}.png').unlink()
aura = next(p for p in folder.glob('155 *.png') if 'aura' in p.name.lower())
aura.rename(aura.with_name('156' + aura.name[3:]))
print(count)
