#!/usr/bin/env python3
"""60 CENT V0.28 +3 disk transport. No graphics/game logic changes.
Builds an auto-booting 80-cylinder double-sided 9x512 DSK, raw sector stream.
Uses a polled uPD765 non-DMA READ DATA (MFM) for track-sized groups.
"""
from pathlib import Path
import sys, struct, json, hashlib, math
from asm import Asm
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent
OUT=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
OUT.mkdir(parents=True,exist_ok=True)
NZ,Z,NC,CY,M,P=0xc2,0xca,0xd2,0xda,0xfa,0xf2
W=lambda n:struct.pack('<H',n)

def fdc(a, boot_mode=False):
 E,L,J,C,A,S,H,D,B,SET=a.emit,a.label,a.jp,a.call,a.lda,a.sta,a.hl,a.de,a.bc,a.set
 # command and result byte routines. Delay allows RQM to settle on actual hardware.
 L('send');E(0xc5,0xd5,0xe5,0x5f);H(0);B(0x2ffd)
 L('send_wait');E(0xed,0x78,0xe6,0xc0,0xfe,0x80);J('send_ok',Z);E(0x2b,0x7c,0xb5);J('send_wait',NZ);J('fatal')
 L('send_ok');E(0x06,0x3f,0x7b,0xed,0x79);E(0,0,0,0,0,0,0,0,0,0);E(0xe1,0xd1,0xc1,0xc9)
 L('recv');E(0xc5,0xe5);H(0);B(0x2ffd)
 L('recv_wait');E(0xed,0x78,0xe6,0xc0,0xfe,0xc0);J('recv_ok',Z);E(0x2b,0x7c,0xb5);J('recv_wait',NZ);J('fatal')
 L('recv_ok');E(0x06,0x3f,0xed,0x78);E(0,0,0,0,0,0,0,0,0,0,0xe1,0xc1,0xc9)
 L('delay');E(0xc5);L('delay_loop');E(0x0b,0x78,0xb1);J('delay_loop',NZ);E(0xc1,0xc9)
 L('motor_on');A('motor');E(0xb7,0xc0);B(0x1ffd);E(0x3e,0x0c,0xed,0x79);B(0);C('delay');C('delay');SET('motor',1)
 # specify step-rate 6ms at 250kbps, head unload 240ms, non-DMA, head load ~4ms.
 for val in (3,0xdf,3):E(0x3e,val);C('send')
 E(0xc9)
 L('motor_off');B(0x1ffd);E(0x3e,4,0xed,0x79,0xaf);S('motor');E(0xc9)
 # SEEK only when physical cylinder changes. Head select in READ DATA.
 if not boot_mode:
  L('seek');A('cylinder');E(0x47);A('current');E(0xb8,0xc8)
  E(0x3e,0x0f);C('send');E(0xaf);C('send');A('cylinder');C('send');SET('seek_tries',120)
  L('sense_loop');B(700);C('delay');E(0x3e,8);C('send');C('recv');E(0xfe,0x80);J('sense_again',Z);S('st0');C('recv');E(0x47);A('cylinder');E(0xb8);J('sense_again',NZ);A('st0');E(0xe6,0xf8,0xfe,0x20);J('sense_again',NZ);A('cylinder');S('current');B(1500);C('delay');E(0xc9)
  L('sense_again');A('seek_tries');E(0x3d);S('seek_tries');J('sense_loop',NZ);J('fatal')
 # Logical track = cylinder*2+head. Caller sets R, EOT, buffer and expected end pointer.
 L('read_group');A('track');E(0xe6,1);S('head');A('track');E(0xcb,0x3f);S('cylinder');
 if not boot_mode:C('seek')
 E(0x3e,0x46);C('send');A('head');E(0x87,0x87);C('send');A('cylinder');C('send');A('head');C('send');A('sector');C('send');E(0x3e,2);C('send');A('eot');C('send');E(0x3e,0x2a);C('send');E(0x3e,0xff);C('send')
 a.ldh('buffer');B(0x2ffd);D(0)
 # Tight execution loop: 89 T-states in the ready path, ~112 T/byte available at 250kbps.
 L('transfer');E(0xed,0x78);J('transfer_ready',M);E(0x1b,0x7a,0xb3);J('transfer',NZ);J('fatal')
 L('transfer_ready');E(0xcb,0x6f);J('result',Z);E(0x06,0x3f,0xed,0x78,0x77,0x23,0x06,0x2f);J('transfer')
 L('result');a.sth('received');C('recv');S('st0');C('recv');S('st1');C('recv');S('st2');E(0x06,4);L('result_tail');C('recv');E(0x05);J('result_tail',NZ)
 A('st0');E(0xe6,0xb8);J('bad',NZ);A('st1');E(0xe6,0x7f);J('bad',NZ);A('st2');E(0xb7);J('bad',NZ);a.ldh('expected');E(0xeb);a.ldh('received');E(0x7c,0xba);J('bad',NZ);E(0x7d,0xbb);J('bad',NZ);E(0x37,0xc9)
 L('bad');E(0xaf,0xc9)
 L('fatal');C('motor_off');E(0x3e,2,0xd3,0xfe);L('fatal_loop');J('fatal_loop')
 for name,val in [('motor',0),('current',0),('cylinder',0),('head',0),('track',0),('sector',2),('eot',3),('seek_tries',0),('st0',0),('st1',0),('st2',0)]:L(name);E(val)
 for name,val in [('buffer',0x6000),('expected',0x6400),('received',0)]:L(name);a.word(val)

