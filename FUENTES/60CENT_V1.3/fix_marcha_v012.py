"""One-off repair using the uncut V0.10 source frames. Pass its root as argv[1]."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,sys
R=Path(__file__).parent; B=Path(sys.argv[1]); black=(0,0,0,255);white=(255,255,255,255)
# Preserve original torso, arms, belt and belly through the specified row.
config={'sin':(32,45,[23,22,22,21],5,5,8,7),'papa':(46,61,[34,36,32,32],11,9,12,9)}
def limb(im,hip,knee,ankle,tw,cw,shoe,near):
 d=ImageDraw.Draw(im);x,y=hip;k,l=knee;a,b=ankle
 def shape(t,c):
  return [(x-t//2,y),(x+(t-1)//2,y),(k+c//2,l),(a+c//2,b-3),(a-c//2,b-3),(k-c//2,l)]
 d.polygon(shape(tw,cw),fill=white,outline=black)
 if not near:
  d.line([(x-1,y+1),(k-1,l),(a-1,b-4)],fill=black,width=1)
 else:
  d.point((k+1,l),fill=black)
 left=a-cw//2;right=left+shoe-1
 d.polygon([(left,b-4),(a+cw//2,b-4),(a+cw//2,b-2),(right-1,b-2),(right,b-1),(right,b),(left,b)],fill=white,outline=black)
 if shoe>9:d.line((left+1,b-2,a,b-2),fill=black)
 d.line((left+1,b-1,right-1,b-1),fill=white)
def pack(d):
 m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];ib=bytearray();mb=bytearray();sh=Image.new('RGBA',(w*8,h*2))
 for i,f in enumerate(m['frames']):
  im=Image.open(d/'frames'/f"{f['name']}.png").convert('RGBA');a=np.array(im);mask=a[:,:,3]>0;ink=(a[:,:,0]>0)&mask;assert len(ib)==f['offset'];assert set(np.unique(a))<={0,255};ib.extend(np.packbits(ink,axis=1).tobytes());mb.extend(np.packbits(~mask,axis=1).tobytes());sh.paste(im,(i//2*w,i%2*h))
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sh.save(d/'SHEET_RGBA.png')
for n,(cut,g,centers,tw,cw,shoe,stride) in config.items():
 d=R/'FASE1/assets'/n;src=B/'FASE1/assets'/n/'frames'
 for i,x in enumerate(centers):
  original=Image.open(src/f'walk_{i+1}_D.png').convert('RGBA'); im=Image.new('RGBA',original.size)
  # Contact / pass / opposite contact / opposite pass; different near/far leg.
  poses=[((-stride,g),(stride,g)),((0,g),(-5,g-4)),((stride,g),(-stride,g)),((-5,g-4),(0,g))]
  for (dx,foot),near in zip(poses[i],[False,True]):
   hx=x+(2 if near else -2);ky=cut+(g-cut)//2; kx=x+round(dx*.55)+(3 if foot<g else 0)
   limb(im,(hx,cut-2),(kx,ky),(x+dx,foot),tw,cw,shoe,near)
  # Copy full original top verbatim, not alpha-over a cutout. The legs overlap the pelvis underneath.
  im.paste(original.crop((0,0,original.width,cut+1)),(0,0))
  a=np.array(im);o=np.array(original);assert np.array_equal(a[:cut+1],o[:cut+1]);assert np.count_nonzero(a[:,:,3])>0
  im.save(d/'frames'/f'walk_{i+1}_D.png');im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(d/'frames'/f'walk_{i+1}_I.png')
 pack(d)
