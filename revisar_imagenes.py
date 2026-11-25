from pathlib import Path
from PIL import Image, ImageDraw
root=Path(__file__).parent
selected={}
for p in sorted((root/'nuevas colonias').glob('*.png')):
    if not p.name[:3].isdigit() or int(p.name[:3])<5: continue
    k=int(p.name[:3])
    if k not in selected or ('corregida' in p.name.lower() and 'final' not in selected[k].name.lower()) or 'corregida final' in p.name.lower(): selected[k]=p
files=[selected[k] for k in sorted(selected)]
for n in range(0,len(files),20):
    batch=files[n:n+20]
    canvas=Image.new('RGB',(1100, 4*355),'white')
    draw=ImageDraw.Draw(canvas)
    for j,p in enumerate(batch):
        im=Image.open(p).convert('RGB'); im.thumbnail((210,320))
        x=(j%5)*220; y=(j//5)*355
        canvas.paste(im,(x,y+25)); draw.text((x+5,y+4),p.name[:3],fill='black')
    canvas.save(root/f'revision_{n//20+1}.jpg',quality=85)
