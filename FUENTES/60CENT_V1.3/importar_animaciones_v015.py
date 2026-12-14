"""Import complete source poses, using one scale per character. No body part splicing."""
from pathlib import Path
import json, shutil
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation,binary_closing,binary_fill_holes,label
from importar_marchas_v014 import pack
R=Path(__file__).parent
S=R/'CONCEPTOS'/'V015'; S.mkdir(exist_ok=True)
# Source grid boundaries, detected from actual sheets.
GRIDS={
 'cent':([10,106,184,258,332,403,480,556,632,706,777,847,915,995,1074,1154,1233,1312,1394,1479],[110,273,438]),
 'barrio':([10,190,351,508,664,821,978,1135,1248,1368,1479],[12,153,294,418,542,661,780,893,1009]),
 'pijas':([10,155,299,444,588,733,877,1024,1149,1259,1367,1480],[10,140,267,391,517,637,760,888,1023])}
HERO={'idle_1':0,'idle_2':0,'walk_1':1,'walk_2':2,'walk_3':3,'walk_4':4,'guard_1':5,'guard_2':6,'punch_1':7,'punch_2':7,'guard_3':6,'kick_ready':8,'kick_1':9,'kick_2':9,'kick_recover':11,'guard_4':5,'crouch':10,'jump':12,'jump_kick':9,'grab_ready':6,'grab':7,'hit_1':13,'hit_2':14,'fall':16,'down':18,'victory':0}
CFG=[('cent',0,'cent',42,'60 CENT'),('barrio',0,'sin',42,'QUINQUI'),('barrio',2,'pater',46,'GORRAS'),('barrio',6,'papa',55,'EL CUÑAO'),('pijas',0,'sin',43,'SAMANTHA'),('pijas',2,'blasphemy',45,'SABRINA'),('pijas',4,'pater',48,'MARTA'),('pijas',6,'papa',55,'DANUTA')]
CROSS=np.array([[0,1,0],[1,1,1],[0,1,0]],bool)
def crop(a,grid,row,col):
 xs,ys=GRIDS[grid]; b=a[ys[row]+5:ys[row+1]-5,xs[col]+5:xs[col+1]-5]; yy,xx=np.where(b>135);assert len(xx)>50,(grid,row,col)
 return b[max(0,yy.min()-2):yy.max()+3,max(0,xx.min()-2):xx.max()+3]
