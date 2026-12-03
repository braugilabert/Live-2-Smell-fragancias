from pathlib import Path
from zipfile import ZipFile
import re
root=Path(__file__).parent
original=root/'Live_2_Smell_Colonias_Completado.pptx'
output=root/'Live_2_Smell_difuminado_actualizado.pptx'
files={int(p.name[:3]):p for p in (root/'nuevas colonias').glob('*.png') if re.match(r'^\d{3} ',p.name)}
with ZipFile(original) as a, ZipFile(output) as b:
    assert b.testzip() is None
    assert set(a.namelist())==set(b.namelist())
    for n in a.namelist():
        if not re.fullmatch(r'ppt/media/colonia_\d{3}\.png',n): assert a.read(n)==b.read(n),n
    for k,p in files.items(): assert b.read(f'ppt/media/colonia_{k:03}.png')==p.read_bytes(),p.name
assert len(files)==90
print('ZIP válido; 90 imágenes de la carpeta coinciden con el PPTX; el resto del archivo permanece idéntico.')