def service(symbols,lengths):
 a=Asm(0xb900);E,L,J,C,A,S,H,D,B,SET=a.emit,a.label,a.jp,a.call,a.lda,a.sta,a.hl,a.de,a.bc,a.set
 # Fixed jump table: boot/restart, phase advance, LD-BYTES replacement, stop+beep, stop+IM2.
 for n in ('restart','next','read','stop_beep','stop_im2'):J(n)
 L('restart');E(0xf3,0xed,0x56);a.op(0x31,0xbdb0);SET('phase',0);SET('track',0);SET('sector',4);J('load_resident')
 L('next');E(0xf3,0xed,0x56);a.op(0x31,0xbdb0);A('phase');E(0x3c);S('phase');E(0xfe,5);J('fatal',NC)
 L('load_resident');B(0x7ffd);E(0x3e,0x10,0xed,0x79);E(0xaf,0xd3,0xfe)
 # Mute AY while loading; prevents a held note from the last interrupt.
 for r in (8,9,10):B(0xfffd);E(0x3e,r,0xed,0x79,0x06,0xbf,0xaf,0xed,0x79)
 A('phase');E(0x87,0x5f,0x16,0);H('lengths');E(0x19,0x5e,0x23,0x56);a.ix(0x8000);C('read');J('fatal',NC)
 A('phase');E(0xb7);J(0x8000,Z)
 # Store lives/score/continue flag at the actual symbol addresses for the new resident.
 A('phase');E(0x87,0x47,0x87,0x80,0x5f,0x16,0);H('carry_table');E(0x19,0x5e,0x23,0x56,0x23,0xeb);A(0xb8f0);E(0x77,0xeb,0x5e,0x23,0x56,0x23,0xeb);A(0xb8f1);E(0x77,0xeb,0x5e,0x23,0x56,0xeb,0x36,1);J(0x8000)
 L('stop_beep');C('motor_off');C('backup');J(symbols[0]['loading_beep'])
 L('stop_im2');C('motor_off');C('backup');E(0xf3,0xed,0x5e,0xc9)
 L('backup');H(0xb900);D(0x5b40);B(1024);E(0xed,0xb0,0xc9)
 # Compatible with the game's ROM read call: IX destination, DE byte count, carry on success.
 L('read');E(0xf3,0xdd,0xe5,0xe1);a.sth('dest');E(0xeb);a.sth('remaining');C('motor_on')
 L('block_loop');a.ldh('remaining');D(511);E(0x19,0xcb,0x3c,0x7c,0x47);A('sector');E(0x4f,0x3e,10,0x91,0xb8);J('group_count',CY);E(0x78)
 L('group_count');S('count');E(0x81,0x3d);S('eot');A('count');E(0x87,0xc6,0x60,0x67,0x2e,0);a.sth('expected');SET('tries',3)
 L('retry');C('read_group');J('copy_group',CY);A('tries');E(0x3d);S('tries');J('retry',NZ);J('fatal')
 L('copy_group');A('count');E(0x87,0x57,0x1e,0);a.ldh('remaining');E(0xb7,0xed,0x52);J('full_group',NC);a.ldh('remaining');E(0x54,0x5d);H(0)
 L('full_group');a.sth('remaining');E(0x42,0x4b);a.ldh('dest');E(0xeb);H(0x6000);E(0xed,0xb0,0xeb);a.sth('dest');A('count');E(0x47);A('sector');E(0x80,0xfe,10);J('sector_store',CY);A('track');E(0x3c);S('track');E(0x3e,1)
 L('sector_store');S('sector');a.ldh('remaining');E(0x7c,0xb5);J('block_loop',NZ);E(0x37,0xc9)
 L('phase');E(0);L('count');E(0);L('tries');E(0);L('dest');a.word(0);L('remaining');a.word(0)
 L('lengths');[a.word(n) for n in lengths]
 L('carry_table');
 for s in symbols:
  for n in ('lives','score','continue_flag'):a.word(s.get(n,0))
 fdc(a)
 b=bytearray(a.finish());assert len(b)<=1024,(len(b),hex(a.base+len(b)))
 # Boot leaves drive spinning at track zero. Initial service state matches hardware.
 b[a.labels['motor']-a.base]=1
 print('service',len(b),'bytes, end',hex(a.base+len(b)))
 return bytes(b).ljust(1024,b'\0'),a.labels

