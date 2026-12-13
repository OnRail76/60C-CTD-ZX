from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json
from scipy.ndimage import label
R=Path(__file__).parent
for phase in (1,2):
 for alias in ('sin','blasphemy','pater','papa'):
  d=R/f'FASE{phase}/assets/{alias}';m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];anchor=m['frames'][0]['anchor'][1]
  def get(n):return np.array(Image.open(d/'frames'/f'{n}_D.png').convert('RGBA'))
  def put(n,a):Image.fromarray(a).save(d/'frames'/f'{n}_D.png');Image.fromarray(a[:,::-1].copy()).save(d/'frames'/f'{n}_I.png')
  if phase==1 and alias=='sin':
   for k in ('walk_3','walk_4'):
    a=get(k);l,n=label(a[:,:,3]>0,np.ones((3,3)));sz=np.bincount(l.ravel());sz[0]=0
    for j in range(1,n+1):
     yy,xx=np.where(l==j)
     if sz[j]<20 and np.ptp(xx)<=2 and np.ptp(yy)>=2:a[l==j]=0
    put(k,a)
  if phase==1 and alias=='papa':
   a=get('walk_2');fragment=a[57:61,13:17].copy();a[57:61,13:17]=0;put('walk_2',a)
   a=get('walk_1');q=a[58:62,14:18];mask=fragment[:,:,3]>0;q[mask]=fragment[mask];put('walk_1',a)
  # Retain actual impact pose; normalize native body height where the source crop shrank it.
  a=get('hit');idle=get('idle');
  def bodybox(a):
   l,n=label(a[:,:,3]>0,np.ones((3,3)));sz=np.bincount(l.ravel());sz[0]=0; yy,xx=np.where(l==sz.argmax());return xx.min(),yy.min(),xx.max()+1,yy.max()+1
  x,y,x1,y1=bodybox(a);ix,iy,ix1,iy1=bodybox(idle);target=round((iy1-iy)*.91)
  if y1-y<target:
   s=min(target/(y1-y),(w-2)/(x1-x)); nw=round((x1-x)*s);nh=round((y1-y)*s);q=Image.fromarray(a[y:y1,x:x1]).resize((nw,nh),Image.Resampling.NEAREST);b=np.zeros_like(a);xx=(w-nw)//2;yy=anchor-nh+1;b[yy:yy+nh,xx:xx+nw]=np.array(q);put('hit',b)
  # regenerate exact packed buffers and preview
  ib=bytearray();mb=bytearray();sheet=Image.new('RGBA',(w*8,h*2))
  for i,f in enumerate(m['frames']):
   p=Image.open(d/'frames'/f"{f['name']}.png").convert('RGBA');a=np.array(p);mask=a[:,:,3]==0;ink=(a[:,:,0]>0)&~mask;assert len(ib)==f['offset'];ib.extend(np.packbits(ink,axis=1).tobytes());mb.extend(np.packbits(mask,axis=1).tobytes());sheet.paste(p,(i//2*w,i%2*h))
  (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sheet.save(d/'SHEET_RGBA.png')
