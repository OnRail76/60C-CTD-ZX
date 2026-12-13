import sys, pathlib
from test_z80 import CPU,S
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
c=CPU();c.boot();c.screen(out/'titulo.png');c.keys=16;c.until('release');c.keys=0;c.until('main')
for j in range(4):
 c.set('stage',j);c.pc=S['new_stage'];c.until('main');c.frame();c.screen(out/f'tramo{j+1}.png')
 if j==3:
  c.set('p_x',25);c.set('p_y',156);c.set('p_face',0);c.set('e0_x',37);c.set('e0_y',156);c.set('e0_face',1);c.frame();c.screen(out/'jefe.png')
print(out)
