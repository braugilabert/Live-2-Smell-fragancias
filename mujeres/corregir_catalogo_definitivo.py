from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import os, re

root = Path(__file__).parent
catalog = root / 'Live2Smell_Catalogo_Completado.pptx'
temporary = root / 'catalogo_actualizacion.tmp'

# Las dos primeras fichas proceden de las entradas 552 y 584 del PDF facilitado.
# Pure XS: https://www.dublinandcorkdutyfree.ie/eau-de-parfum/pure-xs-for-her-eau-de-parfum-50ml/355697.html
# Agua Drop: https://perfumeview.com/es/perfumes/loewe-agua-drop
notes = {
    (28, 2, 0): ['Floral frutal', 'casis, ciclamen y mandarina', 'violeta, grosellas negras y pera', 'almizcle, vainilla de Madagascar y sándalo'],
    (28, 3, 1): ['Floral frutal', 'flor del peral y grosellas negras', 'peonía y flor de azahar del naranjo', 'vainilla de Madagascar, ambroxan y Amberwood'],
    (28, 4, 1): ['Ámbar floral', 'bergamota y cidra', 'flor de naranjo y jazmín', 'ámbar y ambroxan'],
    (29, 2, 0): ['Oriental floral para mujeres', 'mandarina verde, jazmín de agua y flor de jengibre', 'vainilla y sal', 'ámbar gris, madera de cachemira y sándalo'],
    (29, 2, 1): ['Oriental floral', 'ylang-ylang', 'vainilla y palomitas de maíz', 'sándalo y semilla de ambreta'],
}
changes = {'headers': 0, 'names': 0, 'notes': 0}

def text_of(shape):
    return ''.join(t.firstChild.data for t in shape.getElementsByTagName('a:t') if t.firstChild).strip()

def autofit(body, doc):
    for n in list(body.childNodes):
        if n.nodeType == n.ELEMENT_NODE and n.tagName in ('a:spAutoFit', 'a:noAutofit', 'a:normAutofit'):
            body.removeChild(n)
    body.appendChild(doc.createElement('a:normAutofit'))

def set_notes(shape, values, doc):
    body = shape.getElementsByTagName('p:txBody')[0]
    index = 0
    for para in list(body.childNodes):
        if para.nodeType != para.ELEMENT_NODE or para.tagName != 'a:p':
            continue
        runs = [n for n in para.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == 'a:r']
        if not runs:
            body.removeChild(para)
            continue
        if index >= 4:
            raise ValueError('Más de cuatro párrafos de notas')
        label = runs[0]
        text = label.getElementsByTagName('a:t')[0]
        text.firstChild.data = text.firstChild.data.rstrip() + ' '
        text.setAttribute('xml:space', 'preserve')
        for extra in runs[1:]: para.removeChild(extra)
        run = label.cloneNode(True)
        prop = run.getElementsByTagName('a:rPr')[0]
        prop.setAttribute('b', 'false')
        for font in prop.getElementsByTagName('a:latin') + prop.getElementsByTagName('a:ea') + prop.getElementsByTagName('a:cs') + prop.getElementsByTagName('a:sym'):
            font.setAttribute('typeface', 'Montserrat')
        target = run.getElementsByTagName('a:t')[0]
        target.firstChild.data = values[index] + '.'
        target.removeAttribute('xml:space')
        para.appendChild(run)
        index += 1
    if index != 4: raise ValueError('No se han encontrado cuatro campos')
    autofit(body.getElementsByTagName('a:bodyPr')[0], doc)

with ZipFile(catalog) as src, ZipFile(temporary, 'w', compression=ZIP_DEFLATED, allowZip64=True) as dst:
    for item in src.infolist():
        data = src.read(item.filename)
        match = re.fullmatch(r'ppt/slides/slide(\d+)\.xml', item.filename)
        if match and 13 <= int(match.group(1)) <= 32:
            page = int(match.group(1))
            doc = minidom.parseString(data)
            for shape in doc.getElementsByTagName('p:sp'):
                value = text_of(shape)
                prop = shape.getElementsByTagName('p:spPr')
                bod = shape.getElementsByTagName('a:bodyPr')
                if not value or not prop or not bod: continue
                off = prop[0].getElementsByTagName('a:off')
                ext = prop[0].getElementsByTagName('a:ext')
                if not off or not ext: continue
                x, y = int(off[0].getAttribute('x')), int(off[0].getAttribute('y'))
                body = bod[0]
                if re.fullmatch(r'MUJER(?:\s+GAMA\s+(?:MEDIA|ALTA|PREMIUM))?', value, re.I) and y < 700000:
                    off[0].setAttribute('x', '1000000'); off[0].setAttribute('y', '140000')
                    ext[0].setAttribute('cx', '10420600'); ext[0].setAttribute('cy', '570000')
                    body.setAttribute('wrap', 'none'); body.setAttribute('anchor', 'ctr'); autofit(body, doc)
                    for p in shape.getElementsByTagName('a:pPr'): p.setAttribute('algn', 'ctr')
                    changes['headers'] += 1
                row = round((y - 930000) / 2670000)
                if x > 2000000 and 0 <= row <= 3 and abs(y - (930000 + row * 2670000)) < 220000 and not re.search(r'inspirad|familia|notas|perfume exclusivo', value, re.I):
                    right = 12100000 if x > 7000000 else 6000000
                    if x < right:
                        ext[0].setAttribute('cx', str(right - x)); body.setAttribute('wrap', 'none'); autofit(body, doc)
                        for br in list(shape.getElementsByTagName('a:br')): br.parentNode.removeChild(br)
                        for rpr in shape.getElementsByTagName('a:rPr'):
                            if rpr.hasAttribute('sz') and len(value) > 27:
                                rpr.setAttribute('sz', str(min(int(rpr.getAttribute('sz')), 1500 if len(value) > 35 else 1600)))
                        changes['names'] += 1
                if re.search('familia olfativa', value, re.I):
                    row = round((y - 1960000) / 2670000) + 1
                    key = (page, row, 1 if x > 7000000 else 0)
                    if key in notes:
                        set_notes(shape, notes[key], doc); changes['notes'] += 1
            data = doc.toxml(encoding='UTF-8')
        dst.writestr(item, data)

if changes['notes'] != 5 or changes['headers'] != 20:
    raise ValueError(f'No se aplicaron todas las correcciones: {changes}')
with ZipFile(temporary) as check:
    if check.testzip() is not None: raise ValueError('Error de integridad del PowerPoint')
os.replace(temporary, catalog)
print(changes)