def trampoline():
 a=Asm(0x5b00)
 for n in ('restart','next','read'):a.jp(n)
 for n,addr in [('restart',0xb900),('next',0xb903),('read',0xb906)]:
  a.label(n);a.hl(addr);a.jp('restore')
 a.label('restore');a.emit(0xd5,0xc5,0xe5);a.hl(0x5b40);a.de(0xb900);a.bc(1024);a.emit(0xed,0xb0,0xe1,0xc1,0xd1,0xe9)
 b=a.finish();assert len(b)<=64;return b

def boot():
 a=Asm(0xfe00);E,L,J,C,A,S,H,D,B,SET=a.emit,a.label,a.jp,a.call,a.lda,a.sta,a.hl,a.de,a.bc,a.set
 a.data(bytes([3,0x81,80,9,2,1,4,2,0x2a,0x52,0,0,0,0,0,0]))
 # DOS BOOT enters FE10 in all-RAM 4,7,6,3; keep bank3 at top while switching to normal mode.
 E(0xf3);B(0x7ffd);E(0x3e,0x13,0xed,0x79);B(0x1ffd);E(0x3e,4,0xed,0x79);a.op(0x31,0xbdb0);E(0xaf,0xd3,0xfe)
 H('tramp_data');D(0x5b00);B(len(trampoline()));E(0xed,0xb0);C('motor_on');H(0xb900);a.sth('buffer');H(0xbd00);a.sth('expected');C('read_group');J('fatal',NC);J(0xb900)
 fdc(a,boot_mode=True)
 L('tramp_data');a.data(trampoline())
 b=bytearray(a.finish());assert len(b)<=512,len(b);b.extend(bytes(512-len(b)));b[15]=(3-sum(b))&255;assert sum(b)&255==3
 print('boot',len(a.b),'bytes');return bytes(b),a.labels

