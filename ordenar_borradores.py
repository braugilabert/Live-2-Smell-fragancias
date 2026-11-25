from pathlib import Path
import shutil
root=Path(__file__).parent
folder=root/'nuevas colonias'
drafts=root/'borradores anteriores'
drafts.mkdir(exist_ok=True)
chosen={}
paths=sorted(folder.glob('*.png'))
for p in paths:
    if not p.name[:3].isdigit() or int(p.name[:3])<5: continue
    k=int(p.name[:3])
    if k not in chosen or ('corregida' in p.name.lower() and 'final' not in chosen[k].name.lower()) or 'corregida final' in p.name.lower(): chosen[k]=p
for p in paths:
    if p not in chosen.values(): shutil.move(str(p), str(drafts/p.name))
print('Versiones seleccionadas:',len(chosen))
