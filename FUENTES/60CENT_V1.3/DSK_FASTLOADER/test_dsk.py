#!/usr/bin/env python3
"""Functional test of emitted Z80 code with a uPD765 command-level model.
No Fuse, rotational timing, or ROM boot-menu simulation. Starts at documented FE10 entry.
"""
from pathlib import Path
import sys,json,hashlib,struct,collections
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent
OUT=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
sys.path.insert(0,str(ROOT/'FASE1/src'))
import test_z80 as z
index=json.loads((OUT/'DISK_INDEX.json').read_text());sl=index['service_symbols'];bl=index['boot_symbols']
raw=(OUT/'60CENT_V0.28_FASTLOADER_720K.dsk').read_bytes();assert raw[:34]==b'MV - CPCEMU Disk-File\r\nDisk-Info\r\n';assert raw[48:52]==bytes([80,2,0,19]);assert len(raw)==256+160*4864
sec=[]
for t in range(80):
 for h in range(2):
  off=256+(2*t+h)*4864;th=raw[off:off+256];assert th[:12]==b'Track-Info\r\n';assert th[16:18]==bytes([t,h]);assert th[20:22]==bytes([2,9])
  for r in range(1,10):
   assert th[24+(r-1)*8:32+(r-1)*8]==bytes([t,h,r,2,0,0,0,0]);sec.append(raw[off+256+(r-1)*512:off+256+r*512])
