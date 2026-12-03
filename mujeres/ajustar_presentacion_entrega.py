from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.dom import minidom
import os, shutil
root=Path(__file__).parent
ppt=root/'Live2Smell_Catalogo_Completado.pptx';tmp=root/'ajuste_presentacion.tmp'
image=root/'nuevas colonias'/'49 Euphoria Calvin Klein_edit.png'
count=[0,0]
with ZipFile(ppt) as src, ZipFile(tmp,'w',compression=ZIP_DEFLATED,allowZip64=True) as dst:
 base=minidom.parseString(src.read('ppt/slides/slide21.xml'))
 header=next(s for s in base.getElementsByTagName('p:sp') if ''.join(t.firstChild.data for t in s.getElementsByTagName('a:t') if t.firstChild)=='MUJER GAMA ALTA')
 for item in src.infolist():
  data=image.read_bytes() if item.filename=='ppt/media/image203.png' else src.read(item.filename)
  if item.filename.startswith('ppt/slides/slide') and item.filename.endswith('.xml'):
   try:num=int(item.filename.split('slide')[-1][:-4])
   except ValueError:num=0
   if 13<=num<=32:
    doc=minidom.parseString(data)
    for sh in doc.getElementsByTagName('p:sp'):
     text=''.join(t.firstChild.data for t in sh.getElementsByTagName('a:t') if t.firstChild).strip()
     if 22<=num<=31 and text=='MUJER':
      sh.parentNode.replaceChild(doc.importNode(header,True),sh);count[0]+=1;continue
     if 'Familia olfativa:' not in text:continue
     body=sh.getElementsByTagName('p:txBody')[0]
     paras=[p for p in body.childNodes if p.nodeType==p.ELEMENT_NODE and p.tagName=='a:p' and ''.join(t.firstChild.data for t in p.getElementsByTagName('a:t') if t.firstChild).strip()]
     spacing=650 if len(text)<160 else 400 if len(text)<240 else 200 if len(text)<320 else 0
     for para in paras[:-1]:
      props=para.getElementsByTagName('a:pPr')
      if not props:continue
      pr=props[0]
      for node in list(pr.childNodes):
       if node.nodeType==node.ELEMENT_NODE and node.tagName=='a:spcAft':pr.removeChild(node)
      if spacing:
       sp=doc.createElement('a:spcAft');val=doc.createElement('a:spcPts');val.setAttribute('val',str(spacing));sp.appendChild(val);pr.appendChild(sp)
     count[1]+=1
    data=doc.toxml(encoding='UTF-8')
  dst.writestr(item,data)
if count[0]!=10 or count[1]!=155:raise ValueError(count)
with ZipFile(tmp) as z:
 if z.testzip():raise ValueError('Archivo incompleto')
os.replace(tmp,ppt)
shutil.copyfile(image,root/'nuevas colonias'/'49 Euphoria Calvin Klein.png');image.unlink()
print(count)
