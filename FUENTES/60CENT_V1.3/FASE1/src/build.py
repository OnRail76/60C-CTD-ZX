from pathlib import Path
import struct,json,hashlib,os
from asm import Asm
from assets_zx import build,song,POSES,rowaddr,R,compact_map
from arcade08 import font, decor
from music11 import music, pack
link=Path(os.environ['PHASE2_DIR']) if 'PHASE2_DIR' in os.environ else None
music_data,music_symbols=pack(1); banks,fixed,loc,meta,MAP,TITLE=build(music_data); a=Asm(); a.labels.update(music_symbols); E=a.emit; L=a.label; J=a.jp; C=a.call; A=a.lda; S=a.sta; H=a.hl; D=a.de; B=a.bc; X=a.ix; LD=a.ldh; ST=a.sth; SET=a.set
# Preserve the original loading art; store lossless stage 1 intro in spare bank space.
from intro21 import pack_intro
intro=(R/'loading/PRESENTACION.scr').read_bytes()
assert len(intro)==6912
ordered=bytes(intro[rowaddr(y)+x] for x in range(32) for y in range(192))+intro[6144:]
stream=pack_intro(ordered); limit=16384-len(banks[6])-1; cut=0
while cut<len(stream)-1:
 t=stream[cut]; end=cut+(1+t if t<64 else 2 if t<128 else 3)
 if end>limit:break
 cut=end
intro_addr=0xc000+len(banks[6]);banks[6].extend(stream[:cut]+b'\0');intro_tail=stream[cut:]
(R/'bancos/BANK_6.bin').write_bytes(banks[6]); manifest=R/'bancos/MANIFEST.json'; man=json.loads(manifest.read_text());man['banks']['6']=len(banks[6]);man['intro21']={'bank':6,'address':intro_addr,'size':len(stream),'resident_tail':len(intro_tail)};manifest.write_text(json.dumps(man,indent=2))
print('Intro packed',len(stream),'bank6',cut+1,'resident',len(intro_tail))
# Z80 condition opcodes for JP and CALL
NZ,Z,NC,CY=0xc2,0xca,0xd2,0xda
CNZ,CZ=0xc4,0xcc
# actor fields (IX), x in units of four pixels; feet y pixels.
FX,FY,TYPE,HP,FACE,POSE,ANIM,COOL,HIT,DRAW,RETREAT,ID=range(12)
SIZE=12
actors=['p','e0','e1','e2','e3']
def ia(o):E(0xdd,0x7e,o)
def ai(o):E(0xdd,0x77,o)
def ii(o,v):E(0xdd,0x36,o,v)
def incix(o):E(0xdd,0x34,o)
def decix(o):E(0xdd,0x35,o)
def cp(v):E(0xfe,v)
def add(v):E(0xc6,v)
def sub(v):E(0xd6,v)
def bit(n):E(0xcb,0x47+8*n)
def ret():E(0xc9)
def zero(n):E(0xaf);S(n)
def decnz(n,end):A(n);E(0xb7);J(end,Z);E(0x3d);S(n);L(end)
def set_ix(n):X(n)
def abs_a(tag):E(0xcb,0x7f);J(tag, Z);E(0xed,0x44);L(tag)
def clamp(lo,hi,tag):cp(lo);J(tag+'lo',NC);E(0x3e,lo);L(tag+'lo');cp(hi+1);J(tag+'hi',CY);E(0x3e,hi);L(tag+'hi')
# Relocatable tape loader in fixed scratch RAM, outside destination resident and sprite scratch.
if link:
 sy=json.loads((link/'SYMBOLS.json').read_text()); length=len((link/'RESIDENT_8000.bin').read_bytes()); stub=Asm(0xb900);stub.emit(0xf3,0xed,0x56);stub.op(0x31,0xbdb0);stub.ix(0x8000);stub.de(length);stub.emit(0x3e,0xff,0x37);stub.call(0x0556);stub.jp('failed',NC);stub.emit(0xf3);stub.lda(0xb8f0);stub.sta(sy['lives']);stub.lda(0xb8f1);stub.sta(sy['score']);stub.set(sy['continue_flag'],1);stub.jp(0x8000);stub.label('failed');stub.emit(0x3e,2,0xd3,0xfe);stub.label('hang');stub.jp('hang');nextcode=stub.finish()
# resident startup, private interrupt table, stack and shadow disabled
L('loader');E(0xf3);a.op(0x31,0xbdb0)
# Load the supplied SCR into visible bank 5 before the six asset blocks.
loading=(R/'loading'/'60_CENT_LOADING.scr').read_bytes();assert len(loading)==6912
E(0xaf);C('page');X(0x4000);D(6912);E(0x3e,0xff,0x37);C(0x0556);J('load_error',NC)
X(0x7b00);D(1280);E(0x3e,0xff,0x37);C(0x0556);J('load_error',NC)
for k,b in banks.items():
 E(0x3e,k);C('page');X(0xc000);D(len(b));E(0x3e,0xff,0x37);C(0x0556);J('load_error',NC)
# Audible completion cue, then release -> press -> release, before the title.
E(0xf3);C('loading_beep');L('loading_release');C('loading_input');J('loading_release',NZ)
L('loading_wait');C('loading_input');J('loading_wait',Z)
L('loading_release_after');C('loading_input');J('loading_release_after',NZ);J('start')
L('loading_beep');E(0xaf,0x16,120);L('beep_cycle');E(0xee,0x10,0xd3,0xfe,0x06,100);L('beep_delay1');E(0x10,0xfe);E(0xee,0x10,0xd3,0xfe,0x06,100);L('beep_delay2');E(0x10,0xfe);E(0x15);J('beep_cycle',NZ);E(0xaf,0xd3,0xfe);ret()
L('loading_input');B(0x00fe);E(0xed,0x78,0xe6,0x1f,0xfe,0x1f);J('loading_keyboard',NZ)
E(0xdb,0x1f,0x57,0xe6,0xe0);J('loading_none',NZ);E(0x7a,0xe6,0x10);ret()
L('loading_keyboard');E(0x3e,1,0xb7);ret();L('loading_none');E(0xaf);ret()
L('load_error');E(0xf3,0x3e,2,0xd3,0xfe);L('load_fail');J('load_fail')
L('start');E(0xf3);a.op(0x31,0xbdb0);H(0xbe00);D(0xbe01);B(256);E(0x36,0xbd,0xed,0xb0);E(0x3e,0xc3);S(0xbdbd);H('irq');ST(0xbdbe);E(0x3e,0xbe,0xed,0x47,0xed,0x5e);zero('tick');zero('music_i');zero('sfx');C('music_title');E(0xfb);J('title')
L('page');E(0xe6,7);S('pageid');E(0x47);A('visible');E(0xb0,0xf6,0x10);B(0x7ffd);E(0xed,0x79);ret()
L('title');zero('sfx');C('music_title');C('screen5');E(0xaf,0xd3,0xfe);C('page');H(TITLE);D(0x4000);L('title_rle');E(0x7e,0x23,0xb7);J('title_ready',Z);bit(7);J('title_repeat',NZ);E(0x4f,0x06,0,0xed,0xb0);J('title_rle');L('title_repeat');sub(127);E(0x47,0x7e,0x23);L('title_run');E(0x12,0x13,0x10,0xfc);J('title_rle');L('title_ready');zero('title_anim');C('release');L('title_wait');E(0x76);C('title_pulse');C('input');A('keys');bit(4);J('title_wait',Z);C('music_start');E(0x3e,0x47);C('title_color');SET('title_confirm',32);L('title_confirm_wait');E(0x76);A('title_confirm');E(0x3d);S('title_confirm');J('title_confirm_wait',NZ);C('release');SET('lives',3);zero('uzi');zero('uzi_flash');zero('stage');zero('score');zero('prevkeys');zero('special');zero('beam');zero('sfx');SET('p_hp',32);C('intro_show');J('new_stage')
# Prompt: yellow 20 IRQs, off 12, cyan 20, off 12. Only attributes change.
L('title_pulse');A('title_anim');E(0x3c,0xe6,63);S('title_anim');cp(20);J('title_off',Z);cp(32);J('title_cyan',Z);cp(52);J('title_off',Z);E(0xb7,0xc0);E(0x3e,0x46);J('title_color');L('title_cyan');E(0x3e,0x45);J('title_color');L('title_off');E(0xaf);L('title_color');H(0x5ac5);E(0x06,22);L('title_color_a');E(0x77,0x23,0x10,0xfc);H(0x5ae5);E(0x06,22);L('title_color_b');E(0x77,0x23,0x10,0xfc);ret()
L('release');C('input');A('keys');bit(4);J('release',NZ);ret()
# Intro: decompress column-ordered bitmap into temporary clean-map area, then rearrange.
L('intro_show');E(0xf3);C('screen5');E(0x3e,6);C('page');H(intro_addr);D(0x6000);C('intro_unpack');H('intro_tail');C('intro_unpack');zero('intro_y');L('intro_rows');A('intro_y');C('row');E(0xeb);A('intro_y');E(0x6f,0x26,0x60,0x3e,32);B(192);L('intro_cols');E(0xf5,0x7e,0x12,0x13,0x09,0xf1,0x3d);J('intro_cols',NZ);A('intro_y');E(0x3c);S('intro_y');cp(192);J('intro_rows',NZ);H(0x7800);D(0x5800);B(768);E(0xed,0xb0,0xfb);SET('intro_timer',150);L('intro_wait');E(0x76);A('intro_timer');E(0x3d);S('intro_timer');J('intro_wait',NZ);ret()
L('intro_unpack');E(0x7e,0x23,0xb7,0xc8);cp(64);J('intro_literal',CY);cp(128);J('intro_rle',CY);sub(125);S('intro_len');E(0x4e,0x23,0x46,0x23,0xe5,0x62,0x6b,0x09);A('intro_len');E(0x4f,0x06,0,0xed,0xb0,0xe1);J('intro_unpack');L('intro_literal');E(0x4f,0x06,0,0xed,0xb0);J('intro_unpack');L('intro_rle');sub(61);E(0x47,0x7e,0x23);L('intro_repeat');E(0x12,0x13,0x10,0xfc);J('intro_unpack')
for n in ('intro_y','intro_len','intro_timer'):L(n);E(0)

