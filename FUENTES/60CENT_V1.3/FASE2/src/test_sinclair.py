"""Exercise enemy death, reserve refill and player death with actual emitted Z80 routines."""
from test_z80 import CPU,S,R
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main');c.frame()
def run(n):
 c.push(0x7fff);c.pc=S[n]
 for _ in range(500000):
  if c.pc==0x7fff:return
  c.step()
 raise AssertionError(n)
c.ix=S['e0'];c.reg[7]=255;run('damage');assert c.var('e0_hp')==0 and c.var('e0_hit')==12
vis=[]
for j in range(12):
 c.ix=S['e0'];run('enemy');h=c.var('e0_hit');vis.append(bool(h and h&2));assert c.var('e0_hp')==0
assert vis==[True,True,False,False,True,True,False,False,True,True,False,False],vis
old=c.var('reserveidx');run('refill');assert c.var('reserveidx')==old+1 and c.var('e0_hp')>0
# drain reserves without exceeding slot count
for _ in range(9):
 c.set('e0_hp',0);c.set('e0_hit',0);run('refill')
assert c.var('reserveidx')==10
c.set('e0_hp',0);c.set('e0_hit',0);run('refill');assert c.var('e0_hp')==0
lives=c.var('lives');run('p_die');assert c.var('p_death')==12 and c.var('p_pose')==11 and c.var('p_hp')==0
for _ in range(11):run('player');assert c.var('p_pose')==11 and c.var('lives')==lives
run('player');assert c.var('lives')==lives-1 and c.var('p_hp')==32
print('PASS death flash, no HP/attacks after defeat, reserve refill cap, only 60 down pose and respawn')
