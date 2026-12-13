from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_fill_holes, binary_closing, label
import numpy as np, json, math, hashlib
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'
# Preserve approved V0.3 banks untouched. New sheets use exact source crops,
# a shared height scale across poses and explicit left mirrors.
def extract(im,i,n,remove_rule):
 w,h=im.size; bounds=[0,320,590,870,1110,1365,1617,1890,2172] if n==8 and w==2172 else [round(k*w/n) for k in range(n+1)]; a=np.asarray(im.crop((bounds[i],0,bounds[i+1],round(h/2))).convert('L')); black=a<105
 # remove only bottom rule, not boots: long thin line at bottom, crop line and any blank rows below.
 if remove_rule:
  ys=np.where(black.any(1))[0]; bottom=ys[-1]
  run=black.sum(1); cand=[y for y in range(max(0,bottom-10),bottom+1) if run[y]>black.shape[1]*.50]
  if cand: black[min(cand):]=False
 # remove specks, preserve outline and detached small art (staff, fingers)
 lab,nl=label(black,structure=np.ones((3,3))); sizes=np.bincount(lab.ravel()); keep=np.where(sizes>=max(12,black.sum()*.001))[0];keep=keep[keep!=0]; black=np.isin(lab,keep)
 m=binary_fill_holes(binary_closing(black,structure=np.ones((3,3))))|black
 ys,xs=np.where(m); return black[ys.min():ys.max()+1,xs.min():xs.max()+1],m[ys.min():ys.max()+1,xs.min():xs.max()+1]
def to_frame(b,m,w,h,body_h,scale,anchor):
 th=max(1,round(b.shape[0]*scale));tw=max(1,round(b.shape[1]*scale)); f=min(1,(w-2)/tw,(h-3)/th);tw=round(tw*f);th=round(th*f)
 # alpha reconstructed from enclosed areas, light pixels are the white interior of silhouette
 cov=np.array(Image.fromarray(m.astype('uint8')*255).resize((tw,th),Image.Resampling.LANCZOS))/255
 lit=np.array(Image.fromarray((m&~b).astype('uint8')*255).resize((tw,th),Image.Resampling.LANCZOS))/255
 mask=cov>.43; ink=(lit/np.maximum(cov,.2)>.42)&mask
 rgba=np.zeros((h,w,4),dtype='uint8'); y=anchor-th+1;x=(w-tw)//2
 rgba[y:y+th,x:x+tw,:3]=ink[:,:,None]*255;rgba[y:y+th,x:x+tw,3]=mask*255
 return Image.fromarray(rgba)