L('new_stage');A('stage');E(0xb7);J('keep_song',NZ);C('music_game');L('keep_song');C('screen5');SET('target',128);H('hist5');D('hist5_next');B(45);E(0x36,0,0xed,0xb0);SET('p_x',12);SET('p_y',160);SET('p_type',0);zero('p_face');zero('p_pose');zero('p_anim');zero('p_cool');zero('p_hit');zero('p_death');zero('jump');zero('attack');zero('combo');zero('beam');zero('oldbeam');zero('firecd');zero('rectcount');zero('clear');SET('hud5',255);SET('hud7',255);SET('inv',20);C('map_build');C('spawn');C('food_init');A('tick');S('lasttick');J('main')
# map stage: expand 32x24 tile window into backup screen layout at 6000, then publish.
L('map_build');E(0xaf);C('page');zero('tile_y');L('map_y');zero('tile_x');L('map_x');A('tile_y');E(0x87,0x5f,0x16,0);H('maprows');E(0x19,0x5e,0x23,0x56,0xeb);ST('maprowbase');A('stage');E(0x87,0x87,0x87,0x87,0x87,0x47);A('tile_x');E(0x80);S('mapcol');E(0x5f,0x16,0,0x19,0x7e);S('maplow');LD('maprowbase');D(128);E(0x19);A('mapcol');E(0xcb,0x3f,0xcb,0x3f,0xcb,0x3f,0x5f,0x16,0,0x19,0x46);A('mapcol');E(0xe6,7,0x5f,0x16,0);H('mapbits');E(0x19,0x7e,0xa0,0x16,0);J('map_lowonly',Z);E(0x14);L('map_lowonly');A('maplow');E(0x5f,0xeb,0x29,0x29,0x29);D(0xc000);E(0x19);ST('tile_src');A('tile_y');E(0x87,0x87,0x87);S('tile_row');SET('tile_n',8);L('map_row');A('tile_row');C('row');E(0x7c,0xc6,0x20,0x67);A('tile_x');E(0x5f,0x16,0,0x19,0xeb);LD('tile_src');E(0x7e,0x12,0x23);ST('tile_src');A('tile_row');E(0x3c);S('tile_row');A('tile_n');E(0x3d);S('tile_n');J('map_row',NZ);A('tile_x');E(0x3c);S('tile_x');cp(32);J('map_x',NZ);A('tile_y');E(0x3c);S('tile_y');cp(24);J('map_y',NZ);H(0x6000);D(0x4000);B(6144);E(0xed,0xb0);H(0x5800);D(0x5801);B(767);E(0x36,0x47,0xed,0xb0);H(0x5800);D(0x5801);B(63);E(0x36,0x47,0xed,0xb0);E(0x3e,7);C('page');H(0x6000);D(0xc000);B(6144);E(0xed,0xb0);H(0xd800);D(0xd801);B(767);E(0x36,0x47,0xed,0xb0);C('map_colors');ret()
# Color only upper 8 attribute rows (0..63px); combat pixels remain white on black.
L('map_colors');A('stage');E(0x87,0x87,0x87,0x5f,0x16,0);H('decor');E(0x19);D(0x5800);E(0x0e,8);L('attr_row');E(0x7e,0x23,0x06,32);L('attr_fill');E(0x12,0x13,0x10,0xfc,0x0d);J('attr_row',NZ);H(0x5800);D(0xd800);B(256);E(0xed,0xb0);ret()
# row returns HL screen address given A y
L('row');E(0x6f,0x26,0xa0,0x5e,0x24,0x66,0x6b);ret()
# display bit is independent of RAM paging. target is the high-address offset of the hidden screen.
L('screen5');zero('visible');zero('target');E(0xaf);C('page');ret()
L('render_row');C('row');A('target');E(0xb4,0x67);ret()
# restore source HL=clean bank5 address; destination DE=hidden screen. input HL=normal screen address.
L('restore_addr');E(0x54,0x5d);A('target');E(0xb2,0x57,0x7c,0xc6,0x20,0x67);ret()
# history belongs to the physical screen being composed, not the last displayed frame.
L('history_ptr');H('hist5');A('target');E(0xb7,0xc8);H('hist7');ret()
L('flip');C('history_ptr');E(0xeb);H('rects');B(23);E(0xed,0xb0);E(0x76);A('visible');E(0xee,8);S('visible');A('pageid');C('page');A('target');E(0xee,128);S('target');C('history_ptr');D('rects');B(23);E(0xed,0xb0);ret()

# input keys and Kempston; ignore unconnected high bits. A pressed flags
L('input');E(0xaf);S('keys')
for addr,tests in [(0xdffe,[(1,0),(0,1)]),(0xfbfe,[(0,2)]),(0xfdfe,[(0,3)]),(0x7ffe,[(0,4),(2,5)]),(0xfefe,[(2,6)])]:
 B(addr);E(0xed,0x78,0x2f,0x57)
 for src,dst in tests:
  E(0xcb,0x42+8*src);J(f'key_{dst}',Z);A('keys');E(0xf6,1<<dst);S('keys');L(f'key_{dst}')
E(0xdb,0x1f,0x57,0xe6,0xe0);J('input_done',NZ)
for src,dst in [(1,0),(0,1),(3,2),(2,3),(4,4)]:
 E(0xcb,0x42+8*src);J(f'joy_{dst}',Z);A('keys');E(0xf6,1<<dst);S('keys');L(f'joy_{dst}')
L('input_done');ret()
# spawn wave from 4x4 type table; initialize x/y, hit points
L('spawn');C('boss_reset');zero('reserveidx');A('stage');E(0x87,0x87,0x5f,0x16,0);H('waves');E(0x19);ST('waveptr')
for i,n in enumerate(actors[1:]):
 X(n);LD('waveptr');E(0x7e,0x23);ST('waveptr');ai(TYPE);E(0x5f,0x16,0);H('hp_table');E(0x19,0x7e);ai(HP);ii(FX,[52,9,50,12][i]);ii(FY,[143,172,177,150][i]);ii(FACE,0 if i%2 else 1);ii(POSE,0);ii(ANIM,0);ii(COOL,0);ii(HIT,0);ii(DRAW,0);ii(RETREAT,0);C('scooter_spawn');C('director_init')
