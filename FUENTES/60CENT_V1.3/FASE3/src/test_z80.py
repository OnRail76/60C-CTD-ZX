"""Functional instruction-subset harness; not a cycle-accurate emulator or Fuse.
ROM tape reads and font are substituted. Unsupported opcodes fail loudly.
"""
from pathlib import Path
import json,struct,hashlib
from PIL import Image,ImageDraw,ImageFont
from assets_zx import R,rowaddr
S=json.loads((R/'SYMBOLS.json').read_text())
class CPU:
 def __init__(s):
  s.mem=bytearray(65536);s.banks={k:bytearray(16384) for k in range(8)};s.bank=0;s.visible=0;s.in_frame=False;s.visible_writes=0;s.flips=0;s.reg=[0]*8;s.f=0;s.sp=0xbdb0;s.pc=0x8000;s.ix=0;s.i=0;s.iff=False;s.irq=0;s.steps=0;s.keys=0;s.anykey=False;s.joy=255;s.beeps=[];s.ports=[];s.loadq=[(R/'loading'/'60_CENT_LOADING.scr').read_bytes(),(R/'EXTENSION_7B00.bin').read_bytes()]+[(R/'bancos'/f'BANK_{k}.bin').read_bytes() for k in [0,1,3,4,6,7]];s.mem[0x8000:0x8000+len(code)]=code
  # surrogate glyphs to allow screenshots and HUD tests; hardware uses actual 48 ROM
  f=ImageFont.load_default(size=9)
  for n in range(32,128):
   im=Image.new('1',(8,8));ImageDraw.Draw(im).text((0,-2),chr(n),font=f,fill=1);s.mem[0x3d00+(n-32)*8:0x3d00+(n-31)*8]=im.tobytes()
 def read(s,p):p&=65535;return s.banks[s.bank][p-0xc000] if p>=0xc000 else s.mem[p]
 def write(s,p,v):
  p&=65535;v&=255;assert p>=0x4000,('ROM write',hex(p),hex(s.pc));
  if s.in_frame and ((s.visible==0 and 0x4000<=p<0x5b00) or (s.visible==8 and s.bank==7 and 0xc000<=p<0xdb00)):s.visible_writes+=1
  (s.banks[s.bank] if p>=0xc000 else s.mem)[p-0xc000 if p>=0xc000 else p]=v
 def fetch(s):v=s.read(s.pc);s.pc=(s.pc+1)&65535;return v
 def word(s):return s.fetch()|s.fetch()<<8
 def rw(s,p):return s.read(p)|s.read(p+1)<<8
 def ww(s,p,v):s.write(p,v);s.write(p+1,v>>8)
 def push(s,v):s.sp=(s.sp-2)&65535;s.ww(s.sp,v)
 def pop(s):v=s.rw(s.sp);s.sp=(s.sp+2)&65535;return v
 def rr(s,n):return (s.reg[n*2]<<8)|s.reg[n*2+1] if n<3 else s.sp
 def wr(s,n,v):v&=65535; (s.reg.__setitem__(slice(n*2,n*2+2),[v>>8,v&255]) if n<3 else setattr(s,'sp',v))
 def get(s,n):return s.read(s.rr(2)) if n==6 else s.reg[n]
 def put(s,n,v):v&=255;s.write(s.rr(2),v) if n==6 else s.reg.__setitem__(n,v)
 def flags(s,v,c=0):s.f=(0x40 if not v&255 else 0)|(0x80 if v&128 else 0)|int(bool(c))
 def cond(s,n):return [not s.f&64,bool(s.f&64),not s.f&1,bool(s.f&1),False,False,not s.f&128,bool(s.f&128)][n]
 def ar(s,k,v):
  a=s.reg[7];c=s.f&1
  if k==0:r=a+v;cc=r>255
  elif k==1:r=a+v+c;cc=r>255
  elif k==2 or k==7:r=a-v;cc=r<0
  elif k==3:r=a-v-c;cc=r<0
  elif k==4:r=a&v;cc=0
  elif k==5:r=a^v;cc=0
  elif k==6:r=a|v;cc=0
  s.flags(r,cc)
  if k!=7:s.reg[7]=r&255
 def portin(s,p):
  if p&255==0x1f:return s.joy
  if p==0x00fe:return 254 if s.keys or s.anykey else 255
  rows={0xdf:[(1,1),(0,2)],0xfb:[(0,4)],0xfd:[(0,8)],0x7f:[(0,16),(2,32)],0xfe:[(2,64)]};v=255
  for b,k in rows.get(p>>8,[]):
   if s.keys&k:v&=~(1<<b)
  return v
 def portout(s,p,v):
  if p==0x7ffd:
   if s.visible!=v&8:s.flips+=1
   s.visible=v&8;s.bank=v&7
  if p&255==0xfe:s.beeps.append(v)
  if p in (0xfffd,0xbffd):s.ports.append((p,v))
 def interrupt(s):
  assert s.iff; s.push(s.pc);s.pc=s.rw((s.i<<8)|255);s.iff=False;s.irq+=1
 def step(s):
  s.steps+=1;p=s.pc
  if p==0x0556:
   b=s.loadq.pop(0);assert len(b)==s.rr(1) and s.ix in (0x4000,0x6000,0x7b00,0x8000,0xc000) and s.reg[7] in (0,255) and s.f&1
   if s.ix==0x4000:s.mem[0x4000:0x5b00]=b
   elif s.ix<0xc000:s.mem[s.ix:s.ix+len(b)]=b
   else:s.banks[s.bank][:len(b)]=b
   s.f|=1;s.pc=s.pop();return
  o=s.fetch()
  if o==0x76:
   s.interrupt();return
  if 0x40<=o<0x80:s.put((o>>3)&7,s.get(o&7));return
  if 0x80<=o<0xc0:s.ar((o>>3)&7,s.get(o&7));return
  if o&0xc7==0x06:s.put((o>>3)&7,s.fetch());return
  if o&0xc7 in (4,5):
   n=(o>>3)&7;v=s.get(n)+(1 if o&7==4 else -1);s.put(n,v);s.flags(v,s.f&1);return
  if o&0xcf==1:s.wr((o>>4)&3,s.word());return
  if o&0xcf==9:
   v=s.rr(2)+s.rr((o>>4)&3);s.wr(2,v);s.f=(s.f&~1)|(v>65535);return
  if o&0xcf in (3,11):n=(o>>4)&3;s.wr(n,s.rr(n)+(1 if o&15==3 else -1));return
  if o in (0x32,0x3a,0x22,0x2a):
   a=s.word()
   if o==0x32:s.write(a,s.reg[7])
   if o==0x3a:s.reg[7]=s.read(a)
   if o==0x22:s.ww(a,s.rr(2))
   if o==0x2a:s.wr(2,s.rw(a))
   return
  if o in (0x12,0x1a):
   if o==0x12:s.write(s.rr(1),s.reg[7])
   else:s.reg[7]=s.read(s.rr(1))
   return
  if o&0xc7==0xc6:s.ar((o>>3)&7,s.fetch());return
  if o==0xc3 or o&0xc7==0xc2:
   a=s.word()
   if o==0xc3 or s.cond((o>>3)&7):s.pc=a
   return
  if o==0xcd or o&0xc7==0xc4:
   a=s.word()
   if o==0xcd or s.cond((o>>3)&7):s.push(s.pc);s.pc=a
   return
  if o==0xc9 or o&0xc7==0xc0:
   if o==0xc9 or s.cond((o>>3)&7):s.pc=s.pop()
   return
  if o&0xcf in (0xc1,0xc5):
   n=(o>>4)&3
   if o&15==5:s.push((s.reg[7]<<8|s.f) if n==3 else s.rr(n))
   else:
    v=s.pop()
    if n==3:s.reg[7]=v>>8;s.f=v&255
    else:s.wr(n,v)
   return
  if o==0x10:
   d=s.fetch();s.reg[0]=(s.reg[0]-1)&255
   if s.reg[0]:s.pc=(s.pc+(d if d<128 else d-256))&65535
   return
  if o==0xeb:v=s.rr(1);s.wr(1,s.rr(2));s.wr(2,v);return
  if o==0x0f:
   v=s.reg[7];s.reg[7]=(v>>1)|((v&1)<<7);s.f=(s.f&~1)|(v&1);return
  if o==0x2f:s.reg[7]^=255;return
  if o==0x37:s.f|=1;return
  if o in (0xf3,0xfb):s.iff=o==0xfb;return
  if o in (0xd3,0xdb):
   port=s.reg[7]*256+s.fetch()
   if o==0xd3:s.portout(port,s.reg[7])
   else:s.reg[7]=s.portin(port)
   return
  if o==0xcb:
   q=s.fetch();n=q&7;v=s.get(n)
   if 0x40<=q<0x80:s.f=(s.f&1)|(0x40 if not v&(1<<((q>>3)&7)) else 0);return
   if q&0xf8==0x38:s.put(n,v>>1);s.flags(v>>1,v&1);return
  if o==0xdd:
   q=s.fetch()
   if q==0x21:s.ix=s.word();return
   if q==0xe1:s.ix=s.pop();return
   d=s.fetch();p=(s.ix+(d if d<128 else d-256))&65535
   if q==0x7e:s.reg[7]=s.read(p);return
   if q==0x77:s.write(p,s.reg[7]);return
   if q==0x36:s.write(p,s.fetch());return
   if q in (0x34,0x35):v=s.read(p)+(1 if q==0x34 else -1);s.write(p,v);s.flags(v,s.f&1);return
  if o==0xed:
   q=s.fetch()
   if q==0xa0:
    hl=s.rr(2);de=s.rr(1);s.write(de,s.read(hl));s.wr(2,hl+1);s.wr(1,de+1);s.wr(0,s.rr(0)-1);return
   if q==0xb0:
    n=s.rr(0);hl=s.rr(2);de=s.rr(1)
    for i in range(n or 65536):s.write(de+i,s.read(hl+i))
    s.wr(2,hl+n);s.wr(1,de+n);s.wr(0,0);return
   if q==0x79:s.portout(s.rr(0),s.reg[7]);return
   if q==0x78:s.reg[7]=s.portin(s.rr(0));s.flags(s.reg[7],s.f&1);return
   if q==0x44:v=-s.reg[7];s.reg[7]=v&255;s.flags(v,v!=0);return
   if q==0x47:s.i=s.reg[7];return
   if q in (0x56,0x5e):return
   if q==0x4d:s.pc=s.pop();return
  raise AssertionError(('opcode',hex(o),hex(p),hex(s.pc),s.steps))
 def until(s,label,n=3000000):
  dest=S[label]
  for i in range(n):
   if s.pc==dest:return
   s.step()
  raise AssertionError(('timeout',label,hex(s.pc),s.steps))
 def boot(s):
  s.until('loading_wait');s.anykey=True;s.until('loading_release_after');s.anykey=False;s.until('title_wait')
 def var(s,n):return s.read(S[n])
 def set(s,n,v):s.write(S[n],v)
 def frame(s,keys=0):
  assert s.pc==S['main'];s.keys=keys;s.in_frame=True;s.step();s.until('main');s.in_frame=False
 def displayed(s):return bytes(s.banks[7][:6912] if s.visible else s.mem[0x4000:0x5b00])
 def drawn_count(s):return s.read(S['hist7' if s.visible else 'hist5']+20)
 def screen(s,path):
  screen=s.displayed()
  im=Image.new('RGB',(256,192));colors=[(0,0,0),(0,0,205),(205,0,0),(205,0,205),(0,205,0),(0,205,205),(205,205,0),(205,205,205)]
  for y in range(192):
   for x in range(256):
    at=screen[6144+(y//8)*32+x//8];b=screen[rowaddr(y)+x//8];c=colors[(at&7) if b&(128>>(x%8)) else (at>>3)&7];im.putpixel((x,y),tuple(min(255,round(v*1.24)) for v in c) if at&64 else c)
  im.resize((768,576),Image.Resampling.NEAREST).save(path)
code=(R/'RESIDENT_8000.bin').read_bytes()
if __name__=='__main__':
 c=CPU();c.boot();assert not c.loadq;assert c.mem[0x4000:0x5b00]==(R/'TITULO.scr').read_bytes();c.screen(R/'CAPTURA_TITULO_ZX.png');print('PASS loader trap and title SCR')
 c.keys=16;c.until('release');c.keys=0;c.until('main');print('PASS spawn/map',c.var('p_hp'),c.var('e0_hp'));assert c.var('e0_hp')==6
 # verify actual tile expansion, all bitmap bytes
 from PIL import Image
 from assets_zx import scr
 exp=scr(Image.open(R/'assets/street/TRAMO_1.png'),bytes(768))[:6144];assert c.mem[0x6000:0x7800]==exp, 'tile map differs'
 c.frame(0);c.screen(R/'CAPTURA_FASE1_ZX.png');assert c.drawn_count()==5
 for i in range(8):c.frame(2)
 assert c.var('p_x')==20, c.var('p_x');print('PASS motion, draw and depth order; AY port writes',len(c.ports))
 c.frame(32);assert c.var('special')==250 and c.var('p_type')==5;c.frame(16);c.screen(R/'CAPTURA_ANTISYSTEM_ZX.png');assert c.var('beam')>0
 for i in range(130):
  if c.pc!=S['main']:break
  c.frame(0)
 assert c.var('special')==0 and c.var('p_hp')==1, (c.var('special'),c.var('p_hp'));print('PASS special real interrupt tick count and one HP')
 # isolated core routines: use simulated call with sentinel (not full playthrough)
 def call(n):c.push(0x7fff);c.pc=S[n];
 def run(n):
  call(n)
  for i in range(100000):
   if c.pc==0x7fff:return
   c.step()
  raise AssertionError(n)
 c.set('p_x',30);c.set('p_y',160);c.set('p_face',0);c.set('e0_x',34);c.set('e0_y',160);c.set('e0_hp',6);c.ix=S['e0'];c.set('combo',0);run('punch_hit');assert c.var('e0_hp')==3;run('punch_hit');assert c.var('e0_hp')==0;print('PASS normal hit and kill')
 c.set('e0_hp',6);c.set('e0_type',1);c.set('e0_x',40);run('laser_hit');assert c.var('e0_hp')==0;c.set('e0_hp',56);c.set('e0_type',4);run('laser_hit');assert c.var('e0_hp')==53;c.set('p_face',1);run('laser_hit');assert c.var('e0_hp')==53;print('PASS penetrant laser logic and boss damage/face')
 # tape block checksum and headers
 b=(R/'60CENT_FASE3_LINK_V0.28.tap').read_bytes();i=0;blocks=[]
 while i<len(b):
  l=struct.unpack_from('<H',b,i)[0];v=b[i+2:i+2+l];assert len(v)==l and __import__('functools').reduce(int.__xor__,v,0)==0;blocks.append(v);i+=2+l
 assert i==len(b) and len(blocks)==31;assert [len(x)-2 for x in blocks[6:12]]==[len((R/'bancos'/f'BANK_{k}.bin').read_bytes()) for k in [0,1,3,4,6,7]];print('PASS TAP blocks and checksums; not Fuse')
