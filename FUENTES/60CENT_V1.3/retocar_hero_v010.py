"""One-time native-pixel hero pass on V0.9. Same 48x48 canvas and feet anchor.
Expand central body volume without clipping extended limbs. Nearest-neighbor only.
"""
from pathlib import Path
import json, numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
# symmetric half-pixel axis. Core gets +25% width; edges compress smoothly to fit.
xmap=np.rint(np.interp(np.arange(48),[0,5,9,24,38,42,47],[0,7,12,24,35,40,47])).astype(int)
# exact symmetry around 23.5
xmap[24:]=47-xmap[:24][::-1]
def revise(a,action):
 mask=a[:,:,3]>0; ys,xs=np.where(mask); bottom=int(ys.max()); top=int(ys.min())
 # Preserve lifted feet of aerial frames, grounded feet for ordinary frames.
 # No vertical cropping: cap scaling when a frame is already near the top.
 sy=min(1.13,bottom/max(1,bottom-top)) if top else 1.0
 if action in ('down','fall'): sy=1.10
 yy=bottom+(np.arange(48)-bottom)/sy
 iy=np.rint(yy).astype(int);valid=(iy>=0)&(iy<48)&(np.arange(48)<=bottom)
 b=np.zeros_like(a);b[valid]=a[iy[valid]][:,xmap]
 b[:,:,:3]=np.where(b[:,:,3,None]>0,b[:,:,:3],0)
 # Preserve one-pixel leg gaps, avoid synthetic dilation; all transformations map mask and ink together.
 assert np.where(b[:,:,3]>0)[0].max()==bottom
 return b
for phase in ('FASE1','FASE2'):
 d=R/phase/'assets/cent'; m=json.loads((d/'frames.json').read_text()); assert m['width']==m['height']==48
 ib=bytearray();mb=bytearray(); sheet=Image.new('RGBA',(384,336)); inksh=Image.new('1',sheet.size); masksh=Image.new('1',sheet.size,1); stats=[]
 for f,g in zip(m['frames'][::2],m['frames'][1::2]):
  assert f['direction']=='D' and g['direction']=='I'; orig=np.array(Image.open(d/'frames'/f"{f['name']}.png").convert('RGBA')); b=revise(orig,f['action']);stats.append(dict(name=f['action'],before=list(Image.fromarray(orig).getbbox()),after=list(Image.fromarray(b).getbbox()),ink_before=int(((orig[:,:,0]>0)&(orig[:,:,3]>0)).sum()),ink_after=int(((b[:,:,0]>0)&(b[:,:,3]>0)).sum())))
  for item,z in [(f,b),(g,b[:,::-1].copy())]:
   name=item['name'];im=Image.fromarray(z);im.save(d/'frames'/f'{name}.png');mask=z[:,:,3]>0;ink=(z[:,:,0]>0)&mask; assert set(np.unique(z))<={0,255};assert len(ib)==item['offset'];ib.extend(np.packbits(ink,axis=1).tobytes());mb.extend(np.packbits(~mask,axis=1).tobytes());p=tuple(i*48 for i in item['sheet_cell']);sheet.paste(im,p);ii=Image.fromarray(ink);mm=Image.fromarray(~mask);ii.save(d/'masks'/f'{name}_ink.png');mm.save(d/'masks'/f'{name}_and.png');inksh.paste(ii,p);masksh.paste(mm,p)
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sheet.save(d/'SHEET_RGBA.png');inksh.save(d/'SHEET_INK_1BIT.png');masksh.save(d/'SHEET_AND_1BIT.png');prev=Image.new('RGB',sheet.size,'#333333');prev.paste(sheet,(0,0),sheet);prev.resize((768,672),Image.Resampling.NEAREST).save(d/'PREVIEW.png');(d/'HERO_STATS.json').write_text(json.dumps(stats,indent=2));print(phase,stats[0])
