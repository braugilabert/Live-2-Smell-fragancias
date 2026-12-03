from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).parent/'nuevas colonias'; files=sorted(x for x in p.glob('*.png') if x.name[:2].isdigit() and 16<=int(x.name[:2])<=32)
for start in range(0,len(files),20):
 out=Image.new('RGB',(1000,4*310),'white');d=ImageDraw.Draw(out)
 for j,f in enumerate(files[start:start+20]):
  im=Image.open(f).convert('RGB');im.thumbnail((190,285));x=j%5*200;y=j//5*310;out.paste(im,(x,y+20));d.text((x,y),f.name[:5],fill='black')
 out.save(p/f'revision_actual_{start//20+1}.jpg',quality=85)
print('Nuevas desde pagina 16:',len(files))