ret()
# Wait for 2 real interrupt frames; duration of special uses actual elapsed frames.
L('main');J('check_tick');L('wait_tick');E(0x76);L('check_tick');A('lasttick');E(0x47);A('tick');E(0x90);cp(2);J('wait_tick',CY);S('delta');A('tick');S('lasttick');C('input');C('erase');A('framecounter');E(0x3c);S('framecounter');C('player');A('lives');E(0xb7);J('game_over',Z)
for n in actors[1:]:X(n);C('enemy')
C('food_update');C('refill');C('status');A('stage');cp(4);J('victory',NC);A('advance');E(0xb7);J('advance_stage',NZ);C('render');C('hud');C('boss_hud');C('uzi_hud');C('food_message');C('flip');A('keys');S('prevkeys');J('main')
L('advance_stage');zero('advance');A('special');E(0xb7);J('advance_heal',Z);zero('special');SET('p_hp',1);J('new_stage');L('advance_heal');A('p_hp');add(8);clamp(1,32,'heal');S('p_hp');J('new_stage')
# player movement, attack timing, invulnerability, special
L('player');A('p_death');E(0xb7);J('p_not_dead',Z);E(0x3d);S('p_death');J('p_respawn',Z);SET('p_pose',11);ret();L('p_respawn');zero('uzi');zero('uzi_flash');A('lives');E(0x3d);S('lives');SET('p_hp',32);SET('p_x',12);SET('p_y',170);SET('inv',45);zero('p_pose');ret();L('p_not_dead');decnz('uzi_flash','uzi_flash_end');decnz('inv','p_inv_end');decnz('p_hit','p_hit_end');decnz('beam','p_beam_end');decnz('firecd','p_firecd_end');decnz('jump','p_jump_end');A('special');E(0xb7);J('special_check',Z);E(0x47);A('delta');E(0x4f,0x78,0x91);J('special_end',CY);J('special_end',Z);S('special');J('special_check');L('special_end');zero('special');SET('p_type',0);SET('p_hp',1);SET('inv',12);zero('beam');zero('p_pose');SET('sfxkind',5);SET('sfx',5)
L('special_check');A('special');E(0xb7);J('p_move',NZ);A('p_hp');cp(2);J('p_move',CY);A('prevkeys');bit(5);J('p_move',NZ);A('keys');bit(5);J('p_move',Z);SET('special',250);SET('p_type',5);zero('attack');zero('jump');zero('p_hit');SET('sfxkind',5);SET('sfx',12)
L('p_move');zero('moving');A('p_hit');E(0xb7);J('p_action',NZ);A('attack');E(0xb7);J('p_action',NZ);A('keys');E(0xe6,3);cp(1);J('p_right',NZ);A('p_x');E(0x3d);clamp(9,54,'p_left_clamp');S('p_x');zero('p_movedir');SET('p_face',1);SET('moving',1);J('p_vert');L('p_right');cp(2);J('p_vert',NZ);A('p_x');E(0x3c);clamp(9,54,'p_right_clamp');S('p_x');zero('p_face');SET('moving',1)
L('p_vert');A('keys');E(0xe6,12);cp(4);J('p_down',NZ);A('p_y');sub(2);clamp(132,180,'p_up_clamp');S('p_y');SET('moving',1);J('p_action');L('p_down');cp(8);J('p_action',NZ);A('p_y');add(2);clamp(132,180,'p_down_clamp');S('p_y');SET('moving',1)
L('p_action');A('moving');E(0xb7);J('p_idle',Z);A('p_anim');E(0x3c,0xe6,15);S('p_anim');E(0xcb,0x3f,0xcb,0x3f,0x3c);S('p_pose');J('p_special_action');L('p_idle');zero('p_pose');zero('p_anim')
L('p_special_action');A('special');E(0xb7);J('p_normal',Z);A('keys');bit(4);J('p_special_pose',Z);A('firecd');E(0xb7);J('p_special_pose',NZ);SET('firecd',5);SET('beam',4);A('p_face');S('beamface');A('p_x');S('beamx');A('p_y');sub(25);S('beamy')
for n in actors[1:]:X(n);C('laser_hit')
SET('sfxkind',3);SET('sfx',12)
L('p_special_pose');A('moving');E(0xb7);J('p_contact',NZ);A('beam');E(0xb7);J('p_contact',Z);SET('p_pose',5)
L('p_contact')
for n in actors[1:]:X(n);C('contact_hit')
ret()
L('p_normal');A('p_hit');E(0xb7);J('p_nohit',Z);SET('p_pose',10);ret();L('p_nohit');A('jump');E(0xb7);J('jump_try',NZ);A('prevkeys');bit(6);J('jump_try',NZ);A('keys');bit(6);J('jump_try',Z);SET('jump',16);SET('sfxkind',2);SET('sfx',3);L('jump_try');A('jump');E(0xb7);J('p_attack',Z);SET('p_pose',9)
L('p_attack');A('attack');E(0xb7);J('p_startatk',Z);E(0x3d);S('attack');cp(4);J('p_atk_check',CY);cp(9);J('p_atk_check',NC);A('uzi');E(0x47);A('uzi_flash');E(0xb0);J('p_atk_check',NZ)
for n in actors[1:]:X(n);C('scooter_swing')
L('p_atk_check');A('attack');cp(6);J('p_atkpose',NZ);A('sfx');E(0xb7);J('swing_skip',NZ);SET('sfxkind',7);SET('sfx',4);L('swing_skip');A('uzi');E(0xb7);J('uzi_shoot_now',NZ)
for n in actors[1:]:X(n);C('punch_hit')
J('p_atkpose');L('uzi_shoot_now');C('uzi_burst');J('p_atkpose');L('p_startatk');A('keys');bit(4);J('p_ret',Z);SET('attack',11);A('uzi');E(0xb7);J('uzi_combo',Z);zero('combo');J('p_atkpose');L('uzi_combo');A('combo');E(0x3c);cp(3);J('combo_ok',CY);E(0xaf);L('combo_ok');S('combo')
L('p_atkpose');A('attack');E(0xb7);J('p_ret',Z);cp(8);J('p_strikepose',CY);SET('p_pose',5);ret();L('p_strikepose');A('combo');add(6);S('p_pose');L('p_ret');ret()
# distances to player, dx signed enemy - player, dy absolute; A destroyed
L('dist');A('p_x');E(0x47);ia(FX);E(0x90);S('dx');abs_a('dx_abs');S('adx');A('p_y');E(0x47);ia(FY);E(0x90);abs_a('dy_abs');S('ady');ret()
# facing hit predicate: A=dx, carry if enemy behind more than 1 unit
L('front');A('p_face');E(0xb7);A('dx');J('front_r',Z);E(0xed,0x44);L('front_r');add(1);E(0xcb,0x7f);J('front_bad',NZ);E(0xb7);ret();L('front_bad');E(0x37);ret()
L('scooter_swing');ia(TYPE);cp(2);E(0xc0);J('punch_hit');L('punch_hit');ia(HP);E(0xb7);E(0xc8);C('scooter_target');E(0xd8);C('dist');ia(TYPE);cp(2);J('scooter_punch',Z);A('ady');cp(11);E(0xd0);A('adx');cp(9);E(0xd0);C('front');E(0xd8);A('combo');cp(2);E(0x3e,3);J('punch_dmg',NZ);E(0x3e,4);L('punch_dmg');J('damage');L('scooter_punch');A('ady');cp(23);E(0xd0);A('adx');cp(11);E(0xd0);E(0x3e,255);J('damage')
L('laser_hit');ia(HP);E(0xb7,0xc8);C('scooter_target');E(0xd8);C('dist');A('ady');cp(17);E(0xd0);C('front');E(0xd8);ia(TYPE);cp(4);E(0x3e,255);J('laser_dmg',NZ);E(0x3e,3);L('laser_dmg');J('damage')
L('contact_hit');ia(HP);E(0xb7,0xc8);C('scooter_target');E(0xd8);C('dist');A('ady');cp(12);E(0xd0);A('adx');cp(8);E(0xd0);ia(TYPE);cp(4);E(0x3e,255);J('contact_dmg',NZ);ia(HIT);E(0xb7,0xc0);E(0x3e,3);L('contact_dmg');J('damage')
L('damage');J('boss_damage');L('damage_base');E(0x47);ia(HP);E(0x90);J('kill',CY);J('kill',Z);ai(HP);ii(HIT,8);ii(COOL,0);ii(RETREAT,0);ii(ANIM,0);ii(POSE,7);A('special');E(0xb7,0xc0);A('sfx');E(0xb7);J('hit_sound_free',Z);A('sfxkind');cp(4);E(0xc8);cp(8);E(0xc8);L('hit_sound_free');A('combo');cp(2);J('hit_kick',Z);SET('sfxkind',1);SET('sfx',6);ret();L('hit_kick');SET('sfxkind',9);SET('sfx',8);ret();L('kill');ii(HP,0);ii(COOL,0);ii(HIT,12);ii(RETREAT,0);ia(TYPE);cp(2);J('kill_score',NZ);ii(HIT,6);ii(POSE,8);J('kill_score_scooter');L('kill_score');A('score');E(0x3c);S('score');SET('sfxkind',4);SET('sfx',6);ret();L('kill_score_scooter');A('score');E(0x3c);S('score');SET('sfxkind',11);SET('sfx',16);ret()
# Enemy AI. Cool is attack countdown (windup to hit), Hit is stun/death timer.
L('enemy');ia(HP);E(0xb7);J('e_alive',NZ);ia(HIT);E(0xb7,0xc8);decix(HIT);ia(TYPE);cp(2);J('scooter_blast',Z);ia(HIT);cp(7);J('death_pulse',Z);cp(3);J('death_pulse',Z);cp(1);J('death_last',Z);ret();L('death_pulse');SET('sfxkind',4);SET('sfx',5);ret();L('death_last');SET('sfxkind',8);SET('sfx',9);ret();L('scooter_blast');ia(HIT);E(0xb7,0xc8);cp(5);J('blast_first',NC);cp(3);J('blast_second',NC);ii(POSE,10);ret();L('blast_second');ii(POSE,9);ret();L('blast_first');ii(POSE,8);ret();L('e_alive');ia(TYPE);cp(2);J('scooter',Z);ia(HIT);E(0xb7);J('e_cool',Z);decix(HIT);ii(POSE,7);ret()
# Idle is static. A walk pose advances only when an actual displacement is accepted.
# Attack recovery ends in a committed four-step retreat before another approach.
L('e_cool');ia(COOL);E(0xb7);J('e_walk',Z);decix(COOL);cp(13);J('e_recover',CY);cp(17);J('e_wind',NC);ii(POSE,6);cp(16);J('e_return',NZ);C('enemy_attack');ret();L('e_wind');ii(POSE,5);ret();L('e_recover');C('director_recover');E(0xd8);C('boss_recover');ii(POSE,0);ii(ANIM,0);ia(COOL);E(0xb7);J('e_return',NZ);ii(RETREAT,4);L('e_return');ret()
L('e_walk');C('dist');zero('emove');ia(RETREAT);E(0xb7);J('e_approach',Z);decix(RETREAT);J('e_back')
L('e_approach');A('dx');E(0xcb,0x7f);J('e_face_right',NZ);ii(FACE,1);J('e_face_done');L('e_face_right');ii(FACE,0);L('e_face_done');ia(TYPE);E(0x5f,0x16,0);H('ranges');E(0x19,0x7e);S('range');A('special');E(0xb7);J('e_attack_check',Z);ia(TYPE);cp(4);J('e_back',NZ)
L('e_attack_check');A('ady');cp(9);J('e_move',NC);A('range');E(0x47);A('adx');E(0xb8);J('e_move',NC);ii(COOL,24);ii(ANIM,0);ii(POSE,5);ret()
# Retreat away from player, preserving facing towards him. Four moves = 16 px.
L('e_back');A('dx');E(0xcb,0x7f);J('e_back_left',NZ);ia(FX);E(0x3c);J('e_back_try');L('e_back_left');ia(FX);E(0x3d);L('e_back_try');C('try_x');J('e_anim')
# Approach laterally until within striking range; if another actor blocks the
# route, step around it in depth instead of pushing or vibrating in place.
L('e_move');A('range');E(0x47);A('adx');E(0xb8);J('e_vert',CY);A('dx');E(0xcb,0x7f);J('e_move_right',NZ);ia(FX);E(0x3d);J('e_x_try');L('e_move_right');ia(FX);E(0x3c);L('e_x_try');C('try_x');J('e_detour',CY)
L('e_vert');A('ady');cp(7);J('e_anim',CY);A('p_y');E(0x47);ia(FY);E(0xb8);J('e_down',CY);sub(2);J('e_y_try');L('e_down');add(2);L('e_y_try');C('try_y');J('e_anim')
L('e_detour');A('block_y');E(0x47);ia(FY);E(0xb8);J('e_detour_up',CY);J('e_detour_down',NZ);cp(156);J('e_detour_up',CY);L('e_detour_down');add(2);J('e_detour_try');L('e_detour_up');sub(2);L('e_detour_try');C('try_y');J('e_anim')
L('e_anim');A('emove');E(0xb7);J('e_idle',Z);ia(ANIM);E(0xe6,3,0x3c);ai(POSE);ia(ANIM);E(0x3c,0xe6,3);ai(ANIM);ret();L('e_idle');ii(POSE,0);ii(ANIM,0);ret()
# Scooter uses ANIM for ride wobble and COOL for hidden turn-around. No wind-up or attack frames.
L('scooter_spawn');ia(TYPE);cp(2);E(0xc0);A('p_y');clamp(132,180,'sc_firstlane');ai(FY);ia(FACE);E(0xb7);J('sc_spawn_right',NZ);ii(FX,6);ret();L('sc_spawn_right');ii(FX,57);ret()
L('scooter_target');ia(TYPE);cp(2);J('scooter_target_yes',NZ);ia(COOL);E(0xb7);J('scooter_target_yes',Z);E(0x37);ret();L('scooter_target_yes');E(0xb7);ret()
L('scooter');ia(COOL);E(0xb7);J('sc_move',Z);decix(COOL);E(0xc0);ia(FACE);E(0xee,1);ai(FACE);A('p_y');clamp(132,180,'sc_lane');ai(FY);ii(ANIM,0);ii(POSE,0);SET('sfxkind',10);SET('sfx',5);ret()
L('sc_move');ia(HIT);E(0xb7);J('sc_nohit',Z);decix(HIT);L('sc_nohit');ia(ANIM);E(0x3c);ai(ANIM);E(0xe6,2,0xcb,0x3f);ai(POSE);ia(FACE);E(0xb7);J('sc_left',NZ);ia(FX);add(2);cp(58);J('sc_end_right',NC);ai(FX);J('sc_collision');L('sc_left');ia(FX);sub(2);cp(6);J('sc_end_left',CY);ai(FX);J('sc_collision');L('sc_end_right');ii(FX,57);J('sc_pause');L('sc_end_left');ii(FX,6);L('sc_pause');ii(COOL,22);ret()
L('sc_collision');C('dist');A('ady');cp(9);E(0xd0);A('adx');cp(4);E(0xd0);J('enemy_attack')
L('enemy_attack');A('p_death');E(0xb7,0xc0);A('special');E(0xb7,0xc0);A('inv');E(0xb7,0xc0);A('jump');E(0xb7,0xc0);C('dist');A('ady');cp(13);E(0xd0);A('range');E(0x47);ia(TYPE);E(0x5f,0x16,0);H('ranges');E(0x19,0x7e,0x3c,0x47);A('adx');E(0xb8,0xd0);ia(TYPE);E(0x5f,0x16,0);H('damages');E(0x19,0x46);C('director_bonus');A('p_hp');E(0x90);J('p_die',CY);J('p_die',Z);S('p_hp');C('boss_push');SET('p_hit',7);SET('inv',20);C('director_inv');zero('attack');SET('sfxkind',6);SET('sfx',8);ret();L('p_die');zero('p_hp');SET('p_death',12);SET('p_pose',11);zero('p_hit');zero('attack');zero('jump');SET('sfxkind',6);SET('sfx',18);ret()
# Collision-aware movement. X units are four pixels; Y units are pixels.
# Carry on blocked motion. Existing overlaps may unwind but never get closer.
L('try_x');clamp(9,54,'tx');E(0x47);ia(FX);E(0xb8);J('move_same',Z);S('oldaxis');E(0x78);S('candidate');zero('axis');C('can_step');E(0xd8);A('candidate');ai(FX);SET('emove',1);E(0xb7);ret()
L('try_y');clamp(132,180,'ty');E(0x47);ia(FY);E(0xb8);J('move_same',Z);S('oldaxis');E(0x78);S('candidate');SET('axis',1);C('can_step');E(0xd8);A('candidate');ai(FY);SET('emove',1);E(0xb7);ret()
L('move_same');E(0xb7);ret()
L('can_step');ia(ID);S('selfid')
for i,n in enumerate(actors[1:]):
 A('selfid');cp(i+1);J('skip_check'+str(i),Z);H(n);C('check_actor');E(0xd8);L('skip_check'+str(i))
