from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).parent/'nuevas colonias'
files=sorted([*p.glob('14-*.png'),*p.glob('15-*.png')]);canvas=Image.new('RGB',(800,((len(files)+3)//4)*310),'white');d=ImageDraw.Draw(canvas)
for j,f in enumerate(files):
 im=Image.open(f).convert('RGB');im.thumbnail((190,285));x=(j%4)*200;y=(j//4)*310;canvas.paste(im,(x,y+20));d.text((x,y),f.name[:5],fill='black')
canvas.save(p/'revision_14_15.jpg',quality=90)
