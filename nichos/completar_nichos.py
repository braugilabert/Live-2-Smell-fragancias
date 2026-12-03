from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import json,re

root=Path(__file__).parent
rows=json.loads((root/'coincidencias_nicho.json').read_text(encoding='utf8'))
assets={}
for p in (root/'imagenes revisadas').glob('*.png'):
 m=re.match(r'^(\d+) ',p.name)
 if m:assets[int(m.group(1))]=p
labels=re.compile(r'(?:las?\s+)?notas?\s+(?:de\s+)?(salida|cabeza|coraz[oó]n|fondo)\s*(?:son|es|:)?\s*',re.I)
def values(body):
 markers=list(labels.finditer(body));fam=re.search(r'(?:familia olfativa|tipo de fragancia)\s*:?\s*(.+?)(?=(?:las?\s+)?notas?\s+(?:de\s+)?(?:salida|cabeza))',body,re.I)
 if not fam or len(markers)!=3:return None
 out=[fam.group(1).strip(' .;:-')]
 for i,m in enumerate(markers):out.append(body[m.end():markers[i+1].start() if i<2 else len(body)].strip(' .;:-'))
 out=[re.sub(r'\.B5\s*$', '',v,flags=re.I).strip(' .;:-') for v in out]
 if re.fullmatch(r'para (?:hombres(?: y mujeres)?|mujeres)',out[0],re.I):out[0]='No especificada en el PDF'
 return out if all(out) and max(map(len,out))<330 else None
def set_notes(doc,s,vals):
 tb=s.getElementsByTagName('p:txBody')[0];idx=0
 for para in list(tb.childNodes):
  if para.nodeType!=para.ELEMENT_NODE or para.tagName!='a:p':continue
  runs=[n for n in para.childNodes if n.nodeType==n.ELEMENT_NODE and n.tagName=='a:r']
  if not runs:tb.removeChild(para);continue
  if idx>=4:continue
  base=runs[0];tt=base.getElementsByTagName('a:t')[0];label=tt.firstChild.data.split(':')[0]+': ';tt.firstChild.data=label;tt.setAttribute('xml:space','preserve')
  for r in runs[1:]:para.removeChild(r)
  r=base.cloneNode(True);prop=r.getElementsByTagName('a:rPr')[0];prop.setAttribute('b','false')
  for tag in ('a:latin','a:ea','a:cs','a:sym'):
   for font in prop.getElementsByTagName(tag):font.setAttribute('typeface','Montserrat')
  target=r.getElementsByTagName('a:t')[0];target.firstChild.data=vals[idx]+'.';target.removeAttribute('xml:space');para.appendChild(r);idx+=1
 if idx!=4:raise ValueError('Faltan apartados')
 body=tb.getElementsByTagName('a:bodyPr')[0]
 for n in list(body.childNodes):
  if n.nodeType==n.ELEMENT_NODE and n.tagName in ('a:spAutoFit','a:noAutofit','a:normAutofit'):body.removeChild(n)
 body.appendChild(doc.createElement('a:normAutofit'))