def patch_resident(p,sy,i,lab):
 b=bytearray(p.read_bytes())
 def patch(addr,new,old=None):
  off=addr-0x8000
  if old is not None:assert b[off:off+len(old)]==old,(hex(addr),b[off:off+len(old)].hex(),old.hex())
  b[off:off+len(new)]=new
 for off in range(sy['loader']-0x8000,sy['loading_release']-0x8000):
  if b[off:off+3]==b'\xcd\x56\x05':patch(off+0x8000,b'\xcd'+W(0xb906),b'\xcd\x56\x05')
 assert b[:0xaa].count(b'\xcd'+W(0xb906))==8
 patch(sy['loading_release']-3,b'\xcd'+W(0xb909),b'\xcd'+W(sy['loading_beep']))
 # Disk transitions are automatic after loading. Phase 1 goes straight to arcade title.
 patch(sy['loading_release'],b'\xc3'+W(sy['start']))
 if i<5:
  off=b.find(b'\x21'+W(sy['next_stub'])+b'\x11\x00\xb9',sy['end_done']-0x8000)
  assert off>=0 and b[off+11:off+14]==b'\xc3\x00\xb9'
  patch(off+0x8000,b'\xc3'+W(0x5b03)+bytes(11))
 else:
  off=b.find(b'\xcd\x56\x05',sy['final_load']-0x8000);assert off>=0
  patch(off+0x8000,b'\xcd'+W(0x5b06));patch(off+6+0x8000,b'\xcd'+W(0xb90c),b'\xf3\xed\x5e')
  # After fire+release, restart from first disk block, no rewind dialog.
  off=sy['final_fire']-0x8000;release=b'\xcd'+W(sy['release']);j=b.find(release,off);assert j>=0
  patch(j+3+0x8000,b'\xc3'+W(0x5b00),b'\xcd'+W(sy['screen5']))
 return bytes(b)

def main():
 phases=[ROOT/f'FASE{i}' for i in range(1,6)];symbols=[json.loads((p/'SYMBOLS.json').read_text()) for p in phases];lengths=[(p/'RESIDENT_8000.bin').stat().st_size for p in phases]
 srv,slab=service(symbols,lengths);bs,blab=boot();sectors=[bs,srv[:512],srv[512:]];index=[]
 for i,(p,sy) in enumerate(zip(phases,symbols),1):
  resident=patch_resident(p/'RESIDENT_8000.bin',sy,i,slab)
  blocks=[('resident',resident),('scr',(p/'loading/60_CENT_LOADING.scr').read_bytes()),('extension',(p/'EXTENSION_7B00.bin').read_bytes())]+[(f'bank{k}',(p/'bancos'/f'BANK_{k}.bin').read_bytes()) for k in (0,1,3,4,6,7)]
  if i==5:blocks.append(('final',(p/'loading/FINAL.scr').read_bytes()))
  for name,data in blocks:
   index.append({'phase':i,'name':name,'sector_index':len(sectors),'length':len(data),'sha256':hashlib.sha256(data).hexdigest()})
   sectors.extend(data[j:j+512].ljust(512,b'\0') for j in range(0,len(data),512))
 assert len(sectors)<=1440;used=len(sectors);sectors.extend([bytes([0xe5])*512]*(1440-used))
 # Standard CPCEMU DSK geometry (all tracks same size). Sector IDs 1..9, MFM.
 hdr=bytearray(256);sig=b'MV - CPCEMU Disk-File\r\nDisk-Info\r\n';hdr[:len(sig)]=sig;hdr[34:48]=b'60CENT FAST   ';hdr[48]=80;hdr[49]=2;hdr[50:52]=W(4864)
 out=bytearray(hdr)
 for t in range(80):
  for h in range(2):
   th=bytearray(256);th[:12]=b'Track-Info\r\n';th[16]=t;th[17]=h;th[18]=0;th[19]=2;th[20]=2;th[21]=9;th[22]=0x52;th[23]=0xe5
   for j in range(9):th[24+8*j:32+8*j]=bytes([t,h,j+1,2,0,0,0,0])
   out.extend(th);out.extend(b''.join(sectors[(t*2+h)*9:(t*2+h+1)*9]))
 file=OUT/'60CENT_V0.28_FASTLOADER_720K.dsk';file.write_bytes(out)
 (OUT/'BOOT.bin').write_bytes(bs);(OUT/'DISK_SERVICE_B900.bin').write_bytes(srv);(OUT/'DISK_INDEX.json').write_text(json.dumps({'geometry':[80,2,9,512],'used_sectors':used,'blocks':index,'service_symbols':slab,'boot_symbols':blab},indent=2));print('DSK',len(out),'used',used,'of 1440 sectors', 'data',used*512)
if __name__=='__main__':main()
