from test_z80 import CPU,S,R
import json
from PIL import Image
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
c.set('stage',1);c.pc=S['new_stage'];c.until('main');c.set('p_x',12);c.set('p_y',169)
for i,(t,x,y) in enumerate([(6,23,174),(1,34,152),(2,43,177),(3,52,153)]):
 for n,v in [('type',t),('hp',4 if t==6 else 8),('x',x),('y',y),('face',1),('pose',0),('cool',8),('hit',0)]:c.set(f'e{i}_{n}',v)
c.frame(0);c.screen(R/'CAPTURA_REPARTO_PASEO_ZX.png');assert c.drawn_count()==5
for n in ('sin','blasphemy','pater','papa','dog'):
 q=R/'assets'/n/'frames';assert len({(q/f'walk_{i}_D.png').read_bytes() for i in range(1,5)})==4
# A single normal enemy test (dog) in melee range.
for i in range(1,4):c.set(f'e{i}_hp',0);c.set(f'e{i}_hit',0)
c.set('p_x',23);c.set('p_y',174);c.set('p_face',0);c.set('e0_x',27);c.set('e0_y',174);c.set('e0_hp',4);c.set('combo',2);c.ix=S['e0'];c.push(0x7fff);c.pc=S['punch_hit']
for i in range(100000):
 if c.pc==0x7fff:break
 c.step()
assert c.var('e0_hp')==0
print('PASS four ordinary enemy types coexist, distinct walking poses, dog can be hit and defeated')
