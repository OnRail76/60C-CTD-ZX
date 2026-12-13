from pathlib import Path
R=Path(__file__).parent
for ph in (1,2,3):
 p=R/f'FASE{ph}/src'
 name={1:'60CENT_MULTICARGA_V0.19.tap',2:'60CENT_FASE2_LINK_V0.19.tap',3:'60CENT_FASE3_128K_V0.19.tap'}[ph]
 for f in p.glob('test_*.py'):
  s=f.read_text()
  import re
  s=re.sub(r'60CENT_(?:MULTICARGA|FASE[123]_128K)_V0\.(?:17|18)\.tap',name,s)
  s=s.replace('len(blocks)==19',f'len(blocks)=={27 if ph==1 else 19 if ph==2 else 11}') if ph==1 else s.replace('len(blocks)==11',f'len(blocks)=={19 if ph==2 else 11}')
  if f.name=='test_z80.py':s=s.replace("==44;","==32;")
  if f.name=='test_shadow.py':
   s=s.replace("phase=1 if R.name=='FASE1' else 2",f'phase={ph}')
   s=s.replace("if c.var('beam'):\n  y=c.var('beamy');x=c.var('beamx')//2;cols=range(x+3,32) if not c.var('beamface') else range(0,x-1)\n  for i in cols:out[rowaddr(y)+i]^=255", "if c.var('beam'):\n  y=c.var('beamy')&248;x=c.var('beamx')//2;cols=range(x+3,32) if not c.var('beamface') else range(0,x-1)\n  for j in range(1,7):\n   for i in cols:out[rowaddr(y+j)+i]=(0xaa if c.var('framecounter')&1 else 0x55) if j in (1,6) else 255")
   s=s.replace("assert actual[6144:]==want", "if c.var('beam'):\n  y=c.var('beamy')//8;x=c.var('beamx')//2;cols=range(x+3,32) if not c.var('beamface') else range(0,x-1)\n  for i in cols:want[y*32+i]=0x42\n assert actual[6144:]==want")
   if ph==3:s=s.replace("if c.var('beam'):\n  y=c.var('beamy')&248", "if c.var('ball'):\n  x=c.var('ballx')//2;y=c.var('bally')-29\n  for j,v in enumerate([0x18,0x3c,0x7e,0xff,0xff,0x7e,0x3c,0x18]):out[rowaddr(y+j)+x]=v\n if c.var('beam'):\n  y=c.var('beamy')&248")
  f.write_text(s)
