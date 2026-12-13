"""V0.17: test actual Z80 scooter path, generous strike, one-hit death."""
from test_z80 import CPU,S,R
import json
from PIL import Image
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
def run(n):
 c.push(0x7fff);c.pc=S[n]
 for _ in range(500000):
  if c.pc==0x7fff:return
  c.step()
 raise AssertionError(n)
name='e2';c.ix=S[name];assert c.var(name+'_type')==2
assert c.var(name+'_x')==57 and c.var(name+'_face')==1 and c.var(name+'_hp')==1
c.set('p_x',32);c.set('p_y',156);c.set('p_hp',32);c.set('inv',0);c.set('jump',0);c.set(name+'_y',156);c.set(name+'_x',36);run('enemy');assert c.var('p_hp')==29 and c.var(name+'_x')==34
c.set('inv',0);c.set('jump',5);run('enemy');assert c.var('p_hp')==29;c.set('jump',0);c.set('inv',255)
for i in range(20):
 run('enemy')
 if c.var(name+'_cool'):break
assert c.var(name+'_x')==6 and c.var(name+'_cool')==22
hp=c.var(name+'_hp');c.set('p_x',6);c.set('p_face',0);c.set('p_y',156);run('punch_hit');assert c.var(name+'_hp')==hp;run('laser_hit');assert c.var(name+'_hp')==hp
c.set('p_y',175)
for i in range(22):run('enemy')
assert c.var(name+'_face')==0 and c.var(name+'_cool')==0 and c.var(name+'_y')==175
run('enemy');assert c.var(name+'_x')==8
# strike with 22px depth difference and 40px horizontal separation, opposite facing.
# Test accepted area, just outside each boundary, and score exactly once.
for face in (0,1):
 for sx in (-1,1):
  for dy in (-23,-22,0,22,23):
   for dx in (0,10,11):
    c.set(name+'_hp',1);c.set(name+'_hit',0);c.set(name+'_cool',0);c.set(name+'_x',32+sx*dx);c.set(name+'_y',156+dy);c.set('p_x',32);c.set('p_y',156);c.set('p_face',face);c.set('score',0);run('punch_hit');ok=abs(dy)<=22 and dx<=10
    assert c.var(name+'_hp')==int(not ok),(face,dx,dy)
    assert c.var('score')==int(ok)
    if ok:
     assert c.var(name+'_hit')==6;run('punch_hit');assert c.var('score')==1
# Active hit window, using player routine rather than calling damage directly.
for atk in (9,8,7,6,5):
 c.set(name+'_hp',1);c.set(name+'_hit',0);c.set(name+'_cool',0);c.set(name+'_x',37);c.set(name+'_y',176);c.set('p_x',32);c.set('p_y',156);c.set('p_face',1);c.set('attack',atk);c.set('p_hit',0);c.set('special',0);c.set('jump',0);c.set('keys',16);run('player');assert c.var(name+'_hp')==0,atk
c.ix=S[name];x=c.var(name+'_x');y=c.var(name+'_y');
for j in range(6):run('enemy');assert c.var(name+'_x')==x and c.var(name+'_y')==y
assert c.var(name+'_hit')==0
m=json.loads((R/'assets/blasphemy/frames.json').read_text());assert m['width']==48 and m['height']==56
for side in ('D','I'):
 imgs={Image.open(R/'assets/blasphemy/frames'/(f['name']+'.png')).tobytes() for f in m['frames'] if f['name'].endswith(side) and not f['name'].startswith('blast')};assert len(imgs)==2
print('PASS scooter: 60 hitbox cases, 5 active attack updates, one-hit kill, no extra score, short stationary death, jump dodge, hidden return, original two poses')
