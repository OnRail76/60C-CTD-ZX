"""Exercise the actual enemy walk in the functional Z80 simulator, capture the framebuffer."""
from test_z80 import CPU,S,R
from PIL import Image,ImageDraw
from pathlib import Path
import tempfile,json
allframes=[]
with tempfile.TemporaryDirectory() as tmp:
 for typ in range(1,5):
  c=CPU();c.boot();c.keys=16;c.until('release');c.keys=0;c.until('main');c.set('stage',3 if typ==4 else 0);c.pc=S['new_stage'];c.until('main')
  c.set('p_x',11);c.set('p_y',173);c.set('inv',255)
  for j in range(4):c.set(f'e{j}_hp',0);c.set(f'e{j}_hit',0)
  for key,val in dict(type=typ,hp=56 if typ==4 else 12,x=48,y=173,face=1,pose=0,anim=0,cool=0,hit=0,retreat=0).items():c.set('e0_'+key,val)
  frames=[]
  for k in range(12):
   x=c.var('e0_x');c.frame();assert c.var('e0_x')==x-1,(typ,k,x,c.var('e0_x'));assert c.var('e0_pose')==k%4+1,(typ,k,c.var('e0_pose'))
   p=Path(tmp)/'frame.png';c.screen(p);frames.append(Image.open(p).convert('RGB').resize((512,384),Image.Resampling.NEAREST))
  allframes.append(frames);print('PASS type',typ,'12 actual engine movements with 1-2-3-4 cycle')
 names=['TURISTA BORRACHO','SEGURATA CHUNGO','LA DE LA ESCOBA','EL PIGTERVENTOR']; out=[]
 for k in range(12):
  im=Image.new('RGB',(1024,812),'#202020');d=ImageDraw.Draw(im)
  for j in range(4):
   x=j%2*512;y=j//2*406;im.paste(allframes[j][k],(x,y+22));d.text((x+8,y+5),names[j],fill='white')
  out.append(im)
 out[0].save(R.parent/'MARCHA_INGAME_V027.gif',save_all=True,append_images=out[1:],duration=140,loop=0,disposal=2)
