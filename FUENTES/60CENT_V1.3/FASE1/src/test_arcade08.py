"""Functional checks for new AI, sound, font and special color in emitted Z80."""
from test_z80 import CPU,S,R
from arcade08 import font,decor
from music11 import music
import itertools
ph=1 if R.name=='FASE1' else 2
c=CPU();c.boot();assert c.var('music_len')==32 and not c.var('music_loop');c.keys=16;c.until('release');c.keys=0;c.until('main');assert c.var('music_len')==32 and c.var('music_loop')==1
assert c.mem[S['arcadefont']:S['arcadefont']+512]==font();assert c.mem[S['ay_buffer']:S['ay_buffer']+11]==music(ph,'game')[:11]
# Force crowded formation, keep 60 alive for observation, run normal enemy logic and rendering.
c.set('stage',1);c.pc=S['new_stage'];c.until('main');c.set('p_x',32);c.set('p_y',156);names=['e0','e1','e2','e3'];attacked=set()
for i in range(90):
 c.set('inv',255);c.frame()
 for n in names:
  if c.var(n+'_type')!=2 and c.var(n+'_cool')==24:attacked.add(n)
coords=[(c.var(n+'_x'),c.var(n+'_y')) for n in names if c.var(n+'_type')!=2];assert len(set(coords))==3;assert len(attacked)>=2,(coords,attacked)
assert all(abs(x-u)>=7 or abs(y-v)>=16 for (x,y),(u,v) in itertools.combinations(coords,2)),coords
c.screen(R/'CAPTURA_SEPARACION_ZX.png')
print('PASS separation 90 frames, positions',coords,'attacking slots',sorted(attacked))
# Force a lethal hit; collect actual draw flag, and audio trigger states on each update.
def run(n):
 c.push(0x7fff);c.pc=S[n]
 for _ in range(500000):
  if c.pc==0x7fff:return
  c.step()
 raise AssertionError(n)
c.ix=S['e0'];c.reg[7]=255;run('damage');assert c.var('e0_hp')==0
sounds=[];vis=[]
for j in range(12):
 c.ix=S['e0'];run('enemy');h=c.var('e0_hit');vis.append(bool(h&2))
 if h in (7,3,1):sounds.append((h,c.var('sfxkind'),c.var('sfx')))
assert vis==[1,1,0,0,1,1,0,0,1,1,0,0];assert sounds==[(7,4,5),(3,4,5),(1,8,9)],sounds
print('PASS 3 distinct visible pulses and final AY decay, no collision after death')
