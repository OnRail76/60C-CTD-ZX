from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json
from importar_animaciones_v015 import native
from importar_marchas_v014 import pack
R=Path(__file__).parent;p=R/'FASE5'
a=np.array(Image.open(R/'CONCEPTOS/V024/enemigos.png').convert('RGB').resize((1408,1056)))
# Convert the colored source to high-contrast ink; preserve dark garments as black with white edges.
cols=[198,342,488,633,773,915,1058,1233,1392]; rows=[(134,294),(369,523),(607,752),(832,987)]
alt=np.array(Image.open(R/'CONCEPTOS/V024/alternativa.png').convert('RGB'))
preview=Image.new('RGB',(140+8*128,4*138+24),'#303030');d=ImageDraw.Draw(preview)
for i,t in enumerate(['REPOSO','PASO 1','PASO 2','PASO 3','PASO 4','PREPARA','ATAQUE','DANO']):d.text((140+128*i,5),t,fill='white')
for j,(n,name,target) in enumerate([('sin','TURISTA BORRACHO',42),('blasphemy','SEGURATA CHUNGO',49),('pater','LA DE LA ESCOBA',47),('papa','EL PIGTERVENTOR',56)]):
 q=p/'assets'/n;m=json.loads((q/'frames.json').read_text());w,h=m['width'],m['height'];foot=m['frames'][0]['anchor'][1];crops=[]
 for i,(x0,x1) in enumerate(zip(cols,cols[1:])):
  b=a[rows[j][0]:rows[j][1],x0+5:x1-5];
  # The earlier right-facing design has a consistent forward swing.
  alternate=(i==6 and j in (0,1,3))
  if alternate:
   ya,yb=[(143,294),(363,513),(580,732),(803,968)][j]; b=alt[ya:yb,1091:(1278 if j==3 else 1307)]
  b=b.astype(float);v=b.max(axis=2);sat=v-b.min(axis=2); gray=(.25*b[:,:,0]+.5*b[:,:,1]+.25*b[:,:,2]);g=np.where((v>90)&(sat>55),np.maximum(gray,165),gray).astype(np.uint8)
  from scipy.ndimage import label
  lab,num=label(g>135)
  for k in range(1,num+1):
   cy,cx=np.where(lab==k)
   if len(cx) and (cx.max()-cx.min()<=3 and cy.max()-cy.min()>35):g[lab==k]=0
  yy,xx=np.where(g>135);assert len(xx)>100;g=g[max(0,yy.min()-1):yy.max()+2,max(0,xx.min()-1):xx.max()+2];crops.append(np.fliplr(g).copy() if j!=2 and not alternate else g)
 # Fit the extended attack within the fixed cell without shrinking the standing boss.
 scale=min((target-2)/max(b.shape[0] for b in crops[:5]),(w-4)/max(b.shape[1] for b in crops[:5]+crops[7:]),(foot-1)/max(b.shape[0] for b in crops))
 scale*=0.90
 if crops[6].shape[1]*scale>w-4:
  b=crops[6];crops[6]=np.array(Image.fromarray(b).resize((int((w-4)/scale),b.shape[0]),Image.Resampling.BOX))

 frames=[native(b,w,h,foot,scale) for b in crops];assert len({f.tobytes() for f in frames[1:5]})==4
 m['display_name']=name;(q/'frames.json').write_text(json.dumps(m,indent=2));
 for i,fr in enumerate(frames):
  fr.save(q/'frames'/(m['frames'][i*2]['name']+'.png'));fr.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(q/'frames'/(m['frames'][i*2+1]['name']+'.png'));z=fr.resize((w*2,h*2),Image.Resampling.NEAREST);preview.paste(z,(140+i*128+(128-z.width)//2,24+(j+1)*138-5-z.height),z)
 pack(q);d.text((5,24+j*138+8),name,fill='white');print(name,scale,[f.getbbox() for f in frames])
preview.save(R/'SPRITES_SINSANTS_V024.png')
# Native 256x192 station scenery, 4 distinct rooms with 8x8 attributes.
import sys;sys.path.insert(0,str(p/'src'));from arcade08 import font
ft=font(); strips=[];attrs=[]
for st in range(4):
 im=Image.new('1',(256,192));d=ImageDraw.Draw(im);at=np.full((8,32),0x47,np.uint8)
 def color(x0,y0,x1,y1,c):at[max(2,y0//8):min(8,y1//8+1),x0//8:min(32,x1//8+1)]=64+c
 def txt(x,y,s,c=7):
  for i,ch in enumerate(s):
   for k,v in enumerate(ft[(ord(ch)-32)*8:(ord(ch)-31)*8]):
    for z in range(8):
     if v&(128>>z):d.point((x+i*8+z,y+k),fill=1)
  color(x,y,x+8*len(s)-1,y+7,c)
 def rect(box,c=7,fill=None):
  d.rectangle(box,outline=1,fill=fill);color(*box,c)
 # overhead roof, steel beams, lamps
 for x in range(0,256,32):
  d.line((x,16,x+16,31,x+32,16),fill=1,width=1)
 d.line((0,31,255,31),fill=1);color(0,16,255,31,5)
 for x in (8,120,232):
  rect((x,32,x+15,39),6,1)
 if st==0:
  txt(40,40,'ESTACION SINSANTS',6);rect((8,56,247,99),5)
  for x in (16,64,112,160,208):
   rect((x,64,x+31,95),7);d.line((x+15,65,x+15,95),fill=1);d.rectangle((x+5,70,x+10,76),fill=1);d.rectangle((x+20,70,x+25,76),fill=1)
  d.line((8,104,247,104),fill=1);d.line((8,108,247,108),fill=1)
  for x in range(16,240,48):d.rectangle((x,48,x+23,55),outline=1);color(x,48,x+23,55,3)
 elif st==1:
  txt(8,40,'SALIDAS',5);txt(96,40,'RETRASADO',6);txt(16,48,'R1   R2   R3',7);txt(144,48,'AVISO',3)
  rect((8,48,247,87),7)
  for y in (56,64,72):
   txt(16,y,['R1  23:59','R2  00:01','R3  00:02'][(y-56)//8],6);txt(128,y,'CANCELADO',2)
  for x in (24,72,120,168,216):d.rectangle((x,91,x+15,113),outline=1);d.line((x,100,x+15,100),fill=1)
 elif st==2:
  txt(16,40,'ANDEN  3',6);txt(144,40,'SIN SERVICIO',2)
  rect((0,56,255,102),5);d.line((0,59,255,59),fill=1);d.line((0,62,255,62),fill=1);color(0,56,255,63,3)
  for x in range(8,249,48):
   rect((x,64,x+31,82),7);d.line((x+15,64,x+15,82),fill=1);d.line((x+39,56,x+39,102),fill=1)
  d.line((0,88,255,88),fill=1);d.line((0,93,255,93),fill=1);d.line((0,108,255,108),fill=1)
 elif st==3:
  # boss HUD uses y16-31; reserve it. remaining top: sign + station gate
  txt(48,40,'CONTROL BILLETES',6);rect((16,56,239,110),5)
  for x in (24,72,120,168,216):
   rect((x,64,x+15,104),7);d.line((x+7,68,x+7,103),fill=1);d.line((x,80,x+15,80),fill=1)
  d.line((8,112,247,112),fill=1);d.line((8,116,247,116),fill=1);txt(8,48,'BILLETES',5);txt(176,48,'SALIDA',2)
 # fade the monochrome scenery behind tall sprites, and sparse graded lower pavement.
 b=np.array(im,dtype=bool); yy,xx=np.indices(b.shape);zone=(yy>=72)&(yy<120);b[zone]&=(((yy<80)|((xx+yy)%2==0))&((yy<104)|((xx%4)==((yy//2)%2)*2)))[zone];b[120:]=False
 b|=((yy>=120)&(yy<144)&(yy%4==0)&(xx%8==((yy//4)%2)*4));b|=((yy>=144)&(yy<168)&(yy%8==0)&(xx%16==0));b|=((yy>=168)&(yy<184)&(yy%8==0)&(xx%32==0));b[188]=True
 strips.append(b);attrs.append(at)
full=np.concatenate(strips,axis=1);chunks=full.reshape(24,8,128,8).transpose(0,2,1,3).reshape(-1,64);uniq,inv=np.unique(chunks,axis=0,return_inverse=True);assert len(uniq)<512,len(uniq);grid=inv.astype('<u2').reshape(24,128);q=p/'assets/street';(q/'MAP.bin').write_bytes(grid.tobytes());(q/'TILES_8x8.bin').write_bytes(np.packbits(uniq.reshape(-1,8,8),axis=2).reshape(-1,8).tobytes());(q/'map.json').write_text(json.dumps(dict(width_tiles=128,height_tiles=24,tile_count=len(uniq),index_bytes=2,map=grid.tolist())));Image.fromarray(full).save(q/'CALLE_COMPLETA.png');(q/'ATTR_TOP.bin').write_bytes(np.array(attrs).tobytes());
for st,b in enumerate(strips):Image.fromarray(b).save(q/f'TRAMO_{st+1}.png')
print('station tiles',len(uniq))
