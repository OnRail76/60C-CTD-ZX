from pathlib import Path
import re
names=['EL CUNAO','LA FINAL DANUTA','EL SANTISIMO TRICEFALO','EL TELEVANGELISTA']
for i,name in enumerate(names,1):
 p=Path(f'FASE{i}/src/build.py');s=p.read_text();s=s.replace('V0.22.tap','V0.23.tap')
 # reset once per room; scratch routines/data outside page aligned row tables
 s=s.replace("L('spawn');zero('reserveidx');", "L('spawn');C('boss_reset');zero('reserveidx');")
 s=s.replace("L('damage');E(0x47);", "L('damage');J('boss_damage');L('damage_base');E(0x47);")
 s=s.replace("L('e_recover');ii(POSE,0);", "L('e_recover');C('boss_recover');ii(POSE,0);")
 s=s.replace("C('hud');C('food_message')", "C('hud');C('boss_hud');C('food_message')")
 # center stage clear (14 chars), game over (9), prompt (11); preserve explicit fire to start tape
 s=re.sub(r"\('wintext',.*?\),\('overtext'", "('wintext','FASE SUPERADA'),('overtext'",s)
 s=s.replace("('firetext','PRESS FIRE')", "('firetext','PULSA FUEGO')")
 s=s.replace("LD('endtext');D(0x4807);C('text');H('firetext');D(0x48a7);", "LD('endtext');D(0x4809);C('text');H('firetext');D(0x48ab);")
 # center GAME OVER separately via padded string (2 leading spaces); center PULSA FUEGO at x88 row y101
 s=s.replace("('overtext','GAME OVER')", "('overtext','  GAME OVER')")
 # increase scratch base, verified max sprite 779 bytes, end below stack; tape stub only installed after victory
 s=s.replace('D(0xb600);E(0xed,0xb0);H(0xb600)', 'D(0xb780);E(0xed,0xb0);H(0xb780)')
 s=s.replace('<=0xb600,hex(a.base+len(code))','<=0xb780,hex(a.base+len(code))')
 # boss-only guard. Original damage still does score and hit effects. Guard uses actual attack timer.
 extra="""
L('boss_reset');zero('boss_hits');zero('boss_guard');SET('boss_cache5',255);SET('boss_cache7',255);ret()
L('boss_recover');ia(TYPE);cp(4);E(0xc0);zero('boss_guard');zero('boss_hits');ret()
L('boss_damage');E(0x47);ia(TYPE);cp(4);J('boss_plain',NZ);A('special');E(0xb7);J('boss_plain',NZ);A('boss_guard');E(0xb7,0xc0);E(0x78);C('damage_base');ia(HP);E(0xb7,0xc8);A('boss_hits');E(0x3c);S('boss_hits');cp(3);E(0xd8);zero('boss_hits');SET('boss_guard',1);ii(HIT,0);ii(COOL,24);ii(RETREAT,0);ii(POSE,5);C('dist');A('dx');E(0xcb,0x7f);J('boss_face_r',NZ);ii(FACE,1);J('boss_face_ok');L('boss_face_r');ii(FACE,0);L('boss_face_ok');
"""
 if i==3:extra+="zero('boss_shot');"
 if i==4:extra+="zero('boss_shot');A('ball');E(0xb7);J('boss_no_shot',NZ);SET('boss_shot',1);L('boss_no_shot');"
 extra+="""SET('sfxkind',7);SET('sfx',8);ret();L('boss_plain');E(0x78);J('damage_base')
# Dedicated double-buffered boss HUD, 28 health cells (2 HP per cell).
L('boss_hud');A('stage');cp(3);E(0xc0);E(0x3e,7);C('page');H('boss_cache5');A('target');E(0xb7);J('boss_cache_sel',Z);H('boss_cache7');L('boss_cache_sel');A('e0_hp');E(0x47);A('boss_guard');E(0xb7);E(0x78);J('boss_cache_val',Z);E(0xf6,128);L('boss_cache_val');E(0xbe,0xc8,0x77);H('boss_name');A('e0_hp');E(0xb7);J('boss_name_draw',NZ);H('boss_blank');L('boss_name_draw');D(0x4040);C('text');H('boss_blank');D(0x4060);C('text');A('target');E(0xf6,0x58,0x67,0x2e,0x40);A('e0_hp');E(0xb7);J('boss_color_dead',Z);A('boss_guard');E(0xb7);E(0x3e,0x47);J('boss_color_name',Z);E(0x3e,0xc6);J('boss_color_name');L('boss_color_dead');E(0xaf);L('boss_color_name');E(0x06,32);L('boss_name_attr');E(0x77,0x23,0x10,0xfc);E(0xaf,0x77,0x23,0x77,0x23);A('e0_hp');E(0x3c,0xcb,0x3f,0x4f,0x06,28);L('boss_bar_loop');E(0x79,0xb7);J('boss_bar_empty',Z);E(0x0d,0x3e,0x50);J('boss_bar_write');L('boss_bar_empty');E(0x3e,0x08);L('boss_bar_write');E(0x77,0x23,0x10);E((-(a.base+len(a.b)+1-a.labels['boss_bar_loop']))&255);E(0xaf,0x77,0x23,0x77);ret()
L('boss_hits');E(0);L('boss_guard');E(0);L('boss_cache5');E(255);L('boss_cache7');E(255)
L('boss_name');a.data("""+repr(name.center(32).encode()+b'\0')+""" );L('boss_blank');a.data(b' '*32+b'\\0')
"""
 # phase 1/4 pre-area at limit; put all code post-fixed. phase3 also has relocated scratch.
 s=s.replace('code=a.finish();',extra+'\ncode=a.finish();')
 p.write_text(s)
 for t in p.parent.glob('test*.py'):
  x=t.read_text();x=re.sub(r'V0\.(?:21|22)\.tap','V0.23.tap',x)
  if t.name=='test_z80.py' and i==1:x=x.replace('len(blocks)==27','len(blocks)==35')
  t.write_text(x)
