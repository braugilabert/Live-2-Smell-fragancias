from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re, shutil

root=Path(__file__).parent
folder=root/'nuevas colonias'
staging=root/'revision difuminado'
backup=root/'versiones antes de difuminar'
source=root/'Live_2_Smell_Colonias_Completado.pptx'
output=root/'Live_2_Smell_difuminado_actualizado.pptx'
files={int(p.name[:3]):p for p in folder.glob('*.png') if re.match(r'^\d{3} ',p.name)}
edits={int(p.stem):p for p in staging.glob('*.png') if p.stem.isdigit()}
if len(files)!=90 or not set(edits).issubset(files):
    raise ValueError(f'Hay {len(files)} originales y {len(edits)} imágenes revisadas.')
with ZipFile(source) as z:
    data={i.filename:z.read(i) for i in z.infolist()}
for n,p in edits.items():
    key=f'ppt/media/colonia_{n:03}.png'
    if key not in data: raise ValueError(f'No existe imagen {n} en el PPTX')
    data[key]=p.read_bytes()
with ZipFile(output,'w',compression=ZIP_DEFLATED) as z:
    for name,value in data.items(): z.writestr(name,value)
with ZipFile(output) as z:
    if z.testzip() is not None: raise ValueError('Error de integridad ZIP')
backup.mkdir(exist_ok=True)
for n in edits:
    p=files[n]
    old=backup/p.name
    if not old.exists(): shutil.copy2(p,old)
    if p.read_bytes() != edits[n].read_bytes():
        shutil.copyfile(edits[n],p)
print(f'Actualizadas {len(edits)} de {len(files)} imágenes; presentación: {output}')
