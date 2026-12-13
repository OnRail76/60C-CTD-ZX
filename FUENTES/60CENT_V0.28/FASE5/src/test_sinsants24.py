from test_z80 import CPU,S,R
from pathlib import Path
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
for st in range(4):
 c.set('stage',st);c.pc=S['new_stage'];c.until('main');c.set('p_x',12);c.set('p_y',175)
 if st<3:
  for i,(t,x,y) in enumerate([(1,25,153),(2,36,180),(3,48,150),(1,51,180)]):
   for n,v in [('type',t),('hp',[0,6,12,8][t]),('x',x),('y',y),('face',1),('pose',0),('cool',8),('hit',0)]:c.set(f'e{i}_{n}',v)
 else:
  c.set('e0_x',42);c.set('e0_y',164);c.set('e0_face',1);c.set('e0_cool',8)
 c.frame(0);c.screen(R/f'CAPTURA_SINSANTS_TRAMO_{st+1}.png');assert c.drawn_count()==(2 if st==3 else 5)
for n in ('sin','blasphemy','pater','papa'):
 q=R/'assets'/n/'frames';assert len({(q/f'walk_{i}_D.png').read_bytes() for i in range(1,5)})==4
print('PASS station rooms, three enemy types together, unique walk frames, final boss HUD')
