"""Check screen paging, masked composition against independent Python reference,
no writes to displayed VRAM during normal frames, and no asset corruption.
This is a functional Z80 test, not a ULA timing benchmark.
"""
from test_z80 import CPU,S,R,rowaddr
from assets_zx import POSES
import json,struct
manifest=json.loads((R/'bancos/MANIFEST.json').read_text())
frames=manifest['frames']; bankdata={k:(R/'bancos'/f'BANK_{k}.bin').read_bytes() for k in (0,1,2,3,4,6,7)}
names=list(POSES); actors=['p','e0','e1','e2','e3']
# independent replay of each mask over an entirely fresh tiled background.
def expected(c):
 out=bytearray(c.mem[0x6000:0x7800]); active=[n for n in actors if n=='p' or c.var(n+'_hp') or (c.var(n+'_hit') and (c.var(n+'_hit')&2))]
 if c.var('food_state'):
  bits=[b'\x00\x00\x7f\xfe@\x02X\x1aFbA\x82A\x82FbX\x1a@\x02\x7f\xfe\x00\x00', b'\x18p<\xf8\x1e\xf0\x060\x7f\xfe\x7f\xfe&d&d\x16h\x16h\x0f\xf0\x07\xe0'][c.var('food_state')-1]
  for j in range(12):out[rowaddr(165+j)+15:rowaddr(165+j)+17]=bits[2*j:2*j+2]
 for n in sorted(active,key=lambda n:c.var(n+'_y')):
  t=c.var(n+'_type');name=names[t];x=c.var(n+'_x');y=c.var(n+'_y');face=['D','I'][c.var(n+'_face')];pose=POSES[name][c.var(n+'_pose')];k,addr=frames[f'{name}/{pose}/{face}/{(x&1)*4}'];off=addr-(0xa200 if k==2 else 0xc000);buf=bankdata[k];size=struct.unpack_from('<H',buf,off)[0];p=off+2;end=p+size
  rx=x//2-[3,4,4,4,4,4,3][t];ry=y-[45,45,53,53,61,61,45][t]
  if t==0:
   j=c.var('jump');ry-=j*(16-j)//4
  for row in range([48,48,56,56,64,64,48][t]):
   header=buf[p];p+=1;count=header>>4
   if not count:continue
   lo=header&15
   dest=rowaddr(ry+row)+rx+lo
   for i in range(count):out[dest+i]=(out[dest+i]&buf[p])|buf[p+1];p+=2
  assert p==end
 if c.var('ball'):
  x=c.var('ballx')//2;y=c.var('bally')-29
  for j,v in enumerate([0x18,0x3c,0x7e,0xff,0xff,0x7e,0x3c,0x18]):out[rowaddr(y+j)+x]=v
 if c.var('beam'):
  y=c.var('beamy')&248;x=c.var('beamx')//2;cols=range(x+3,32) if not c.var('beamface') else range(0,x-1)
  for j in range(1,7):
   for i in cols:out[rowaddr(y+j)+i]=(0xaa if c.var('framecounter')&1 else 0x55) if j in (1,6) else 255
 return bytes(out)
def check(c,keys):
 old=c.visible;f=c.flips;w=c.visible_writes;c.frame(keys)
 assert c.visible==old^8 and c.flips==f+1,('flip',old,c.visible,f,c.flips)
 assert c.visible_writes==w,('wrote visible screen',c.visible_writes-w)
 actual=c.displayed(); exp=bytearray(expected(c))
 if c.var('stage')==3:
  name=bytes(c.mem[S['boss_name']:S['boss_name']+32]) if c.var('e0_hp') else b' '*32
  for y in range(16,32):
   off=rowaddr(y);exp[off:off+32]=bytes(c.mem[S['arcadefont']+(ch-32)*8+(y-16)] for ch in name) if y<24 else bytes(32)
 # HUD occupies first two rows, compare bitmap bytes by logical y.
 for y in range(16,192):
  off=rowaddr(y);assert actual[off:off+32]==exp[off:off+32],('ghost or bad sprite',y,c.var('stage'),c.var('framecounter'),c.visible)
 from arcade08 import decor
 phase=3
 cols=(R/'assets/street/ATTR_TOP.bin').read_bytes()[c.var('stage')*256:(c.var('stage')+1)*256]
 want=bytearray(cols+bytes([0x47])*512)
 want[32:48]=bytes([0xc2 if c.var('special') else 0x46])*16;want[48:64]=bytes([0x44])*16
 if c.var('stage')==3:
  hp=c.var('e0_hp');n=(hp+1)//2;want[64:96]=bytes([0xc6 if c.var('boss_guard') else 0x47])*32 if hp else bytes(32);want[96:128]=bytes(2)+bytes([0x50])*n+bytes([0x08 if hp else 0])*(28-n)+bytes(2)
 if c.var('beam'):
  y=c.var('beamy')//8;x=c.var('beamx')//2;cols=range(x+3,32) if not c.var('beamface') else range(0,x-1)
  for i in cols:want[y*32+i]=0x42
 assert actual[6144:]==want, ('attributes',c.var('stage'),c.var('special'))
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
count=0
for stage in range(4):
 c.set('stage',stage);c.pc=S['new_stage'];c.until('main')
 # fixed input schedule, including jump, attacks, directions and special
 for keys in [0]*3+[2]*8+[4|2]*4+[16]*8+[64]*4+[0]*5+[32]+[16|1]*8+[16|2]*8+[0]*12:
  check(c,keys);count+=1
 # verify the previously loaded sprite data was untouched, including shadow bank tail
 for k in (0,1,3,4,6,7):
  start=6912 if k==7 else 0;assert c.banks[k][start:len(bankdata[k])]==bankdata[k][start:]
 assert c.mem[0xa200:0xa200+len(bankdata[2])]==bankdata[2]
print(f'PASS {count} combat frames across 4 stages: one flip per frame, zero visible VRAM writes, exact pixels vs clean reference; sprite banks intact')
