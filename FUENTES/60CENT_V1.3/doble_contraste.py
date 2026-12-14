from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation
R=Path(__file__).parent
stats=[]; panels=[]
for i in range(1,6):
 for d in sorted((R/f'FASE{i}/assets').iterdir()):
  if not (d/'frames.json').exists():continue
  m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];ib=(d/'SPRITES.bin').read_bytes();mb=(d/'MASKS_AND.bin').read_bytes();out=bytearray(mb);sheet=Image.new('RGBA',(w*(len(m['frames'])//2),h*2));count=0
  for j,f in enumerate(m['frames']):
   off,size=f['offset'],f['size']; ink=np.unpackbits(np.frombuffer(ib[off:off+size],np.uint8)).reshape(h,w).astype(bool);old=~np.unpackbits(np.frombuffer(mb[off:off+size],np.uint8)).reshape(h,w).astype(bool);assert not (ink&~old).any()
   # One extra opaque black pixel around existing silhouette, keeping cell and anchor fixed.
   new=binary_dilation(old,structure=np.array([[0,1,0],[1,1,1],[0,1,0]],bool));count+=int((new&~old).sum());out[off:off+size]=np.packbits(~new,axis=1).tobytes();a=np.zeros((h,w,4),np.uint8);a[:,:,:3]=ink[:,:,None]*255;a[:,:,3]=new*255;im=Image.fromarray(a)
   name=f['name'];p=d/'frames'/f'{name}.png';p=p if p.exists() else d/f'{name}.png';im.save(p);sheet.paste(im,(j//2*w,j%2*h))
   for q in (d/f'{name}_and.png',d/'masks'/f'{name}_and.png',d/'frames'/f'{name}_and.png'):
    if q.exists():Image.fromarray(~new).save(q)
   if j==0:
    bg=Image.new('RGB',(w,h)); bg.putdata([(255,255,255) if (x+y)%3==0 else (0,0,0) for y in range(h) for x in range(w)]);before=bg.copy();a[:,:,3]=old*255;b=Image.fromarray(a);before.paste(b,(0,0),b);bg.paste(im,(0,0),im);panels.append((i,d.name,before,bg))
  (d/'MASKS_AND.bin').write_bytes(out);sheet.save(d/'SHEET_RGBA.png');
  if (d/'SHEET_AND_1BIT.png').exists():sheet.getchannel('A').point(lambda x:255-x).convert('1').save(d/'SHEET_AND_1BIT.png')
  stats.append(dict(phase=i,slot=d.name,frames=len(m['frames']),extra_black=count));assert (d/'SPRITES.bin').read_bytes()==ib
(R/'CONTRASTE_V1.1.json').write_text(json.dumps(stats,indent=2)); print(sum(x['frames'] for x in stats),'frames',sum(x['extra_black'] for x in stats),'added black pixels')
canvas=Image.new('RGB',(900,((len(panels)+3)//4)*180),'#333333');dr=ImageDraw.Draw(canvas)
for i,(phase,name,a,b) in enumerate(panels):
 x=(i%4)*225;y=(i//4)*180;dr.text((x+3,y+3),f'F{phase} {name} | antes / después',fill='white');canvas.paste(a.resize((a.width*2,a.height*2),Image.Resampling.NEAREST),(x,y+20));canvas.paste(b.resize((b.width*2,b.height*2),Image.Resampling.NEAREST),(x+110,y+20))
canvas.save(R/'CONTRASTE_V1.1.png')