E(0xb7);ret()
L('check_actor');E(0x46,0x23,0x4e,0x23,0x7e);cp(2);J('step_clear',Z);E(0x23,0x7e,0xb7);J('step_clear',Z)
# B,C = other x,y. Select the moving axis and check separation on fixed axis.
A('axis');E(0xb7);J('check_y',NZ);ia(FY);E(0x91);abs_a('cy_abs');cp(16);J('step_clear',NC);E(0x58,0x16,8);J('check_delta')
L('check_y');ia(FX);E(0x90);abs_a('cx_abs');cp(8);J('step_clear',NC);E(0x59,0x16,16)
L('check_delta');A('candidate');E(0x93);abs_a('new_abs');E(0xba);J('step_clear',NC);E(0x57);A('oldaxis');E(0x93);abs_a('old_abs');E(0xba);J('step_clear',CY);E(0x79);S('block_y');E(0x37);ret()
L('step_clear');E(0xb7);ret()
# status stage clear only after enemies/death animations gone
L('refill');A('stage');cp(3);E(0xd0);A('reserveidx');cp(10);E(0xd0)
for i,n in enumerate(actors[1:]):
 A(n+'_hp');E(0x47);A(n+'_hit');E(0xb0);J('refill_skip'+str(i),NZ);X(n);J('refill_slot');L('refill_skip'+str(i))
ret()
L('refill_slot');A('stage');E(0x87,0x47,0x87,0x87,0x80,0x47);A('reserveidx');E(0x80,0x5f,0x16,0);H('reserves');E(0x19,0x7e);ai(TYPE);E(0x5f,0x16,0);H('hp_table');E(0x19,0x7e);ai(HP);A('reserveidx');E(0x3c);S('reserveidx');E(0xe6,1);J('refill_left',Z);ii(FX,54);ii(FACE,1);J('refill_pos');L('refill_left');ii(FX,9);ii(FACE,0);L('refill_pos');A('framecounter');E(0xe6,31);add(140);ai(FY);ii(POSE,0);ii(ANIM,0);ii(COOL,0);ii(HIT,0);ii(DRAW,0);ii(RETREAT,0);C('scooter_spawn');C('director_init');ret()
L('status');zero('advance');A('p_death');E(0xb7,0xc0)
for n in actors[1:]:A(n+'_hp');E(0xb7,0xc0);A(n+'_hit');E(0xb7,0xc0)
SET('clear',1);A('stage');cp(3);J('status_next',NZ);SET('stage',4);ret();L('status_next');A('p_x');cp(54);E(0xd8);A('keys');bit(1);E(0xc8);A('stage');E(0x3c);S('stage');SET('advance',1);ret()
# Erase prior sprite rectangles from clean tiled screen. Erase previous beam by row.
L('erase');E(0x3e,7);C('page');A('oldbeam');E(0xb7);J('erase_rects',Z);A('oldbeamy');S('beamrow');SET('beamrows',8);L('beam_erase_row');A('beamrow');C('row');C('restore_addr');B(32);E(0xed,0xb0);A('beamrow');E(0x3c);S('beamrow');A('beamrows');E(0x3d);S('beamrows');J('beam_erase_row',NZ);A('oldbeamy');C('beam_attr_addr');E(0x06,32,0x3e,0x47);L('beam_attr_erase');E(0x77,0x23,0x10,0xfc);zero('oldbeam')
L('erase_rects');H('rects');ST('rectptr');A('rectcount');S('rectleft');L('erase_next');A('rectleft');E(0xb7);J('erase_done',Z);LD('rectptr');E(0x7e,0x23);S('rx');E(0x7e,0x23);S('ry');E(0x7e,0x23);S('rw');E(0x7e,0x23);S('rh');ST('rectptr');A('ry');E(0x4f,0x47);A('rh');E(0x80);S('rowend');L('erase_row');E(0x79);C('row');A('rx');E(0xb5,0x6f,0x54,0x5d);A('target');E(0xb2,0x57,0x7c,0xc6,0x20,0x67,0xc5);A('rw');cp(9);J('erase7',NZ);E(0xed,0xa0,0xed,0xa0);L('erase7');E(*([0xed,0xa0]*7),0xc1,0x0c);A('rowend');E(0xb9);J('erase_row',NZ);A('rectleft');E(0x3d);S('rectleft');J('erase_next');L('erase_done');zero('rectcount');J('food_erase')
# depth sort via selection; fixed actor slots, farthest feet first.
L('render');C('food_draw')
for n in actors:zero(n+'_draw')
SET('sortleft',5);L('sort_again');SET('besty',255);H(0);ST('best')
for i,n in enumerate(actors):
 A(n+'_draw');E(0xb7);J(f'sort_skip{i}',NZ)
 if i:
  A(n+'_hp');E(0xb7);J(f'sort_alive{i}',NZ);A(n+'_hit');E(0xb7);J(f'sort_skip{i}',Z);A(n+'_type');cp(2);J(f'sort_alive{i}',Z);A(n+'_hit');bit(1);J(f'sort_skip{i}',Z);L(f'sort_alive{i}');A(n+'_hp');E(0xb7);J(f'sort_sc_ok{i}',Z);A(n+'_type');cp(2);J(f'sort_sc_ok{i}',NZ);A(n+'_cool');E(0xb7);J(f'sort_skip{i}',NZ);L(f'sort_sc_ok{i}')
 A('besty');E(0x47);A(n+'_y');E(0xb8);J(f'sort_skip{i}',NC);S('besty');H(n);ST('best');L(f'sort_skip{i}')
