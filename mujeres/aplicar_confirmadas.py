from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.dom import minidom
import json,re

root=Path(__file__).parent
matches=json.loads((root/'coincidencias_pdf.json').read_text(encoding='utf8'))
source=root/'Live2Smell_mujer_pagina17_en_progreso.pptx'
out=root/'Live2Smell_mujer_avance_notas_completas.pptx'
manual={
 'agua drop loewe':'Familia olfativa Ámbar Floral. Notas de Salida: bergamota y cidra. Notas de Corazón: flor del naranjo y jazmín. Notas de Fondo: ámbar y ambroxan.',
 'pure xs for her':'Familia olfativa Oriental Floral. Notas de Salida: ylang-ylang y vaina de vainilla. Notas de Corazón: palomitas y semilla de abelmosco. Notas de Fondo: madera de sándalo.',
 'lady million de paco rabbane':'Familia olfativa Floral Frutal. Notas de Salida: frambuesa, neroli y limón de Amalfi. Notas de Corazón: jazmín, flor del naranjo africano y gardenia. Notas de Fondo: miel blanca, pachulí y ámbar.',
 'la vie est belle elixir de lancome':'Familia olfativa Floral, Frutal, Gourmand. Notas de Salida: licor de frambuesa, bergamota de Calabria. Notas de Corazón: absoluto de hoja de violeta, absoluto de rosa. Notas de Fondo: absoluto de manteca de cacao, acorde de cuero y cedro de Virginia.',
 'bond no.9 bleecker street':'Familia olfativa Oriental Amaderada. Notas de Salida: hojas de violeta, moras azules, casis y tomillo. Notas de Corazón: cedro, jazmín y canela. Notas de Fondo: musgo de roble, gamuza, pachulí, ámbar, vainilla y caramelo.',
 'valentino born in roma donna':'Familia olfativa Oriental Floral. Notas de Salida: grosellas negras, pimienta rosa y bergamota. Notas de Corazón: jazmín, jazmín sambac y té de jazmín. Notas de Fondo: vainilla Bourbon, cachemira y madera de gaiac.',
 'valentino born in roma green stravaganza donna':'Familia olfativa Ámbar Floral. Notas de Salida: té Lapsang Souchong. Notas de Corazón: jazmín. Notas de Fondo: vainilla.'}
for row in matches:
    ref=row['reference'].lower()
    for key,body in manual.items():
        if key in ref:
            row['matches'][0]['body']=body
            break
with ZipFile(source) as z:data={i.filename:z.read(i) for i in z.infolist()}
pattern=re.compile(r'(?:las?\s+)?notas?\s+(?:de\s+)?(salida|coraz[oó]n|fondo)\s*(?:son|es|:)\s*',re.I)
def parse(body):
    markers=list(pattern.finditer(body));familia=re.search(r'familia\s+olfativa\s*:?\s*(.+?)(?=(?:las?\s+)?notas?\s+(?:de\s+)?salida)',body,re.I)
    if not familia or len(markers)!=3:return None
    result={'familia':familia.group(1).strip(' .;:-')}
    for i,m in enumerate(markers):
        key=m.group(1).lower().replace('ó','o');value=body[m.end():markers[i+1].start() if i<2 else len(body)].strip(' .;:-')
        if not value or len(value)>380:return None
        result[key]=value
    return result if all(k in result for k in ('familia','salida','corazon','fondo')) else None
count=0
for num in range(13,33):
    relevant=[r for r in matches if r['slide']==num and r['matches']]
    if not relevant:continue
    name=f'ppt/slides/slide{num}.xml';doc=minidom.parseString(data[name]);changed=False
    for row in relevant:
        vals=parse(row['matches'][0]['body'])
        if not vals:continue
        candidates=[]
        for s in doc.getElementsByTagName('p:sp'):
            txt=''.join(t.firstChild.data for t in s.getElementsByTagName('a:t') if t.firstChild)
            if not re.search('familia olfativa',txt,re.I):continue
            off=s.getElementsByTagName('a:off')
            if not off:continue
            x,y=int(off[0].getAttribute('x')),int(off[0].getAttribute('y'))
            if abs(x-row['x'])<400000 and row['y']<y<row['y']+1900000:candidates.append((y,s,txt))
        if not candidates:continue
        _,shape,existing=min(candidates,key=lambda v:v[0])
        rest=re.sub(r'familia\s+olfativa|notas?\s+de\s+salida|notas?\s+de\s+coraz[oó]n|notas?\s+de\s+fondo|[\s:.;-]','',existing,flags=re.I)
        if rest:continue
        keys=[('familia','familia'),('salida','salida'),('coraz','corazon'),('fondo','fondo')]
        found=set()
        for para in shape.getElementsByTagName('a:p'):
            runs=[n for n in para.childNodes if n.nodeType==n.ELEMENT_NODE and n.tagName=='a:r']
            if not runs:continue
            label=''.join(t.firstChild.data for t in runs[0].getElementsByTagName('a:t') if t.firstChild).lower()
            key=next((v for a,v in keys if a in label),None)
            if not key:continue
            if len(runs)>1:target=runs[1]
            else:
                target=runs[0].cloneNode(True);props=target.getElementsByTagName('a:rPr')
                if props:
                    if props[0].hasAttribute('b'):props[0].removeAttribute('b')
                    for tag in ('a:latin','a:ea','a:cs','a:sym'):
                        for font in props[0].getElementsByTagName(tag):
                            if 'bold' in font.getAttribute('typeface').lower():font.setAttribute('typeface','Montserrat')
                para.appendChild(target)
            t=target.getElementsByTagName('a:t')[0]
            while t.firstChild:t.removeChild(t.firstChild)
            t.appendChild(doc.createTextNode(vals[key]+'.'));found.add(key)
        if len(found)==4:
            body=shape.getElementsByTagName('a:bodyPr')[0]
            for fit in list(body.getElementsByTagName('a:spAutoFit')):body.replaceChild(doc.createElement('a:normAutofit'),fit)
            count+=1;changed=True
        else:raise ValueError(f'No se pudieron rellenar los cuatro campos: {row["reference"]}')
    if changed:data[name]=doc.toxml(encoding='UTF-8')
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
    for name,value in data.items():z.writestr(name,value)
print('Fichas rellenadas con coincidencia exacta y cuatro campos:',count)
