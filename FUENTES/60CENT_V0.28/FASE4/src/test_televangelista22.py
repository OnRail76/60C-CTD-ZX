from test_z80 import CPU,S,R
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main');c.set('stage',3);c.pc=S['new_stage'];c.until('main')
# Boss alone, fixed lane, player far away; normal AI creates windup then fireball.
c.set('p_x',12);c.set('p_y',156);c.set('e0_x',46);c.set('e0_y',156);c.set('inv',0)
for i in range(20):
 c.frame(0)
 if c.var('ball'):break
assert c.var('ball') and c.var('e0_pose')==6 and c.var('ballface')==1,(i,c.var('ball'),c.var('e0_pose'));c.screen(R/'CAPTURA_DESCARGA_TELEVANGELISTA_ZX.png')
for i in range(25):
 c.frame(0)
 if c.var('p_hp')<32:break
assert c.var('p_hp')==27 and c.var('ball')==0,(i,c.var('p_hp'))
# Close range attack (no special) does damage through the existing book strike strike window.
c.set('p_x',27);c.set('p_y',156);c.set('e0_x',34);c.set('e0_y',156);c.set('e0_cool',0);c.set('e0_retreat',0);c.set('e0_hit',0);c.set('inv',0);c.set('p_hit',0)
for i in range(15):
 c.frame(0)
 if c.var('p_hp')<27:break
assert c.var('p_hp')==21,(i,c.var('p_hp'))
assert c.visible_writes==0;print('PASS boss ranged telegraph, projectile travel, hit 5HP, book strike 6HP, no displayed screen writes')
