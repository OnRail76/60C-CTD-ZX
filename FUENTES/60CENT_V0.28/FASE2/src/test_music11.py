from test_z80 import CPU,S,R
from music11 import music
ph=1 if R.name=='FASE1' else 2
c=CPU();c.boot()
def call(name):
 c.push(0x7fff);c.pc=S[name]
 for _ in range(10000):
  if c.pc==0x7fff:return
  c.step()
 raise AssertionError(name)
for mode in ('game','title','over','win','start'):
 call('music_'+mode);raw=music(ph,mode);n=len(raw)//11
 for i in range(n):
  got=bytes(c.mem[S['ay_buffer']:S['ay_buffer']+11]);assert got==raw[11*i:11*i+11],(mode,i,got,raw[11*i:11*i+11]);call('music_advance')
 assert bytes(c.mem[S['ay_buffer']:S['ay_buffer']+11])==(raw[:11] if mode=='game' else raw[-11:]); print('PASS',mode,n,'rows, wrap or silent tail, exact AY register values')
