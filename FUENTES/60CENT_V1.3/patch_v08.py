from pathlib import Path
R=Path(__file__).parent
for phase in (1,2):
 p=R/f'FASE{phase}/src/build.py';s=p.read_text();s=s.replace('from assets_zx import build,song,POSES,rowaddr,R','from assets_zx import build,song,POSES,rowaddr,R\nfrom arcade08 import font, music, decor')
 # Separation pass after enemy logic, six pairs. signed deltas; push away on both axes with boundaries. No separation from player (combat).
 s=s.replace("C('refill');C('status');", "C('refill');C('separate');C('status');")
 insert="""# Separation of living enemies: opposite sides / depth, no piling up on one point.
L('separate')
for i in range(4):
 for j in range(i+1,4):
  X(actors[i+1]);H(actors[j+1]);C('sep_pair')
ret()
L('sep_pair');ia(HP);E(0xb7,0xc8);E(0xe5,0x23,0x23,0x23,0x7e,0xe1,0xb7,0xc8)
# HL points to other X, B=other X, C=other Y
E(0x46,0x23,0x4e,0x2b);ia(FX);E(0x90);abs_a('sep_xabs');cp(10);E(0xd0);ia(FY);E(0x91);abs_a('sep_yabs');cp(22);E(0xd0)
# preserve attack positions when only one actor is close; push apart in x and y
ia(FX);E(0xb8);J('sep_right',NC);E(0x3d);clamp(9,54,'sep_xleft');ai(FX);E(0x78,0x3c);J('sep_xother');L('sep_right');E(0x3c);clamp(9,54,'sep_xright');ai(FX);E(0x78,0x3d);L('sep_xother');clamp(9,54,'sep_ox');E(0x77,0x23)
ia(FY);E(0xb9);J('sep_down',NC);sub(2);clamp(132,180,'sep_yup');ai(FY);E(0x79);add(2);J('sep_yother');L('sep_down');add(2);clamp(132,180,'sep_ydown');ai(FY);E(0x79);sub(2);L('sep_yother');clamp(132,180,'sep_oy');E(0x77);ret()
"""
 s=s.replace('# status stage clear only after enemies/death animations gone',insert+'# status stage clear only after enemies/death animations gone')
 # use stable last hit pose for flashing; three visible phases 12..9, 8..5, 4..1: bit1 (two on, two off), 12 total; sync audio event when enemy timer 12,8,4, last 1.
 s=s.replace("ii(HIT,13);ii(POSE,7);A('score')", "ii(HIT,13);A('score')")
 s=s.replace("A('special');E(0xb7,0xc0);SET('sfxkind',4);SET('sfx',9);ret()", "SET('sfxkind',4);SET('sfx',6);ret()")
 s=s.replace("ia(HIT);E(0xb7,0xc8);decix(HIT);ret();L('e_alive')", "ia(HIT);E(0xb7,0xc8);decix(HIT);ia(HIT);cp(8);J('death_pulse',Z);cp(4);J('death_pulse',Z);cp(1);J('death_last',Z);ret();L('death_pulse');SET('sfxkind',4);SET('sfx',5);ret();L('death_last');SET('sfxkind',8);SET('sfx',9);ret();L('e_alive')")
 # attack sounds: distinct combo kick, damage and swoosh, don't overwrite death sfx by later damage same tick
 s=s.replace("SET('sfxkind',1);SET('sfx',4)\nfor n in actors[1:]", "SET('sfxkind',7);SET('sfx',4)\nfor n in actors[1:]")
 s=s.replace("A('special');E(0xb7,0xc0);SET('sfxkind',1);SET('sfx',4);ret();L('kill')", "A('special');E(0xb7,0xc0);A('sfxkind');cp(4);E(0xc8);cp(8);E(0xc8);A('combo');cp(2);J('hit_kick',Z);SET('sfxkind',1);SET('sfx',6);ret();L('hit_kick');SET('sfxkind',9);SET('sfx',8);ret();L('kill')")
 # remove original font, resident font.
 s=s.replace('D(0x3d00);','D(\'arcadefont\');')
 # top attrs generated as 256 bytes per stage? use compact runs with direct writes: stage table 4x 8 row colors, each row 32 repeated; plus sign rectangles via decor per stage emitted data as 4*? use 8 rows 32 each would exceed; rows color, HUD segmented
 s=s.replace("H(0xd800);D(0xd801);B(767);E(0x36,0x47,0xed,0xb0);ret()", "H(0xd800);D(0xd801);B(767);E(0x36,0x47,0xed,0xb0);C('map_colors');ret()")
 # 8 row palette via generated code (all upper rows). select stage index, 8 bytes. 8*32 copy repeat direct.
 s=s.replace("# row returns HL", """# Color only upper 8 attribute rows (0..63px); combat pixels remain white on black.
L('map_colors');A('stage');E(0x87,0x87,0x87,0x5f,0x16,0);H('decor');E(0x19);D(0x5800);E(0x0e,8);L('attr_row');E(0x7e,0x23,0x06,32);L('attr_fill');E(0x12,0x13,0x10,0xfc,0x0d);J('attr_row',NZ);H(0x5800);D(0xd800);B(256);E(0xed,0xb0);ret()
# row returns HL""")
 # hud warning 16 chars, bar 15 cells at x17; original rect 16 x15 => x31 ends at30; text 16 chars includes 1 gap. GO was at x9 overwrites warning; avoid when special. HUD health string 17 chars and GO x9; use 15 bars instead of16? keep 16 start x16. 'ANTI SYSTEM MODE' length16 exactly. flashing attrs per char hardware FLASH but entire 16 chars only, requested red. attr set per HUD update on hidden screen. color normal yellow, warning red FLASH. GO only if not special.
 s=s.replace("D(0x402f)","D(0x4030)")
 s=s.replace("L('hud_bar');S('barcount');", "L('hud_bar');S('barcount');C('hud_colors');")
 s=s.replace("A('clear');E(0xb7);J('hud_ret',Z);H('gotxt')", "A('special');E(0xb7);J('hud_ret',NZ);A('clear');E(0xb7);J('hud_ret',Z);H('gotxt')")
 s=s.replace("# end screens", """L('hud_colors');A('target');E(0xf6,0x58,0x67,0x2e,0x20);A('special');E(0xb7);J('hc_normal',Z);E(0x3e,0xc2);J('hc_fill');L('hc_normal');E(0x3e,0x46);L('hc_fill');E(0x06,16);L('hc_loop');E(0x77,0x23,0x10,0xfc);E(0x3e,0x44,0x06,16);L('hc_bar');E(0x77,0x23,0x10,0xfc);ret()
# end screens""")
 s=s.replace("('healthtxt','ENERGY         '),('specialtxt','ANTISYSTEM     ')","('healthtxt','ENERGY          '),('specialtxt','ANTI SYSTEM MODE')")
 # music pointer/index mode. game tune uses 56 samples x 4 ticks; jingle 12 samples, one shot (last silent). Use absolute pointer variable, indexed via existing multiply.
 s=s.replace("L('title');C('screen5');", "L('title');C('music_title');C('screen5');")
 s=s.replace("L('new_stage');C('screen5');", "L('new_stage');C('music_game');C('screen5');")
 s=s.replace("L('win_no_special');H('wintext');", "L('win_no_special');C('music_win');H('wintext');")
 s=s.replace("L('game_over');H('overtext');", "L('game_over');C('music_over');H('overtext');")
 # init pointer before EI, so no uninitialized interrupt even before title; song mode sets DI/EI? initial irq disabled and EI following; use routine no DI since changing pointer must be atomic, use DI EI; called before start EI not required as IM2 configured. use simple switch via DI and EI (EI then ret safe)
 s=s.replace("zero('music_i');zero('sfx');E(0xfb)", "zero('music_i');zero('sfx');C('music_title');E(0xfb)")
 s=s.replace("D('song');E(0x19);E(0x16,0,0x0e,0xfd)", "E(0xe5);LD('music_ptr');E(0xeb,0xe1,0x19);E(0x16,0,0x0e,0xfd)")
 s=s.replace("A('music_i');E(0x3c);cp(224);J('ay_idx',CY);E(0xaf);L('ay_idx');S('music_i');A('sfx')", "A('tick');E(0xe6,3);J('ay_no_advance',NZ);A('music_len');E(0x47);A('music_i');E(0x3c,0xb8);J('ay_idx',CY);A('music_loop');E(0xb7);J('ay_reset',NZ);A('music_len');E(0x3d);J('ay_idx');L('ay_reset');E(0xaf);L('ay_idx');S('music_i');L('ay_no_advance');A('sfx')")
 # death pulses audio pitch; other noise vary based on sfxkind as well
 s=s.replace("A('sfx');E(0xe6,15,0xc6,2,0x16,6)","A('sfxkind');E(0x87,0x47);A('sfx');E(0x80,0xe6,31,0x16,6)")
 s=s.replace("A('sfx');E(0xe6,3);J('sfx_volume',NZ);E(0xaf,0x16,10);C('ay_write');J('irq_end');", "E(0x3e,5,0x16,6);C('ay_write');J('sfx_volume');")
 s=s.replace("# fixed data", """# music mode setup, interrupt-safe pointer swap
for mode,ln,loop in [('title',12,0),('game',56,1),('over',12,0),('win',12,0)]:
 L('music_'+mode);E(0xf3);H('song_'+mode);ST('music_ptr');SET('music_len',ln);SET('music_loop',loop);zero('music_i');E(0xfb);ret()
# fixed data""")
 s=s.replace("L('song');a.data(song()[:224*11]);(R/'IN_DA_HOOD_AY.bin').write_bytes(song()[:224*11])", "L('arcadefont');a.data(font());L('decor');a.data(decor("+str(phase)+"));\nfor mode in ('title','game','over','win'):\n L('song_'+mode);data=music("+str(phase)+",mode);a.data(data);(R/(mode.upper()+'_AY_50HZ.bin')).write_bytes(b''.join(data[i:i+11]*4 for i in range(0,len(data),11)))")
 s=s.replace("'reserveidx','p_death'", "'music_len','music_loop','reserveidx','p_death'")
 s=s.replace("'waveptr','tile_src'", "'music_ptr','waveptr','tile_src'")
 s=s.replace('V0.7.tap','V0.8.tap')
 # more space before row table: compact track + font etc. report assert address
 s=s.replace('assert a.base+len(a.b)<=0xa000;',"assert a.base+len(a.b)<=0xa000, hex(a.base+len(a.b));")
 p.write_text(s)
