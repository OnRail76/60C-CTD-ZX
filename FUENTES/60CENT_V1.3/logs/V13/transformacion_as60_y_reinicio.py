from pathlib import Path
import numpy as np,json,re
from PIL import Image
R=Path('/mnt/data/as13/60CENT_V1.1')
im=np.array(Image.open('/mnt/data/60CENT_AS60_LAMINA.png').convert('RGB'))[1::3,1::3];print(im.shape,np.unique(im.reshape(-1,3),axis=0))
# approved V1.2 native sheet: idle, 4 walks, fire. User uses sheet indices 1,2,4,5.
indices=[0,0,1,3,4,0]; poses=['idle','walk_1','walk_2','walk_3','walk_4','fire']
for i in range(1,6):
 p=R/f'FASE{i}';d=p/'assets/mecha';m=json.loads((d/'frames.json').read_text());ib=bytearray();mb=bytearray();sheet=Image.new('RGBA',(384,128));ink_sheet=Image.new('1',(384,128));mask_sheet=Image.new('1',(384,128));
 for f in m['frames']:
  pose,face=f['name'].rsplit('_',1);col=poses.index(pose);row=int(face=='I');src=indices[col];a=im[row*64:(row+1)*64,src*64:(src+1)*64];white=a[:,:,0]==255;opaque=np.all(a==0,axis=2)|white; assert np.all(opaque[white]);rgba=np.zeros((64,64,4),np.uint8);rgba[:,:,:3]=white[:,:,None]*255;rgba[:,:,3]=opaque*255;img=Image.fromarray(rgba);ink=Image.fromarray(white);mask=Image.fromarray(~opaque);img.save(d/(f['name']+'.png'));ink.save(d/(f['name']+'_ink.png'));mask.save(d/(f['name']+'_and.png'));assert len(ib)==f['offset'];ib.extend(np.packbits(white,axis=1).tobytes());mb.extend(np.packbits(~opaque,axis=1).tobytes());sheet.paste(img,(col*64,row*64));ink_sheet.paste(ink,(col*64,row*64));mask_sheet.paste(mask,(col*64,row*64))
 (d/'SPRITES.bin').write_bytes(ib);(d/'MASKS_AND.bin').write_bytes(mb);sheet.save(d/'SHEET_RGBA.png');ink_sheet.save(d/'SHEET_INK_1BIT.png');mask_sheet.save(d/'SHEET_AND_1BIT.png')
 s=p/'src/build.py';t=s.read_text();t=t.replace("L('director_bonus');E(0xc5);C('director_ptr');E(0xc1,0x7e);cp(3);E(0xd8);E(0x78);add(3);E(0x47);ret()","L('director_bonus');ret()")
 # V1.2 beam alignment: use native muzzle position (feet 61, barrel around row 30 -> 31px above feet). old is 33; inspect sheet and align 34? maintain previously aligned beam based on exact art: 61-28=33. 
 # check death before advancing. Phase1 reuses own resident; all later phases need full restart.
 key="L('end_done');C('release');";assert t.count(key)==1
 t=t.replace(key,key+"A('lives');E(0xb7);J('"+('title' if i==1 else 'restart_prompt')+"',Z);")
 if i>1:
  # direct final victory path preserved; share prompt code in phase5
  if i==5:
   t=t.replace("L('final_fire');E(0x76);C('input');A('keys');bit(4);J('final_fire',Z);C('release');C('screen5');","L('final_fire');E(0x76);C('input');A('keys');bit(4);J('final_fire',Z);C('release');L('restart_prompt');C('screen5');")
   t=re.sub(r"L\('rewind_load'\);X\(0x6000\).*?J\(0x8000\)\n",'',t,count=1)
   t=t.replace("L('final_timer');E(0);L('rewind_text');a.data(b'REBOBINA LA CINTA\\x00');L('rewind_fire');a.data(b'PULSA FUEGO Y PLAY\\x00')","L('final_timer');E(0)")
  # avoid resident overwrite: relocate a complete loader to B900, preserving stack above it.
  prompt="L('restart_prompt');C('screen5');H(0x4000);D(0x4001);B(6143);E(0x36,0,0xed,0xb0);H(0x5800);D(0x5801);B(767);E(0x36,0x46,0xed,0xb0);H('rewind_text');D(0x4807);C('text');H('rewind_fire');D(0x4847);C('text');C('release');L('rewind_wait');E(0x76);C('input');A('keys');bit(4);J('rewind_wait',Z);C('release');E(0xf3,0xed,0x56);J('rewind_load')\n"
  if i!=5: t=t.replace('resident=a; a=Asm(0x7b00)',prompt+'resident=a; a=Asm(0x7b00)')
  stub="""# Restart tape from a safe, fixed memory stub outside the resident being overwritten.
rst=Asm(0xb900);rst.emit(0xf3,0xed,0x56);rst.op(0x31,0xbdb0)
for target,flag in [(0x6000,0),(0x6000,255),(0x6000,0),(0x8000,255)]:
 rst.ix(target)
 if flag==0:rst.de(17)
 else:rst.ldh(0x600b);rst.emit(0xeb)
 rst.emit(0x3e,flag,0x37);rst.call(0x0556);rst.jp('failed',NC)
rst.jp(0x8000);rst.label('failed');rst.emit(0x3e,2,0xd3,0xfe);rst.jp('failed');rstcode=rst.finish()
L('rewind_load');H('rewind_stub');D(0xb900);B(len(rstcode));E(0xed,0xb0);J(0xb900)
L('rewind_stub');a.data(rstcode)
L('rewind_text');a.data(b'REBOBINA LA CINTA\\x00');L('rewind_fire');a.data(b'PULSA FUEGO Y PLAY\\x00')
"""
  t=t.replace('resident=a; a=Asm(0x7b00)',stub+'resident=a; a=Asm(0x7b00)')
 s.write_text(t)
 # test expected normal damage values for both rage attacks
 test=p/'src/test_director28.py';q=test.read_text();q=q.replace("print('PASS selective berserker, two hits, bonus damage, guard ends',hits)","assert all(d==c.read(S['damages']+3) for _,d in hits),hits\nprint('PASS selective berserker, two hits, normal damage, guard ends',hits)");test.write_text(q)
# DSK restart after defeat or ending: patch shared restart prompt to restart trampoline (without showing rewind prompt)
p=R/'DSK_FASTLOADER/build_dsk.py';t=p.read_text();needle=" # Disk transitions are automatic after loading. Phase 1 goes straight to arcade title."
t=t.replace(needle," if i>1:patch(sy['restart_prompt'],b'\\xc3'+W(0x5b00))\n"+needle)
# final old patch at release works identically and is kept; patch already modified screen5 bytes, remove old patch
start=t.index('  # After fire+release, restart from first disk block');end=t.index(' return bytes(b)',start);t=t[:start]+t[end:];p.write_text(t)
