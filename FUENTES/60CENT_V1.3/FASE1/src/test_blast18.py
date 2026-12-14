from test_z80 import CPU,S,R
from PIL import Image
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
for n in ('e0','e1','e3'):
 c.set(n+'_hp',0);c.set(n+'_hit',0)
c.set('reserveidx',10);c.set('p_x',32);c.set('p_y',155);c.set('p_hp',32);c.set('inv',255);c.set('e2_x',37);c.set('e2_y',155);c.set('e2_cool',0)
# Real fire input, allowing the usual windup.
for _ in range(10):
 c.frame(16)
 if c.var('e2_hp')==0:break
assert c.var('e2_hp')==0 and c.var('score')==1 and c.var('e2_pose')==8 and c.var('e2_hit')==5
assert c.var('sfxkind')==11
p0=c.var('p_hp');poses=[];img=[]
for j in range(5):
 assert c.var('e2_hp')==0 and c.var('p_hp')==p0
 assert c.drawn_count()==2
 poses.append(c.var('e2_pose'))
 if j in (0,1,3):
  p=R/f'EXPLOSION_{j}.png';c.screen(p);img.append(Image.open(p).copy())
 c.frame(0)
assert poses==[8,9,9,10,10],poses
assert c.var('e2_hit')==0 and c.drawn_count()==1 and c.var('score')==1 and c.visible_writes==0
assert any(c.ports[i]==(0xfffd,7) and c.ports[i+1]==(0xbffd,0x1c) for i in range(len(c.ports)-1))
assert any(c.ports[i]==(0xfffd,6) and 16<=c.ports[i+1][1]<=31 for i in range(len(c.ports)-1) if c.ports[i+1][0]==0xbffd)
canvas=Image.new('RGB',(768*3,576));
for i,im in enumerate(img):canvas.paste(im,(768*i,0))
canvas.save(R/'EXPLOSION_PATINETE.png')
print('PASS actual fire input, 3 explosion poses over 5 visible updates, AY noise registers, no repeated score or collision, no visible VRAM writes, cleanup')
