from test_z80 import CPU,S,R,rowaddr

def boot():
 c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main');c.set('stage',3);c.pc=S['new_stage'];c.until('main');c.set('p_x',26);c.set('p_y',156);c.set('p_face',0);c.set('e0_x',32);c.set('e0_y',156);c.set('e0_face',1);c.set('inv',0);return c

def hit(c):
 pc=c.pc;c.ix=S['e0'];c.push(0x7fff);c.pc=S['punch_hit'];c.set('combo',0)
 for _ in range(50000):
  if c.pc==0x7fff:break
  c.step()
 else:raise AssertionError('hit routine')
 c.pc=pc
c=boot();assert c.var('e0_hp')==56
for _ in range(3):hit(c)
assert c.var('e0_hp')==47 and c.var('boss_guard')==1 and c.var('e0_cool')==24 and c.var('e0_hit')==0
for _ in range(3):hit(c)
assert c.var('e0_hp')==47
c.frame();c.screen(R/'CAPTURA_CONTRAATAQUE_V023.png');actual=c.displayed();assert actual[6144+64]==0xc6 and actual[6144+98:6144+122]==bytes([0x50])*24
for i in range(10):
 hit(c);c.frame()
assert c.var('p_hp')<32,(c.var('p_hp'),c.var('e0_cool'),c.var('boss_guard'))
for i in range(5):c.frame()
assert c.var('boss_guard')==0
c.set('p_x',26);hp=c.var('e0_hp');hit(c);assert c.var('e0_hp')==hp-3
# dodge by staying in a different depth lane throughout the counterattack.
c=boot()
for _ in range(3):hit(c)
c.set('p_y',180)
for i in range(20):c.frame()
assert c.var('p_hp')==32 and c.var('boss_guard')==0
# special bypass: true runtime special; laser routine direct call with valid geometry
c=boot()
for _ in range(3):hit(c)
c.set('special',250);c.set('p_type',5);c.ix=S['e0'];c.push(0x7fff);c.pc=S['laser_hit']
for _ in range(50000):
 if c.pc==0x7fff:break
 c.step()
assert c.var('e0_hp')==44 and c.var('boss_guard')==0,c.var('e0_hp')
c.pc=S['main'];c.frame();c.screen(R/'CAPTURA_BARRA_JEFE_V023.png')
assert c.visible_writes==0
print('PASS 3 hits, guard vs repeated hits, counterattack damage, dodge, vulnerability restored, ANTISYSTEM bypass, exact health bar')
