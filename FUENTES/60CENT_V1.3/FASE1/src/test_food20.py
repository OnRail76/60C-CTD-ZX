from test_z80 import CPU,S,R,rowaddr
from arcade08 import font
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
def room(hp=8):
 c.set('stage',1);c.pc=S['new_stage'];c.until('main')
 for i in range(4):
  c.set(f'e{i}_hp',0);c.set(f'e{i}_hit',0)
 c.set('reserveidx',10);c.set('p_hp',hp);c.set('p_x',26);c.set('p_y',176);c.set('inv',0)
 assert c.var('food_state')==1

def frame(k=0):
 w=c.visible_writes;c.frame(k);assert c.visible_writes==w

def phrase():
 text='@EL POLLO POPEYE ES LA POLLA!'.center(32);f=font();return b''.join(bytes(f[(ord(ch)-32)*8+y] for ch in text) for y in range(8))
def hud():
 s=c.displayed();return b''.join(s[rowaddr(y):rowaddr(y)+32] for y in range(8))
room();frame();c.screen(R/'CAPTURA_CAJA_V020.png');assert c.var('food_state')==1
# Facing away: no break.
c.set('p_face',1);frame(16)
for _ in range(12):frame()
assert c.var('food_state')==1
# Facing toward box, normal strike opens it.
c.set('p_face',0);frame(16)
for _ in range(12):frame()
assert c.var('food_state')==2 and c.var('p_hp')==8
c.screen(R/'CAPTURA_POLLO_V020.png')
# Walk toward item, collect once.
for _ in range(5):frame(2)
assert c.var('food_state')==0 and c.var('p_hp')==24 and c.var('food_timer')>0
assert hud()==phrase();c.screen(R/'CAPTURA_MENSAJE_V020.png')
for _ in range(50):frame(1)
assert c.var('food_timer')==0 and c.var('p_hp')==24 and hud()!=phrase()
for y in range(165,177):
 off=rowaddr(y)+15;assert c.displayed()[off:off+2]==c.mem[0x6000+off:0x6000+off+2]
# Reset room (cap and no collection when jumping or special).
room(29);c.set('food_state',2);c.set('p_x',32);c.set('jump',9);frame();assert c.var('food_state')==2 and c.var('p_hp')==29
c.set('jump',0);c.set('special',100);c.set('p_type',5);frame();assert c.var('food_state')==2
c.set('special',0);c.set('p_type',0);frame();assert c.var('food_state')==0 and c.var('p_hp')==32 and c.var('sfxkind')==12
# No duplicate pickup.
for _ in range(3):frame()
assert c.var('p_hp')==32 and c.var('food_state')==0
print('PASS box strike, facing, collection, +16 cap32, message, expiration, no ghosts, no double pickup, jump/special restrictions')