LD('best');E(0x7c,0xb5);J('draw_beam',Z);E(0xe5,0xdd,0xe1);ii(DRAW,1);C('draw_actor');C('uzi_draw');A('sortleft');E(0x3d);S('sortleft');J('sort_again',NZ)
L('draw_beam');A('beam');E(0xb7,0xc8);E(0x3e,7);C('page');A('beamy');E(0xe6,0xf8);S('oldbeamy');A('beamx');E(0xcb,0x3f,0x5f,0x16,0);A('beamface');E(0xb7);J('beam_left',NZ);E(0x7b);add(3);cp(32);E(0xd0);S('beamcol');E(0x47,0x3e,32,0x90);S('beamwidth');J('beam_do');L('beam_left');E(0x7b);sub(2);E(0xd8);E(0x3c);S('beamwidth');zero('beamcol');L('beam_do');A('oldbeamy');C('beam_attr_addr');A('beamcol');E(0xb5,0x6f);A('beamwidth');E(0x47,0x3e,0x42);L('beam_attr_loop');E(0x77,0x23,0x10,0xfc);A('oldbeamy');E(0x3c);S('beamrow');SET('beamrows',6);L('beam_draw_row');A('beamrow');C('render_row');A('beamcol');E(0xb5,0x6f);A('beamwidth');E(0x47);A('beamrows');cp(6);J('beam_edge',Z);cp(1);J('beam_edge',Z);E(0x3e,255);J('beam_fill');L('beam_edge');A('framecounter');E(0xe6,1,0x3e,0x55);J('beam_fill',Z);E(0x3e,0xaa);L('beam_fill');E(0x77,0x23,0x10,0xfc);A('beamrow');E(0x3c);S('beamrow');A('beamrows');E(0x3d);S('beamrows');J('beam_draw_row',NZ);SET('oldbeam',1);ret()
L('beam_attr_addr');E(0xe6,0xf8,0x6f,0x26,0,0x29,0x29);A('target');E(0xf6,0x58,0xb4,0x67);ret()
# sprite descriptor lookup; type tables: base, anchor in bytes, height, anchor_y
L('draw_actor');ia(TYPE);E(0x5f,0x16,0);H('anchorsx');E(0x19,0x46);ia(FX);E(0xcb,0x3f,0x90);S('rx');ia(TYPE);E(0x5f,0x16,0);H('heights');E(0x19,0x7e);S('rh');H('widths');E(0x19,0x7e);S('rw');H('anchorsy');E(0x19,0x46);ia(FY);E(0x90);S('ry');ia(TYPE);E(0xb7);J('draw_nojump',NZ);A('jump');E(0x5f,0x16,0);H('jumpz');E(0x19,0x46);A('ry');E(0x90);S('ry');L('draw_nojump');A('rectcount');E(0x87,0x87,0x5f,0x16,0);H('rects');E(0x19);A('rx');E(0x77,0x23);A('ry');E(0x77,0x23);A('rw');E(0x77,0x23);A('rh');E(0x77);A('rectcount');E(0x3c);S('rectcount')
ia(TYPE);E(0x87,0x5f,0x16,0);H('tables');E(0x19,0x5e,0x23,0x56,0xeb);ia(POSE);E(0x87,0x87,0x47,0x87,0x80,0x5f,0x16,0,0x19);ia(FACE);E(0x87,0x47,0x87,0x80,0x5f,0x16,0,0x19);ia(FX);E(0xe6,1);J('draw_shift0',Z);E(0x23,0x23,0x23);L('draw_shift0');E(0x7e,0x23,0x5e,0x23,0x56,0xeb);ST('spriteptr');C('page');LD('spriteptr');E(0x4e,0x23,0x46,0x23);A('target');E(0xb7);J('sprite_direct',Z);D(0xb7a0);E(0xed,0xb0);H(0xb7a0);E(0x3e,7);C('page');L('sprite_direct');E(0xe5);A('ry');E(0x4f,0x47);A('rh');E(0x80);S('rowend');E(0xe1)
L('sprite_row');E(0x7e,0x23,0xb7);J('sprite_empty',Z);E(0x47,0xe6,15,0x57,0x78,0x0f,0x0f,0x0f,0x0f,0xe6,15,0x47);A('rx');E(0x82,0xe5,0xf5,0x79);C('row');A('target');E(0xb4,0x67,0xf1,0xb5,0x6f,0xeb,0xe1)
L('sprite_bytes');E(0x1a,0xa6,0x23,0xb6,0x23,0x12,0x1c,0x10,0xf7);L('sprite_empty');E(0x0c);A('rowend');E(0xb9);J('sprite_row',NZ);ret()
# HUD ROM font (48K ROM), character row fixed 8 px aligned. A char; DE screen address.
L('char');E(0xf5);A('target');E(0xb2,0x57,0xf1);sub(32);E(0x6f,0x26,0,0x29,0x29,0x29,0xd5);D('arcadefont');E(0x19,0xd1,0xc5,0xd5,0x06,8);L('char_loop');E(0x7e,0x12,0x23,0x14,0x10,0xfa,0xd1,0xc1,0x13);ret()
# print null terminated string HL, DE start. preserve HL
L('text');E(0x7e,0xb7,0xc8,0x23,0xe5);C('char');E(0xe1);J('text')
L('hud');E(0x3e,7);C('page');A('special');E(0xb7);J('hud_cache_hp',Z);E(0xcb,0x3f,0xcb,0x3f,0xcb,0x3f,0xcb,0x3f,0xf6,128);J('hud_cache_check');L('hud_cache_hp');A('p_hp');L('hud_cache_check');S('hud_current_hp');zero('hud_dirty');H('hud5');A('target');E(0xb7);J('hud_selected',Z);H('hud7');L('hud_selected')
for cur in ['hud_current_hp','score','lives','stage','clear']:
 A(cur);E(0xbe);J('cache_same_'+cur,Z);E(0x77);SET('hud_dirty',1);L('cache_same_'+cur);E(0x23)
A('hud_dirty');E(0xb7,0xc8);H('hud1');D(0x4000);C('text');A('lives');add(48);D(0x4009);C('char');E(0x3e,49);D(0x4010);C('char');A('score');E(0x06,0);L('hud_div');cp(10);J('hud_digits',CY);sub(10);E(0x04);J('hud_div');L('hud_digits');S('ones');E(0x78);add(48);D(0x401e);C('char');A('ones');add(48);C('char');A('special');E(0xb7);J('hud_health',Z);H('specialtxt');D(0x4020);C('text');A('special');E(0xcb,0x3f,0xcb,0x3f,0xcb,0x3f,0xcb,0x3f);J('hud_bar');L('hud_health');H('healthtxt');D(0x4020);C('text');A('p_hp');E(0x3c,0xcb,0x3f);L('hud_bar');S('barcount');C('hud_colors');D(0x4030);A('target');E(0xb2,0x57,0x06,16);L('hud_barloop');A('barcount');E(0xb7);J('hud_empty',Z);E(0x3d);S('barcount');E(0x3e,0xff);J('hud_cell');L('hud_empty');E(0x3e,0x81);L('hud_cell');E(0xd5,0xc5,0x06,8);L('hud_cellrow');E(0x12,0x14,0x10,0xfc,0xc1,0xd1,0x13,0x05);J('hud_barloop',NZ);A('special');E(0xb7);J('hud_ret',NZ);A('clear');E(0xb7);J('hud_ret',Z);H('gotxt');D(0x4029);C('text');L('hud_ret');ret()
L('hud_colors');A('target');E(0xf6,0x58,0x67,0x2e,0x20);A('special');E(0xb7);J('hc_normal',Z);E(0x3e,0xc2);J('hc_fill');L('hc_normal');E(0x3e,0x46);L('hc_fill');E(0x06,16);L('hc_loop');E(0x77,0x23,0x10,0xfc);E(0x3e,0x44,0x06,16);L('hc_bar');E(0x77,0x23,0x10,0xfc);ret()
# end screens
L('victory');A('special');E(0xb7);J('win_no_special',Z);SET('p_hp',1);zero('special');L('win_no_special');C('music_win');H('wintext');J('end_screen');L('game_over');C('music_over');H('overtext');L('end_screen');ST('endtext');C('screen5');H(0x4000);D(0x4001);B(6143);E(0x36,0,0xed,0xb0);H(0x5800);D(0x5801);B(767);E(0x36,0x46,0xed,0xb0);LD('endtext');D(0x4809);C('text');C('end_prepare');C('release');L('endwait');E(0x76);C('input');A('keys');bit(4);J('end_done',NZ);C('end_delay');J('endwait',NZ);L('end_done');C('release');A('lives');E(0xb7);J('title',Z);
if link:
 A('stage');cp(4);J('title',NZ);E(0xf3,0xed,0x56);A('lives');S(0xb8f0);A('score');S(0xb8f1);H('next_stub');D(0xb900);B(len(nextcode));E(0xed,0xb0);J(0xb900)
