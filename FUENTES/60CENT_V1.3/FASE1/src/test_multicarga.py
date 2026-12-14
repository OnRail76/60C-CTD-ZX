from pathlib import Path
import test_z80 as z
import json,struct,functools
from PIL import Image
from assets_zx import scr
r=z.R; raw=(r/'60CENT_MULTICARGA_V0.28.tap').read_bytes();i=0;blocks=[]
while i<len(raw):
 n=struct.unpack_from('<H',raw,i)[0];b=raw[i+2:i+2+n];assert len(b)==n and functools.reduce(int.__xor__,b,0)==0;blocks.append(b);i+=n+2
assert i==len(raw) and len(blocks)==49
c=z.CPU();c.loadq.extend(b[1:-1] for b in blocks[12:]);c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main');c.set('lives',2);c.set('score',27)
for ph in (2,3,4,5):
 nxt=r.parent/f'FASE{ph}';ns=json.loads((nxt/'SYMBOLS.json').read_text());off=12+(ph-2)*9
 assert blocks[off+2][1:-1]==(nxt/'EXTENSION_7B00.bin').read_bytes();assert blocks[off][1:-1]==(nxt/'RESIDENT_8000.bin').read_bytes();assert blocks[off+1][1:-1]==(nxt/'loading/60_CENT_LOADING.scr').read_bytes()
 c.set('stage',3);c.pc=z.S['new_stage'];c.until('main')
 for j in range(4):c.set(f'e{j}_hp',0);c.set(f'e{j}_hit',0)
 c.step();c.until('endwait');assert c.var('stage')==4;c.keys=16;c.until('release');c.keys=0
 for _ in range(500000):
  if c.pc==0x8000:break
  c.step()
 else:raise AssertionError('continuation did not arrive')
 z.S=ns;c.until('loading_wait');assert c.var('continue_flag')==1 and c.mem[0x4000:0x5b00]==blocks[off+1][1:-1]
 c.screen(nxt/'CAPTURA_TRANSICION_ZX.png');c.anykey=True;c.until('loading_release_after');c.anykey=False;c.until('main');assert c.var('score')==27 and c.var('lives')==2 and c.var('p_hp')==32 and c.var('stage')==0
 assert c.mem[0x6000:0x7800]==scr(Image.open(nxt/'assets/street/TRAMO_1.png'),bytes(768))[:6144];c.frame();c.screen(nxt/'CAPTURA_MULTICARGA_ZX.png');print('PASS phase',ph,'SCR exact, resident replaced, six banks, preserved lives and score, map')
assert len(c.loadq)==1
c.set('stage',3);c.pc=z.S['new_stage'];c.until('main')
for j in range(4):c.set(f'e{j}_hp',0);c.set(f'e{j}_hit',0)
c.step();c.until('endwait');c.keys=16;c.until('release');c.keys=0;c.until('final_hold');assert not c.loadq
assert c.displayed()==(nxt/'loading/FINAL.scr').read_bytes()==blocks[-1][1:-1]
c.screen(nxt/'CAPTURA_FINAL_ZX.png');print('PASS all 49 TAP blocks, four transitions and byte-exact official ending (forced victory, simulated ROM tape reads)')

# 250 interrupts with byte-exact illustration; held fire cannot skip it.
irq=c.irq;c.until('final_fire');assert c.irq-irq==250,(c.irq-irq);c.screen(nxt/'CAPTURA_FINAL_PULSA_FUEGO_V028.png')
c.keys=16;c.until('release');c.keys=0;c.until('rewind_wait');c.screen(nxt/'CAPTURA_REBOBINAR_V028.png')
# Rewind actual TAP block stream in simulator, including headers and BASIC block.
c.loadq.extend(b[1:-1] for b in blocks);c.keys=16;c.until('release');c.keys=0;c.until('rewind_load');
for _ in range(500000):
 if c.pc==0x8000:break
 c.step()
else:raise AssertionError('no return to initial resident')
z.S=json.loads((r/'SYMBOLS.json').read_text());c.until('loading_wait');c.anykey=True;c.until('loading_release_after');c.anykey=False;c.until('title_wait');assert c.displayed()==(r/'TITULO.scr').read_bytes();assert len(c.loadq)==len(blocks)-12
c.keys=16;c.until('release');c.keys=0;c.until('main');assert c.var('lives')==3 and c.var('score')==0 and c.var('p_hp')==32 and c.var('stage')==0
print('PASS final 250 IRQs, prompt, rewind TAP headers, first title and clean restart')
