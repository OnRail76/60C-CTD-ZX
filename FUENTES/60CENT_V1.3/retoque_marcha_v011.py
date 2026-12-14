from pathlib import Path
from PIL import Image,ImageDraw
import json,numpy as np
R=Path(__file__).parent
# Each tuple: hip center x, hip y, bottom, thigh width, calf width, shoe length, style.
# Contact A / passing A / contact B / passing B. Far leg shaded, near leg bright.
settings={('FASE1','sin'):(23,27,45,5,4,7,'jeans'),('FASE1','pater'):(27,32,53,6,5,8,'jeans'),('FASE1','papa'):(32,39,61,9,7,10,'jeans'),('FASE2','sin'):(23,28,45,6,4,5,'heel'),('FASE2','blasphemy'):(31,34,53,6,4,6,'heel'),('FASE2','pater'):(28,32,53,7,5,6,'heel'),('FASE2','papa'):(32,39,61,9,6,7,'boot')}
black=(0,0,0,255);white=(255,255,255,255)
def leg(im,hip,knee,ankle,tw,cw,shoe,style,near):
 d=ImageDraw.Draw(im);x,y=hip;k,l=knee;a,b=ankle
 def poly(cx,cy,w):return [(cx-w//2,cy),(cx+(w-1)//2,cy)]
 pts=poly(x,y,tw)+poly(k,l,cw+1)[::-1]+poly(a,b-2,cw)[::-1] # explicit perimeter
 pts=[(x-tw//2,y),(x+(tw-1)//2,y),(k+cw//2,l),(a+(cw-1)//2,b-2),(a-cw//2,b-2),(k-cw//2,l)]
 d.polygon(pts,fill=black)
 if near:
  d.line([(x,y+1),(k,l),(a,b-3)],fill=white,width=max(2,cw-1));
  if style=='jeans':d.point((k+1,l),fill=black)
  if style=='boot':
   d.line([(k,l+2),(a,b-3)],fill=black,width=max(2,cw-2));d.line([(k-1,l+2),(a-1,b-3)],fill=white,width=1)
 else:
  d.line([(x-1,y+1),(k-1,l),(a-1,b-3)],fill=white,width=max(1,cw-3))
 if style=='heel':
  d.polygon([(a-2,b-4),(a+1,b-4),(a+1,b-2),(a+shoe-3,b-1),(a+shoe-3,b),(a-2,b)],fill=black);d.line([(a-1,b-3),(a-1,b-1),(a+shoe-4,b-1)],fill=white,width=1)
 else:
  d.polygon([(a-cw//2,b-4),(a+cw//2,b-4),(a+cw//2,b-2),(a+shoe-cw//2-1,b-2),(a+shoe-cw//2,b-1),(a+shoe-cw//2,b),(a-cw//2,b)],fill=black)
  d.line([(a-cw//2+1,b-1),(a+shoe-cw//2-1,b-1)],fill=white if near else (255,255,255,255));
  if style=='jeans' and near:d.line([(a-1,b-3),(a+1,b-3)],fill=white)
def walk(d,setting):
 x,y,g,tw,cw,shoe,style=setting; old=[Image.open(d/'frames'/f'walk_{i}_D.png').convert('RGBA') for i in range(1,5)]
 # fixed torso with natural opposing arm poses, 1 px bob only during passing.
 # Longitudinal feet contact offsets; passing lifts alternate foot by 4 pixels.
 stride=8 if tw<7 else 9; lift=5 if style!='boot' else 4
 coords=[((-stride,g),(stride,g)),((1,g),(-4,g-lift)),((stride,g),(-stride,g)),((-4,g-lift),(1,g))]
 for i,(far,near) in enumerate(coords):
  im=Image.new('RGBA',old[0].size);top=old[i].crop((0,0,old[i].width,y+2)); bob=1 if i%2 else 0
  hipy=y+bob; length=g-hipy
  for (dx,foot),isnear in [(far,False),(near,True)]:
   hip=(x+(1 if isnear else -1),hipy-1); kx=x+round(dx*.48)+(6 if foot<g else 1); ky=hipy+length//2-(1 if foot<g else 0);leg(im,hip,(kx,ky),(x+dx,foot),tw,cw,shoe,style,isnear)
  # preserve torso/handbag in upper image; feet never inherit crop debris.
  im.alpha_composite(top,(0,bob));
  if d.parent.parent.name=='FASE2' and d.name in ('sin','pater','papa'):
   # Draw complete bags, not cropped fragments. Strap begins under rear hand, swing varies by step.
   dr=ImageDraw.Draw(im);bx=x-tw//2-4+([0,-1,1,0][i]);by=y+2+bob;bw={'sin':7,'pater':9,'papa':11}[d.name];bh={'sin':6,'pater':7,'papa':9}[d.name];left=bx-bw//2
   dr.line([(bx+1,by-5),(bx-1,by)],fill=black,width=3);dr.line([(bx+1,by-5),(bx-1,by)],fill=white,width=1)
   dr.rounded_rectangle((left,by,left+bw-1,by+bh-1),radius=1,fill=black,outline=white)
   dr.line((left+1,by+2,left+bw-2,by+2),fill=white);dr.point((bx,by+3),fill=white)
  put(d,f'walk_{i+1}',im)
def put(d,n,im):
 im.save(d/'frames'/f'{n}_D.png');im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(d/'frames'/f'{n}_I.png')
def scooter(d):
 old=Image.open(d/'frames/idle_D.png').convert('RGBA');w,h=old.size
 for i in range(2):
  im=Image.new('RGBA',(w,h));dr=ImageDraw.Draw(im)
  # 2 wheels, deck, angled handle stem, rider in stable stance.
  for x in (20,48):
   dr.ellipse((x-4,46,x+4,53),fill=black,outline=white);dr.point((x,49),fill=white);dr.point((x,50),fill=white)
  dr.rounded_rectangle((20,43,48,48),radius=2,fill=black,outline=white);dr.line([(47,45),(44,27),(44,25)],fill=black,width=4);dr.line([(47,44),(44,27),(44,25)],fill=white,width=2);dr.line((40,25,48,25),fill=black,width=4);dr.line((40,25,48,25),fill=white,width=2)
  # stable bent legs on deck, torso from approved patinetero; hands connect to handle.
  leg(im,(29,30),(25,37),(29,44),6,5,7,'jeans',False);leg(im,(32,30),(35,37),(37,44),6,5,7,'jeans',True)
  torso=old.crop((19,10,42,33));im.alpha_composite(torso,(20,8+i));dr=ImageDraw.Draw(im);dr.line([(34,23+i),(39,27),(44,25)],fill=black,width=5);dr.line([(34,23+i),(39,27),(44,25)],fill=white,width=2)
  put(d,'idle' if i==0 else 'walk_1',im.crop((8,0,56,56)))
 m=json.loads((d/'frames.json').read_text());m['width']=48
 for j,f in enumerate(m['frames']):f['offset']=j*336;f['size']=336;f['anchor'][0]=24
 (d/'frames.json').write_text(json.dumps(m,indent=2))
 # Keep logical pose slots for the original engine, alias them to only two unique images.
 for n in ('walk_2','walk_3','walk_4','attack_1','attack_4','hit'):
  put(d,n,Image.open(d/'frames'/('walk_1_D.png' if n in ('walk_3','attack_4') else 'idle_D.png')).convert('RGBA'))
def pack(d):
 m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];ib=bytearray();mb=bytearray();sh=Image.new('RGBA',(w*8,h*2))
 for i,f in enumerate(m['frames']):
  im=Image.open(d/'frames'/f"{f['name']}.png").convert('RGBA');a=np.array(im);mask=a[:,:,3]>0;ink=(a[:,:,0]>0)&mask;assert len(ib)==f['offset'];assert set(np.unique(a))<={0,255};ib.extend(np.packbits(ink,axis=1).tobytes());mb.extend(np.packbits(~mask,axis=1).tobytes());sh.paste(im,(i//2*w,i%2*h))
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sh.save(d/'SHEET_RGBA.png')
for (ph,n),s in settings.items():d=R/ph/'assets'/n;walk(d,s);pack(d)
d=R/'FASE1/assets/blasphemy';scooter(d);pack(d)
# native sheets and animation previews on a checker background, no interpolation.
for ph in ('FASE1','FASE2'):
 out=Image.new('RGB',(5*64*3,4*72*3),'#444444');draw=ImageDraw.Draw(out);anim=[]
 for i,n in enumerate(('sin','blasphemy','pater','papa')):
  for j,pose in enumerate(('idle','walk_1','walk_2','walk_3','walk_4')):
   a=Image.open(R/ph/'assets'/n/'frames'/f'{pose}_D.png').convert('RGBA');a=a.resize((a.width*3,a.height*3),Image.Resampling.NEAREST);out.paste(a,(j*192,i*216),a)
  draw.text((0,i*216+192),json.loads((R/ph/'assets'/n/'frames.json').read_text())['display_name'],fill='white')
 out.save(R/ph/'MARCHA_V011.png')
 for j in range(4):
  fr=Image.new('RGB',(4*64*4,64*4),'#454545')
  for i,n in enumerate(('sin','blasphemy','pater','papa')):
   a=Image.open(R/ph/'assets'/n/'frames'/f'walk_{j+1}_D.png').convert('RGBA');a=a.resize((a.width*4,a.height*4),Image.Resampling.NEAREST);fr.paste(a,(i*256+(256-a.width)//2,256-a.height),a)
  anim.append(fr)
 anim[0].save(R/ph/'MARCHA_V011.gif',save_all=True,append_images=anim[1:],duration=140,loop=0,disposal=2)
