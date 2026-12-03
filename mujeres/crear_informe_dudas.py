from pathlib import Path
import json,re
root=Path(__file__).parent
rows=json.loads((root/'coincidencias_pdf.json').read_text(encoding='utf8'))
pattern=re.compile(r'(?:las?\s+)?notas?\s+(?:de\s+)?(salida|coraz[oó]n|fondo)\s*(?:son|es|:)\s*',re.I)
lines=['# Referencias que requieren revisión','','Fichas con campos vacíos y coincidencia dudosa o información incompleta en el PDF. Una propuesta similar no confirma que se trate de la misma variante.','']
for row in rows:
 existing=row['detail'];rest=re.sub(r'familia\s+olfativa|notas?\s+de\s+salida|notas?\s+de\s+coraz[oó]n|notas?\s+de\s+fondo|[\s:.;-]','',existing,flags=re.I)
 if rest or not existing:continue
 m=row['matches'][0];body=m['body'];markers=list(pattern.finditer(body));fam=re.search(r'familia\s+olfativa\s*:?\s*(.+?)(?=(?:las?\s+)?notas?\s+(?:de\s+)?salida)',body,re.I)
 valid=bool(fam and len(markers)==3 and all(markers[i].end()<(markers[i+1].start() if i<2 else len(body)) for i in range(len(markers))))
 if m['score']==1 and valid:continue
 lines.append(f"- **Página {row['slide']} — {row['reference']}**. Entrada más parecida del PDF: {m['title']} (coincidencia aproximada {m['score']:.0%}). Revisar variante y datos antes de rellenar.")
(root/'referencias_dudosas.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('Referencias a revisar:',len(lines)-4)
