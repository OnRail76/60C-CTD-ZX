from test_z80 import CPU,S,R
from functools import reduce
import struct
scr=(R/'loading'/'60_CENT_LOADING.scr').read_bytes()
# screen loaded first, stays intact after all data has been read
c=CPU();c.anykey=True;c.until('loading_beep');assert not c.loadq
assert c.mem[0x4000:0x5b00]==scr
c.until('loading_release');assert c.beeps==[16,0]*120+[0]
for _ in range(500):c.step()
assert c.pc!=S['title'] and c.mem[0x4000:0x5b00]==scr
c.anykey=False;c.until('loading_wait')
for _ in range(500):c.step()
assert c.mem[0x4000:0x5b00]==scr
c.anykey=True;c.until('loading_release_after')
for _ in range(500):c.step()
assert c.mem[0x4000:0x5b00]==scr
c.anykey=False;c.until('title_wait');assert c.mem[0x4000:0x5b00]==(R/'TITULO.scr').read_bytes()
print('PASS completion beep, held key rejected, new key and release required, title separate')
# Kempston FIRE press/release, and disconnected FF port ignored
c=CPU();c.joy=16;c.until('loading_release');c.joy=0;c.until('loading_wait');c.joy=16;c.until('loading_release_after');c.joy=0;c.until('title_wait');print('PASS Kempston fire edge')
# tape structure and exact original SCR
b=(R/'60CENT_FASE3_LINK_V0.28.tap').read_bytes();i=0;blocks=[]
while i<len(b):
 n=struct.unpack_from('<H',b,i)[0];v=b[i+2:i+2+n];assert len(v)==n and reduce(int.__xor__,v,0)==0;blocks.append(v);i+=n+2
assert i==len(b) and len(blocks)==31 and blocks[4][0]==255 and blocks[4][1:-1]==scr
print('PASS exact original SCR is first raw data block')
