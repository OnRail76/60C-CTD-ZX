"""Game over across all phases: install phase resident and banks, force final life loss, then exercise the actual rewind loader with ROM reads substituted."""
import json,struct,functools
from pathlib import Path
import test_z80 as z
root=z.R.parent; first=json.loads((root/'FASE1/SYMBOLS.json').read_text());raw=(root/'FASE1/60CENT_MULTICARGA_V0.28.tap').read_bytes(); blocks=[];off=0
while off<len(raw):
 n=struct.unpack_from('<H',raw,off)[0];b=raw[off+2:off+2+n];assert functools.reduce(int.__xor__,b,0)==0;blocks.append(b[1:-1]);off+=2+n
for phase in range(1,6):
 p=root/f'FASE{phase}';z.S=json.loads((p/'SYMBOLS.json').read_text());c=z.CPU();resident=(p/'RESIDENT_8000.bin').read_bytes();c.mem[0x8000:0x8000+len(resident)]=resident;c.mem[0x7b00:0x8000]=(p/'EXTENSION_7B00.bin').read_bytes()
 for k in (0,1,3,4,6,7):
  b=(p/f'bancos/BANK_{k}.bin').read_bytes();c.banks[k][:len(b)]=b
 c.pc=z.S['start'];c.until('title_wait');c.keys=16;c.until('release');c.keys=0;c.until('main');c.set('stage',2);c.set('score',25);c.set('lives',1);c.set('p_death',1);c.step();c.until('endwait');assert c.var('lives')==0
 c.keys=16;c.until('release');c.keys=0
 if phase>1:
  c.until('rewind_wait');c.loadq=list(blocks);c.keys=16;c.until('release');c.keys=0;c.until('rewind_load');
  for _ in range(500000):
   if c.pc==0x8000:break
   c.step()
  else:raise AssertionError('no reload')
  z.S=first;c.until('loading_wait');c.anykey=True;c.until('loading_release_after');c.anykey=False
 c.until('title_wait');assert c.displayed()==(root/'FASE1/TITULO.scr').read_bytes();c.keys=16;c.until('release');c.keys=0;c.until('main');assert [c.var(x) for x in ('stage','lives','score','p_hp')]==[0,3,0,32];print('PASS TAP game over phase',phase,'-> El Barrio, score 0 lives 3 HP 32',flush=True)
