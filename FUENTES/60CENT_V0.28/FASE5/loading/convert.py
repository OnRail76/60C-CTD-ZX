from PIL import Image, ImageFilter
import numpy as np
from pathlib import Path
from itertools import combinations
import sys
root=Path(__file__).parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else root/'original.png'
# Spectrum color order: black blue red magenta green cyan yellow white
palette=np.array([[(v if k&2 else 0,v if k&4 else 0,v if k&1 else 0) for k in range(8)] for v in (205,255)],dtype=np.uint8)
# Perceptual luminance/chroma coordinates, weighted to preserve detail.
def percept(a):
 a=np.asarray(a,dtype=np.float32)/255
 r,g,b=np.moveaxis(a,-1,0)
 return np.stack((.299*r+.587*g+.114*b, .52*(r-b), .48*(g-(r+b)/2)),axis=-1)
P=percept(palette)
img=Image.open(source).convert('RGB').resize((256,192),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.7,percent=65,threshold=2))
T=percept(np.asarray(img))
# 8x8 cells, two colors with a shared BRIGHT bit, no FLASH.
bitmap=bytearray(6144); attrs=bytearray(768)
for cy in range(24):
 for cx in range(32):
  block=T[cy*8:cy*8+8,cx*8:cx*8+8].reshape(64,3)
  best=None
  for br in (0,1):
   d=((block[:,None,:]-P[br][None,:,:])**2).sum(axis=-1)
   for paper,ink in combinations(range(8),2):
    bits=d[:,ink]<d[:,paper]
    error=np.minimum(d[:,ink],d[:,paper]).sum()
    if best is None or error<best[0]: best=(error,br,paper,ink,bits)
  _,br,paper,ink,bits=best
  attrs[cy*32+cx]=(br<<6)|(paper<<3)|ink
  for ry,row in enumerate(bits.reshape(8,8)):
   y=cy*8+ry
   addr=((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|cx
   bitmap[addr]=sum(int(bit)<<(7-i) for i,bit in enumerate(row))
scr=bytes(bitmap+attrs); assert len(scr)==6912
out=root/'60_CENT_LOADING.scr'; out.write_bytes(scr)
# Independent decoder for the final native bytes.
s=out.read_bytes(); decoded=np.zeros((192,256,3),dtype=np.uint8)
for y in range(192):
 for xbyte in range(32):
  a=s[6144+(y//8)*32+xbyte]; br=(a>>6)&1; paper=(a>>3)&7; ink=a&7
  b=s[((y&192)<<5)|((y&7)<<8)|((y&56)<<2)|xbyte]
  for i in range(8): decoded[y,xbyte*8+i]=palette[br,ink if b&(128>>i) else paper]
for y in range(0,192,8):
 for x in range(0,256,8): assert len(np.unique(decoded[y:y+8,x:x+8].reshape(-1,3),axis=0))<=2
preview=Image.fromarray(decoded); preview.save(root/'60_CENT_LOADING.png'); preview.resize((1024,768),Image.Resampling.NEAREST).save(root/'60_CENT_PREVIEW_4X.png')
print('Verified:',len(s),'bytes; 768 attribute cells; FLASH disabled')
