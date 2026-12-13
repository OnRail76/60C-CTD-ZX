from test_z80 import *
from assets_zx import scr
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
for stage,expected in [(1,[1,3,6,2]),(2,[2,3,1,6]),(3,[4,0,0,0])]:
 c.set('stage',stage);c.pc=S['new_stage'];c.until('main');assert [c.var(f'e{i}_type') for i in range(4)]==expected
 target=scr(Image.open(R/'assets/street'/f'TRAMO_{stage+1}.png'),bytes(768))[:6144];assert c.mem[0x6000:0x7800]==target
 c.frame(0);assert c.drawn_count()==1+sum(x!=0 for x in expected);c.screen(R/f'CAPTURA_TRAMO_{stage+1}_ZX.png')
 print('PASS stage',stage+1,'tile map, enemies, draw order')
 # exercise several combat frames (avoid state injection during frame)
 for _ in range(8):c.frame(16)
# forced victory via status after simulated defeat (not a full playthrough)
for i in range(4):c.set(f'e{i}_hp',0);c.set(f'e{i}_hit',0)
c.keys=0;c.step();c.until('endwait');assert c.var('stage')==4;print('PASS victory screen transition (forced stage/defeat)')
