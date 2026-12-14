from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json
from importar_animaciones_v015 import native
from importar_marchas_v014 import pack
R=Path(__file__).parent
img=np.asarray(Image.open(R/'CONCEPTOS/V019/catedral.png').convert('L'))
rows=[(0,245),(252,492),(510,740),(748,1024)]
cols=[[0,195,390,575,765,945,1137,1364,1536],[0,195,390,575,765,945,1137,1364,1536],[0,195,390,575,765,945,1137,1364,1536],[0,195,390,570,765,939,1122,1364,1536]]
preview=Image.new('RGB',(140+8*128,4*138+24),'#303030');d=ImageDraw.Draw(preview)
for i,t in enumerate(['IDLE','CONTACTO A','PASO A','CONTACTO B','PASO B','PREPARA','ATAQUE','DANO']):d.text((140+128*i,5),t,fill='white')
for j,(n,target) in enumerate(zip(['sin','blasphemy','pater','papa'],[42,46,46,56])):
 p=R/'FASE3/assets'/n;m=json.loads((p/'frames.json').read_text());w,h=m['width'],m['height'];foot=m['frames'][0]['anchor'][1];y0,y1=rows[j];crops=[]
 for x0,x1 in zip(cols[j],cols[j][1:]):
  b=img[y0:y1,x0:x1]; yy,xx=np.where(b>135);b=b[max(0,yy.min()-2):yy.max()+3,max(0,xx.min()-2):xx.max()+3];crops.append(b)
 scale=min((target-2)/max(b.shape[0] for b in crops[:5]),(w-3)/max(b.shape[1] for b in crops),(foot-1)/max(b.shape[0] for b in crops))
 frames=[native(b,w,h,foot,scale) for b in crops]
 assert len({im.tobytes() for im in frames[1:5]})==4
 for i,fr in enumerate(frames):
  nm=m['frames'][i*2]['name'];fr.save(p/'frames'/f'{nm}.png');fr.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(p/'frames'/m['frames'][i*2+1]['name'].replace('.png','').__add__('.png'));z=fr.resize((w*2,h*2),Image.Resampling.NEAREST);preview.paste(z,(140+i*128+(128-z.width)//2,24+(j+1)*138-5-z.height),z)
 pack(p);d.text((5,24+j*138+8),m['display_name'],fill='white');print(n,scale,[f.getbbox() for f in frames])
preview.save(R/'SPRITES_CATEDRAL_V019.png')
