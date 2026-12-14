from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json, shutil
from scipy.ndimage import binary_fill_holes, label
BASE=Path(__file__).parent
ROOT=BASE/'CONCEPTOS'
# For fixed type IDs 1,2,3,4, keep old internal aliases for compatibility.
# Coordinates are manually chosen on the approved concept sheets; exact mirroring after conversion.
def extract(im,box,ref=None):
 if ref:box=tuple(round(v*im.size[i%2]/ref[i%2]) for i,v in enumerate(box))
 ar=np.array(im.crop(box).convert('RGBA')); g=ar[:,:,:3].mean(2); alpha=ar[:,:,3]
 if im.mode=='RGBA':
  m=alpha>120; ink=(g>115)&m
 else:
  ink=g>150
  # Only remove straight table rules near the crop edges, never anatomical strokes.
  for y in list(range(0,12))+list(range(ink.shape[0]-12,ink.shape[0])):
   if ink[y].mean()>.65:ink[y]=False
  for x in list(range(0,8))+list(range(ink.shape[1]-8,ink.shape[1])):
   if ink[:,x].mean()>.55:ink[:,x]=False
  lab,k=label(ink,structure=np.ones((3,3)));sz=np.bincount(lab.ravel());sz[0]=0
  for i in np.flatnonzero(sz):
   yy,xx=np.where(lab==i); hh=np.ptp(yy)+1;ww=np.ptp(xx)+1
   if (hh<7 and ww>30) or (ww<7 and hh>30) or sz[i]<8:ink[lab==i]=False
  from scipy.ndimage import binary_closing
  m=binary_fill_holes(binary_closing(ink,structure=np.ones((3,3))))|ink
 if im.mode=='RGBA':
  lab,k=label(m,structure=np.ones((3,3))); sizes=np.bincount(lab.ravel());sizes[0]=0;m=lab==sizes.argmax();ink&=m
 yy,xx=np.where(m);return ink[yy.min():yy.max()+1,xx.min():xx.max()+1],m[yy.min():yy.max()+1,xx.min():xx.max()+1]
