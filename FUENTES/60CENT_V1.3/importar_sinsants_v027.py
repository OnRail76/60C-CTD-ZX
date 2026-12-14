"""Import the entire new monochrome artwork. No previous pixels, limb splices or old poses."""
from pathlib import Path
import json, numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_fill_holes,binary_closing,binary_dilation
from importar_marchas_v014 import pack
R=Path(__file__).parent
src=R/'CONCEPTOS/V027/enemigos.png'
a=np.array(Image.open(src).convert('L'))
rows=[(0,218),(218,442),(442,655),(655,887)]
cols=[0,224,460,655,902,1095,1335,1590,1774]
# In row 3 the broom/attack almost touches the next column; gaps are measured separately.
xs=[cols,cols,[0,235,465,655,905,1090,1336,1580,1774],[0,223,450,661,899,1098,1320,1590,1774]]
config=[('sin','TURISTA BORRACHO',42),('blasphemy','SEGURATA CHUNGO',43),('pater','LA DE LA ESCOBA',42),('papa','EL PIGTERVENTOR',48)]
frames=[]
cross=np.array([[0,1,0],[1,1,1],[0,1,0]],bool)
for i,(slot,name,target) in enumerate(config):
 d=R/'FASE5/assets'/slot;m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];foot=m['frames'][0]['anchor'][1]
 crops=[]
 for l,r in zip(xs[i],xs[i][1:]):
  b=a[rows[i][0]:rows[i][1],l:r];yy,xx=np.where(b>130);assert len(xx)>100
  crops.append(b[yy.min():yy.max()+1,xx.min():xx.max()+1])
 # Preserve standing size and one scale per character. Fit an entire long attack pose in its existing cell.
 scale=min((target-2)/max(b.shape[0] for b in crops[:5]),(foot-1)/max(b.shape[0] for b in crops),(w-4)/max(b.shape[1] for b in crops))
 out=[]
 for j,b in enumerate(crops):
  g=np.asarray(Image.fromarray(b).resize((round(b.shape[1]*scale),round(b.shape[0]*scale)),Image.Resampling.BOX)); ink=np.pad(g>112,2)
  opaque=binary_dilation(binary_fill_holes(binary_closing(ink,structure=cross)|ink),structure=cross)
  yy,xx=np.where(opaque); y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1
  ink=ink[y0:y1,x0:x1];opaque=opaque[y0:y1,x0:x1];hh,ww=ink.shape
  # body alignment independent of feet, weapon or swinging arm; use the central torso band
  band=opaque[hh*2//5:hh*3//5]; yv,xv=np.where(band); mid=np.median(xv) if len(xv) else ww/2
  x=max(0,min(w-ww,round(w/2-mid)));y=foot-hh+1;assert y>=0 and x+ww<=w
  im=np.zeros((h,w,4),np.uint8);im[y:y+hh,x:x+ww,:3]=ink[:,:,None]*255;im[y:y+hh,x:x+ww,3]=opaque*255
  fr=Image.fromarray(im);out.append(fr)
  fr.save(d/'frames'/(m['frames'][2*j]['name']+'.png'));fr.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(d/'frames'/(m['frames'][2*j+1]['name']+'.png'))
 assert len({im.tobytes() for im in out[1:5]})==4
 pack(d);frames.append(out);print(name,'scale',scale,'bounds',[f.getbbox() for f in out])
# Full-resolution native sheet and GIF with same sequence used by the game.
cell=144;rh=150;pic=Image.new('RGB',(140+8*cell,25+4*rh),'#303030');dr=ImageDraw.Draw(pic)
for j,k in enumerate(['REPOSO','PASO 1','PASO 2','PASO 3','PASO 4','PREPARA','ATAQUE','DANO']):dr.text((140+j*cell,6),k,fill='white')
for i,(_,name,_) in enumerate(config):
 dr.text((6,25+i*rh+6),name,fill='white')
 for j,im in enumerate(frames[i]):
  s=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST);pic.paste(s,(140+j*cell+(cell-s.width)//2,25+(i+1)*rh-5-s.height),s)
pic.save(R/'SPRITES_SINSANTS_V027.png')
anim=[]
for j in range(1,5):
 im=Image.new('RGB',(4*224,230),'#303030');dr=ImageDraw.Draw(im)
 for i,(_,name,_) in enumerate(config):
  s=frames[i][j];s=s.resize((s.width*3,s.height*3),Image.Resampling.NEAREST);im.paste(s,(i*224+(224-s.width)//2,202-s.height),s);dr.text((i*224+8,210),name,fill='white')
 anim.append(im)
anim[0].save(R/'MARCHA_SINSANTS_V027.gif',save_all=True,append_images=anim[1:],duration=140,loop=0,disposal=2)
