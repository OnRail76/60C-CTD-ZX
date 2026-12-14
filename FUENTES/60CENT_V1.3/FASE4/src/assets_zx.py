from pathlib import Path
import json,struct,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1]; A=R/'assets'; O=R/'bancos'
POSES={ 'cent':['idle_1','walk_1','walk_2','walk_3','walk_4','guard_1','punch_1','punch_2','kick_1','jump','hit_1','down'], 'sin':['idle','walk_1','walk_2','walk_3','walk_4','rosary_windup','rosary_swing','hit'],'blasphemy':['idle','walk_1','walk_2','walk_3','walk_4','attack_1','attack_4','hit'],'pater':['idle','walk_1','walk_2','walk_3','walk_4','attack_1','attack_4','hit'],'papa':['idle','walk_1','walk_2','walk_3','walk_4','attack_1','attack_4','hit'],'mecha':['idle','walk_1','walk_2','walk_3','walk_4','fire']}
POSES['papa'].append('melee')
POSES['dog']=['idle','walk_1','walk_2','walk_3','walk_4','attack_1','attack_4','hit']
# ZX screen ordering
rowaddr=lambda y: ((y&192)<<5)|((y&7)<<8)|((y&56)<<2)
def scr(im,attr):
 a=np.packbits(np.asarray(im.convert('1'),dtype=np.uint8),axis=1);b=bytearray(6144)
 for y in range(192):b[rowaddr(y):rowaddr(y)+32]=a[y].tobytes()
 return bytes(b)+bytes(attr)
