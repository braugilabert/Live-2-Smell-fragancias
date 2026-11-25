from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).parent
files=sorted((root/'revision difuminado').glob('*.png'))
for n in range(0,len(files),20):
    canvas=Image.new('RGB',(1100,1420),'white');draw=ImageDraw.Draw(canvas)
    for j,p in enumerate(files[n:n+20]):
        im=Image.open(p).convert('RGB');im.thumbnail((210,320));x=j%5*220;y=j//5*355
        canvas.paste(im,(x,y+25));draw.text((x+5,y+4),p.stem,fill='black')
    canvas.save(root/f'difuminado_revision_{n//20+1}.jpg',quality=85)
print('Imágenes listas:',len(files))