assert sum(sec[0])&255==3 and sec[0]==(OUT/'BOOT.bin').read_bytes();assert sec[1]+sec[2]==(OUT/'DISK_SERVICE_B900.bin').read_bytes()
assert index['used_sectors']==3+sum((v['length']+511)//512 for v in index['blocks']) and index['used_sectors']<=1440
for v in index['blocks']:
 data=b''.join(sec[v['sector_index']:v['sector_index']+(v['length']+511)//512])[:v['length']];assert hashlib.sha256(data).hexdigest()==v['sha256']
 p=ROOT/f"FASE{v['phase']}";n=v['name']
 if n!='resident':
  src=({'scr':'loading/60_CENT_LOADING.scr','extension':'EXTENSION_7B00.bin','final':'loading/FINAL.scr'}.get(n) or f"bancos/BANK_{n[4:]}.bin");assert data==(p/src).read_bytes()
print('PASS DSK geometry, boot checksum, 46 block SHA256 checks',flush=True)
class DiskCPU(z.CPU):
 def __init__(s):
  super().__init__();s.mem[0x8000:0xc000]=bytes(16384);s.bank=3;s.banks[3][0x3e00:]=sec[0];s.pc=0xfe10;s.sp=0xfe00;s.motor=False;s.cyl=0;s.cmd=[];s.data=collections.deque();s.result=collections.deque();s.sense=None;s.reads=[];s.injected=False;s.retry=[];s.minsp=0xffff;s.loadq=[];s.motor_changes=[];s.specified=False;s.result_gap=False
 def portout(s,p,v):
  if p==0x1ffd:
   assert v in (4,12);s.motor=bool(v&8);s.motor_changes.append(s.motor);return
  if p==0x3ffd:
   assert not s.data and not s.result,('write during result',s.pc)
   s.cmd.append(v);n={3:3,15:3,8:1,0x46:9}[s.cmd[0]]
   if len(s.cmd)<n:return
   q=s.cmd;s.cmd=[]
   if q[0]==3:assert q[2]&1;s.specified=True
   elif q[0]==15:assert s.motor;s.cyl=q[2];s.sense=[0x20,s.cyl]
   elif q[0]==8:s.result.extend(s.sense or [0x80]);s.sense=None
   elif q[0]==0x46:
    _,dh,t,h,r,sz,eot,gap,dtl=q;assert s.motor and s.specified and t==s.cyl and dh==h*4 and sz==2 and 1<=r<=eot<=9 and gap==0x2a and dtl==255,(q,s.cyl,s.motor)
    i=(2*t+h)*9+r-1;s.reads.append((i,eot-r+1))
    if i>=40 and not s.injected:
     s.injected=True;s.retry.append(i);s.result.extend([0x40|dh,0x20,0,t,h,r,2]);return
    for k in range(i,i+eot-r+1):s.data.extend(sec[k])
    s.result.extend([0x40|dh,0x80,0,t,h,eot,2])
   return
  super().portout(p,v)
 def portin(s,p):
  if p==0x2ffd:return 0xf0 if s.data else 0xd0 if s.result else 0x80
  if p==0x3ffd:
   if s.data:return s.data.popleft()
   assert s.result,('read empty FDC',s.pc);return s.result.popleft()
  return super().portin(p)
 def step(s):
  p=s.pc;s.minsp=min(s.sp,s.minsp)
  if p in (bl['fatal_loop'],sl['fatal_loop']):raise AssertionError(('fatal loader',hex(p),s.reads[-5:]))
  assert p!=0x0556,'Tape ROM called in disk build'
  # Skip real time delay loop, not FDC state or data transfer; waits are not timing-tested.
  if p in (bl['delay'],sl['delay']):s.pc=s.pop();return
  # Optional batched execution of the already modeled non-DMA data loop.
  # Commands, results, errors and sector payloads still use the FDC model; no timing claims.
  if p in (bl['transfer'],sl['transfer']) and s.data:
   addr=s.rr(2);data=bytes(s.data);s.data.clear();assert 0x6000<=addr<0xc000 and addr+len(data)<=0xc000;s.mem[addr:addr+len(data)]=data;s.wr(2,addr+len(data));s.pc=bl['result'] if p==bl['transfer'] else sl['result'];return
  op=s.read(p)
  if op==0:s.pc+=1;return
  if op==0xe9:s.pc=s.rr(2);return
  if op==0xdd and s.read(p+1)==0xe5:s.pc+=2;s.push(s.ix);return
  if op==0xed and s.read(p+1)==0x52:
   s.pc+=2;v=s.rr(2)-s.rr(1)-(s.f&1);s.wr(2,v);s.f=(64 if not v&65535 else 0)|(128 if v&32768 else 0)|int(v<0);return
  super().step()

def until(c,addr,n=18000000):
 for k in range(n):
  if c.pc==addr:return
  c.step()
 raise AssertionError(('timeout',hex(addr),hex(c.pc),c.reads[-4:]))

c=DiskCPU();until(c,z.S['title_wait']);assert not c.motor;assert c.displayed()==(ROOT/'FASE1/TITULO.scr').read_bytes();assert c.injected;assert sum(1 for x,n in c.reads if x==c.retry[0])==2
print('PASS boot FE10 -> service -> actual disk sectors -> title, injected CRC error retried',flush=True)
# Check exact loaded banks before playing, except bank0/title rendering etc does not alter bank assets.
def assert_phase(p):
 for bank in (0,1,3,4,6,7):
  data=(p/'bancos'/f'BANK_{bank}.bin').read_bytes();start=6912 if bank==7 else 0;assert c.banks[bank][start:len(data)]==data[start:], (p.name,bank)
def check_play():
 saved=bytes(c.mem[0x5b00:0x5f40]);before=len(c.reads)
 for i in range(64):c.frame([0,2,0,16,4,0,8,1][i%8])
 assert c.mem[0x5b00:0x5f40]==saved and len(c.reads)==before and not c.motor
assert_phase(ROOT/'FASE1');c.keys=16;until(c,z.S['release']);c.keys=0;until(c,z.S['main']);check_play();c.set('lives',2);c.set('score',27)
for i in range(2,6):
 c.set('lives',2);c.set('score',27);p=ROOT/f'FASE{i}';ns=json.loads((p/'SYMBOLS.json').read_text());c.set('stage',3);c.pc=z.S['new_stage'];until(c,z.S['main'])
 for j in range(4):c.set(f'e{j}_hp',0);c.set(f'e{j}_hit',0)
 c.step();until(c,z.S['endwait']);assert c.var('stage')==4;c.keys=16;until(c,z.S['release']);c.keys=0;until(c,0x8000)
 z.S=ns;until(c,z.S['start']);assert c.displayed()==(p/'loading/60_CENT_LOADING.scr').read_bytes();assert c.var('continue_flag')==1;assert not c.motor;assert_phase(p)
 until(c,z.S['main']);assert c.var('score')==27 and c.var('lives')==2 and c.var('stage')==0;assert c.mem[0x5b40+sl['phase']-0xb900]==i-1;check_play();print('PASS transition',i,'SCR and six banks exact, lives/score retained',flush=True)
# End and restart (forced victory, not gameplay completion).
c.set('stage',3);c.pc=z.S['new_stage'];until(c,z.S['main'])
for j in range(4):c.set(f'e{j}_hp',0);c.set(f'e{j}_hit',0)
c.step();until(c,z.S['endwait']);c.keys=16;until(c,z.S['release']);c.keys=0;until(c,z.S['final_hold']);assert c.displayed()==(ROOT/'FASE5/loading/FINAL.scr').read_bytes();assert not c.motor;irq=c.irq;until(c,z.S['final_fire']);assert c.irq-irq==250
c.keys=16;until(c,z.S['release']);c.keys=0;until(c,0x8000);z.S=json.loads((ROOT/'FASE1/SYMBOLS.json').read_text());until(c,z.S['title_wait']);assert c.displayed()==(ROOT/'FASE1/TITULO.scr').read_bytes();assert not c.motor
c.keys=16;until(c,z.S['release']);c.keys=0;until(c,z.S['main']);assert c.var('lives')==3 and c.var('score')==0 and c.var('p_hp')==32 and c.var('stage')==0
print('PASS ending exact, 250 IRQs, fire -> direct disk restart -> original title and clean new game',flush=True)
assert c.minsp>max(sl.values()),(hex(c.minsp),'stack collision');print('PASS 320 gameplay frames with disk service backup unchanged; no tape calls, minimum SP',hex(c.minsp),'disk reads',len(c.reads),'motor transitions',c.motor_changes,flush=True)

# Exercise real Game Over branch in all five loaded phases, then physical sector restart.
first=json.loads((ROOT/'FASE1/SYMBOLS.json').read_text())
for phase in range(1,6):
 p=ROOT/f'FASE{phase}';z.S=json.loads((p/'SYMBOLS.json').read_text())
 for v in (v for v in index['blocks'] if v['phase']==phase):
  data=b''.join(sec[v['sector_index']:v['sector_index']+(v['length']+511)//512])[:v['length']]
  if v['name']=='resident':c.mem[0x8000:0x8000+len(data)]=data
  elif v['name']=='extension':c.mem[0x7b00:0x8000]=data
  elif v['name'].startswith('bank'):c.banks[int(v['name'][4:])][:len(data)]=data
 c.pc=z.S['start'];c.keys=0;until(c,z.S['title_wait']);c.keys=16;until(c,z.S['release']);c.keys=0;until(c,z.S['main']);c.set('stage',2);c.set('score',25);c.set('lives',1);c.set('p_death',1);c.step();until(c,z.S['endwait']);assert c.var('lives')==0
 c.keys=16;until(c,z.S['release']);c.keys=0
 if phase>1:until(c,0x8000);z.S=first
 until(c,z.S['title_wait']);assert c.displayed()==(ROOT/'FASE1/TITULO.scr').read_bytes() and not c.motor
 c.keys=16;until(c,z.S['release']);c.keys=0;until(c,z.S['main']);assert [c.var(x) for x in ('stage','lives','score','p_hp')]==[0,3,0,32]
 print('PASS DSK game over phase',phase,'-> El Barrio, score 0 lives 3 HP 32',flush=True)