def bank(r,alias,display,im,boxes,ref,w,h,body):
 raw=[extract(im,b,ref) for b in boxes]; scale=body/max(x[0].shape[0] for x in raw[:5]);frames={}; anchor=h-3
 for k,(ink,m) in zip(['idle','walk_1','walk_2','walk_3','walk_4','attack_1','attack_4','hit'],raw):
  hh,ww=m.shape;s=min((body/hh if k.startswith('walk') or k=='idle' else scale),(w-2)/ww,(h-3)/hh);sz=(max(1,round(ww*s)),max(1,round(hh*s))); mm=np.array(Image.fromarray(m.astype('uint8')*255).resize(sz,Image.Resampling.LANCZOS))>110;ii=(np.array(Image.fromarray(ink.astype('uint8')*255).resize(sz,Image.Resampling.LANCZOS))>105)&mm
  lab,nn=label(mm,structure=np.ones((3,3))); sizes=np.bincount(lab.ravel()); sizes[0]=0; mm=np.isin(lab,np.flatnonzero(sizes>=max(3,int(mm.sum()*.008))));ii&=mm
  rgba=np.zeros((h,w,4),np.uint8);x=(w-sz[0])//2;y=anchor-sz[1]+1;rgba[y:y+sz[1],x:x+sz[0],:3]=ii[:,:,None]*255;rgba[y:y+sz[1],x:x+sz[0],3]=mm*255
  frames[k]=Image.fromarray(rgba)
 # Patinetero: use scooter as a visible accessory, preserving walking animation; riding pose uses same character and small kick scooter.
 if display=='PATINETERO':
  for k in ['idle','walk_1','walk_2','walk_3','walk_4']:
   p=frames[k]; d=ImageDraw.Draw(p);x=w//2+12; y=anchor-2; d.line((x-13,y-3,x+4,y-3),fill='white',width=2);d.line((x+3,y-3,x+1,y-22),fill='white',width=2);d.line((x-3,y-22,x+6,y-22),fill='white',width=2)
   for xx in (x-12,x+3):d.ellipse((xx-2,y-2,xx+2,y+2),fill='black',outline='white')
 # type 1 expects these aliases
 if alias=='sin':frames['rosary_windup']=frames.pop('attack_1');frames['rosary_swing']=frames.pop('attack_4')
 out=r/'assets'/alias;shutil.rmtree(out);(out/'frames').mkdir(parents=True); b=bytearray();m=bytearray();meta=[];sheet=Image.new('RGBA',(w*len(frames),h*2))
 for i,(k,p) in enumerate(frames.items()):
  for j,side in enumerate(('D','I')):
   q=p if not j else p.transpose(Image.Transpose.FLIP_LEFT_RIGHT);ar=np.array(q);mask=ar[:,:,3]==0;ink=(ar[:,:,0]>0)&~mask;off=len(b);b.extend(np.packbits(ink,axis=1).tobytes());m.extend(np.packbits(mask,axis=1).tobytes());q.save(out/'frames'/f'{k}_{side}.png');sheet.paste(q,(i*w,j*h));meta.append(dict(name=f'{k}_{side}',offset=off,size=w*h//8,anchor=[w//2,anchor]))
 (out/'SPRITES.bin').write_bytes(b);(out/'MASKS_AND.bin').write_bytes(m);(out/'frames.json').write_text(json.dumps(dict(width=w,height=h,display_name=display,frames=meta),indent=2));sheet.save(out/'SHEET_RGBA.png')
# barrio: crop interior of each pose cell, omit text and border
im=Image.open(ROOT/'hoja_de_sprites_zx_spectrum_enemigos_del_barrio.png')
# coordinates refer to displayed 1408x1056 design
for alias,name,y0,y1,cols,w,h,body in [
 ('sin','QUINQUI',119,294,[(182,278),(280,355),(355,430),(430,505),(505,579),(925,1002),(1002,1127),(1264,1395)],48,48,42),
 ('blasphemy','PATINETERO',350,535,[(183,278),(280,355),(355,430),(430,505),(505,579),(890,1004),(1119,1250),(1272,1397)],64,56,43),
 ('pater','GORRAS',590,754,[(181,285),(292,368),(368,445),(445,520),(520,594),(950,1090),(1090,1241),(1248,1396)],56,56,46),
 ('papa','EL CUÑAO',811,1010,[(174,276),(277,351),(351,427),(427,500),(500,570),(850,990),(995,1120),(1256,1395)],64,64,57)]:
 bank(BASE/'FASE1',alias,name,im,[(x,y0,x2,y1) for x,x2 in cols],(1408,1056),w,h,body)
# individual approved pijas sheets; crop right-facing frames, exact mirrors.
def pi(alias,name,file,boxes,w,h,body):bank(BASE/'FASE2',alias,name,Image.open(ROOT/file),boxes,None,w,h,body)
pi('sin','SAMANTHA','a_clean_transparent_background_sprite_sheet_image.png',[(0,0,180,244),(714,0,895,244),(895,0,1075,244),(1075,0,1255,244),(1255,0,1435,244),(1160,248,1345,482),(1530,248,1760,482),(1140,487,1345,724)],48,48,43)
pi('blasphemy','SABRINA','a_clean_high_contrast_monochrome_black_and_white.png',[(0,0,174,295),(680,0,830,295),(830,0,980,295),(980,0,1120,295),(1120,0,1260,295),(930,300,1085,555),(1085,300,1265,555),(795,811,935,1024)],64,56,44)
pi('pater','MARTA','a_detailed_pixel_art_sprite_sheet_on_a_transparent.png',[(20,0,195,245),(20,245,151,438),(151,245,278,438),(278,245,394,438),(394,245,520,438),(20,445,178,650),(744,445,900,650),(793,850,940,1024)],56,56,47)
pi('papa','DANUTA','a_clean_sprite_sheet_illustration_on_a_transparent.png',[(15,0,167,220),(645,0,790,220),(790,0,930,220),(930,0,1070,220),(1070,0,1210,220),(727,225,895,430),(1212,225,1380,430),(170,840,310,1024)],64,64,55)
# puerto map from native reusable primitive modules, 4 screens 256x192. No brand logos.
r=BASE/'FASE2';out=r/'assets/street'; bg=Image.new('1',(1024,192),0);d=ImageDraw.Draw(bg)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def txt(x,y,s,size=9):d.text((x,y),s,font=ImageFont.truetype(fontpath,size),fill=1,stroke_width=0)
def ln(coords,width=1):d.line(coords,fill=1,width=width)
def rect(box,fill=0):d.rectangle(box,fill=fill,outline=1)
def palm(x,y):
 ln((x,y,x+3,y-43),3)
 for dx,dy in [(-23,-10),(-19,-20),(-8,-27),(9,-27),(22,-16),(26,-4)]:
  ln((x+3,y-43,x+3+dx//2,y-43+dy,x+3+dx,y-43+dy//2),2)
  for t in (0,1,2):ln((x+3+dx//2+t*dx//6,y-43+dy,x+3+dx//2+t*dx//6,y-35+dy))
def boat(x,y,w):
 d.polygon([(x,y),(x+w,y),(x+w-7,y+6),(x+8,y+6)],outline=1,fill=0);ln((x+w//2,y-29,x+w//2,y));ln((x+w//2,y-26,x+7,y-4,x+w//2,y-4));ln((x+w//2+2,y-22,x+w-5,y-3,x+w//2+2,y-3))
for i in range(4):
 x=i*256;ln((x,98,x+255,98));ln((x,108,x+255,108));ln((x,116,x+255,116));ln((x,124,x+255,124));ln((x,188,x+255,188))
 for j in range(0,256,16):ln((x+j,100,x+j,107));ln((x+j,117,x+j,123))
 for j in range(0,256,32):ln((x+j,184,x+j+12,184))
 for j in range(0,256,32):ln((x+j,86,x+j+12,86));ln((x+j+12,92,x+j+24,92))
 if i!=3:
  for j,hh in [(0,13),(16,19),(32,12),(48,24),(64,16),(80,20),(96,13),(144,19),(160,13),(176,23),(192,16),(208,20),(224,13),(240,17)]:
   # distant silhouette, sparse window lights
   ln((x+j,59,x+j,59-hh,x+j+15,59-hh,x+j+15,59))
   for wy in range(62-hh,57,5):d.point((x+j+4,wy),1);d.point((x+j+11,wy),1)
  if i==0:d.ellipse((x+180,21,x+194,35),outline=1)
 for j in range(4,256,16):ln((x+j,101,x+j+5,101));ln((x+j+2,102,x+j+2,106))
 for j in (20,116,212):boat(x+j,76,39)
 for j in (10,234):palm(x+j,111)
 for j in (55,190):
  ln((x+j,110,x+j,63),2);ln((x+j-7,65,x+j+7,65));d.ellipse((x+j-9,57,x+j-3,64),fill=1);d.ellipse((x+j+3,57,x+j+9,64),fill=1)
 if i in (0,2):
  # Colón-inspired distant silhouette, not an actual map.
  rect((x+126,56,x+135,75));rect((x+123,75,x+138,79));ln((x+130,39,x+130,56),3);d.ellipse((x+128,34,x+132,38),fill=1);ln((x+130,43,x+140,41),2)
 if i==1:
  for j in (82,155):
   d.polygon([(x+j-24,67),(x+j,53),(x+j+24,67)],outline=1,fill=0);ln((x+j,67,x+j,95));rect((x+j-13,92,x+j+13,96));ln((x+j-9,96,x+j-9,109));ln((x+j+9,96,x+j+9,109))
 if i==3:
  rect((x+28,28,x+228,111));rect((x+35,35,x+221,59));txt(x+72,32,'KE PACHA',17);txt(x+87,50,'DISCO CLUB',7)
  for j in (43,83,173,213):rect((x+j,66,x+j+7,108));ln((x+j+3,69,x+j+3,105))
  rect((x+105,66,x+155,108));ln((x+130,66,x+130,108));ln((x+110,75,x+150,75));txt(x+108,88,'VIP',10)
# tile dictionary
arr=np.array(bg,dtype=np.uint8);tiles=[];ids={};grid=[]
for y in range(0,192,8):
 row=[]
 for x in range(0,1024,8):
  b=np.packbits(arr[y:y+8,x:x+8],axis=1).tobytes()
  if b not in ids:ids[b]=len(tiles);tiles.append(b)
  row.append(ids[b])
 grid.append(row)
(out/'TILES_8x8.bin').write_bytes(b''.join(tiles));(out/'MAP.bin').write_bytes(np.array(grid,dtype='<u2').tobytes());(out/'map.json').write_text(json.dumps(dict(width_tiles=128,height_tiles=24,tile_count=len(tiles),index_bytes=2,map=grid)));bg.save(out/'CALLE_COMPLETA.png')
for i in range(4):bg.crop((i*256,0,(i+1)*256,192)).save(out/f'TRAMO_{i+1}.png')
print('Puerto tiles:',len(tiles))
for ph in (1,2):
 r=BASE/f'FASE{ph}';preview=Image.new('RGB',(640,4*76),'#333333');dd=ImageDraw.Draw(preview)
 for i,n in enumerate(['sin','blasphemy','pater','papa']):
  path=r/'assets'/n;meta=json.loads((path/'frames.json').read_text());dd.text((3,i*76+3),meta['display_name'],fill='white')
  for j,f in enumerate(['idle','walk_1','walk_2','walk_3','walk_4','rosary_windup' if n=='sin' else 'attack_1','rosary_swing' if n=='sin' else 'attack_4','hit']):
   p=Image.open(path/'frames'/f'{f}_D.png');preview.paste(p,(102+j*66,i*76+6),p)
 preview.resize((1280,608),Image.Resampling.NEAREST).save(r/'NUEVO_REPARTO.png')