else:J('title')
# 50Hz IM2 music, fixed resident register sequence, effects overlay channel C
L('irq');E(0xf5,0xc5,0xd5,0xe5);A('tick');E(0x3c);S('tick');H('ay_buffer');E(0x16,0,0x0e,0xfd);L('ay_loop');E(0x06,0xff,0x7a,0xed,0x79,0x06,0xbf,0x7e,0xed,0x79,0x23,0x14,0x7a,0xfe,11);J('ay_loop',NZ);A('tick');E(0xe6,3);J('ay_no_advance',NZ);C('music_advance');L('ay_no_advance');A('sfx');E(0xb7);J('irq_end',Z);E(0x3d);S('sfx');E(0x47);# noise pitch varies as envelope
# C sound envelope; keep music A/B alive. Jump/laser/transform use tone, impacts use noise.
A('sfxkind');cp(13);J('uzi_sound',Z);cp(12);J('food_sound',Z);cp(11);J('sfx_blast',Z);cp(10);J('sfx_motor',Z);cp(4);J('sfx_death',Z);cp(2);J('sfx_tone',Z);cp(3);J('sfx_laser',Z);cp(5);J('sfx_tone',Z)
E(0x16,7,0x3e,0x1c);C('ay_write');A('sfxkind');E(0x87,0x47);A('sfx');E(0x80,0xe6,31,0x16,6);C('ay_write');J('sfx_volume')
L('sfx_blast');E(0x16,7,0x3e,0x1c);C('ay_write');A('sfx');E(0x47,0x3e,31,0x90,0x16,6);C('ay_write');A('sfx');cp(15);J('blast_vol_ok',CY);E(0x3e,15);L('blast_vol_ok');E(0x16,10);C('ay_write');J('irq_end');L('sfx_motor');E(0x16,7,0x3e,0x38);C('ay_write');A('sfx');E(0x87,0x87,0x87,0xc6,0x50,0x16,4);C('ay_write');E(0x3e,4,0x16,5);C('ay_write');J('sfx_volume')
L('sfx_laser');E(0x16,7,0x3e,0x18);C('ay_write');E(0x16,6,0x3e,14);C('ay_write');J('sfx_tone_body');L('sfx_death');E(0x16,7,0x3e,0x1c);C('ay_write');E(0x3e,5,0x16,6);C('ay_write');J('sfx_volume');L('sfx_tone');E(0x16,7,0x3e,0x38);C('ay_write');L('sfx_tone_body');A('sfx');E(0x87,0x87,0x87,0xc6,36,0x16,4);C('ay_write');E(0xaf,0x16,5);C('ay_write')
L('sfx_volume');A('sfx');E(0x87,0xc6,6);cp(14);J('sfx_vok',CY);E(0x3e,14);L('sfx_vok');E(0x16,10);C('ay_write');L('irq_end');E(0xe1,0xd1,0xc1,0xf1,0xfb,0xed,0x4d)
L('ay_write');E(0x5f,0x01,0xfd,0xff,0x7a,0xed,0x79,0x06,0xbf,0x7b,0xed,0x79,0xc9)
# Music player: fixed RAM bar order, 32 rows/bar, 3 dictionary indices per row.
L('music_advance');A('music_i');cp(31);J('music_bar_end',Z);E(0x3c);S('music_i');LD('music_row');D(3);E(0x19);ST('music_row');J('music_decode')
L('music_bar_end');LD('music_order');E(0x23,0x23,0x5e,0x23,0x56,0x2b,0x7a,0xb3);J('music_next_bar',NZ);A('music_loop');E(0xb7,0xc8);LD('music_ptr');E(0x5e,0x23,0x56,0x2b);L('music_next_bar');ST('music_order');E(0xeb);ST('music_row');zero('music_i');J('music_decode')
L('music_decode');LD('music_row');E(0x7e,0x6f,0x26,0,0x29,0x29);D('tone_table');E(0x19,0x7e);S('ay_buffer');E(0x23,0x7e);S('ay_b1');E(0x23,0x7e);S('ay_v0');LD('music_row');E(0x23,0x7e,0x6f,0x26,0,0x29,0x29);D('tone_table');E(0x19,0x7e);S('ay_b2');E(0x23,0x7e);S('ay_b3');E(0x23,0x7e);S('ay_v1');LD('music_row');E(0x23,0x23,0x7e,0x6f,0x26,0,0x29,0x29,0x29);D('drum_table');E(0x19,0x7e);S('ay_b4');E(0x23,0x7e);S('ay_b5');E(0x23,0x7e);S('ay_b6');E(0x23,0x7e);S('ay_b7');E(0x23,0x7e);S('ay_v2');ret()
for mode,ln,loop in [('title',32,0),('game',32,1),('over',32,0),('win',32,0),('start',32,0)]:
 L('music_'+mode);E(0xf3);H('song_'+mode);ST('music_ptr');ST('music_order');E(0x5e,0x23,0x56,0xeb);ST('music_row');SET('music_len',ln);SET('music_loop',loop);zero('music_i');C('music_decode');E(0xfb);ret()
# Popeye: one breakable box in the second room of every phase.
# Coordinates are fixed (x=128, feet y=176); no extra actor slot or sprite bank.

