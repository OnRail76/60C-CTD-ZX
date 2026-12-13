from pathlib import Path
import json, math
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).parent/'FASE1/assets/blasphemy'; m=json.loads((root/'frames.json').read_text()); w,h=m['width'],m['height']; sprites=bytearray((root/'SPRITES.bin').read_bytes()); masks=bytearray((root/'MASKS_AND.bin').read_bytes())
assert not any(f['name'].startswith('blast') for f in m['frames'])
for i in range(3):
 im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); cx,cy=24,34
 def star(r,inner,n,offset=0):
  return [(round(cx+(r if j%2==0 else inner)*math.cos(offset+j*math.pi/n)),round(cy+(r if j%2==0 else inner)*math.sin(offset+j*math.pi/n))) for j in range(n*2)]
 if i<2:
  d.polygon(star([12,20][i],[6,10][i],8,math.pi/8),fill='white',outline='black',width=1)
  if i==1:d.polygon(star(10,5,7),fill='black');d.polygon(star(5,2,6),fill='white')
 else:
  for j in range(10):
   t=j*2*math.pi/10+.2; r=12+(j%3)*3; x=round(cx+r*math.cos(t));y=round(cy+r*math.sin(t));d.line((x,y,x+round(4*math.cos(t)),y+round(4*math.sin(t))),fill='white',width=2)
  d.polygon(star(5,2,6),fill='white')
 for face,frame in [('D',im),('I',im.transpose(Image.Transpose.FLIP_LEFT_RIGHT))]:
  a=np.asarray(frame); b=(a[:,:,0]>127)&(a[:,:,3]>0); mask=a[:,:,3]==0; name=f'blast_{i+1}_{face}'; m['frames'].append({'name':name,'offset':len(sprites),'size':w*h//8,'anchor':[24,53]});sprites.extend(np.packbits(b,axis=1).tobytes());masks.extend(np.packbits(mask,axis=1).tobytes());frame.save(root/'frames'/f'{name}.png')
(root/'SPRITES.bin').write_bytes(sprites);(root/'MASKS_AND.bin').write_bytes(masks);(root/'frames.json').write_text(json.dumps(m,indent=2))
