from test_z80 import CPU,S,R
from assets_zx import rowaddr
from music11 import music
orig=(R/'assets/title/ORIGINAL.scr').read_bytes();title=(R/'TITULO.scr').read_bytes()
assert len(title)==len(orig)==6912
allowed={rowaddr(y)+x for y in range(176,192) for x in range(5,27)}|{6144+y*32+x for y in (22,23) for x in range(5,27)}
assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(orig,title)))
assert any(a!=b for a,b in zip(orig,title))
ph=1 if R.name=='FASE1' else 2
c=CPU();c.boot();assert c.displayed()==title
for i in range(1,129):
 c.step();c.until('title_wait'); assert c.var('title_anim')==i%64
 color=0x46 if i%64<20 else 0 if i%64<32 else 0x45 if i%64<52 else 0
 disp=c.displayed();assert disp[:6144]==title[:6144]
 for x in range(768):
  assert disp[6144+x]==(color if x//32 in (22,23) and 5<=x%32<27 else title[6144+x])
 if i in (20,32,64): c.screen(R/f'TITULO_FASE_{i}.png')
print('PASS original SCR unchanged outside footer; 128 IRQs, 2 cycles yellow/off/cyan/off')
c.keys=16;c.until('title_confirm_wait');assert c.var('title_confirm')==32;assert c.displayed()[6144+22*32+5]==0x47
assert c.mem[S['ay_buffer']:S['ay_buffer']+11]==music(ph,'start')[:11]
irq=c.irq;c.until('release');assert c.irq-irq==32
for _ in range(100):c.step()
assert c.pc!=S['main'];c.keys=0;c.until('main');assert c.var('music_loop')==1
assert c.mem[S['ay_buffer']:S['ay_buffer']+11]==music(ph,'game')[:11]
print('PASS distinct AY start jingle, 32 IRQ delay, held fire requires release, game theme starts')
c=CPU();c.boot();c.joy=16;c.until('title_confirm_wait');c.joy=0;c.until('main');print('PASS Kempston fire')
