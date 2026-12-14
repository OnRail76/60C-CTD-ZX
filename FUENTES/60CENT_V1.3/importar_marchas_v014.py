"""Import approved unlabelled source sheets into the existing native frame layout.
New complete idle/walk poses; no splices. Combat frames remain V0.13 pending new artwork.
"""
from pathlib import Path
import json,shutil
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation,binary_closing,binary_fill_holes
R=Path(__file__).parent
SRC=R/'CONCEPTOS'/'V014'; SRC.mkdir(parents=True,exist_ok=True)
NAMES=['barrio.png','pijas.png']
# y crop boundaries include all white pixels of each row. x boundaries lie in clear gaps.
Y=[[(67,218),(233,369),(375,508),(514,664)],[(17,202),(208,380),(388,571),(578,783)]]
X=[[0,195,380,548,730,900],[0,240,450,635,845,1010]]
# native height and existing engine slot; bosses retain their larger size.
CFG=[(0,0,'cent',42,'60 CENT'),(0,1,'sin',42,'QUINQUI'),(0,2,'pater',46,'GORRAS'),(0,3,'papa',55,'EL CUÑAO'),(1,0,'sin',43,'SAMANTHA'),(1,1,'blasphemy',45,'SABRINA'),(1,2,'pater',48,'MARTA'),(1,3,'papa',55,'DANUTA')]

def get_crops(a,group,row):
 y0,y1=Y[group][row]; out=[]
 for x0,x1 in zip(X[group],X[group][1:]):
  b=a[y0:y1,x0:x1]; yy,xx=np.where(b>130); assert len(xx)>100
  # leave 5 px for black contour beyond white body
  out.append(b[max(0,yy.min()-5):yy.max()+6,max(0,xx.min()-5):xx.max()+6])
 return out

def convert(crops,w,h,foot,target):
 # fixed scale across the five poses. Height measured on source ink only.
 heights=[]
 for b in crops:
  yy,xx=np.where(b>130);heights.append(int(yy.max()-yy.min()+1))
 scale=min((target-2)/max(heights),(w-5)/max(b.shape[1] for b in crops)); out=[]
 for b in crops:
  bw,bh=max(1,round(b.shape[1]*scale)),max(1,round(b.shape[0]*scale)); gray=np.asarray(Image.fromarray(b).resize((bw,bh),Image.Resampling.BOX)); ink=gray>115
  # Black source is ambiguous outside and inside. Close small contour gaps, fill enclosed dark areas,
  # then add a single-pixel dark separation outline. Keep the open space between limbs transparent.
  ink=np.pad(ink,2); core=binary_fill_holes(binary_closing(ink,structure=np.ones((3,3)))|ink)
  opaque=binary_dilation(core,structure=np.array([[0,1,0],[1,1,1],[0,1,0]],bool))
  yy,xx=np.where(opaque); y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1
  ink=ink[y0:y1,x0:x1]; opaque=opaque[y0:y1,x0:x1]; hh,ww=ink.shape
  # Body anchor derived from middle of torso, avoiding stride-induced lateral movement.
  yy,xx=np.where(opaque[hh//4:hh//2]); mid=(xx.min()+xx.max())/2
  x=int(round(w/2-mid)); x=max(1,min(w-ww-1,x)); y=foot-hh+1; assert y>=0 and x+ww<=w
  fr=np.zeros((h,w,4),np.uint8); fr[y:y+hh,x:x+ww,:3]=ink[:,:,None]*255;fr[y:y+hh,x:x+ww,3]=opaque*255
  out.append(Image.fromarray(fr))
 return out

def pack(d):
 m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];ib=bytearray();mb=bytearray();sh=Image.new('RGBA',(w*(len(m['frames'])//2),h*2))
 for i,f in enumerate(m['frames']):
  im=Image.open(d/'frames'/f'{f["name"]}.png').convert('RGBA');a=np.asarray(im);mask=a[:,:,3]>0;ink=(a[:,:,0]>128)&mask
  assert im.size==(w,h) and len(ib)==f['offset'] and set(np.unique(a))<={0,255}
  ib.extend(np.packbits(ink,axis=1).tobytes());mb.extend(np.packbits(~mask,axis=1).tobytes());sh.paste(im,(i//2*w,i%2*h))
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sh.save(d/'SHEET_RGBA.png')
 if d.name=='cent':
  sh.getchannel('R').convert('1').save(d/'SHEET_INK_1BIT.png');sh.getchannel('A').point(lambda x:255-x).convert('1').save(d/'SHEET_AND_1BIT.png')

def main():
 imgs=[np.asarray(Image.open(SRC/n).convert('L')) for n in NAMES]; previews=[];stats=[]
 for group,row,slot,target,name in CFG:
  phases=['FASE1','FASE2'] if slot=='cent' else [f'FASE{group+1}']; d=R/phases[0]/'assets'/slot
  m=json.loads((d/'frames.json').read_text()); w,h=m['width'],m['height'];foot=m['frames'][0]['anchor'][1]
  ims=convert(get_crops(imgs[group],group,row),w,h,foot,target); assert len({im.tobytes() for im in ims[1:]})==4
  for phase in phases:
   d=R/phase/'assets'/slot
   for j,im in enumerate(ims):
    p=('idle_1' if slot=='cent' else 'idle') if j==0 else f'walk_{j}'
    for face,fr in [('D',im),('I',im.transpose(Image.Transpose.FLIP_LEFT_RIGHT))]:
     fr.save(d/'frames'/f'{p}_{face}.png')
     if slot=='cent' and j==0:fr.save(d/'frames'/f'idle_2_{face}.png')
   pack(d)
  previews.append((name,ims));stats.append({'name':name,'dimensions':[w,h],'foot':foot,'right_poses':5,'walk_unique':4,'phases':phases})
  print(name, [(im.getbbox()) for im in ims])
 # native PNGs displayed on neutral background; animation actually uses 4 frames, not idle.
 z=3;cw=64*z;rh=68*z; canvas=Image.new('RGB',(140+5*cw,len(previews)*rh+25),'#383838'); dr=ImageDraw.Draw(canvas)
 for j,t in enumerate(['IDLE','CONTACTO 1','PASO 1','CONTACTO 2','PASO 2']):dr.text((140+j*cw+10,5),t,fill='white')
 for i,(name,ims) in enumerate(previews):
  dr.text((7,25+i*rh+10),name,fill='white')
  for j,im in enumerate(ims):
   s=im.resize((im.width*z,im.height*z),Image.Resampling.NEAREST);canvas.paste(s,(140+j*cw+(cw-s.width)//2,25+(i+1)*rh-9-s.height),s)
 canvas.save(R/'SPRITES_V014.png'); anim=[]
 for j in range(1,5):
  fr=Image.new('RGB',(4*cw,2*rh),'#383838');d=ImageDraw.Draw(fr)
  for i,(name,ims) in enumerate(previews):
   im=ims[j];s=im.resize((im.width*z,im.height*z),Image.Resampling.NEAREST);x=i%4*cw;y=i//4*rh;fr.paste(s,(x+(cw-s.width)//2,y+64*z-s.height),s);d.text((x+5,y+rh-10),name,fill='white')
  anim.append(fr)
 anim[0].save(R/'MARCHA_V014.gif',save_all=True,append_images=anim[1:],duration=150,loop=0,disposal=2)
 (R/'MARCHA_V014.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
