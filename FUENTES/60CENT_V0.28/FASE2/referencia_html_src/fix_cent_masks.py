"""Native pixel corrections, only combat poses; keep approved walk and mecha untouched.
Coordinates refer to 48x48 right-facing sprites. Inclusive row ranges of the negative space.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json
R=Path(__file__).resolve().parents[1]; d=R/'assets/cent'; m=json.loads((d/'frames.json').read_text()); f=d/'frames'
# Each sequence starts at first row with a visible gap under the crotch.
# Retain a black contour on each inner leg and open through the old ground line.
gaps={
'punch_1':(37,[(19,19),(18,20),(18,20),(17,20),(16,20),(16,20),(15,21),(15,21),(15,21)]),
'punch_2':(38,[(17,17),(17,18),(16,18),(16,18),(16,18),(15,18),(15,19),(15,19)]),
'guard_1':(38,[(21,21),(21,22),(21,22),(21,23),(21,23),(21,23),(20,23),(20,25)]),
'guard_2':(38,[(21,21),(21,22),(20,22),(20,23),(20,23),(20,23),(20,24),(20,25)]),
'guard_3':(38,[(21,21),(20,22),(20,22),(20,23),(20,23),(20,24),(20,24),(20,25)]),
'kick_ready':(38,[(22,22),(22,23),(21,23),(21,23),(21,24),(21,24),(20,24),(20,25)]),
'grab':(39,[(21,21),(21,22),(20,22),(20,23),(20,23),(20,23),(20,24)]),
'grab_ready':(38,[(22,22),(22,23),(21,24),(21,24),(21,24),(21,24),(20,24),(20,25)]),
'hit_1':(38,[(24,24),(23,24),(23,24),(22,25),(22,25),(21,25),(21,25),(21,26)]),
'hit_2':(40,[(25,25),(25,26),(25,26),(25,27),(25,27),(25,28)]),
'victory':(36,[(23,23),(22,24),(22,24),(21,25),(21,25),(20,26),(20,26),(20,27),(20,27),(20,27)]),
}
for name,(y0,rows) in gaps.items():
 p=f/(name+'_D.png');a=np.array(Image.open(p).convert('RGBA'))
 for y,(lo,hi) in enumerate(rows,y0):
  # Black inner outline immediately either side; do not extend silhouette.
  for x in (lo-1,hi+1):
   if a[y,x,3]:a[y,x,:3]=0
  a[y,lo:hi+1]=0
 im=Image.fromarray(a);im.save(p);im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(f/(name+'_I.png'))
# Repair a scanline accidentally erased by former ground-line cleanup in guard_4.
p=f/'guard_4_D.png';a=np.array(Image.open(p));a[37]=a[38];im=Image.fromarray(a);im.save(p);im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(f/'guard_4_I.png')
# Remove the thin stray ground extension beyond the actual supporting shoe.
p=f/'kick_recover_D.png';a=np.array(Image.open(p));a[45,24:]=0;im=Image.fromarray(a);im.save(p);im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(f/'kick_recover_I.png')
# Rebuild all representations at original offsets and cells.
cols=max(q['sheet_cell'][0] for q in m['frames'])+1;rows=max(q['sheet_cell'][1] for q in m['frames'])+1
sheet=Image.new('RGBA',(48*cols,48*rows));ink=bytearray();mask=bytearray()
for q in m['frames']:
 n=q['name'];im=Image.open(f/(n+'.png')).convert('RGBA');a=np.array(im);i=(a[:,:,0]>0)&(a[:,:,3]>0);b=a[:,:,3]==0
 assert q['offset']==len(ink);ink.extend(np.packbits(i,axis=1).tobytes());mask.extend(np.packbits(b,axis=1).tobytes())
 for k,v in [('ink',i),('and',b)]:Image.fromarray(v.astype('uint8')*255).convert('1').save(d/'masks'/f'{n}_{k}.png')
 x,y=q['sheet_cell'];sheet.paste(im,(x*48,y*48))
(d/'SPRITES.bin').write_bytes(ink);(d/'MASKS_AND.bin').write_bytes(mask);sheet.save(d/'SHEET_RGBA.png');a=np.array(sheet)
Image.fromarray(((a[:,:,0]>0)&(a[:,:,3]>0)).astype('uint8')*255).convert('1').save(d/'SHEET_INK_1BIT.png');Image.fromarray(255-a[:,:,3]).convert('1').save(d/'SHEET_AND_1BIT.png')
pr=Image.new('RGB',sheet.size,'#555555');pr.paste(sheet,(0,0),sheet);pr.resize((pr.width*2,pr.height*2),Image.Resampling.NEAREST).save(d/'PREVIEW.png')
print('Corrected',len(gaps)+2,'right-facing combat poses and exact mirrors')
