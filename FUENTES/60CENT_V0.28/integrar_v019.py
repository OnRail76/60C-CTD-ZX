from pathlib import Path
R=Path(__file__).parent
p1=R/'FASE1/src/build.py';p2=R/'FASE2/src/build.py';p3=R/'FASE3/src/build.py'
# Generalize existing loader/linked TAP logic from phase 1 to phase 2.
a=p1.read_text();b=p2.read_text()
link=a[a.index('link='):a.index('music_data,')];b=b.replace('music_data,music_symbols=',link+'music_data,music_symbols=',1)
start=a[a.index('# Relocatable tape loader'):a.index('# resident startup')];b=b.replace('# resident startup',start+'# resident startup',1)
# End-of-phase transfer preserves lives/score, including ROM loading / IM2 reset.
end=a[a.index("if link:\n A('stage')"):a.index('# 50Hz IM2 music')]
b=b.replace("C('release');J('title')\n# 50Hz IM2 music","C('release');\n"+end+'# 50Hz IM2 music',1)
# Embed next resident stub in resident memory, before text data or fixed data.
for l in a.splitlines():
 if "L('next_stub')" in l: print('stub data',l);b=b.replace("L('arcadefont');",l+"\nL('arcadefont');",1)
# append continuation payload recursively, without duplicate BASIC headers.
start=a[a.index('if link:\n tap+='):a.index("(R/('60CENT_MULTICARGA")];b=b[:b.index("(R/'60CENT_FASE2_128K_V0.17.tap')")]+start+"(R/('60CENT_FASE2_LINK_V0.19.tap' if link else '60CENT_FASE2_128K_V0.19.tap')).write_bytes(tap);print('TAP',len(tap))\n"
p2.write_text(b)
# Make phase 1 append the optional phase3 payload after phase2 banks.
a=a.replace("(R/('60CENT_MULTICARGA", "if link and (link/'60CENT_FASE2_LINK_V0.19.tap').exists():\n raw=(link/'60CENT_FASE2_LINK_V0.19.tap').read_bytes();off=0\n for _ in range(11):off+=2+struct.unpack_from('<H',raw,off)[0]\n tap+=raw[off:]\n(R/('60CENT_MULTICARGA",1);p1.write_text(a)
# Third phase, independent title, and one shared fireball (boss only).
c=p3.read_text().replace('pack(2)','pack(3)').replace('music(2,mode)','music(3,mode)').replace('decor(2)','decor(3)').replace('DANUTA DOWN!','TRICEFALO DOWN!').replace('60CENT_FASE2_128K_V0.17.tap','60CENT_FASE3_128K_V0.19.tap')
c=c.replace("zero('beam');zero('oldbeam');", "zero('beam');zero('ball');zero('oldbeam');",1)
c=c.replace("C('refill');C('status')", "C('ball_update');C('refill');C('status')",1)
# Ranged boss attacks use same windup/strike animation and cooldown. Store shot mode by boss-specific variable.
c=c.replace("L('e_attack_check');A('ady');cp(9)","L('e_attack_check');ia(TYPE);cp(4);J('e_melee_check',NZ);A('ball');E(0xb7);J('e_melee_check',NZ);A('ady');cp(11);J('e_melee_check',NC);A('adx');cp(14);J('e_melee_check',CY);SET('boss_shot',1);ii(COOL,24);ii(ANIM,0);ii(POSE,5);ret();L('e_melee_check');zero('boss_shot');A('ady');cp(9)",1)
c=c.replace("C('enemy_attack');ret();L('e_wind')", "ia(TYPE);cp(4);J('e_strike_melee',NZ);A('boss_shot');E(0xb7);J('e_strike_melee',Z);zero('boss_shot');C('ball_spawn');ret();L('e_strike_melee');C('enemy_attack');ret();L('e_wind')",1)
# ball x in actor units, y in lane coordinates; fixed horizontal projectile and actual collision.
ball="""L('ball_spawn');SET('ball',1);ia(FX);S('ballx');ia(FY);S('bally');ia(FACE);S('ballface');SET('sfxkind',3);SET('sfx',8);ret()
L('ball_update');A('ball');E(0xb7,0xc8);A('ballface');E(0xb7);A('ballx');J('ball_left',NZ);add(2);cp(60);J('ball_end',NC);J('ball_pos');L('ball_left');sub(2);cp(3);J('ball_end',CY);L('ball_pos');S('ballx');A('p_x');E(0x47);A('ballx');E(0x90);abs_a('ball_dx');cp(3);E(0xd0);A('p_y');E(0x47);A('bally');E(0x90);abs_a('ball_dy');cp(10);E(0xd0);A('jump');E(0xb7,0xc0);A('special');E(0xb7,0xc0);A('inv');E(0xb7,0xc0);zero('ball');A('p_hp');sub(5);J('p_die',CY);J('p_die',Z);S('p_hp');SET('p_hit',7);SET('inv',20);zero('attack');SET('sfxkind',6);SET('sfx',8);ret();L('ball_end');zero('ball');ret()
# Single ball in the boss-only final room, two actor rects plus its own erase rect.
L('draw_ball');A('ball');E(0xb7);J('draw_beam',Z);E(0x3e,7);C('page');A('ballx');E(0xcb,0x3f);S('ballcol');sub(1);J('ball_col_ok',NC);E(0xaf);L('ball_col_ok');cp(26);J('ball_col_max',CY);E(0x3e,25);L('ball_col_max');S('rx');A('bally');sub(29);S('ry');A('rectcount');E(0x87,0x87,0x5f,0x16,0);H('rects');E(0x19);A('rx');E(0x77,0x23);A('ry');E(0x77,0x23,0x36,7,0x23,0x36,8);A('rectcount');E(0x3c);S('rectcount');zero('ballrow');L('ball_draw_row');A('ry');E(0x47);A('ballrow');E(0x80);C('render_row');A('ballcol');E(0xb5,0x6f);E(0xe5);A('ballrow');E(0x5f,0x16,0);H('ballbits');E(0x19,0x7e,0xe1,0x77);A('ballrow');E(0x3c);S('ballrow');cp(8);J('ball_draw_row',NZ);J('draw_beam');L('ballbits');a.data(bytes([0x18,0x3c,0x7e,0xff,0xff,0x7e,0x3c,0x18]))
"""
c=c.replace("J('draw_beam',Z);E(0xe5", "J('draw_ball',Z);E(0xe5",1).replace('# sprite descriptor lookup',ball+'# sprite descriptor lookup',1)
c=c.replace("'title_anim','title_confirm'", "'ball','ballx','bally','ballface','ballcol','ballrow','boss_shot','title_anim','title_confirm'",1)
c=c.replace("zero('ball');zero('oldbeam');", "zero('ball');zero('boss_shot');zero('oldbeam');",1)
p3.write_text(c)
# Bright red, four/five scanlines in a single 8px attribute band. Restore full band on hidden screen only.
for ph,p in enumerate((p1,p2,p3),1):
 s=p.read_text();s=s.replace('V0.18.tap','V0.19.tap').replace('V0.17.tap','V0.19.tap')
 s=s.replace("A('ady');cp(9);E(0xd0);C('front');E(0xd8);ia(TYPE);cp(4);E(0x3e,255);J('laser_dmg',NZ);E(0x3e,12)","A('ady');cp(17);E(0xd0);C('front');E(0xd8);ia(TYPE);cp(4);E(0x3e,255);J('laser_dmg',NZ);E(0x3e,24)",1)
 s=s.replace("SET('beam',3);","SET('beam',4);",1)
 old="A('oldbeamy');C('row');C('restore_addr');B(32);E(0xed,0xb0);zero('oldbeam')"
 new="A('oldbeamy');S('beamrow');SET('beamrows',8);L('beam_erase_row');A('beamrow');C('row');C('restore_addr');B(32);E(0xed,0xb0);A('beamrow');E(0x3c);S('beamrow');A('beamrows');E(0x3d);S('beamrows');J('beam_erase_row',NZ);A('oldbeamy');C('beam_attr_addr');E(0x06,32,0x3e,0x47);L('beam_attr_erase');E(0x77,0x23,0x10,0xfc);zero('oldbeam')"
 assert old in s;s=s.replace(old,new,1)
 st=s.index("L('draw_beam');");en=s.index('\n',st)
 beam="""L('draw_beam');A('beam');E(0xb7,0xc8);E(0x3e,7);C('page');A('beamy');E(0xe6,0xf8);S('oldbeamy');A('beamx');E(0xcb,0x3f,0x5f,0x16,0);A('beamface');E(0xb7);J('beam_left',NZ);E(0x7b);add(3);cp(32);E(0xd0);S('beamcol');E(0x47,0x3e,32,0x90);S('beamwidth');J('beam_do');L('beam_left');E(0x7b);sub(2);E(0xd8);E(0x3c);S('beamwidth');zero('beamcol');L('beam_do');A('oldbeamy');C('beam_attr_addr');A('beamcol');E(0xb5,0x6f);A('beamwidth');E(0x47,0x3e,0x42);L('beam_attr_loop');E(0x77,0x23,0x10,0xfc);A('oldbeamy');E(0x3c);S('beamrow');SET('beamrows',6);L('beam_draw_row');A('beamrow');C('render_row');A('beamcol');E(0xb5,0x6f);A('beamwidth');E(0x47);A('beamrows');cp(6);J('beam_edge',Z);cp(1);J('beam_edge',Z);E(0x3e,255);J('beam_fill');L('beam_edge');A('framecounter');E(0xe6,1,0x3e,0x55);J('beam_fill',Z);E(0x3e,0xaa);L('beam_fill');E(0x77,0x23,0x10,0xfc);A('beamrow');E(0x3c);S('beamrow');A('beamrows');E(0x3d);S('beamrows');J('beam_draw_row',NZ);SET('oldbeam',1);ret()
L('beam_attr_addr');E(0xe6,0xf8,0x6f,0x26,0,0x29,0x29);A('target');E(0xf6,0x58,0xb4,0x67);ret()"""
 s=s[:st]+beam+s[en:];s=s.replace("'title_anim','title_confirm'", "'beamrow','beamrows','beamcol','beamwidth','title_anim','title_confirm'",1)
 # phase number in HUD for all four rooms; original ST counter was room number, retain that separately by title.
 if ph==3: s=s.replace("A('stage');add(49);D(0x4010)","E(0x3e,51);D(0x4010)",1)
 if ph==2: s=s.replace("A('stage');add(49);D(0x4010)","E(0x3e,50);D(0x4010)",1)
 if ph==1: s=s.replace("A('stage');add(49);D(0x4010)","E(0x3e,49);D(0x4010)",1)
 p.write_text(s)
# Independent third phase colour palette; coloured zones entirely above combat.
p=R/'FASE3/src/arcade08.py';s=p.read_text().replace('out.extend(a)','if phase==3:a=[0x46,0x43,0x45,0x46,0x45,0x43,0x46,0x47] if st!=2 else [0x46,0x45,0x43,0x46,0x43,0x45,0x46,0x47]\n  out.extend(a)');p.write_text(s)