def native(b,w,h,foot,scale,air=0):
 gray=np.asarray(Image.fromarray(b).resize((max(1,round(b.shape[1]*scale)),max(1,round(b.shape[0]*scale))),Image.Resampling.BOX)); ink=np.pad(gray>120,2)
 # Keep contiguous outlines and enclosed black garment areas; do not close inter-leg gaps artificially.
 core=binary_fill_holes(binary_closing(ink,structure=CROSS)|ink)
 opaque=binary_dilation(core,structure=CROSS)
 yy,xx=np.where(opaque); y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1; ink=ink[y0:y1,x0:x1];opaque=opaque[y0:y1,x0:x1];hh,ww=ink.shape
 # Anchor body torso, not the extremity, and keep it within the engine cell.
 yy,xx=np.where(opaque[max(0,hh//4):max(1,hh//2)]);mid=(xx.min()+xx.max())/2 if len(xx) else ww/2
 x=max(0,min(w-ww,int(round(w/2-mid))));y=max(0,foot-hh+1-air);assert y+hh<=h and x+ww<=w,(w,h,hh,ww)
 fr=np.zeros((h,w,4),np.uint8);fr[y:y+hh,x:x+ww,:3]=ink[:,:,None]*255;fr[y:y+hh,x:x+ww,3]=opaque*255;return Image.fromarray(fr)
def main():
 imgs={g:np.asarray(Image.open(S/(g+'.png')).convert('L')) for g in GRIDS}; preview=[]
 for g,row,slot,target,name in CFG:
  phases=['FASE1','FASE2'] if g=='cent' else ['FASE1' if g=='barrio' else 'FASE2']; d=R/phases[0]/'assets'/slot;m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];foot=m['frames'][0]['anchor'][1]
  mapping=HERO if g=='cent' else {'idle':0,'walk_1':1,'walk_2':2,'walk_3':3,'walk_4':4,'hit':7,**({'rosary_windup':6 if g=='barrio' else 5,'rosary_swing':5 if g=='barrio' else 6} if slot=='sin' else {'attack_1':6 if g=='barrio' else 5,'attack_4':5 if g=='barrio' else 6})}
  # The hero's first five cells comprise idle + four walk poses. In the barrio sheet the attack/hit cells are 5,6,7.
  crops={k:crop(imgs[g],g,row,v) for k,v in mapping.items()}
  if g=='cent': crops['punch_2']=np.fliplr(crop(imgs[g],g,row+1,7)).copy()
  if g=='pijas': crops['walk_4']=np.fliplr(crop(imgs[g],g,row+1,2)).copy()
  scale=min((target-2)/max(crops[k].shape[0] for k in mapping if k.startswith(('idle','walk'))),(w-3)/max(b.shape[1] for b in crops.values()),(foot-1)/max(b.shape[0] for b in crops.values()))
  frames={k:native(b,w,h,foot,scale) for k,b in crops.items()}
  assert len({frames[f'walk_{i}'].tobytes() for i in range(1,5)})==4,name
  for phase in phases:
   d=R/phase/'assets'/slot
   for k,im in frames.items():
    im.save(d/'frames'/f'{k}_D.png');im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(d/'frames'/f'{k}_I.png')
   pack(d)
  preview.append((name,frames)); print(name,scale,[(k,im.getbbox()) for k,im in frames.items()])
 # Display actual game-selected poses, not unused archive entries.
 cols=['idle','walk_1','walk_2','walk_3','walk_4','ready','strike','strike2','kick','jump','hit','down'];z=2;cw=132;rh=138
 pic=Image.new('RGB',(140+len(cols)*cw,25+len(preview)*rh),'#303030');dr=ImageDraw.Draw(pic)
 for j,k in enumerate(cols):dr.text((140+j*cw+6,5),k,fill='white')
 for i,(name,fs) in enumerate(preview):
  dr.text((8,25+i*rh+6),name,fill='white');keys=['idle_1' if name=='60 CENT' else 'idle',*[f'walk_{n}' for n in range(1,5)],'guard_1' if name=='60 CENT' else 'rosary_windup' if 'rosary_windup' in fs else 'attack_1','punch_1' if name=='60 CENT' else 'rosary_swing' if 'rosary_swing' in fs else 'attack_4','punch_2','kick_1','jump','hit_1' if name=='60 CENT' else 'hit','down']
  for j,k in enumerate(keys):
   if k not in fs:continue
   im=fs[k];s=im.resize((im.width*z,im.height*z),Image.Resampling.NEAREST);pic.paste(s,(140+j*cw+(cw-s.width)//2,25+(i+1)*rh-5-s.height),s)
 pic.save(R/'SPRITES_V015.png')
 anim=[]
 for j in range(1,5):
  im=Image.new('RGB',(4*cw,2*rh),'#303030');d=ImageDraw.Draw(im)
  for i,(name,fs) in enumerate(preview):
   s=fs[f'walk_{j}'];s=s.resize((s.width*z,s.height*z),Image.Resampling.NEAREST);x=i%4*cw;y=i//4*rh;im.paste(s,(x+(cw-s.width)//2,y+128-s.height),s);d.text((x+4,y+128),name,fill='white')
  anim.append(im)
 anim[0].save(R/'MARCHA_V015.gif',save_all=True,append_images=anim[1:],duration=150,loop=0,disposal=2)
if __name__=='__main__':main()