def rotated_down(im,anchor):
 # Placeholder knockdown: pose rotated, reposition to feet plane. Replaced with dedicated art later.
 r=im.crop(im.getbbox()).transpose(Image.Transpose.ROTATE_270);w,h=im.size
 r.thumbnail((w-2,h-2),Image.Resampling.NEAREST);out=Image.new('RGBA',im.size);out.paste(r,((w-r.width)//2,anchor-r.height+1));return out

def bank(name,file,n,w,h,target,rule):
 im=Image.open(A/'concepts'/file); crops=[extract(im,i,n,rule) for i in range(n)];anchor=h-3
 scale=target/max(c[0].shape[0] for c in crops[:4]); frames={}
 for i,(b,m) in enumerate(crops):
  frames[('walk_'+str(i+1)) if i<4 else ('attack_'+str(i-3))]=to_frame(b,m,w,h,target,scale,anchor)
 frames['idle']=frames['walk_1'].copy()
 if n==4:
  # Approved walk art only; temp pose aliases for gameplay timing.
  frames['attack_1']=frames['walk_1'].copy();frames['attack_2']=frames['walk_2'].copy();frames['attack_3']=frames['walk_3'].copy();frames['attack_4']=frames['walk_4'].copy()
 frames['hit']=frames['idle'].copy();frames['down']=rotated_down(frames['idle'],anchor)
 out=A/name; (out/'frames').mkdir(parents=True,exist_ok=True);data=bytearray();masks=bytearray();meta=[];sheet=Image.new('RGBA',(w*len(frames),h*2))
 for i,(k,img) in enumerate(frames.items()):
  for j,side in enumerate(('D','I')):
   p=img if j==0 else img.transpose(Image.Transpose.FLIP_LEFT_RIGHT); ar=np.asarray(p); ink=(ar[:,:,0]>0)&(ar[:,:,3]>0); mask=ar[:,:,3]==0
   p.save(out/'frames'/f'{k}_{side}.png'); sheet.paste(p,(i*w,j*h));meta.append({'name':f'{k}_{side}','offset':len(data),'size':w*h//8,'anchor':[w//2,anchor],'sheet_cell':[i,j]});data.extend(np.packbits(ink,axis=1).tobytes());masks.extend(np.packbits(mask,axis=1).tobytes())
 sheet.save(out/'SHEET_RGBA.png');(out/'SPRITES.bin').write_bytes(data);(out/'MASKS_AND.bin').write_bytes(masks);(out/'frames.json').write_text(json.dumps({'width':w,'height':h,'bytes_per_frame':w*h//8,'packing':'MSB first, row-major','render':'(background AND mask) OR ink','frames':meta,'walk_sequence':[1,2,3,4],'provisional_attack_aliases':n==4},indent=2)); return sheet
bank('blasphemy','sister_blasphemy.png',8,64,56,43,False)
bank('pater','pater_muerte.png',4,56,56,51,True)
bank('papa','anti_papa.png',4,64,64,59,True)
# Street composition at native resolution. Tile dedup on 8x8 aligned world bitmap.
W,H=1024,192; bg=Image.new('1',(W,H),0);d=ImageDraw.Draw(bg); font=ImageFont.load_default(size=9); fsmall=ImageFont.load_default(size=8)
def line(coords,fill=1,width=1):d.line(coords,fill=fill,width=width)
def rect(box,fill=0,outline=1):d.rectangle(box,fill=fill,outline=outline)
def label(x,y,t,font=font,fill=1):d.text((x,y),t,font=font,fill=fill,stroke_width=0)
# Hand-defined 5x7 capital glyphs, with two extra rows for Spanish accents.
SIGN_FONT={
 'A':['01110','10001','10001','11111','10001','10001','10001'],
 'B':['11110','10001','10001','11110','10001','10001','11110'],
 'C':['01111','10000','10000','10000','10000','10000','01111'],
 'D':['11110','10001','10001','10001','10001','10001','11110'],
 'E':['11111','10000','10000','11110','10000','10000','11111'],
 'G':['01111','10000','10000','10111','10001','10001','01111'],
 'H':['10001','10001','10001','11111','10001','10001','10001'],
 'I':['01110','00100','00100','00100','00100','00100','01110'],
 'K':['10001','10010','10100','11000','10100','10010','10001'],
 'L':['10000','10000','10000','10000','10000','10000','11111'],
 'N':['10001','11001','11001','10101','10011','10011','10001'],
 'O':['01110','10001','10001','10001','10001','10001','01110'],
 'P':['11110','10001','10001','11110','10000','10000','10000'],
 'R':['11110','10001','10001','11110','10100','10010','10001'],
 'S':['01111','10000','10000','01110','00001','00001','11110'],
 'T':['11111','00100','00100','00100','00100','00100','00100'],
 'U':['10001','10001','10001','10001','10001','10001','01110'],
 '.':['00000','00000','00000','00000','00000','00110','00110'],
 ' ':['00000']*7}
SIGN_ACCENTS={'Ñ':('N',['01001','00110']),'Ó':('O',['00010','00100'])}
def sign_text(x,y,w,t):
 width=len(t)*6-1; x+=(w-width)//2
 for j,c in enumerate(t):
  base,accent=SIGN_ACCENTS.get(c,(c,['00000']*2))
  for yy,row in enumerate(accent+SIGN_FONT[base]):
   for xx,v in enumerate(row):
    if v=='1':d.point((x+j*6+xx,y+yy),1)
def sign(x,y,w,h,t,sub=None):
 rect((x,y,x+w-1,y+h-1));rect((x+2,y+2,x+w-3,y+h-3),0,1)
 sign_text(x,y+3 if sub else y+(h-9)//2,w,t)
 if sub:sign_text(x,y+13,w,sub)
def brick(x0,x1,y0,y1):
 for y in range(y0,y1,8):
  line((x0,y,x1,y));
  for x in range(x0+(8 if y//8%2 else 0),x1,16):line((x,y,x,y+7))
def shutter(x,y,w,h):
 rect((x,y,x+w-1,y+h-1));rect((x+3,y+3,x+w-4,y+h-4),0,1)
 for yy in range(y+6,y+h-4,5):line((x+4,yy,x+w-5,yy))
 line((x+4,y+h-9,x+w-5,y+h-9));rect((x+w//2-2,y+h-7,x+w//2+2,y+h-5),1)
def window(x,y,w,h):
 rect((x,y,x+w-1,y+h-1));rect((x+3,y+3,x+w-4,y+h-4),0,1);line((x+w//2,y+4,x+w//2,y+h-5));line((x+4,y+h//2,x+w-5,y+h//2));line((x+4,y+12,x+11,y+5));line((x+w-12,y+h-5,x+w-5,y+h-12))
def door(x,y,w,h):
 rect((x,y,x+w-1,y+h-1));rect((x+3,y+3,x+w-4,y+h-4));rect((x+6,y+6,x+w-7,y+24));rect((x+6,y+h//2+3,x+w-7,y+h-6));d.point((x+w-8,y+28),1)
def wall(x,w,typ):
 rect((x,16,x+w-1,111));line((x+1,19,x+w-2,19));line((x+1,45,x+w-2,45));line((x,109,x+w-1,109));
 for xx in range(x+12,x+w-18,40):window(xx,23,24,17)
 if typ=='bar':
  sign(x+7,49,w-14,19,'BAR LOS CUÑAOS');window(x+8,74,48,35);door(x+61,72,26,37);window(x+93,74,w-101,35)
  for xx in range(x+7,x+w-7,8):rect((xx,69,xx+7,72),int((xx-x)//8%2==0),1)
 elif typ=='chino':
  sign(x+4,47,w-8,25,'RTE. CHINO','DOBLE DRAGÓN');window(x+8,78,42,30);door(x+55,76,34,33);window(x+94,78,w-102,30)
  for xx in (x+12,x+w-13):d.ellipse((xx-5,73,xx+5,83),outline=1);line((xx,72,xx,84));line((xx-3,76,xx+3,76))
 elif typ=='boss':
  sign(x+8,50,w-16,17,'PARKING');shutter(x+8,72,w-16,37)
 else:
  if w>95:shutter(x+7,57,51,52);door(x+65,62,27,47)
  else:shutter(x+7,57,w-14,52)
  if w>110:window(x+100,58,w-108,51)
  if typ=='brick':brick(x+2,x+w-3,48,55)
for x,w,t in [(0,96,'brick'),(96,160,'normal'),(256,160,'bar'),(416,96,'brick'),(512,160,'chino'),(672,96,'normal'),(768,128,'brick'),(896,128,'boss')]:wall(x,w,t)
# Sparse roadway: keep fighting area uncluttered.
for y in [112,120,123,188]:line((0,y,W-1,y))
for x in range(0,W,16):line((x,113,x,119));
for x in range(0,W,48):line((x,184,x+20,184))
for x in [80,240,464,728,864]:
 line((x,112,x,60),width=2);line((x,60,x+11,55),width=2);rect((x+10,53,x+20,57),1);rect((x-2,109,x+3,113),1)
for x in [36,220,444,744,840]:
 rect((x,102,x+17,119));rect((x-2,100,x+19,103));line((x+4,105,x+4,115));line((x+13,105,x+13,115))
# utility labels / grafitti outside major signs
label(104,48,'BCN',fsmall); label(426,48,'NO FUTURE',fsmall); label(784,48,'60',fsmall)
# HUD area drawn at runtime; top two rows blank.
d.rectangle((0,0,W-1,15),fill=0)
# Compile unique 8x8 tiles and exact tilemap; reconstruct preview from those bytes.
a=np.asarray(bg,dtype=np.uint8); tiles=[]; ids={}; grid=[]
for yy in range(0,H,8):
 row=[]
 for xx in range(0,W,8):
  b=np.packbits(a[yy:yy+8,xx:xx+8],axis=1).tobytes()
  if b not in ids:ids[b]=len(tiles);tiles.append(b)
  row.append(ids[b])
 grid.append(row)
# If signs create >256 unique patterns, use 16-bit indices (still small); record exact format.
wide=len(tiles)>256;out=A/'street';out.mkdir(exist_ok=True);(out/'TILES_8x8.bin').write_bytes(b''.join(tiles));(out/'MAP.bin').write_bytes(np.array(grid,dtype='<u2' if wide else 'u1').tobytes());(out/'map.json').write_text(json.dumps({'width_tiles':W//8,'height_tiles':H//8,'tile_count':len(tiles),'index_bytes':2 if wide else 1,'map':grid,'tiles':[list(x) for x in tiles]},separators=(',',':')))
rebuild=np.zeros_like(a)
for y,row in enumerate(grid):
 for x,i in enumerate(row):rebuild[y*8:y*8+8,x*8:x*8+8]=np.unpackbits(np.frombuffer(tiles[i],dtype=np.uint8)).reshape(8,8)
assert np.array_equal(a,rebuild);bg.save(out/'CALLE_COMPLETA.png');
for i in range(4):bg.crop((256*i,0,256*(i+1),192)).save(out/f'TRAMO_{i+1}.png')
# human-readable preview of all characters in correct native dimensions.
preview=Image.new('RGB',(800,480),'#141414');pd=ImageDraw.Draw(preview)
for row,name in enumerate(['cent','sin','blasphemy','pater','papa','mecha']):
 folder=A/name;fr=folder/'frames' if (folder/'frames').is_dir() else folder;pd.text((5,row*80+4),name.upper(),fill='white');
 for i,k in enumerate(['walk_1','walk_2','walk_3','walk_4']):
  p=Image.open(fr/f'{k}_D.png');preview.paste(p,(110+i*80,row*80+8),p)
  p=Image.open(fr/f'{k}_I.png');preview.paste(p,(430+i*80,row*80+8),p)
preview.resize((1600,960),Image.Resampling.NEAREST).save(ROOT/'SHEET_REPARTO.png')
print('tiles',len(tiles),'map',len((out/'MAP.bin').read_bytes()),'tiles bytes',len(tiles)*8)
