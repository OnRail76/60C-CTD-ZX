from test_z80 import CPU,S,R
import itertools
c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
def run(label):
 c.push(0x7fff);c.pc=S[label]
 for _ in range(500000):
  if c.pc==0x7fff:return
  c.step()
 raise AssertionError(label)
names=['e0','e1','e2','e3'];n='e0'
for name in names:
 c.set(name+'_hp',0);c.set(name+'_hit',0)
c.set('p_x',32);c.set('p_y',156);c.set('inv',255);c.set(n+'_hp',6);c.set(n+'_type',1);c.set(n+'_x',46);c.set(n+'_y',156);c.set(n+'_cool',0);c.set(n+'_anim',0);c.set(n+'_retreat',0);c.ix=S[n]
# Four consecutive updates, actual 4px movement and four distinct walk poses.
for i in range(4):
 run('enemy');assert c.var(n+'_x')==45-i and c.var(n+'_pose')==i+1
# Force attack recovery at a safe position, no motion and no cycle change.
c.set(n+'_x',37);c.set(n+'_cool',8)
for i in range(8):
 run('enemy');assert c.var(n+'_x')==37 and c.var(n+'_y')==156 and c.var(n+'_pose')==0
assert c.var(n+'_retreat')==4
for i in range(4):
 run('enemy');assert c.var(n+'_x')==38+i and c.var(n+'_pose')==i+1
for i in range(4):
 run('enemy');assert c.var(n+'_x')==40-i and c.var(n+'_pose')==i+1
# Hard blocked at edge: must remain static, no fake walk.
c.set(n+'_x',54);c.set(n+'_retreat',4)
for i in range(4):
 run('enemy');assert c.var(n+'_x')==54 and c.var(n+'_pose')==0
# Stationary attack/idle must not be repositioned by other enemies.
# Check a crowded wave over 160 normal updates.
c.set('stage',1);c.pc=S['new_stage'];c.until('main');c.set('p_x',32);c.set('p_y',156)
walking=0;idle=0;retreats=0;attackers=set();prev={}
for i in range(160):
 c.set('inv',255);c.frame()
 for n in names:
  if not c.var(n+'_hp') or (R.name=='FASE1' and c.var(n+'_type')==2):continue
  x,y,pose,cool,retreat=[c.var(n+'_'+v) for v in ('x','y','pose','cool','retreat')]
  if cool==24:attackers.add(n)
  if n in prev:
   ox,oy,op,oc,orr=prev[n]
   if 1<=pose<=4:
    assert (x,y)!=(ox,oy),(i,n,x,y,pose);walking+=1
   if pose==0 and cool:
    assert (x,y)==(ox,oy),(i,n,'sliding idle');idle+=1
   if retreat and (x,y)!=(ox,oy):retreats+=1
   assert abs(x-ox)<=1 and abs(y-oy)<=2,(i,n,'shove',x,y,ox,oy)
  prev[n]=(x,y,pose,cool,retreat)
assert walking>0 and idle>0 and retreats>0 and len(attackers)>=2
print('PASS four actual steps, static recovery, four-step retreat and return, blocked idle, 160 crowded updates:',walking,'moving poses,',idle,'static recovery frames,',retreats,'retreat moves, attackers',sorted(attackers))
