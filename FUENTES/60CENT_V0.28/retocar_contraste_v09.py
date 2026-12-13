"""Apply native 1-bit contrast and retile stage 1. Run once on V0.8 assets only."""
from pathlib import Path
from PIL import Image,ImageDraw
import json, numpy as np
from scipy.ndimage import binary_dilation,convolve
R=Path(__file__).resolve().parent/'FASE1'; A=R/'assets'
cross=np.array([[0,1,0],[1,1,1],[0,1,0]],bool)
stats={}
for n in ('sin','blasphemy','pater','papa'):
 d=A/n; m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];anchor=m['frames'][0]['anchor'][1]; ib=bytearray();mb=bytearray();sheet=Image.new('RGBA',(w*8,h*2));oldink=newink=oldmask=newmask=0
 for j,f in enumerate(m['frames'][::2]):
  k=f['name']; assert k.endswith('_D'); p=d/'frames'/f'{k}.png';a=np.array(Image.open(p).convert('RGBA')); mask=a[:,:,3]>0;ink=(a[:,:,0]>0)&mask
  # Strengthen fragile white contours of Quinqui, without altering the preexisting black details.
  # Only connect near-neighbor ink, never fill large gaps (legs/arms) or scooter frame.
  count=convolve(ink.astype(np.uint8),cross.astype(np.uint8),mode='constant',cval=0)
  boost=(~mask)&(count>= (2 if n=='sin' else 3))
  # Feet remain at original anchor. Do not add a floor or shadow line.
  boost[anchor+1:]=False
  newi=ink|boost
  # Opaque black 1-pixel keyline around existing geometry. No flood-filling of leg gaps.
  newm=binary_dilation(mask|newi,structure=np.array([[1,1,1]],bool));newm[anchor+1:]=mask[anchor+1:]
  oldink+=int(ink.sum());newink+=int(newi.sum());oldmask+=int(mask.sum());newmask+=int(newm.sum())
  b=np.zeros_like(a);b[:,:,:3]=newi[:,:,None]*255;b[:,:,3]=newm*255
  for side,z in [('D',b),('I',b[:,::-1].copy())]:
   name=k[:-1]+side; im=Image.fromarray(z);im.save(d/'frames'/f'{name}.png');sheet.paste(im,(j*w,0 if side=='D' else h));al=z[:,:,3]>0;px=(z[:,:,0]>0)&al;ib.extend(np.packbits(px,axis=1).tobytes());mb.extend(np.packbits(~al,axis=1).tobytes())
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sheet.save(d/'SHEET_RGBA.png');stats[m['display_name']]={'ink_before':oldink,'ink_after':newink,'opaque_before':oldmask,'opaque_after':newmask}
# Fade only the lower façade. Signs and colored upper rows untouched. No new runtime operations.
d=A/'street';im=Image.open(d/'CALLE_COMPLETA.png').convert('1');a=np.array(im,dtype=bool); yy,xx=np.indices(a.shape);old=a.copy()
# y 64–79: mostly keep architecture. y 80–119: reduce crowded horizontal and vertical lines.
# y 120–127: keep a dashed curb. Road already black, leave intact.
zone=(yy>=72)&(yy<128)
keep=((xx+yy)%2==0)
# Keep corners/intersections with both x/y neighboring original lines in the upper transition.
trans=(yy<80)&((xx%4)!=0);keep|=trans
a[zone]&=keep[zone]
# Deduplicate real tiles; preserve 16-bit indices and entire map geometry.
tiles=[];index={};grid=[]
for y in range(0,192,8):
 row=[]
 for x in range(0,1024,8):
  b=np.packbits(a[y:y+8,x:x+8],axis=1).tobytes()
  if b not in index:index[b]=len(tiles);tiles.append(b)
  row.append(index[b])
 grid.append(row)
(d/'TILES_8x8.bin').write_bytes(b''.join(tiles));(d/'MAP.bin').write_bytes(np.array(grid,dtype='<u2').tobytes());(d/'map.json').write_text(json.dumps(dict(width_tiles=128,height_tiles=24,tile_count=len(tiles),index_bytes=2,map=grid,tiles=[list(t) for t in tiles])));out=Image.fromarray(a);out.save(d/'CALLE_COMPLETA.png')
for i in range(4):out.crop((i*256,0,(i+1)*256,192)).save(d/f'TRAMO_{i+1}.png')
preview=Image.new('RGB',(640,304),'#333333');dd=ImageDraw.Draw(preview)
for i,n in enumerate(('sin','blasphemy','pater','papa')):
 path=A/n;m=json.loads((path/'frames.json').read_text());dd.text((3,i*76+3),m['display_name'],fill='white')
 for j,f in enumerate(m['frames'][::2]):
  p=Image.open(path/'frames'/f"{f['name']}.png");preview.paste(p,(102+j*66,i*76+6),p)
preview.resize((1280,608),Image.Resampling.NEAREST).save(R/'NUEVO_REPARTO.png')
stats['background']={'y72_127_ink_before':int(old[72:128].sum()),'y72_127_ink_after':int(a[72:128].sum()),'tiles':len(tiles)}
(R/'CONTRASTE_STATS.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