overrides={
13:['Amaderada acuática','pimienta rosa y sal','bálsamo de abeto, algas y notas marinas','oud, ámbar, ámbar gris, styrax y almizcle'],
15:['Amaderada chipre; nota principal: pachulí','no publicada por Dior','no publicada por Dior','no publicada por Dior'],
21:['Oriental floral','clavo','rosa de Damasco','madera de oud'],
11:['Cuero','lavanda y esclarea','cuero, almendra amarga, vainilla y raíz de lirio','cuero, haba tonka, cachemira, maderas blancas y ámbar'],
16:['Ámbar vainilla','notas florales','rosa y café','vainilla, almizcle blanco y ámbar'],
17:['Oriental amaderada','azafrán y bergamota','madera de oud y rosa de Bulgaria','haba tonka, caña de azúcar, ámbar, almizcle blanco y musgo de roble'],
30:['Familia no especificada en el PDF','naranja brasileña, limón siciliano, bergamota de Calabria y jengibre','melón, pera, manzana verde, canela, cardamomo y clavos','almizcle blanco, ámbar, vainilla de Madagascar y notas amaderadas'],
31:['Cítrica gourmand','lavanda, bergamota y limón','miel, canela, cachemira y jazmín sambac','hojas de tabaco, vainilla y haba tonka'],
32:['Aromática verde','menta, limón, albahaca y tomillo','grosellas negras, romero, lavanda y jazmín','almizcle y verbena'],
37:['Oriental','limón, bergamota y lima','rosa de mayo, jazmín de Grasse, ylang-ylang e higo','canela, azafrán, pachulí, musgo de roble, sándalo, oud, benjuí, lirio, abedul, ámbar gris y almizcle'],
39:['Chipre floral','bergamota','ylang-ylang, jazmín y rosa de Mai','benjuí, musgo de roble, clavos de olor, iris, canela, vainilla, ládano, ámbar, jengibre, pachulí, madera de amyris, styrax, vetiver y cedro'],
43:['Cuero','bergamota, cardamomo y azafrán','comino y geranio','oud, cuero, almizcle, pachulí, haba tonka y vetiver'],
45:['Oriental','lichi, pera, bergamota, pimienta rosa y pomelo','rosa turca, madera de oud e incienso','vainilla, ámbar, notas amaderadas, almizcle, vetiver y Evernil'],
46:['Oriental vainilla','canela, flor de azahar del naranjo, cardamomo y bergamota','vainilla Bourbon y elemí','praliné, almizcle, ambroxan, madera de gaiac, haba tonka y almendras acarameladas'],
49:['Oriental vainilla','orquídea de vainilla y jazmín','azúcar moreno y haba tonka','ámbar, Amberwood, almizcle y pachulí'],
50:['Floral frutal gourmand','pistacho, helado, bergamota, avellana, ron y cardamomo','lirio de los valles, pera, jazmín, peonía, geranio, melocotón blanco y frambuesa','crema batida, malvavisco, algodón de azúcar, haba tonka, loukhoum, sándalo, cacao y cedro'],
52:['Floral frutal','lichi, grosellas negras, manzana roja y limón italiano','violeta, rosa y jazmín sambac','azúcar, absoluto de vainilla, almizcle, ámbar, sándalo y cedro'],
53:['Floral frutal','pera, avellana e incienso de olíbano','osmanto, rosa, azafrán y jazmín sambac','sándalo, vainilla, Akigalawood, ámbar gris y ládano'],
55:['Amaderada aromática','cardamomo, iris, violeta y ambrox','sándalo australiano, papiro y cedro','notas especiadas, cuero y almizcle'],
56:['Cuero','maracuyá, notas afrutadas, azafrán y rosa turca','madera de oud, benjuí y hojas de pachulí de Indonesia','cuero, Akigalawood, ámbar, vainilla y ládano'],
57:['Aromática amaderada','albahaca tailandesa y pimienta timut','Akigalawood y vetiver','ambroxan y pachulí'],
}
reasons={
4:'El PowerPoint indica solo «Creed Aventus», mientras que el PDF distingue Aventus de hombre y Aventus de mujer. Se han usado las notas de mujer por la coincidencia del texto, pero hay que confirmar la variante y el frasco ilustrado.',
5:'El PDF enumera las notas, pero no especifica una familia olfativa para Absolut Aventus.',
13:'Se ha utilizado la distribución publicada para Oud Minérale de 2023; el PowerPoint no especifica versión. Fuente: https://fragrancesdb.com/perfumes/tom-ford-oud-minerale-edp',
15:'Dior identifica el pachulí como nota principal, pero no publica una pirámide por fases. Los apartados sin datos se indican como no publicados. Fuente: https://www.dior.com/fr_fr/beauty/products/patchouli-elixir-precieux-Y0997037.html',
21:'Se ha interpretado como Velvet Rose & Oud y usado la pirámide de Jo Malone: https://www.jomalone.co.uk/product/18625/22688/fragrances/the-collections/cologne-intense-collection/velvet-rose-oud/',
28:'El PDF enumera las notas, pero no especifica una familia olfativa para Tempest 2023.',
30:'El PDF facilita las tres fases, pero no identifica una familia olfativa concreta para Erba Pura Gold.',
32:'El PowerPoint dice «Torino» sin variante; se han utilizado provisionalmente las notas de Torino 21 del PDF.',
43:'El PDF no separa las fases; se ha usado la distribución de Nose Paris: https://noseparis.com/en/african-leather',
49:'El PowerPoint indica «Vanilla de Kayali» sin número; se ha utilizado provisionalmente Vanilla | 28 del PDF.',
55:'El PowerPoint indica «Le Labo de Santal» sin número; se ha elegido Santal 33 del PDF y usado la distribución https://www.ralik.ca/docs/fiche/produitshotellerie/tds/HUNTER_lelabo-santal33.pdf',
57:'El PDF no separa las notas en fases; se ha utilizado esta distribución orientativa: https://scentapedia.com/perfumes/bois-imperial',
}
notes={};pending=[]
for i,r in enumerate(rows,1):
 m=r['matches'][0]
 if i==4:
  m=next((x for x in r['matches'] if 'MUJER' in x['title'].upper()),m)
 v=overrides.get(i) or (values(m['body']) if m['score']>=0.9 and i not in (32,49) else None)
 if v:notes[(r['slide'],round((r['y']-1340000)/2670000)*2+(2 if r['x']>7000000 else 1))]=v
 if i in reasons:pending.append(f"{i:02} · página {r['slide']} · {r['reference']}\nProblema: {reasons[i]}\n")
 elif not v:pending.append(f"{i:02} · página {r['slide']} · {r['reference']}\nProblema: la coincidencia automática o las notas extraídas del PDF no son suficientemente claras; verificar la entrada y sus cuatro apartados.\n")
