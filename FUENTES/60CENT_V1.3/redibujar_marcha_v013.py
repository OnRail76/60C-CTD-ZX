"""Whole-body native 1-bit walk redraw; heads retain original character identity.
Run from the root of V0.13. No torso or leg strips are pasted.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import json,numpy as np
R=Path(__file__).parent
BLACK=(0,0,0,255); WHITE=(255,255,255,255)
# original head is the sole reusable component; outline joins the newly drawn neck.
# widths, height, floor, hip level, upper shoulder, neck, head end, head origin
CFG={'sin':(48,48,45,29,17,15,16),'pater':(56,56,53,35,22,20,20),'papa':(64,64,61,44,24,22,22)}
# Four phases: contact, passing, opposite contact, opposite passing.
# (far foot x, lift, knee offset; near foot x, lift, knee offset)
STEPS=[((-8,0,-4),(8,0,4)),((0,0,0),(-5,5,4)),((8,0,4),(-8,0,-4)),((-5,5,4),(0,0,0))]
def draw_pose(n,i):
 w,h,g,hip,shoulder,neck,head_end=CFG[n];c=w//2; bob=1 if i%2 else 0; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
 def p(points,fill=WHITE,outline=BLACK):d.polygon(points,fill=fill,outline=outline)
 def line(points,fill=BLACK,width=1):d.line(points,fill=fill,width=width)
 # Different anatomy and stride for every character. All limbs overlap at joints under clothing.
 heavy=n=='papa'; hood=n=='pater'; stride=.9 if heavy else 1.0; tw=12 if heavy else 8 if hood else 7; cw=8 if heavy else 6 if hood else 5
 for k,(dx,lift,kdx) in enumerate(STEPS[i]):
  near=k==1; x=c+round(dx*stride)+(1 if heavy else 0); fy=g-lift; hx=c+(3 if near else -3); ky=hip+(g-hip)//2-(2 if lift else 0); kx=c+round(kdx*stride)+(2 if near else -1)
  top=hip-3+bob; a=fy-4
  p([(hx-tw//2,top),(hx+tw//2,top),(kx+cw//2+1,ky),(x+cw//2,a),(x-cw//2,a+1),(kx-cw//2-1,ky+1)],WHITE)
  if not near:line([(hx-1,top+3),(kx-1,ky),(x-1,a-1)],BLACK,max(1,cw-4))
  else:
   line([(hx-2,top+2),(kx-2,ky),(x-1,a-1)],BLACK);line([(kx,ky+1),(kx+1,ky+1)],BLACK)
   if heavy:line([(kx+2,ky-2),(kx+3,ky)],BLACK)
  # Rounded sneaker with a short toe; heel is proportionate to shin.
  l=x-cw//2-1; r=x+cw//2+(3 if heavy else 2)
  p([(l,a-1),(x+cw//2,a-1),(x+cw//2,a+1),(r-1,fy-2),(r,fy-1),(r,fy),(l,fy),(l,a+1)],WHITE)
  line([(l+1,fy-1),(r-1,fy-1)],BLACK)
  if near:line([(x-1,a+1),(x+1,a+1)],BLACK)
 # Back arm and full torso: continuous shape, no horizontal splice across waist.
 b=bob; swing=[-2,0,2,0][i]
 if n=='sin':
  p([(c+1,shoulder+b),(c+6,shoulder+2+b),(c+8+swing,shoulder+8+b),(c+4+swing,shoulder+12+b),(c+1,shoulder+10+b)],BLACK)
  line([(c+5,shoulder+3+b),(c+6+swing,shoulder+8+b)],WHITE,2)
  p([(c+3,neck+b),(c+7,neck+2+b),(c+5,shoulder+5+b),(c+4,hip-4+b),(c+5,hip+3+b),(c+1,hip+5+b),(c-5,hip+3+b),(c-7,hip+b),(c-6,shoulder+4+b),(c-3,shoulder+b)])
  line([(c+3,shoulder+2+b),(c,hip-3+b),(c+2,hip+b)],BLACK);line([(c-4,hip+b),(c+2,hip+2+b)],BLACK)
  # close arm swing, shoulder seam, fist, shirt folds
  p([(c-4,shoulder+b),(c,shoulder+1+b),(c-2,shoulder+6+b),(c-3+swing,shoulder+9+b),(c+3+swing,shoulder+10+b),(c+4+swing,shoulder+13+b),(c+swing,shoulder+14+b),(c-7+swing,shoulder+11+b),(c-8,shoulder+8+b),(c-7,shoulder+3+b)])
  line([(c-5,shoulder+4+b),(c-5,shoulder+8+b)],BLACK);d.point((c+2+swing,shoulder+12+b),fill=BLACK)
 elif hood:
  # hoodie with thick hem, hanging drawstring, hood seam and tracksuit pocket
  p([(c+4,shoulder+b),(c+9,shoulder+3+b),(c+10+swing,shoulder+9+b),(c+6+swing,shoulder+11+b),(c+3,shoulder+9+b)],BLACK)
  line([(c+7,shoulder+4+b),(c+7+swing,shoulder+8+b)],WHITE,2)
  p([(c+1,neck+b),(c+7,neck+2+b),(c+8,shoulder+8+b),(c+7,hip-2+b),(c+8,hip+2+b),(c+4,hip+5+b),(c-5,hip+4+b),(c-10,hip+b),(c-10,shoulder+6+b),(c-7,shoulder+1+b),(c-3,neck+b)])
  line([(c-4,neck+2+b),(c-2,shoulder+3+b),(c+1,shoulder+3+b),(c+4,shoulder+b)],BLACK);line([(c+3,shoulder+4+b),(c+3,shoulder+10+b)],BLACK);line([(c-5,hip+b),(c+3,hip+2+b),(c+6,hip+b)],BLACK)
  p([(c-6,shoulder+2+b),(c-2,shoulder+3+b),(c-4,shoulder+9+b),(c-3+swing,hip-3+b),(c+2+swing,hip-2+b),(c+3+swing,hip+1+b),(c+swing,hip+3+b),(c-7+swing,hip+1+b),(c-10,hip-4+b),(c-9,shoulder+6+b)])
  line([(c-7,shoulder+5+b),(c-8,hip-4+b)],BLACK)
 else:
  # Broad shoulders, vest, belly, curved belt and trousers. Whole body drawn around belly.
  p([(c+7,shoulder-2+b),(c+12,shoulder+b),(c+15,shoulder+6+b),(c+15+swing,hip-6+b),(c+12+swing,hip-3+b),(c+9,hip-5+b)],BLACK)
  line([(c+12,shoulder+2+b),(c+13,hip-7+b)],WHITE,3)
  p([(c-5,neck+b),(c+4,neck+b),(c+9,shoulder-2+b),(c+12,shoulder+4+b),(c+13,shoulder+9+b),(c+15,hip-6+b),(c+14,hip-2+b),(c+11,hip+1+b),(c+7,hip+4+b),(c-6,hip+4+b),(c-11,hip+1+b),(c-13,hip-6+b),(c-13,shoulder+5+b),(c-10,shoulder+b)])
  # neckline, necklace, singlet shoulder straps, navel and arcing belt
  line([(c-3,neck+2+b),(c+1,shoulder+2+b),(c+6,shoulder+4+b),(c+9,shoulder+2+b)],BLACK,2)
  for x,y in [(c-1,shoulder+b),(c+2,shoulder+2+b),(c+5,shoulder+3+b),(c+7,shoulder+3+b)]:d.point((x,y),fill=WHITE)
  d.rectangle((c+4,shoulder+4+b,c+6,shoulder+6+b),fill=BLACK);d.point((c+5,shoulder+5+b),fill=WHITE)
  line([(c+11,hip-5+b),(c+10,hip-4+b)],BLACK);line([(c-7,hip+b),(c+1,hip+2+b),(c+8,hip+2+b),(c+12,hip+b)],BLACK,2)
  p([(c-10,shoulder+b),(c-5,shoulder+1+b),(c-4,shoulder+5+b),(c-8,shoulder+11+b),(c-7+swing,hip-5+b),(c-2+swing,hip-3+b),(c-2+swing,hip+b),(c-6+swing,hip+2+b),(c-11+swing,hip-1+b),(c-16,hip-7+b),(c-17,shoulder+9+b),(c-14,shoulder+3+b)])
  line([(c-12,shoulder+4+b),(c-13,shoulder+9+b),(c-11,hip-7+b)],BLACK);line([(c-5+swing,hip-2+b),(c-5+swing,hip+b)],BLACK)
 # Original head as a separate cel, natural collar joint (not a horizontal torso graft).
 ref=Image.open(R/'ORIGINALES_V010'/'FASE1/assets'/n/'frames/walk_1_D.png').convert('RGBA') if (R/'ORIGINALES_V010'/'FASE1/assets'/n/'frames/walk_1_D.png').exists() else Image.open(R/'ORIGINALES_V010'/'FASE1/assets'/n/'frames/idle_D.png').convert('RGBA')
 head=ref.crop((0,0,w,head_end));
 # Strip shoulder fragments from the head cel and connect the neck anatomically.
 if heavy:
  hd=ImageDraw.Draw(head);hd.rectangle((0,17,c-5,head_end-1),fill=(0,0,0,0))
  p([(c+1,neck-3+b),(c+8,neck-3+b),(c+9,shoulder+1+b),(c+5,shoulder+2+b),(c+1,shoulder+b)])
 elif hood:
  p([(c+1,neck-3+b),(c+6,neck-3+b),(c+6,shoulder+b),(c+2,shoulder+1+b)])
 else:
  p([(c+1,neck-3+b),(c+6,neck-3+b),(c+5,shoulder+1+b),(c+1,shoulder+b)])
 im.alpha_composite(head,(0,b))
 return im

def pack(d):
 m=json.loads((d/'frames.json').read_text());w,h=m['width'],m['height'];ib=bytearray();mb=bytearray();sh=Image.new('RGBA',(w*8,h*2))
 for i,f in enumerate(m['frames']):
  im=Image.open(d/'frames'/f"{f['name']}.png").convert('RGBA');a=np.array(im);mask=a[:,:,3]>0;ink=(a[:,:,0]>0)&mask;assert len(ib)==f['offset'];assert set(np.unique(a))<={0,255};ib.extend(np.packbits(ink,axis=1).tobytes());mb.extend(np.packbits(~mask,axis=1).tobytes());sh.paste(im,(i//2*w,i%2*h))
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sh.save(d/'SHEET_RGBA.png')
if __name__=='__main__':
 for n in CFG:
  d=R/'FASE1/assets'/n
  for i in range(4):
   im=draw_pose(n,i);im.save(d/'frames'/f'walk_{i+1}_D.png');im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(d/'frames'/f'walk_{i+1}_I.png')
  pack(d)
 # Preview all four and idle for direct comparison, and animated cycle.
 out=Image.new('RGB',(5*64*4,3*72*4),'#414141');dr=ImageDraw.Draw(out);anim=[]
 for i,n in enumerate(CFG):
  d=R/'FASE1/assets'/n
  for j,pose in enumerate(('idle','walk_1','walk_2','walk_3','walk_4')):
   a=Image.open(d/'frames'/f'{pose}_D.png').convert('RGBA');a=a.resize((a.width*4,a.height*4),Image.Resampling.NEAREST);out.paste(a,(j*256+(256-a.width)//2,i*288+256-a.height),a)
  dr.text((8,i*288+266),json.loads((d/'frames.json').read_text())['display_name'],fill='white')
 out.save(R/'FASE1/MARCHA_V013.png')
 for j in range(4):
  fr=Image.new('RGB',(3*256,256),'#414141')
  for i,n in enumerate(CFG):
   a=Image.open(R/'FASE1/assets'/n/'frames'/f'walk_{j+1}_D.png').convert('RGBA');a=a.resize((a.width*4,a.height*4),Image.Resampling.NEAREST);fr.paste(a,(i*256+(256-a.width)//2,256-a.height),a)
  anim.append(fr)
 anim[0].save(R/'FASE1/MARCHA_V013.gif',save_all=True,append_images=anim[1:],duration=140,loop=0,disposal=2)
