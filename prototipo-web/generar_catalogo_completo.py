"""Actualiza ambas copias de la web a partir del PowerPoint final.

Necesita Pillow. Conserva los identificadores y las rutas de imágenes de la web,
pero obtiene los textos y las fotografías del catálogo completo y más reciente.
"""

from collections import Counter
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import os
import posixpath
import re

from PIL import Image, ImageChops, ImageOps, ImageStat


PROJECT = Path(__file__).resolve().parent.parent
PRESENTATION = PROJECT / 'nichos' / 'Live2Smell_Catalogo_Nichos_Completado.pptx'
DESTINATIONS = (PROJECT / 'prototipo-web' / 'dist', PROJECT / 'sitio-publicacion' / 'dist')
NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}
ROW_TOP = 742826
ROW_HEIGHT = 2670048
DETAIL_LABEL = re.compile(r'(?=Notas?\s+de\s+(?:Salida|Coraz[oó]n|Fondo)\s*:)', re.I)


def shape_text(shape):
    return ''.join(t.text or '' for t in shape.findall('.//a:t', NS)).strip()


def slide_parts(archive):
    presentation = ET.fromstring(archive.read('ppt/presentation.xml'))
    relations = ET.fromstring(archive.read('ppt/_rels/presentation.xml.rels'))
    targets = {r.get('Id'): r.get('Target') for r in relations}
    for slide in presentation.findall('.//p:sldId', NS):
        target = targets[slide.get(f"{{{NS['r']}}}id")]
        yield target.lstrip('/') if target.startswith('/') else posixpath.normpath('ppt/' + target)


def slide_relations(archive, slide_path):
    folder, filename = posixpath.split(slide_path)
    rel_path = posixpath.join(folder, '_rels', filename + '.rels')
    relations = ET.fromstring(archive.read(rel_path))
    return {r.get('Id'): posixpath.normpath(posixpath.join(folder, r.get('Target')))
            for r in relations if r.get('Target')}


def split_details(shapes):
    text = ' '.join(shape_text(s) for s in shapes if shape_text(s))
    # El carácter aislado delante de esta etiqueta es un artefacto del documento.
    text = re.sub(r'\\(?=Notas?\s+de\s+)', '', text, flags=re.I)
    return [re.sub(r'\s+', ' ', part).strip() for part in DETAIL_LABEL.split(text)
            if part.strip()]


def extract_catalog(archive):
    products, images = [], {}
    section = 'Hombre'
    last_number = None
    current_range = None

    for page, slide_path in enumerate(slide_parts(archive), 1):
        xml = ET.fromstring(archive.read(slide_path))
        relations = slide_relations(archive, slide_path)
        headers = [re.sub(r'\s+', ' ', shape_text(s)).upper()
                   for s in xml.findall('.//p:sp', NS)]
        if 'NICHOS' in headers:
            section = 'Nicho'
            current_range = 'Colección nicho'
        else:
            for heading, label in (('GAMA MEDIA', 'Gama media'),
                                   ('GAMA ALTA', 'Gama alta'),
                                   ('GAMA PREMIUM', 'Gama premium')):
                if heading in headers:
                    current_range = label
                    break

        cards, photo_groups = {}, []
        for shape in xml.findall('.//p:spTree/*', NS):
            is_group = shape.tag.endswith('}grpSp')
            prefix = './p:grpSpPr/a:xfrm/' if is_group else './p:spPr/a:xfrm/'
            offset, size = shape.find(prefix + 'a:off', NS), shape.find(prefix + 'a:ext', NS)
            if offset is None or size is None:
                continue
            x, y = int(offset.get('x')), int(offset.get('y'))
            width, height = int(size.get('cx')), int(size.get('cy'))
            if is_group:
                if 1700000 < width < 2600000 and height > 2000000:
                    targets = [relations.get(blip.get(f"{{{NS['r']}}}embed"), '')
                               for blip in shape.findall('.//a:blip', NS)]
                    targets = [t for t in targets if t.lower().endswith(('.png', '.jpg', '.jpeg'))]
                    if targets:
                        photo_groups.append((x, y, targets))
                continue

            text = shape_text(shape)
            if not text or y < 700000:
                continue
            if text.isdigit() and (x < 1000000 or 6000000 < x < 7000000):
                row, col = round((y - 859536) / ROW_HEIGHT), int(x >= 6000000)
                if 0 <= row <= 3:
                    cards.setdefault((row, col), {})['id'] = int(text)
            elif x > 1800000:
                row, col = (y - ROW_TOP) // ROW_HEIGHT, int(x >= 6000000)
                if 0 <= row <= 3:
                    cards.setdefault((row, col), {}).setdefault('text', []).append((y, x, shape))

        cards = [(position, card) for position, card in sorted(cards.items()) if 'id' in card]
        if not cards:
            continue
        # Las páginas finales son plantillas vacías, no fichas para la web.
        real_cards = []
        for position, card in cards:
            text = sorted(card.get('text', []), key=lambda item: (item[0], item[1]))
            if text and shape_text(text[0][2]).upper().startswith('NOMBRE L2S'):
                continue
            real_cards.append((position, card, text))
        if not real_cards:
            continue

        first_number = real_cards[0][1]['id']
        if section == 'Hombre' and first_number == 1 and last_number is not None and last_number >= 90:
            section = 'Mujer'
        for (row, col), card, text in real_cards:
            if len(text) < 3 or not current_range:
                raise ValueError(f'Ficha incompleta en página {page}, posición {(row, col)}')
            number = card['id']
            matches = [g for g in photo_groups if int(g[0] >= 6000000) == col
                       and abs(g[1] - (750000 + row * ROW_HEIGHT)) < 400000]
            if len(matches) != 1 or len(matches[0][2]) != 1:
                raise ValueError(f'Imagen ambigua o ausente en página {page}, número {number}')
            prefix = {'Hombre': 'h', 'Mujer': 'm', 'Nicho': 'n'}[section]
            key = f'{prefix}-{number:03}'
            if key in images:
                raise ValueError(f'Número duplicado en {section}: {number}')
            filename = (f'{number:03}.webp' if section == 'Hombre'
                        else f'{"mujer" if section == "Mujer" else "nicho"}-{number:03}.webp')
            images[key] = matches[0][2][0]
            products.append({
                'id': f'{number:03}', 'key': key, 'section': section,
                'name': shape_text(text[0][2]), 'inspiration': shape_text(text[1][2]),
                'details': split_details([item[2] for item in text[2:]]),
                'range': current_range, 'image': f'img/{filename}',
            })
            if not products[-1]['details']:
                raise ValueError(f'Notas ausentes en {key}, página {page}')
            last_number = number
    return products, images