# fixed data
if link:L('next_stub');a.data(nextcode)
# Row addresses use two aligned pages at A000 and A100, emitted at end.
L('maprows');
for off in compact_map((R/'assets/street/MAP.bin').read_bytes())[1]:a.word(MAP+off)
L('mapbits');a.data(bytes(128>>i for i in range(8)));L('maprowbase');a.word(0);L('mapcol');E(0);L('maplow');E(0)
L('waves');a.data(bytes([1,1,2,0,1,3,1,2,2,3,1,3,4,0,0,0]));L('reserves');a.data(bytes([1, 2, 1, 1, 2, 3, 1, 3, 2, 3, 2, 1, 3, 1, 2, 3, 1, 3, 2, 3, 3, 2, 1, 3, 2, 3, 1, 3, 2, 3]));L('hp_table');a.data(bytes([0,6,1,12,56,0]));L('ranges');a.data(bytes([0,6,5,7,10,0]));L('damages');a.data(bytes([0,2,3,5,6,0]));L('jumpz');a.data(bytes([j*(16-j)//4 for j in range(17)]));L('anchorsx');a.data(bytes([3,3,3,4,4,4]));L('heights');a.data(bytes([48,48,56,56,64,64]));L('widths');a.data(bytes([7,7,7,9,9,9]));L('anchorsy');a.data(bytes([45,45,53,53,61,61]));L('tables');
for n in POSES:a.word('table_'+n)
for n,poses in POSES.items():
 L('table_'+n)
 for p in poses:
  for face in ['D','I']:
   for sh in [0,4]:k,ad=loc[n,p,face,sh];E(k);a.word(ad)
for n,t in [('hud1','60CENT L:0   ST:0       KILLS:00'),('healthtxt','ENERGY          '),('specialtxt','ANTI SYSTEM MODE'),('gotxt','GO!'),('wintext','FASE SUPERADA'),('overtext','  GAME OVER'),('firetext','PULSA FUEGO')]:L(n);a.data(t.encode()+b'\0')
L('decor');a.data(decor(1));
for mode in ('title','game','over','win','start'):
 data=music(1,mode);(R/(mode.upper()+'_AY_50HZ.bin')).write_bytes(b''.join(data[i:i+11]*4 for i in range(0,len(data),11)))
L('ay_buffer');E(0)
for n in ['ay_b1','ay_b2','ay_b3','ay_b4','ay_b5','ay_b6','ay_b7','ay_v0','ay_v1','ay_v2']:L(n);E(0)
L('music_order');a.word(0);L('music_row');a.word(0)
for i,n in enumerate(actors):
 L(n)
 for field in ['x','y','type','hp','face','pose','anim','cool','hit','draw','retreat']:L(n+'_'+field);E(0)
 L(n+'_id');E(i)
for n in ['beamrow','beamrows','beamcol','beamwidth','title_anim','title_confirm','music_len','music_loop','reserveidx','p_death','tick','framecounter','lasttick','delta','music_i','sfx','sfxkind','keys','prevkeys','lives','stage','score','special','beam','beamface','beamx','beamy','firecd','inv','jump','attack','combo','moving','p_movedir','clear','advance','tile_y','tile_x','tile_row','tile_n','dx','adx','ady','range','emove','axis','candidate','oldaxis','selfid','block_y','rx','ry','rw','rh','rectleft','sortleft','besty','count','sx','barcount','ones','hud_current_hp','hud_cached_hp','hud_cached_score','hud_cached_lives','hud_cached_stage','hud_cached_clear','hud_dirty','visible','target','pageid']:L(n);E(0)
for n in ['music_ptr','waveptr','tile_src','rectptr','best','spriteptr','endtext']:L(n);a.word(0)
L('rowend');E(0);L('hud5');a.data(bytes(5));L('hud7');a.data(bytes(5));L('rects');a.data(bytes(20));L('rectcount');E(0);L('oldbeam');E(0);L('oldbeamy');E(0);L('hist5');E(0);L('hist5_next');a.data(bytes(22));L('hist7');a.data(bytes(23))
assert a.base+len(a.b)<=0xa000, hex(a.base+len(a.b)); a.data(bytes(0xa000-a.base-len(a.b))); L('rows'); a.data(bytes((0x4000+rowaddr(y))&255 for y in range(192))+bytes(64)); L('rows_hi'); a.data(bytes((0x4000+rowaddr(y))>>8 for y in range(192))+bytes(64))
assert a.base+len(a.b)==0xa200; a.data(fixed)
L('intro_tail');a.data(intro_tail)
L('food_box');a.data(b'\x00\x00\x7f\xfe@\x02X\x1aFbA\x82A\x82FbX\x1a@\x02\x7f\xfe\x00\x00');L('food_bucket');a.data(b'\x18p<\xf8\x1e\xf0\x060\x7f\xfe\x7f\xfe&d&d\x16h\x16h\x0f\xf0\x07\xe0');L('food_text');a.data(b' @EL POLLO POPEYE ES LA POLLA!  \x00')
L('arcadefont');af=bytearray(font());af[(91-32)*8:(92-32)*8]=bytes([0x38,0x54,0,0x66,0x76,0x6e,0x66,0x66]);af[(93-32)*8:(94-32)*8]=bytes([0x0c,0x18,0,0x7e,0x18,0x18,0x18,0x7e]);af[(94-32)*8:(95-32)*8]=bytes([0x0c,0x18,0,0x7e,0x60,0x7c,0x60,0x7e]);a.data(af)

L('boss_reset');zero('boss_hits');zero('boss_guard');SET('boss_cache5',255);SET('boss_cache7',255);ret()
L('boss_recover');ia(TYPE);cp(4);E(0xc0);zero('boss_guard');zero('boss_hits');ret()
L('boss_damage');E(0x47);ia(TYPE);cp(4);J('boss_plain',NZ);A('special');E(0xb7);J('boss_special',NZ);A('boss_guard');E(0xb7,0xc0);E(0x78);C('damage_base');ia(HP);E(0xb7,0xc8);A('boss_hits');E(0x3c);S('boss_hits');cp(3);E(0xd8);zero('boss_hits');SET('boss_guard',1);ii(HIT,0);ii(COOL,24);ii(RETREAT,0);ii(POSE,5);C('dist');A('dx');E(0xcb,0x7f);J('boss_face_r',NZ);ii(FACE,1);J('boss_face_ok');L('boss_face_r');ii(FACE,0);L('boss_face_ok');
SET('sfxkind',7);SET('sfx',8);ret();L('boss_special');ia(HIT);E(0xb7,0xc0);zero('boss_guard');zero('boss_hits');E(0x78);C('damage_base');ia(HP);E(0xb7,0xc8);ii(HIT,11);ret();L('boss_plain');J('director_damage')
# Dedicated double-buffered boss HUD, 28 health cells (2 HP per cell).
L('boss_hud');A('stage');cp(3);E(0xc0);E(0x3e,7);C('page');H('boss_cache5');A('target');E(0xb7);J('boss_cache_sel',Z);H('boss_cache7');L('boss_cache_sel');A('e0_hp');E(0x47);A('boss_guard');E(0xb7);E(0x78);J('boss_cache_val',Z);E(0xf6,128);L('boss_cache_val');E(0xbe,0xc8,0x77);H('boss_name');A('e0_hp');E(0xb7);J('boss_name_draw',NZ);H('boss_blank');L('boss_name_draw');D(0x4040);C('text');H('boss_blank');D(0x4060);C('text');A('target');E(0xf6,0x58,0x67,0x2e,0x40);A('e0_hp');E(0xb7);J('boss_color_dead',Z);A('boss_guard');E(0xb7);E(0x3e,0x47);J('boss_color_name',Z);E(0x3e,0xc6);J('boss_color_name');L('boss_color_dead');E(0xaf);L('boss_color_name');E(0x06,32);L('boss_name_attr');E(0x77,0x23,0x10,0xfc);E(0xaf,0x77,0x23,0x77,0x23);A('e0_hp');E(0x3c,0xcb,0x3f,0x4f,0x06,28);L('boss_bar_loop');E(0x79,0xb7);J('boss_bar_empty',Z);E(0x0d,0x3e,0x50);J('boss_bar_write');L('boss_bar_empty');A('e0_hp');E(0xb7);J('boss_bar_write',Z);E(0x3e,0x08);L('boss_bar_write');E(0x77,0x23,0x10);E((-(a.base+len(a.b)+1-a.labels['boss_bar_loop']))&255);E(0xaf,0x77,0x23,0x77);ret()
L('boss_hits');E(0);L('boss_guard');E(0);L('boss_cache5');E(255);L('boss_cache7');E(255)
L('boss_name');a.data(b'            EL CU[AO            \x00');L('boss_blank');a.data(b' '*32+b'\0')

L('end_prepare');SET('end_timer',100);A('stage');cp(4);E(0xc8);H('firetext');D(0x48ab);J('text')
L('end_delay');A('stage');cp(4);E(0xc0);A('end_timer');E(0x3d);S('end_timer');ret()
L('end_timer');E(0)
L('boss_push');ia(TYPE);cp(4);E(0xc0);A('boss_guard');E(0xb7,0xc8);A('dx');E(0xcb,0x7f);A('p_x');J('boss_push_right',NZ);sub(3);J('boss_push_limit');L('boss_push_right');add(3);L('boss_push_limit');clamp(9,54,'boss_push_clamp');S('p_x');ret()

resident=a; a=Asm(0x7b00); E=a.emit; L=a.label; J=a.jp; C=a.call; A=a.lda; S=a.sta; H=a.hl; D=a.de; B=a.bc; X=a.ix; LD=a.ldh; ST=a.sth; SET=a.set
L('food_init');zero('food_state');zero('food_timer');A('stage');sub(1);cp(2);E(0xd0);SET('food_state',1);ret()
L('food_update');A('food_timer');E(0xb7);J('food_check',Z);E(0x3d);S('food_timer');J('food_check',NZ);SET('hud5',255);SET('hud7',255)
L('food_check');A('food_state');E(0xb7,0xc8);A('p_death');E(0xb7,0xc0);A('special');E(0xb7,0xc0);A('jump');E(0xb7,0xc0);A('p_y');sub(176);abs_a('food_dy');cp(13);E(0xd0);A('p_x');sub(32);S('food_dx');abs_a('food_abs');E(0x47);A('food_state');cp(2);J('food_collect',Z);E(0x78);cp(8);E(0xd0);A('attack');cp(6);E(0xc0);A('p_face');E(0xb7);A('food_dx');J('food_facing',NZ);E(0xed,0x44);L('food_facing');add(1);E(0xcb,0x7f);J('food_break',Z);ret()

L('food_break');SET('food_state',2);SET('sfxkind',4);SET('sfx',5);ret()
L('food_collect');E(0x78);cp(4);E(0xd0);zero('food_state');A('stage');cp(2);J('uzi_collect',Z);A('p_hp');add(16);cp(33);J('food_heal',CY);E(0x3e,32);L('food_heal');S('p_hp');SET('food_timer',50);SET('sfxkind',12);SET('sfx',18);ret()
# Restore fixed rectangle from clean map before painting actors, even after pickup.
L('food_erase');A('stage');sub(1);cp(2);E(0xd0);E(0x06,12,0x0e,165);L('food_erase_row');E(0x79);C('row');E(0x7d,0xf6,15,0x6f);C('restore_addr');E(0x7e,0x12,0x23,0x13,0x7e,0x12,0x0c,0x10);E((- (a.base+len(a.b)+1-a.labels['food_erase_row']))&255);ret()
L('food_draw');A('food_state');E(0xb7,0xc8);E(0x3e,7);C('page');H('food_box');A('food_state');cp(1);J('food_draw_begin',Z);H('food_bucket');A('stage');cp(2);J('food_draw_begin',NZ);H('uzi_pickup');L('food_draw_begin');E(0x06,12,0x0e,165);L('food_draw_row');E(0xe5,0x79);C('render_row');E(0x7d,0xf6,15,0x6f,0xeb,0xe1,0x7e,0x12,0x23,0x13,0x7e,0x12,0x23,0x0c,0x10);E((-(a.base+len(a.b)+1-a.labels['food_draw_row']))&255);ret()
L('food_message');A('food_timer');E(0xb7,0xc8);H('food_text');D(0x4000);J('text')
# Three-tone ascending AY pickup cue (channel C, background music stays on A/B).
L('food_sound');E(0x16,7,0x3e,0x38);C('ay_write');A('sfx');cp(12);E(0x3e,220);J('food_pitch',NC);A('sfx');cp(6);E(0x3e,175);J('food_pitch',NC);E(0x3e,131);L('food_pitch');E(0x16,4);C('ay_write');E(0xaf,0x16,5);C('ay_write');J('sfx_volume')
L('food_state');E(0);L('food_timer');E(0);L('food_dx');E(0)
# Per-slot director state: 0 ordinary, 1 eligible, 2 warned by first hit, 3/4 two-strike rage.
L('director_ptr');ia(ID);E(0x5f,0x16,0);H('director_state');E(0x19);ret()
L('director_init');C('director_ptr');E(0x36,0);ia(TYPE);cp(3);E(0xc0);A('reserveidx');E(0x47);ia(ID);E(0x80,0xe6,1,0xc0);E(0x36,1);ret()
L('director_damage');A('special');E(0xb7);J('dir_plain',NZ);E(0xc5);C('director_ptr');E(0xc1,0x7e);E(0xb7);J('dir_plain',Z);cp(3);J('dir_guard',NC);E(0xc5);E(0x78);C('damage_base');E(0xc1);ia(HP);E(0xb7,0xc8);C('director_ptr');E(0x34,0x7e);cp(3);E(0xd8);ii(HIT,0);ii(COOL,20);ii(RETREAT,0);ii(POSE,5);C('dist');A('dx');E(0xcb,0x7f);J('dir_face_r',NZ);ii(FACE,1);J('dir_warn');L('dir_face_r');ii(FACE,0);L('dir_warn');SET('sfxkind',7);SET('sfx',8);ret()
L('dir_guard');ia(COOL);cp(13);E(0xd0);L('dir_plain');E(0x78);J('damage_base')
L('director_recover');C('director_ptr');E(0x7e);cp(3);J('dir_second',Z);cp(4);J('dir_recovered',NZ);E(0x36,0);L('dir_recovered');E(0xb7);ret();L('dir_second');E(0x36,4);ii(COOL,20);ii(POSE,5);E(0x37);ret()
L('director_bonus');ret()
L('director_inv');C('director_ptr');E(0x7e);cp(3);E(0xd8);SET('inv',6);ret()
L('director_state');a.data(bytes(5))
L('uzi_sound');E(0x16,7,0x3e,0x1c);C('ay_write');E(0x16,6,0x3e,9);C('ay_write');A('sfx');E(0xe6,3);J('uzi_sound_gap',Z);E(0x3e,14);J('uzi_sound_vol');L('uzi_sound_gap');E(0xaf);L('uzi_sound_vol');E(0x16,10);C('ay_write');J('irq_end')
L('uzi_collect');SET('uzi',3);SET('sfxkind',12);SET('sfx',18);ret()
L('uzi_burst');A('uzi');E(0xb7,0xc8,0x3d);S('uzi');SET('uzi_flash',4)
for n in actors[1:]:X(n);C('uzi_hit')
SET('sfxkind',13);SET('sfx',14);ret()
L('uzi_hit');ia(HP);E(0xb7,0xc8)
C('scooter_target');E(0xd8)
C('dist');A('ady');cp(17);E(0xd0);C('front');E(0xd8);ia(TYPE);cp(4);J('uzi_boss',Z);J('kill');L('uzi_boss');E(0x3e,3);J('damage')
L('uzi_hud');A('food_timer');E(0xb7,0xc0);H('uzi_blank');A('uzi');E(0xb7);J('uzi_hud_text',Z);add(48);S('uzi_digit');H('uzi_text');L('uzi_hud_text');D(0x4012);J('text')
L('uzi_text');a.data(b'UZI ');L('uzi_digit');E(51,0);L('uzi_blank');a.data(b'     \x00')
L('uzi');E(0);L('uzi_flash');E(0)
# Weapon bitmap entirely inside hero's existing erase rectangle. Per-pose hand height, no edits to actor assets.
L('uzi_draw');ia(TYPE);E(0xb7,0xc0);A('uzi');E(0x47);A('uzi_flash');E(0xb0,0xc8);ia(POSE);cp(8);E(0xd0);E(0x5f,0x16,0);H('uzi_y');E(0x19,0x46);A('ry');E(0x80);S('uzi_row');A('p_face');E(0xb7);J('uzi_left',NZ);H('uzi_right_bits');A('uzi_flash');E(0xb7);J('uzi_r_selected',Z);H('uzi_right_fire');L('uzi_r_selected');A('rx');add(4);J('uzi_draw_start');L('uzi_left');H('uzi_left_bits');A('uzi_flash');E(0xb7);J('uzi_l_selected',Z);H('uzi_left_fire');L('uzi_l_selected');A('rx');add(1);L('uzi_draw_start');S('uzi_col');ST('uzi_ptr');SET('uzi_rows',7);E(0x3e,7);C('page');L('uzi_draw_loop');A('uzi_row');C('render_row');A('uzi_col');E(0xb5,0x6f,0xeb);LD('uzi_ptr');E(0x1a,0xa6,0x23,0xb6,0x23,0x12,0x13,0x1a,0xa6,0x23,0xb6,0x23,0x12);ST('uzi_ptr');A('uzi_row');E(0x3c);S('uzi_row');A('uzi_rows');E(0x3d);S('uzi_rows');J('uzi_draw_loop',NZ);ret()
L('uzi_y');a.data(bytes([24,24,24,24,24,24,18,18]));L('uzi_row');E(0);L('uzi_col');E(0);L('uzi_rows');E(0);L('uzi_ptr');a.word(0)
# (mask,ink) for each byte. Compact weapon, grip, magazine; mirrored exactly.
weapon=[0x3f00,0x7fc0,0x7ff8,0x3f00,0x0c00,0x0c00,0x0800]
for label,rev,flash in [('uzi_right_bits',False,False),('uzi_left_bits',True,False),('uzi_right_fire',False,True),('uzi_left_fire',True,True)]:
 L(label)
 for j,v in enumerate(weapon):
  if flash and j in (1,2,3):v|= (7 if j==2 else 2)
  if rev:v=int(f'{v:016b}'[::-1],2)
  for b in [v>>8,v&255]:E(255^b,b)
L('uzi_pickup');a.data(bytes([0,0,0,0,0,0,0,0,0x3f,0,0x7f,0xc0,0x7f,0xf8,0x3f,0,0x0c,0,0x0c,0,0x08,0,0,0]))
extension_asm=a; assert len(a.b)<=1280, (len(a.b),hex(a.base+len(a.b)));a.data(bytes(1280-len(a.b)));resident.labels.update(a.labels);a.labels.update(resident.labels);extension=a.finish();(R/'EXTENSION_7B00.bin').write_bytes(extension);a=resident
code=a.finish();assert a.base+len(code)<=0xb7a0,hex(a.base+len(code));(R/'RESIDENT_8000.bin').write_bytes(code);(R/'SYMBOLS.json').write_text(json.dumps(a.labels,indent=2));print('resident',len(code),hex(a.base+len(code)))
# BASIC autostart, CLEAR below resident. 48 BASIC on 128 machine; ROM 48 bit4 selected, bit5 never set.
def num(n):return str(n).encode()+b'\x0e\0\0'+struct.pack('<H',n)+b'\0'
def line(i,s):s+=b'\r';return struct.pack('>H',i)+struct.pack('<H',len(s))+s
basic=line(10,b'\xfd '+num(32767))+line(20,b'\xef "" \xaf '+num(32768))+line(30,b'\xf9 \xc0 '+num(32768))
def tapblock(flag,data):
 d=bytes([flag])+data;cs=0
 for x in d:cs^=x
 return struct.pack('<H',len(d)+1)+d+bytes([cs])
def pair(name,typ,data,p1,p2):return tapblock(0,bytes([typ])+name.encode().ljust(10,b' ')[:10]+struct.pack('<HHH',len(data),p1,p2))+tapblock(255,data)
tap=pair('60CENT',0,basic,10,len(basic))+pair('RESIDENT',3,code,32768,32768)
tap+=tapblock(255,loading)+tapblock(255,extension)
for k,b in banks.items():tap+=tapblock(255,b)
if link:
 tap+=tapblock(255,(link/'RESIDENT_8000.bin').read_bytes())
 tap+=tapblock(255,(link/'loading/60_CENT_LOADING.scr').read_bytes())
 tap+=tapblock(255,(link/'EXTENSION_7B00.bin').read_bytes())
 for k in (0,1,3,4,6,7):tap+=tapblock(255,(link/'bancos'/f'BANK_{k}.bin').read_bytes())
if link and (link/'60CENT_FASE2_LINK_V0.28.tap').exists():
 raw=(link/'60CENT_FASE2_LINK_V0.28.tap').read_bytes();off=0
 for _ in range(12):off+=2+struct.unpack_from('<H',raw,off)[0]
 tap+=raw[off:]
(R/('60CENT_MULTICARGA_V0.28.tap' if link else '60CENT_FASE1_128K_V0.28.tap')).write_bytes(tap);print('TAP',len(tap))
