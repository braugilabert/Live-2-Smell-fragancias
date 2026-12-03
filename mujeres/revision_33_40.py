from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).parent/'nuevas colonias';files=sorted(x for x in p.glob('*.png') if x.name[:2].isdigit() and 33<=int(x.name[:2])<=40)
out=Image.new('RGB',(800,620),'white');d=ImageDraw.Draw(out)
for j,f in enumerate(files):
 im=Image.open(f).convert('RGB');im.thumbnail((190,285));x=j%4*200;y=j//4*310;out.paste(im,(x,y+20));d.text((x,y),f.name[:2],fill='black')
out.save(p/'revision_33_40.jpg',quality=90)
