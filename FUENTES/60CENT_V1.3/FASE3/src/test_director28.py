from test_z80 import CPU,S,R,rowaddr
from pathlib import Path

def boot():
 c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main');return c

def call(c,label,slot=None,a=None):
 old=c.pc
 if slot is not None:c.ix=S[f'e{slot}']
 if a is not None:c.reg[7]=a
 c.push(0x7fff);c.pc=S[label]
 for _ in range(500000):
  if c.pc==0x7fff:break
  c.step()
 else:raise AssertionError(('timeout',label,hex(c.pc)))
 c.pc=old

def room(c,stage):
 c.set('stage',stage);c.pc=S['new_stage'];c.until('main')

def actors_clear(c):
 for n in range(4):c.set(f'e{n}_hp',0);c.set(f'e{n}_hit',0)

def place(c,slot,t,hp,x,y):
 for field,v in [('type',t),('hp',hp),('x',x),('y',y),('face',1),('pose',0),('hit',0),('cool',0),('retreat',0)]:c.set(f'e{slot}_{field}',v)
 c.write(S['director_state']+slot+1,0)

c=boot();count=0
for stage in range(3):
 room(c,stage);initial=sum(bool(c.var(f'e{n}_hp')) for n in range(4));assert initial in (3,4)
 count+=initial
 # exhaust reserves, verify every added enemy has valid type
 for i in range(10):
  actors_clear(c);call(c,'refill');assert c.var('reserveidx')==i+1;assert sum(bool(c.var(f'e{n}_hp')) for n in range(4))==1;count+=1
 actors_clear(c);call(c,'refill');assert c.var('reserveidx')==10 and not any(c.var(f'e{n}_hp') for n in range(4))
assert count==41
print('PASS 10 reserves per ordinary room; 41 total normal enemies per phase, 4 more per room')
# Full frames through normal gameplay: no writes to displayed VRAM.
c=boot();frames=0
for stage in range(4):
 room(c,stage)
 for keys in [0]*3+[2]*8+[6]*4+[16]*8+[64]*4+[0]*5+[32]+[17]*8+[18]*8+[0]*12:
  old=c.visible;w=c.visible_writes;c.frame(keys);assert c.visible==old^8 and c.visible_writes==w;frames+=1
print('PASS',frames,'gameplay frames, no visible VRAM writes')
# Normal vs director enemy, two strikes and counter recovery
c=boot();room(c,1);actors_clear(c);c.set('reserveidx',10);c.set('p_x',26);c.set('p_y',156);c.set('p_face',0);c.set('inv',0)
place(c,1,3,12,32,156);call(c,'director_init',1);assert c.read(S['director_state']+2)==1
place(c,0,3,12,40,175);call(c,'director_init',0);assert c.read(S['director_state']+1)==0
for _ in range(2):c.set('combo',0);call(c,'punch_hit',1)
assert c.var('e1_hp')==6 and c.read(S['director_state']+2)==3 and c.var('e1_cool')==20
call(c,'punch_hit',1);assert c.var('e1_hp')==6
# remove other enemy, keep enough player life, enemy should land twice when stationary
c.set('e0_hp',0);hp=c.var('p_hp');hits=[]
for i in range(25):
 old=c.var('p_hp');c.frame();new=c.var('p_hp')
 if old!=new:hits.append((i,old-new))
assert len(hits)>=2,(hits,c.var('e1_cool'),c.var('p_hp'),c.read(S['director_state']+2))
assert c.read(S['director_state']+2)==0, c.read(S['director_state']+2)
assert all(d==c.read(S['damages']+3) for _,d in hits),hits
print('PASS selective berserker, two hits, normal damage, guard ends',hits)
# UZI obtained through actual crate flow and three distinct shots with ammo decrement
c=boot();room(c,2);actors_clear(c);c.set('reserveidx',10);c.set('p_x',26);c.set('p_y',176);c.set('p_face',0);c.set('inv',0)
assert c.var('food_state')==1
c.frame(16)
for i in range(12):c.frame()
assert c.var('food_state')==2
for i in range(5):c.frame(2)
assert c.var('food_state')==0 and c.var('uzi')==3
c.screen(R/'CAPTURA_UZI_V028.png')
for j in range(3):
 place(c,0,1,6,40,176);place(c,1,3,12,44,176);place(c,2,1,6,42,140);place(c,3,1,6,14,176)
 c.set('p_x',30);c.set('p_y',176);c.set('p_face',0);c.set('attack',0);c.set('inv',250);c.frame(16)
 for k in range(5):c.frame()
 assert c.var('uzi')==2-j and c.var('e0_hp')==0 and c.var('e1_hp')==0 and c.var('e2_hp')==6 and c.var('e3_hp')==6,(j,c.var('uzi'),c.var('e0_hp'),c.var('e1_hp'),c.var('e2_hp'),c.var('e3_hp'))
 assert c.var('uzi_flash')>0
 if j==0:c.screen(R/'CAPTURA_UZI_RAFAGA_V028.png')
 for k in range(7):c.frame()
assert c.var('uzi')==0 and c.var('uzi_flash')==0
print('PASS real crate, pickup, three bursts, facing and depth, ammo exhausted')
# boss takes 3 from laser; direct contact/laser cannot stack in same hit stun interval
c=boot();room(c,3);c.set('p_x',26);c.set('p_y',156);c.set('p_face',0);c.set('e0_x',32);c.set('e0_y',156);c.set('special',250);c.set('p_type',5)
call(c,'laser_hit',0);assert c.var('e0_hp')==53
for i in range(10):call(c,'contact_hit',0);call(c,'laser_hit',0)
assert c.var('e0_hp')==53
c.set('e0_hit',0);call(c,'contact_hit',0);assert c.var('e0_hp')==50
c.set('special',0);c.set('p_type',0);c.set('e0_hit',0);c.set('uzi',3);call(c,'uzi_burst');assert c.var('e0_hp')==47 and c.var('uzi')==2
print('PASS boss damage 3 for laser/contact/UZI, no same-frame stack')
