from pathlib import Path
R=Path(__file__).parent
p=R/'FASE5/src/build.py';s=p.read_text();s=s.replace('pack(3)','pack(5)').replace('music(3,mode)','music(5,mode)').replace('E(0x3e,51);D(0x4010)','E(0x3e,53);D(0x4010)').replace("b'     EL SANT]SIMO TRIC^FALO     \\x00'",repr('EL PIGTERVENTOR'.center(32).encode()+b'\0'))
# Per-cell color like phase 4; same sprite engine and geometry as phase 3.
s4=(R/'FASE4/src/build.py').read_text();s=s.replace(next(x for x in s.splitlines() if x.startswith("L('map_colors')")),next(x for x in s4.splitlines() if x.startswith("L('map_colors')")))
s=s.replace("L('e_attack_check');ia(TYPE);cp(4);J('e_melee_check',NZ);A('ball');E(0xb7);J('e_melee_check',NZ);A('ady');cp(11);J('e_melee_check',NC);A('adx');cp(14);J('e_melee_check',CY);SET('boss_shot',1);ii(COOL,24);ii(ANIM,0);ii(POSE,5);ret();L('e_melee_check');", "L('e_attack_check');L('e_melee_check');")
# Pig boss counterattack pushes 12px. Normal attack is validadora; no unrelated fireball.
s=s.replace("S('p_hp');SET('p_hit',7);SET('inv',20);zero('attack');SET('sfxkind',6);SET('sfx',8);ret();L('p_die')", "S('p_hp');C('boss_push');SET('p_hit',7);SET('inv',20);zero('attack');SET('sfxkind',6);SET('sfx',8);ret();L('p_die')",1)
push=next(x for x in (R/'FASE1/src/build.py').read_text().splitlines() if x.startswith("L('boss_push')"));s=s.replace("L('end_timer');E(0)","L('end_timer');E(0)\n"+push)
# Security is tougher, broom has long reach. Preserve initial tourist hp for legacy tests.
s=s.replace('bytes([0,6,8,12,56,0])','bytes([0,6,12,8,56,0])').replace('bytes([0,6,9,7,10,0])','bytes([0,6,7,10,10,0])').replace('bytes([0,2,3,5,6,0])','bytes([0,2,5,3,6,0])')
# Final screen tape block consumed only on victory, hold permanently with victory music.
s=s.replace("else:J('title')", "else:\n A('stage');cp(4);J('title',NZ);J('final_load')",1)
s=s.replace("L('end_timer');E(0)","""L('end_timer');E(0)
L('final_load');E(0xf3,0xed,0x56);C('screen5');X(0x4000);D(6912);E(0x3e,0xff,0x37);C(0x0556);J('load_error',NC);E(0xf3,0xed,0x5e);C('music_win');E(0xfb);L('final_hold');E(0x76);J('final_hold')""")
s=s.replace("(R/('60CENT_FASE3_LINK_V0.23.tap' if link else '60CENT_FASE3_128K_V0.23.tap')).write_bytes(tap)","tap+=tapblock(255,(R/'loading/FINAL.scr').read_bytes())\n(R/'60CENT_FASE5_128K_V0.24.tap').write_bytes(tap)")
p.write_text(s)
p=R/'FASE5/src/assets_zx.py';s=p.read_text().replace('tiles+mp+packed',"tiles+mp+(A/'street/ATTR_TOP.bin').read_bytes()+packed").replace('0xc000+len(tiles)+len(mp)','0xc000+len(tiles)+len(mp)+1024');p.write_text(s)
# Add link to FASE4 by copying proven continuation stub and packing tail from phase 5.
p=R/'FASE4/src/build.py';s=p.read_text();base=(R/'FASE3/src/build.py').read_text();s=s.replace('import struct,json,hashlib','import struct,json,hashlib,os') if 'import struct,json,hashlib,os' not in s else s
if "link=Path(os.environ" not in s:s=s.replace('music_data,music_symbols=',"link=Path(os.environ['PHASE2_DIR']) if 'PHASE2_DIR' in os.environ else None\nmusic_data,music_symbols=",1)
if "stub=Asm(0xb900)" not in s:s=s.replace('# resident startup',base[base.index('# Relocatable tape loader'):base.index('# resident startup')]+'# resident startup',1)
s=s.replace("L('end_done');C('release');J('title')", "L('end_done');C('release');\n"+base[base.index('if link:\n A(\'stage\');cp(4)'):base.index('# 50Hz IM2 music')].rstrip())
if "if link:L('next_stub')" not in s:s=s.replace("L('waves');", "if link:L('next_stub');a.data(nextcode)\nL('waves');",1)
s=s.replace("(R/'60CENT_FASE4_128K_V0.23.tap').write_bytes(tap)","""if link:
 tap+=tapblock(255,(link/'RESIDENT_8000.bin').read_bytes());tap+=tapblock(255,(link/'loading/60_CENT_LOADING.scr').read_bytes())
 for k in (0,1,3,4,6,7):tap+=tapblock(255,(link/'bancos'/f'BANK_{k}.bin').read_bytes())
 raw=(link/'60CENT_FASE5_128K_V0.24.tap').read_bytes();off=0
 for _ in range(11):off+=2+struct.unpack_from('<H',raw,off)[0]
 tap+=raw[off:]
(R/('60CENT_FASE4_LINK_V0.24.tap' if link else '60CENT_FASE4_128K_V0.24.tap')).write_bytes(tap)""")
p.write_text(s)
# Recursively append remaining blocks from phase 4 and update versions.
p=R/'FASE3/src/build.py';s=p.read_text();s=s.replace("(R/('60CENT_FASE3_LINK", "if link and (link/'60CENT_FASE4_LINK_V0.24.tap').exists():\n raw=(link/'60CENT_FASE4_LINK_V0.24.tap').read_bytes();off=0\n for _ in range(11):off+=2+struct.unpack_from('<H',raw,off)[0]\n tap+=raw[off:]\n(R/('60CENT_FASE3_LINK");p.write_text(s)
for i in range(1,6):
 for p in (R/f'FASE{i}/src').glob('*.py'):
  if p.name!='build.py' and i!=5:continue
  s=p.read_text().replace('V0.23.tap','V0.24.tap');
  if i==5:s=s.replace('FASE3_128K','FASE5_128K')
  p.write_text(s)
