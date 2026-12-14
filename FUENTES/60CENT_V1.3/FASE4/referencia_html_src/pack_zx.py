"""Lossless native asset archive. Sparse masked rows, 16K pages, no runtime yet."""
from pathlib import Path
import json,struct,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];A=R/'assets';O=R/'ZX_BANKS';O.mkdir(exist_ok=True)
# Keep both facings, but deduplicate exact packed frames within a bank.
def encode(ink,mask,w,h):
 stride=w//8;out=bytearray()
 for y in range(h):
  a=ink[y*stride:(y+1)*stride];b=mask[y*stride:(y+1)*stride];nonzero=[i for i in range(stride) if b[i]!=255]
  if not nonzero:out.append(0);continue
  lo,hi=nonzero[0],nonzero[-1];out.append(hi-lo+1);out.append(lo)
  for i in range(lo,hi+1):out.extend([b[i],a[i]&(~b[i]&255)])
 return bytes(out)
def decode(p,w,h):
 s=w//8;ink=bytearray(w*h//8);mask=bytearray([255])*(w*h//8);i=0
 for y in range(h):
  n=p[i];i+=1
  if n:
   lo=p[i];i+=1
   for j in range(lo,lo+n):mask[y*s+j]=p[i];ink[y*s+j]=p[i+1];i+=2
 assert i==len(p);return bytes(ink),bytes(mask)
records=[];chunks=[];raw=0;packed=0;seen={}
for name in ['cent','sin','blasphemy','pater','papa','mecha']:
 d=A/name; m=json.loads((d/'frames.json').read_text());ib=(d/'SPRITES.bin').read_bytes();mb=(d/'MASKS_AND.bin').read_bytes();w,h=m['width'],m['height'];raw+=len(ib)+len(mb)
 for fr in m['frames']:
  off=fr['offset'];size=fr['size'];a,b=ib[off:off+size],mb[off:off+size];p=encode(a,b,w,h);aa,bb=decode(p,w,h);assert b==bb and all((v&(~z&255))==vv for v,z,vv in zip(a,b,aa));assert all((v&z)==0 for v,z in zip(a,b)),(name,fr['name']);key=(w,h,p)
  if key not in seen:seen[key]=len(chunks);chunks.append((name+'/'+fr['name'],p));packed+=len(p)
  records.append(dict(name=name+'/'+fr['name'],width=w,height=h,anchor=fr['anchor'],chunk=seen[key]))
for n in ['TILES_8x8.bin','MAP.bin']:
 p=(A/'street'/n).read_bytes();records.append(dict(name='street/'+n,chunk=len(chunks)));chunks.append(('street/'+n,p));raw+=len(p);packed+=len(p)
# Page assignment largest-first; all objects stay wholly within one 16K page.
pages={n:bytearray() for n in [0,1,3,4,6,7]};loc={}
for i in sorted(range(len(chunks)),key=lambda i:-len(chunks[i][1])):
 _,p=chunks[i];choices=[(16384-len(v)-len(p),n) for n,v in pages.items() if len(v)+len(p)<=16384];assert choices
 _,n=min(choices);off=len(pages[n]);pages[n].extend(p);loc[i]={'bank':n,'offset':off,'address':49152+off,'length':len(p)}
for r in records:r.update(loc[r.pop('chunk')])
for n,p in pages.items():
 if p:(O/f'BANK_{n}.bin').write_bytes(p)
assert sum(map(len,pages.values()))==packed
meta=dict(format='per row: count; if count nonzero: byte offset then count interleaved AND,INK pairs. Empty row is 0. Both facings included; exact duplicates share offsets.',map_format='128x24 unsigned little-endian 16-bit tile IDs, 8 bytes per tile, 8x8 MSB-first',bank_capacity=16384,raw_bytes=raw,packed_bytes=packed,pages={n:len(p) for n,p in pages.items() if p},records=records)
(O/'MANIFEST.json').write_text(json.dumps(meta,indent=2));print('PASS lossless sparse rows; raw',raw,'packed',packed,'pages',meta['pages'])
