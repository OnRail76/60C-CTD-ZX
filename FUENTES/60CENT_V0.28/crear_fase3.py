from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,shutil
R=Path(__file__).parent
# Original native pixel assets; no resizing or reuse of old enemy drawings.
def sprite(kind,pose,w,h):
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im);cx=w//2;foot=h-3
 W=(255,255,255,255);K=(0,0,0,255)
 def poly(points,fill=W):d.polygon(points,fill=fill,outline=K)
 def line(points,fill=W,width=1):d.line(points,fill=fill,width=width)
 def rect(b,fill=W):d.rectangle(b,fill=fill,outline=K)
 def ell(b,fill=W):d.ellipse(b,fill=fill,outline=K)
 walk=[(-7,6,0,0),(-2,1,-3,0),(6,-7,0,0),(1,-2,0,-3)]
 a,b,la,lb=walk[pose-1] if 1<=pose<=4 else (-4,4,0,0)
 boss=kind==3; nun=kind<2
 top=foot-(56 if boss else 44 if kind==2 or kind==1 else 40);hip=foot-17 if boss or not nun else foot-14
 shift=-2 if pose in (5,7) else 3 if pose==6 else 0
 x=cx+shift
 # articulated legs, back then front, anchored to the floor
 for i,(dx,dy) in enumerate(((a,la),(b,lb))):
  sx=x+(-5 if i==0 else 4);ex=cx+dx;ey=foot+dy
  poly([(sx-3,hip-2),(sx+4,hip-2),(ex+3,ey-4),(ex+4,ey),(ex-4,ey),(ex-4,ey-4)],K)
  line([(sx-2,hip),(ex-2,ey-4)],W,2);line([(ex-3,ey-1),(ex+4,ey-1)],W,1)
 shoulder=top+(22 if boss else 15);waist=hip-4;sw=13 if boss else 9 if kind!=0 else 8
 if nun:
  # skirt split preserves the independent feet and arm silhouettes
  poly([(x-7,shoulder),(x+8,shoulder),(x+9,waist),(x+12,hip+5),(x-11,hip+5),(x-8,waist)],K)
  line([(x-7,shoulder),(x-8,waist),(x-11,hip+5)],W,2);line([(x+7,shoulder),(x+7,waist),(x+10,hip+4)],W,1)
  line([(x-2,waist),(x-3,hip+4)],W,1);line([(x+3,waist),(x+5,hip+3)],W,1)
 else:
  poly([(x-sw,shoulder),(x+sw,shoulder+1),(x+sw-2,hip),(x-sw+2,hip)],K)
  line([(x-sw,shoulder),(x-sw+2,hip),(x+sw-2,hip),(x+sw,shoulder+1)],W,2)
  if boss:
   poly([(x-7,shoulder),(x+7,shoulder),(x,waist)],W);poly([(x-1,shoulder+2),(x+2,shoulder+2),(x+2,waist-1),(x,waist+1),(x-2,waist-1)],K)
   line([(x-7,shoulder),(x-10,shoulder+8),(x-3,waist)],W);line([(x+7,shoulder),(x+10,shoulder+8),(x+3,waist)],W)
  else:
   rect((x-3,shoulder,x+4,shoulder+4));rect((x-1,shoulder+2,x+2,shoulder+4),K);line([(x,shoulder+12),(x,hip-1)],W)
 # arms; windup and attack distinct full body positions
 if pose==6 and not boss: endpoints=[(x-12,shoulder+13),(min(w-4,x+19),shoulder+7)]
 elif pose==5:endpoints=[(x-10,shoulder+9),(x+9,shoulder+4)]
 elif pose==7:endpoints=[(x-14,shoulder+7),(x+13,shoulder+2)]
 else:endpoints=[(x-11+(b//2),shoulder+13),(x+10+(a//2),shoulder+12)]
 for i,(ex,ey) in enumerate(endpoints):
  sx=x+(-sw+2 if i==0 else sw-2);sy=shoulder+3;line([(sx,sy),(ex,ey)],K,7);line([(sx,sy),(ex,ey)],W,3);ell((ex-2,ey-2,ex+3,ey+3))
 if nun:
  # two distinct habits, broad veil vs pointed wimple; faces in profile
  poly([(x-10,top+15),(x-10,top+5),(x-5,top),(x+6,top+1),(x+10,top+6),(x+10,top+15),(x+13 if kind else x+8,shoulder+5),(x-13,shoulder+6)],K)
  line([(x-10,top+14),(x-10,top+5),(x-5,top),(x+6,top+1),(x+10,top+6)],W,2)
  poly([(x-2,top+3),(x+7,top+4),(x+8,top+8),(x+11,top+10),(x+7,top+12),(x+7,top+15),(x+1,top+16),(x-2,top+12)])
  line([(x+4,top+7),(x+8,top+7)],K,1);line([(x+5,top+12),(x+8,top+12)],K)
  line([(x-6,top+4),(x-5,top+14),(x+1,top+18),(x+8,top+16)],W,2)
  if kind==0:
   line([(x,shoulder+6),(x,shoulder+14)],W);line([(x-3,shoulder+9),(x+3,shoulder+9)],W)
  else:line([(x-5,shoulder+6),(x+7,shoulder+6)],W,2)
 elif not boss:
  ell((x-7,top,x+8,top+15));poly([(x+5,top+6),(x+11,top+10),(x+6,top+12)])
  rect((x-7,top,x+6,top+4),K);line([(x-6,top+1),(x+4,top+1)],W);line([(x+2,top+6),(x+7,top+6)],K,2);line([(x+3,top+12),(x+7,top+12)],K)
 else:
  # three necks emerge from a single business suit; separate silhouette/head shapes.
  hx=[x-13,x,x+12];hy=[top+5,top,top+7]
  if pose==6:hx=[v+6 for v in hx];hy=[v+3 for v in hy]
  if pose==5:hy=[v-1 for v in hy]
  for i in (0,2,1):
   xx,yy=hx[i],hy[i];line([(x+(i-1)*5,shoulder+1),(xx,yy+11)],K,8);line([(x+(i-1)*5,shoulder+1),(xx,yy+11)],W,5)
   poly([(xx-7,yy+4),(xx-8,yy-2),(xx-3,yy+1),(xx+3,yy-2),(xx+5,yy+2),(xx+8,yy+4),(xx+11,yy+6),(xx+11,yy+10),(xx+4,yy+12),(xx-3,yy+10),(xx-7,yy+7)])
   line([(xx+2,yy+4),(xx+5,yy+4)],K,2);line([(xx+5,yy+8),(xx+10,yy+8)],K);line([(xx-4,yy+5),(xx-2,yy+8)],K)
   if pose==6:line([(xx+6,yy+9),(xx+10,yy+11)],K,2)
 if not boss:
  z=im.crop(im.getbbox()); z=z.resize((max(1,round(z.width*.80)),max(1,round(z.height*.92))),Image.Resampling.NEAREST); im=Image.new("RGBA",(w,h)); im.paste(z,((w-z.width)//2,foot-z.height+1))
 return im

def pack(alias,kind,w,h,name):
 p=R/'FASE3/assets'/alias;shutil.rmtree(p);(p/'frames').mkdir(parents=True);names=['idle','walk_1','walk_2','walk_3','walk_4','rosary_windup' if alias=='sin' else 'attack_1','rosary_swing' if alias=='sin' else 'attack_4','hit'];ink=bytearray();mask=bytearray();frames=[];sheet=Image.new('RGBA',(w*8,h*2))
 for i,n in enumerate(names):
  im=sprite(kind,i,w,h)
  for j,side in enumerate(('D','I')):
   q=im if j==0 else im.transpose(Image.Transpose.FLIP_LEFT_RIGHT);ar=np.array(q);m=ar[:,:,3]>0;b=(ar[:,:,0]>0)&m;frames.append(dict(name=n+'_'+side,offset=len(ink),size=w*h//8,anchor=[w//2,h-3]));ink.extend(np.packbits(b,axis=1).tobytes());mask.extend(np.packbits(~m,axis=1).tobytes());q.save(p/'frames'/f'{n}_{side}.png');sheet.paste(q,(i*w,j*h))
 (p/'SPRITES.bin').write_bytes(ink);(p/'MASKS_AND.bin').write_bytes(mask);(p/'frames.json').write_text(json.dumps(dict(width=w,height=h,display_name=name,frames=frames),indent=2));sheet.save(p/'SHEET_RGBA.png')
for v in [('sin',0,48,48,'SISTER SIN'),('blasphemy',1,64,56,'SISTER BLASPHEMY'),('pater',2,56,56,'PATER MUERTE'),('papa',3,64,64,'EL SANTISIMO TRICEFALO')]:pack(*v)
# Street background: each screen has its own skyline, portals, gothic arches and stained glass.
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(d,xy,s,size=10):d.text(xy,s,font=ImageFont.truetype(fontpath,size),fill=1)
bg=Image.new('1',(1024,192));d=ImageDraw.Draw(bg)
for i in range(4):
 x=i*256
 def line(p,w=1):d.line([(x+a,b) for a,b in p],fill=1,width=w)
 def rect(a,b,c,e):d.rectangle((x+a,b,x+c,e),outline=1)
 def arch(cx,y,w,h):
  line([(cx-w//2,y+h),(cx-w//2,y+12),(cx,y),(cx+w//2,y+12),(cx+w//2,y+h)])
  line([(cx-w//2+3,y+h),(cx-w//2+3,y+14),(cx,y+4),(cx+w//2-3,y+14),(cx+w//2-3,y+h)])
 line([(0,110),(255,110)]);line([(0,119),(255,119)])
 for j in range(0,256,32):
  line([(j,111),(j,118)]);line([(j+12,124),(j+24,124)])
 for j in (0,64,128,192,255):
  rect(max(0,j-4),35,min(255,j+4),108);line([(max(0,j-7),35),(j,16 if i%2 else 8),(min(255,j+7),35)])
 for j in (32,96,160,224):
  arch(j,19 if i==1 else 27,42,76 if i==1 else 65)
  if i!=3:
   line([(j,34),(j,83)]);line([(j-15,52),(j+15,52)]);line([(j-15,66),(j+15,66)])
   for off in (-9,9):line([(j+off,45),(j+off,79)])
  else:
   line([(j-18,86),(j+18,86)]);line([(j-12,87),(j-12,104)])
 for y in range(86,109,8):
  for j in range(8,256,16):line([(j,y),(j+10,y)])
 if i in (0,3):
  d.rectangle((x+65,3,x+190,15),fill=0,outline=1);text(d,(x+76,3),'CATEDRAL DEL MAL' if i==0 else 'HE VISTO LA LUZ',9)
 if i==2:
  d.ellipse((x+102,18,x+153,68),outline=1);d.ellipse((x+109,25,x+146,61),outline=1)
  for j in range(0,8):
   import math
   t=j*math.pi/4;line([(128,43),(128+round(22*math.cos(t)),43+round(22*math.sin(t)))])
# Same lower-facade dither as approved stage 1; road sparse low contrast.
def retile(im,ph):
 a=np.array(im.convert('1'),dtype=bool); yy,xx=np.indices(a.shape);zone=(yy>=72)&(yy<128);keep=((xx+yy)%2==0)|((yy<80)&((xx%4)!=0));a[zone]&=keep[zone]
 # Sparse ordered dots in otherwise empty lower street, fading toward player feet.
 a|=((yy>=128)&(yy<152)&(yy%4==0)&(xx%8==((yy//4)%2)*4));a|=((yy>=152)&(yy<168)&(yy%8==0)&(xx%16==0))
 p=R/f'FASE{ph}/assets/street';tiles=[];ids={};grid=[]
 for y in range(0,192,8):
  row=[]
  for x in range(0,1024,8):
   b=np.packbits(a[y:y+8,x:x+8],axis=1).tobytes()
   if b not in ids:ids[b]=len(tiles);tiles.append(b)
   row.append(ids[b])
  grid.append(row)
 assert len(tiles)<512;(p/'TILES_8x8.bin').write_bytes(b''.join(tiles));(p/'MAP.bin').write_bytes(np.array(grid,dtype='<u2').tobytes());(p/'map.json').write_text(json.dumps(dict(width_tiles=128,height_tiles=24,tile_count=len(tiles),index_bytes=2,map=grid)));out=Image.fromarray(a);out.save(p/'CALLE_COMPLETA.png')
 for i in range(4):out.crop((i*256,0,(i+1)*256,192)).save(p/f'TRAMO_{i+1}.png')
 print('tiles',ph,len(tiles))
retile(Image.open(R/'FASE2/assets/street/CALLE_COMPLETA.png'),2);retile(bg,3)
# Native stage intro SCR from original pixel scenery, with full cell colours and a title card.
def intro(ph,name,sub):
 p=R/f'FASE{ph}';im=Image.open(p/'assets/street/TRAMO_1.png').convert('1');d=ImageDraw.Draw(im);d.rectangle((0,0,255,31),fill=0);d.rectangle((0,126,255,191),fill=0)
 def center(y,s,size):
  f=ImageFont.truetype(fontpath,size);d.text(((256-d.textlength(s,font=f))//2,y),s,font=f,fill=1)
 center(4,f'FASE 0{ph}',20);center(130,name,16);center(151,sub,9);center(176,'CARGANDO... / PULSA FUEGO',9)
 a=np.full((24,32),0x47,np.uint8);a[:4]=0x46;a[4:8]=0x45;a[8:11]=0x43;a[11:16]=0x47;a[16:19]=0x46;a[19:21]=0x45;a[22:]=0x47
 bits=np.packbits(np.asarray(im,dtype=np.uint8),axis=1);raw=bytearray(6144)
 for y in range(192):off=((y&192)<<5)|((y&7)<<8)|((y&56)<<2);raw[off:off+32]=bits[y].tobytes()
 raw+=a.tobytes();(p/'loading/60_CENT_LOADING.scr').write_bytes(raw)
 colors=np.array([(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)],np.uint8);pix=np.array(im,dtype=bool);at=np.repeat(np.repeat(a,8,axis=0),8,axis=1);rgb=colors[np.where(pix,at&7,(at>>3)&7)];Image.fromarray(rgb).save(p/'loading/60_CENT_LOADING.png');Image.fromarray(rgb).resize((1024,768),Image.Resampling.NEAREST).save(p/'loading/60_CENT_PREVIEW_4X.png')
intro(2,'PASEO MALÍSIMO','EL PASEO MARÍTIMO DEL MAL');intro(3,'CATEDRAL DEL MAL','EL SANTÍSIMO HA TOMADO SU CUERPO')
