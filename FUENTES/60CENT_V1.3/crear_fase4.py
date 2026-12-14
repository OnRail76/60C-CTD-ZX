from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,shutil
from importar_animaciones_v015 import native
from importar_marchas_v014 import pack
R=Path(__file__).parent; p=R/'FASE4'; src=R/'CONCEPTOS/V022';src.mkdir(exist_ok=True)
# source coordinates measured against the approved 1408x1056 sheet
im=Image.open(src/'enemigos.png').convert('L').resize((1408,1056)); a=np.asarray(im)
rows=[(83,141),(213,289),(376,457),(548,631),(775,895)]
cols=[(214,294),(348,435),(478,565),(607,694),(736,823),(877,1052),(1100,1210)]
# boss has a different grid; use its melee and broadcast poses as separate assets
bcols=[(207,309),(331,423),(454,552),(575,675),(692,788),(801,925),(944,1099),(1110,1223)]
preview=Image.new('RGB',(140+9*128,5*138+24),'#303030');d=ImageDraw.Draw(preview)
for i,t in enumerate(['IDLE','PASO 1','PASO 2','PASO 3','PASO 4','PREPARA','ATAQUE','DANO','GOLPE JEFE']):d.text((140+128*i,5),t,fill='white')
for j,(n,name,w,h,target) in enumerate([('dog','PERRO PIJO',48,48,20),('sin','EL DEL DIARIO',64,48,38),('blasphemy','DONA FACHISIMA',64,56,40),('pater','EL DE LOS CHURROS',56,56,38),('papa','EL TELEVANGELISTA',64,64,51)]):
 y0,y1=rows[j]; c=bcols if j==4 else cols; crops=[]
 for ci,(x0,x1) in enumerate(c):
  if j==3 and ci==5:x1=980 # detached flying churro excluded from the sprite
  if j==4 and ci==6:x1=1048 # broadcast graphic, projectile drawn by engine
  b=a[y0:y1,x0:x1]; yy,xx=np.where(b>145);assert len(xx)>40,(name,x0);crops.append(b[max(0,yy.min()-1):yy.max()+2,max(0,xx.min()-1):xx.max()+2])
 # use idle as preparation for ordinary enemies; boss uses broadcast as striking pose
 if j!=4:crops=crops[:5]+[crops[0],crops[5],crops[6]]
 else:crops=crops[:5]+[crops[0],crops[6],crops[7],crops[5]]
 foot=h-3; scale=min((target-2)/max(b.shape[0] for b in crops[:5]),(w-4)/max(b.shape[1] for b in crops),(foot-1)/max(b.shape[0] for b in crops))
 frames=[native(b,w,h,foot,scale) for b in crops]; print(name,scale,[f.getbbox() for f in frames]); q=p/'assets'/n
 if q.exists():shutil.rmtree(q)
 (q/'frames').mkdir(parents=True);names=['idle','walk_1','walk_2','walk_3','walk_4','rosary_windup' if n=='sin' else 'attack_1','rosary_swing' if n=='sin' else 'attack_4','hit']; meta=[]
 if j==4:names.append('melee')
 for i,(nm,fr) in enumerate(zip(names,frames)):
  for side,f in [('D',fr),('I',fr.transpose(Image.Transpose.FLIP_LEFT_RIGHT))]:
   fname=nm+'_'+side; f.save(q/'frames'/f'{fname}.png');meta.append(dict(name=fname,offset=len(meta)*w*h//8,size=w*h//8,anchor=[w//2,foot]))
  z=fr.resize((w*2,h*2),Image.Resampling.NEAREST);preview.paste(z,(140+i*128+(128-z.width)//2,24+(j+1)*138-5-z.height),z)
 (q/'frames.json').write_text(json.dumps(dict(width=w,height=h,display_name=name,frames=meta),indent=2));pack(q);d.text((5,24+j*138+8),name,fill='white')
preview.save(R/'SPRITES_PASEO_V022.png')
# Source scenery, only the upper background of the approved concept, no HUD or actors.
im=Image.open(src/'escenario.png').convert('RGB').resize((1408,1056)); strips=[]; attrs=[]
palette=np.array([[0,0,0],[0,0,255],[255,0,0],[255,0,255],[0,255,0],[0,255,255],[255,255,0],[255,255,255]],dtype=float)
for st,(x0,x1) in enumerate([(18,565),(320,867),(650,1197),(845,1392)]):
 q=im.crop((x0,164,x1,491)).resize((256,104),Image.Resampling.LANCZOS); rgb=np.array(q,dtype=float); b=np.zeros((192,256),bool); at=np.full((8,32),0x47,np.uint8)
 # build high contrast bitmap with cell-local hue; reduce clutter in lower facade
 lum=rgb.max(axis=2);b[16:120]=lum>105
 for y in range(2,8):
  for x in range(32):
   pix=rgb[(y-2)*8:(y-1)*8,x*8:(x+1)*8]; sel=pix[pix.max(axis=2)>100]
   if len(sel):
    norm=sel/np.maximum(sel.max(axis=1,keepdims=True),1)*255; idx=((norm[:,None,:]-palette[None,1:,:])**2).sum(axis=2).argmin(axis=1)+1;at[y,x]=64+np.bincount(idx,minlength=8)[1:].argmax()+1
 yy,xx=np.indices(b.shape); zone=(yy>=72)&(yy<120);keep=((xx+yy)%2==0)&((yy<96)|((xx%4)==((yy//2)%2)*2));b[zone]&=keep[zone];b[120:]=False
 b|=((yy>=120)&(yy<152)&(yy%4==0)&(xx%8==((yy//4)%2)*4));b|=((yy>=152)&(yy<168)&(yy%8==0)&(xx%16==0));strips.append(b);attrs.append(at)
# Tile dictionary limited to 512 entries. Keep common tiles exactly and choose diverse representatives.
full=np.concatenate(strips,axis=1); chunks=full.reshape(24,8,128,8).transpose(0,2,1,3).reshape(-1,64); uniq,inv,counts=np.unique(chunks,axis=0,return_inverse=True,return_counts=True);counts=counts.astype(float);dist=np.full(len(uniq),65); chosen=[]
for _ in range(min(480,len(uniq))):
 k=int(np.argmax(dist*np.sqrt(counts)));chosen.append(k);dist=np.minimum(dist,np.count_nonzero(uniq!=uniq[k],axis=1));dist[chosen]=0
lut=[]
for row in uniq:lut.append(int(np.count_nonzero(uniq[chosen]!=row,axis=1).argmin()))
grid=np.array(lut,dtype='<u2')[inv].reshape(24,128); tiles=np.packbits(uniq[chosen].reshape(-1,8,8),axis=2).reshape(-1,8);out=uniq[chosen][grid].reshape(24,128,8,8).transpose(0,2,1,3).reshape(192,1024);q=p/'assets/street';(q/'MAP.bin').write_bytes(grid.tobytes());(q/'TILES_8x8.bin').write_bytes(tiles.tobytes());(q/'map.json').write_text(json.dumps(dict(width_tiles=128,height_tiles=24,tile_count=len(tiles),index_bytes=2,map=grid.tolist())));Image.fromarray(out).save(q/'CALLE_COMPLETA.png');(q/'ATTR_TOP.bin').write_bytes(np.array(attrs).tobytes())
for st in range(4):Image.fromarray(out[:,st*256:(st+1)*256]).save(q/f'TRAMO_{st+1}.png')
print('tiles',len(tiles),'original',len(uniq))
