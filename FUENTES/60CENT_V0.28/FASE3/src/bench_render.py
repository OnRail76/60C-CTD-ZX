"""Nominal active Z80 T-states in functional harness, not ULA or real FPS.
Usage: python /path/to/bench_render.py /path/to/project
LDIR counted by bytes, interrupts counted as executed, HALT idle time excluded.
"""
import sys
from pathlib import Path
if len(sys.argv)>1:sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'src'))
from test_z80 import CPU,S
class Timed(CPU):
 def __init__(self):super().__init__();self.t=0
 def step(self):
  p=self.pc; o=self.read(p); q=self.read(p+1); n=0
  if p==0x0556:n=0 # ROM load trap; outside benchmark
  elif o==0x76:n=4+19 # HALT instruction + IM2 acknowledge; excludes actual idle time
  elif 0x40<=o<0x80:n=7 if ((o>>3)&7)==6 or (o&7)==6 else 4
  elif 0x80<=o<0xc0:n=7 if (o&7)==6 else 4
  elif o&0xc7==0x06:n=10 if ((o>>3)&7)==6 else 7
  elif o&0xc7 in (4,5):n=11 if ((o>>3)&7)==6 else 4
  elif o&0xcf==1:n=10
  elif o&0xcf==9:n=11
  elif o&0xcf in (3,11):n=6
  elif o in (0x32,0x3a):n=13
  elif o in (0x22,0x2a):n=16
  elif o in (0x12,0x1a):n=7
  elif o&0xc7==0xc6:n=7
  elif o==0xc3 or o&0xc7==0xc2:n=10
  elif o==0xcd or o&0xc7==0xc4:n=17 if o==0xcd or self.cond((o>>3)&7) else 10
  elif o==0xc9:n=10
  elif o&0xc7==0xc0:n=11 if self.cond((o>>3)&7) else 5
  elif o&0xcf in (0xc1,0xc5):n=11 if o&15==5 else 10
  elif o==0x10:n=13 if self.reg[0]!=1 else 8
  elif o in (0xeb,0x2f,0x37,0xf3,0xfb):n=4
  elif o in (0xd3,0xdb):n=11
  elif o==0xcb:n=12 if q&7==6 and 0x40<=q<0x80 else 15 if q&7==6 else 8
  elif o==0xdd:n={0x21:14,0xe1:14,0x7e:19,0x77:19,0x36:19,0x34:23,0x35:23}[q]
  elif o==0xed:
   if q==0xb0:n=21*(self.rr(0) or 65536)-5
   else:n={0xa0:16,0x79:12,0x78:12,0x44:8,0x47:9,0x5e:8,0x4d:14}[q]
  else:raise AssertionError((hex(p),hex(o)))
  self.t+=n;super().step()
c=Timed();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main')
for stage in range(4):
 c.set('stage',stage);c.pc=S['new_stage'];c.until('main');ts=[];ins=[]
 for i in range(12):
  t=c.t;st=c.steps;c.frame(2 if i%4<2 else 1);ts.append(c.t-t);ins.append(c.steps-st)
 print(f'Tramo {stage+1}: T nominales activos media={round(sum(ts[2:])/10)} pico={max(ts[2:])}; instrucciones harness media={round(sum(ins[2:])/10)}')
