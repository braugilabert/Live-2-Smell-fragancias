from pathlib import Path
from zipfile import ZipFile
from xml.dom import minidom
root=Path(__file__).parent
with ZipFile(root/'Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx') as original, ZipFile(root/'Live_2_Smell_avance_corregido.pptx') as result:
    assert result.testzip() is None
    for i in range(14,38):
        for path in [f'ppt/slides/slide{i}.xml',f'ppt/slides/_rels/slide{i}.xml.rels']:
            assert original.read(path)==result.read(path), path
    for i in range(1,5):
        path=f'ppt/media/image{i}.png'
        assert original.read(path)==result.read(path), path
    a=minidom.parseString(original.read('ppt/slides/slide1.xml'))
    b=minidom.parseString(result.read('ppt/slides/slide1.xml'))
    def examples(doc):
        out={}
        for g in doc.getElementsByTagName('p:grpSp'):
            for blip in g.getElementsByTagName('a:blip'):
                k=blip.getAttribute('r:embed')
                if k in ('rId2','rId3','rId4','rId5'): out[k]=g.toxml()
        return out
    assert examples(a)==examples(b)
    images=[n for n in result.namelist() if n.startswith('ppt/media/colonia_')]
    assert len(images)==90
    print('ZIP correcto; 90 imágenes añadidas; 4 ejemplos originales y páginas 14-37 conservados.')