with ZipFile(root/'Live2Smell_Catalogo_Hombre.pptx.pptx') as z:data={i.filename:z.read(i) for i in z.infolist()}
placed=[];filled=[]
for slide in range(33,41):
 name=f'ppt/slides/slide{slide}.xml';rn=f'ppt/slides/_rels/slide{slide}.xml.rels';doc=minidom.parseString(data[name]);rels=minidom.parseString(data[rn])
 for group in doc.getElementsByTagName('p:grpSp'):
  props=[c for c in group.childNodes if c.nodeType==c.ELEMENT_NODE and c.tagName=='p:grpSpPr'];b=[v for v in group.getElementsByTagName('a:blip') if v.getAttribute('r:embed')=='rId8']
  if not props or len(b)!=1:continue
  off=props[0].getElementsByTagName('a:off')[0];x,y=int(off.getAttribute('x')),int(off.getAttribute('y'));slot=round((y-764505)/2670000)*2+(2 if x>3000000 else 1);i=(slide-33)*8+slot
  if i not in assets or i>len(rows):continue
  rid=f'rIdNicho_{i}';b[0].setAttribute('r:embed',rid)
  for fill in group.getElementsByTagName('a:fillRect'):
   for k,v in {'l':'0','r':'0','t':'-7000','b':'-7000'}.items():fill.setAttribute(k,v)
  rel=rels.createElementNS('http://schemas.openxmlformats.org/package/2006/relationships','Relationship');rel.setAttribute('Id',rid);rel.setAttribute('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image');rel.setAttribute('Target',f'../media/nicho_{i}.png');rels.documentElement.appendChild(rel);data[f'ppt/media/nicho_{i}.png']=assets[i].read_bytes();placed.append(i)
 for shape in doc.getElementsByTagName('p:sp'):
  t=''.join(v.firstChild.data for v in shape.getElementsByTagName('a:t') if v.firstChild).strip();pr=shape.getElementsByTagName('p:spPr')
  if not pr:continue
  off=pr[0].getElementsByTagName('a:off');ext=pr[0].getElementsByTagName('a:ext')
  if not off or not ext:continue
  x,y=int(off[0].getAttribute('x')),int(off[0].getAttribute('y'))
  if 'familia olfativa' in t.lower():
   slot=round((y-1960000)/2670000)*2+(2 if x>7000000 else 1);v=notes.get((slide,slot))
   if v:
    set_notes(doc,shape,v);filled.append((slide,slot))
    row=round((y-1960000)/2670000);limit=(930000+(row+1)*2670000-120000) if row<3 else 11390000
    if limit>y+700000:ext[0].setAttribute('cy',str(limit-y))
    right=12100000 if x>7000000 else 6000000
    if x<right:ext[0].setAttribute('cx',str(right-x))
  elif t.isdigit() and (x<1000000 or 6000000<x<7000000):
   slot=round((y-859536)/2670000)*2+(2 if x>6000000 else 1);i=(slide-33)*8+slot
   if 1<=i<=len(rows):shape.getElementsByTagName('a:t')[0].firstChild.data=f'{i:02}'
 data[name]=doc.toxml(encoding='UTF-8');data[rn]=rels.toxml(encoding='UTF-8')
if len(placed)!=57 or len(filled)!=57:
 raise ValueError(f'El catálogo no está completo: {len(placed)} imágenes y {len(filled)} fichas.')
out=root/'Live2Smell_Catalogo_Nichos_Completado.pptx'
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
 for n,v in data.items():z.writestr(n,v)
(root/'pendientes_nichos.txt').write_text('REVISIÓN DE REFERENCIAS Y NOTAS\n\n'+'\n'.join(pending)+'\nIMÁGENES: Son recreaciones generadas; la forma de algunos frascos y el tono del líquido pueden diferir del original. Revisar visualmente las referencias antes de su entrega.\n',encoding='utf8')
print('Imagenes colocadas:',len(placed),'de',len(rows),'Notas verificadas:',len(filled),'Pendientes:',len(pending))