# Original author-supplied SCR, with text confined to its blank 16px footer.
def title():
 from arcade08 import font
 raw=bytearray((A/'title/ORIGINAL.scr').read_bytes());assert len(raw)==6912
 glyph=font(); strip=Image.new('1',(176,16));draw=ImageDraw.Draw(strip)
 for i,ch in enumerate('PULSA FUEGO'):
  for y,v in enumerate(glyph[(ord(ch)-32)*8:(ord(ch)-31)*8]):
   for x in range(8):
    if v & (128>>x):draw.rectangle((i*16+x*2,y*2,i*16+x*2+1,y*2+1),fill=1)
 bits=np.packbits(np.asarray(strip,dtype=np.uint8),axis=1)
 for y in range(16):
  off=rowaddr(176+y)+5;raw[off:off+22]=bits[y].tobytes()
 for y in (22,23):raw[6144+y*32+5:6144+y*32+27]=bytes([0x46])*22
 colors=[(0,0,0),(0,0,205),(205,0,0),(205,0,205),(0,205,0),(0,205,205),(205,205,0),(205,205,205)]
 im=Image.new('RGB',(256,192)); pix=im.load()
 for y in range(192):
  for x in range(256):
   at=raw[6144+(y//8)*32+x//8];b=raw[rowaddr(y)+x//8];c=colors[(at&7) if b&(128>>(x%8)) else (at>>3)&7];pix[x,y]=tuple(min(255,round(v*1.24)) for v in c) if at&64 else c
 im.resize((1024,768),Image.Resampling.NEAREST).save(R/'TITULO_PREVIEW.png')
 return bytes(raw)
def compact_map(raw):
 # 9-bit tile indices, with deduplicated full-width rows. Low bytes then 16 high-bit bytes.
 rows=np.frombuffer(raw,dtype='<u2').reshape(24,128); assert rows.max()<512
 chunks=[]; indices=[]
 for row in rows:
  b=(row&255).astype(np.uint8).tobytes()+np.packbits((row>>8).astype(np.uint8)).tobytes()
  if b not in chunks:chunks.append(b)
  indices.append(chunks.index(b)*144)
 return b''.join(chunks),indices
def build(music_data=b''):
 tiles=(A/'street/TILES_8x8.bin').read_bytes();mp,_=compact_map((A/'street/MAP.bin').read_bytes());tt=title();
 # Mixed literal/run coding, only used when displaying the title (not during combat).
 packed=bytearray();i=0
 while i<len(tt):
  j=i+1
  while j<len(tt) and tt[j]==tt[i] and j-i<128:j+=1
  if j-i>=3:packed.extend((127+j-i,tt[i]));i=j;continue
  start=i;i+=1
  while i<len(tt) and i-start<127:
   if i+2<len(tt) and tt[i]==tt[i+1]==tt[i+2]:break
   i+=1
  packed.append(i-start);packed.extend(tt[start:i])
 packed.append(0);bank0=bytearray(tiles+mp+(A/'street/ATTR_TOP.bin').read_bytes()+packed); assert len(bank0)<=16384
 (R/'TITULO.scr').write_bytes(tt)
 banks={0:bank0,1:bytearray(),3:bytearray(),4:bytearray(),6:bytearray(),7:bytearray(6912),2:bytearray(music_data)}; chunks={}; entries={}; meta={}
 for n,poses in POSES.items():
  d=A/n;m=json.loads((d/'frames.json').read_text());ib=(d/'SPRITES.bin').read_bytes();mb=(d/'MASKS_AND.bin').read_bytes();w,h=m['width'],m['height'];meta[n]={'width':64 if w==56 else w,'height':h,'anchor_y':m['frames'][0]['anchor'][1]};lookup={f['name']:f for f in m['frames']}
  for pose in poses:
   for face in ['D','I']:
    f=lookup[pose+'_'+face];off=f['offset'];size=f['size'];a=np.unpackbits(np.frombuffer(ib[off:off+size],np.uint8)).reshape(h,w);b=np.unpackbits(np.frombuffer(mb[off:off+size],np.uint8)).reshape(h,w)
    for shift in [0,4]:
     pad=4 if w==56 else 0
     aa=np.packbits(np.pad(a,((0,0),(pad+shift,pad+8-shift))),axis=1);bb=np.packbits(np.pad(b,((0,0),(pad+shift,pad+8-shift)),constant_values=1),axis=1);out=bytearray()
     for ar,br in zip(aa,bb):
      nz=np.flatnonzero(br!=255);out.append(0 if not len(nz) else ((int(nz[-1]-nz[0]+1)<<4)|int(nz[0])))
      if len(nz):
       lo,hi=int(nz[0]),int(nz[-1])+1;assert hi-lo<16 and lo<16;out.extend(np.stack([br[lo:hi],ar[lo:hi]],axis=1).tobytes())
     p=struct.pack("<H",len(out))+bytes(out);chunks[p]=None;entries[(n,pose,face,shift)]=p
 print("NEEDED",sum(map(len,chunks))+len(bank0)+6912, "CAPACITY",6*16384+5120, "bank0",len(bank0));
 for p in sorted(chunks,key=len,reverse=True):
  avail=[(16384-len(b)-len(p),k) for k,b in banks.items() if k != 2 and len(b)+len(p)<=16384];
  if not avail: avail=[(5120-len(banks[2])-len(p),2)] if len(banks[2])+len(p)<=5120 else []
  assert avail,('full',len(p),{k:len(b) for k,b in banks.items()});_,k=min(avail);chunks[p]=(k,(0xa200 if k==2 else 0xc000)+len(banks[k]));banks[k].extend(p)
 loc={k:chunks[p] for k,p in entries.items()};print('BANKS', {k:len(b) for k,b in banks.items()})
 for k,b in banks.items():(O/f'BANK_{k}.bin').write_bytes(b)
 (O/'MANIFEST.json').write_text(json.dumps({'banks':{k:len(b) for k,b in banks.items()},'tiles':0xc000,'map':0xc000+len(tiles),'title':0xc000+len(tiles)+len(mp)+1024,'frames':{'/'.join(map(str,k)):v for k,v in loc.items()}},indent=2))
 fixed=banks.pop(2);return banks,fixed,loc,meta,0xc000+len(tiles),0xc000+len(tiles)+len(mp)+1024
# Original two-bar bass groove and sparse minor-key synth motif. 50 Hz register stream.
def song():
 def period(m):return round(1773400/(16*440*2**((m-69)/12)))
 out=bytearray(); step_ticks=7
 bass=[36,None,36,39,36,None,43,None,34,None,34,41,34,None,39,None,36,None,48,None,39,36,None,43,34,None,46,None,41,None,39,None]
 lead=[None,72,None,None,70,None,67,None,None,None,65,None,67,None,None,None,None,72,None,75,None,None,70,None,None,67,None,None,65,None,63,None]
 for t in range(256):
  st=(t//step_ticks)%32;sub=t%step_ticks;b=bass[st];l=lead[st];pa=period(b or 36);pb=period(l or 67)
  # kick and snare use C tone/noise, open hats on offbeats
  kick=st%8 in (0,3,6) and sub<3;snare=st%8 in (2,6) and sub<3;hat=st%2==1 and sub<2
  pc=150+sub*120 if kick else 300;noise=4 if snare else 13 if hat else 20
  mix=0x38 # A B C tone on, noise disabled all
  if snare or hat:mix=(mix&~0x20)|4
  vc=13-sub*3 if kick else 11-sub*2 if snare else 5 if hat else 0
  va=(12 if sub<2 else 9 if sub<5 else 5) if b is not None else 0;vb=(7 if sub<3 else 4) if l is not None else 0
  out.extend([pa&255,pa>>8,pb&255,pb>>8,pc&255,pc>>8,noise,mix,va,vb,vc])
 return bytes(out)