def replace_if_different(path, content):
    if path.exists() and path.read_bytes() == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.actualizando')
    temporary.write_bytes(content)
    os.replace(temporary, path)
    return True


def same_picture_at_better_resolution(existing, rendered):
    """Reutiliza una foto web nítida solo si coincide con la versión del PPT.

    La comparación incluye la esquina del frasco de referencia para conservar
    sus cambios de difuminado aunque afecten a una zona pequeña de la imagen.
    """
    if not existing.exists():
        return False
    try:
        with Image.open(existing) as old_image:
            old = ImageOps.exif_transpose(old_image).convert('RGB')
        with Image.open(BytesIO(rendered)) as new_image:
            new = new_image.convert('RGB')
        if old.width < new.width or old.height < new.height:
            return False
        if abs(old.width / old.height - new.width / new.height) > 0.003:
            return False
        old = old.resize(new.size, Image.Resampling.LANCZOS)
        width, height = new.size

        def rms(box):
            delta = ImageChops.difference(old.crop(box), new.crop(box))
            return sum(ImageStat.Stat(delta).rms) / 3

        return (rms((0, 0, width, height)) < 4.2
                and rms((width // 2, 0, width, height // 3)) < 3.75
                and rms((3 * width // 4, 0, width, height // 4)) < 4.25)
    except (OSError, ValueError):
        return False


def main():
    for destination in DESTINATIONS:
        if not (destination / 'index.html').is_file():
            raise FileNotFoundError(f'No se encuentra la web: {destination}')
    changed = Counter()
    with ZipFile(PRESENTATION) as archive:
        products, images = extract_catalog(archive)
        counts = Counter(p['section'] for p in products)
        if counts != {'Hombre': 94, 'Mujer': 156, 'Nicho': 57}:
            raise ValueError(f'El contenido del catálogo ha cambiado; revisar: {dict(counts)}')
        for index, product in enumerate(products, 1):
            source = archive.read(images[product['key']])
            with Image.open(BytesIO(source)) as source_image:
                image = ImageOps.exif_transpose(source_image).convert('RGB')
                image.thumbnail((540, 810), Image.Resampling.LANCZOS)
                buffer = BytesIO()
                image.save(buffer, 'WEBP', quality=80, method=5)
            content = buffer.getvalue()
            # Algunos PPT comprimen las fotos. Si la web ya tiene la misma foto
            # en más resolución, mantenerla evita perder detalle al regenerar.
            for destination in DESTINATIONS:
                previous = destination / product['image']
                if same_picture_at_better_resolution(previous, content):
                    content = previous.read_bytes()
                    break
            for destination in DESTINATIONS:
                if replace_if_different(destination / product['image'], content):
                    changed['imagenes'] += 1
            if index % 50 == 0:
                print(f'Imágenes revisadas: {index}/{len(products)}', flush=True)
    catalog = ('window.CATALOGO = ' + json.dumps(products, ensure_ascii=False) + ';').encode('utf-8')
    for destination in DESTINATIONS:
        replace_if_different(destination / 'catalogo.js', catalog)
    print(f"Catálogo actualizado: {counts['Hombre']} hombre, {counts['Mujer']} mujer, "
          f"{counts['Nicho']} nicho; {changed['imagenes']} imágenes actualizadas entre las dos copias.")


if __name__ == '__main__':
    main()
