from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import json,re,shutil
root=Path(__file__).parent
source=root/'Live2Smell_mujer_avance_actual.pptx';out=root/'Live2Smell_mujer_numerado_en_progreso.pptx'
rows=json.loads((root/'coincidencias_pdf.json').read_text(encoding='utf8'))
ordered=sorted(rows,key=lambda r:(r['slide'],round((r['y']-1340000)/2670000)*2+(2 if r['x']>7000000 else 1)))
mapping={(r['slide'],round((r['y']-1340000)/2670000)*2+(2 if r['x']>7000000 else 1)):i for i,r in enumerate(ordered,1)}
with ZipFile(source) as z:data={i.filename:z.read(i) for i in z.infolist()}
count=0
for page in range(13,33):
 name=f'ppt/slides/slide{page}.xml';doc=minidom.parseString(data[name])
 for shape in doc.getElementsByTagName('p:sp'):
  ts=shape.getElementsByTagName('a:t'); text=''.join(t.firstChild.data for t in ts if t.firstChild).strip()
  if text not in [f'{n:03}' for n in range(81,89)]:continue
  off=shape.getElementsByTagName('a:off')
  if not off:continue
  x,y=int(off[0].getAttribute('x')),int(off[0].getAttribute('y'))
  idx=round((y-849125)/2670000)*2+(2 if x>3000000 else 1);key=(page,idx)
  if key not in mapping:continue
  ts[0].firstChild.data=f'{mapping[key]:02}';count+=1
 data[name]=doc.toxml(encoding='UTF-8')
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
 for n,v in data.items():z.writestr(n,v)
for folder in [root/'nuevas colonias',root/'borradores pendientes de revision']:
 for p in list(folder.glob('*.png')):
  m=re.match(r'^(\d\d)-(\d\d) (.+)$',p.name)
  if not m:continue
  key=(int(m.group(1)),int(m.group(2)))
  if key not in mapping:continue
  target=p.with_name(f'{mapping[key]:02} {m.group(3)}')
  if target.exists():raise FileExistsError(target)
  p.rename(target)
report=root/'referencias_dudosas.md'
if report.exists():
 text=report.read_text(encoding='utf8')
 for r in ordered:
  page=r['slide'];idx=round((r['y']-1340000)/2670000)*2+(2 if r['x']>7000000 else 1)
  old=f"**Página {page} — {r['reference']}**";new=f"**Nº {mapping[(page,idx)]:02} · página {page} — {r['reference']}**";text=text.replace(old,new)
 report.write_text(text,encoding='utf8')
print('Fichas identificadas:',len(mapping),'numeradas en presentación:',count)
