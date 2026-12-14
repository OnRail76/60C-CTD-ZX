from pathlib import Path
import json,base64
R=Path(__file__).resolve().parents[1]; A=R/'assets'; banks={}
for name in ['cent','sin','blasphemy','pater','papa','mecha']:
 d=A/name; bank={};m=json.loads((d/'frames.json').read_text()); f=d/'frames' if (d/'frames').is_dir() else d
 for entry in m['frames']:
  n=entry['name'];p=f/(n+'.png');bank[n]={'anchor':entry['anchor'],'src':'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()}
 banks[name]=bank
s=(R/'src/demo.html').read_text().replace('/* GAME_CODE */',(R/'src/game.js').read_text()).replace('/* ASSET_DATA */',json.dumps(banks,separators=(',',':'))).replace('/* MAP_DATA */',(A/'street/map.json').read_text());(R/'JUGAR_FASE_1.html').write_text(s)
