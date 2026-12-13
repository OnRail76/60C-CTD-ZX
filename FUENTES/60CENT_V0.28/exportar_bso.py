from pathlib import Path
import sys,wave
import numpy as np
R=Path(__file__).parent;sys.path.insert(0,str(R/'FASE1/src'))
from arcade08 import font
from music11 import music
O=R/'BSO_AY';O.mkdir(exist_ok=True)
tracks=[(1,'game','01_IN_DA_HOOD'),(2,'game','02_PUERTO_MAL'),(3,'game','03_CATEDRAL_DEL_MAL'),(4,'game','04_PASEO_DE_LA_DESGRACIA'),(5,'game','05_SANTS_SIN_SANTOS'),(1,'title','06_TITULO'),(1,'over','07_GAME_OVER'),(1,'win','08_FASE_SUPERADA'),(1,'start','09_PRESS_FIRE')]
# AY approximation for audition; actual game plays same register frames.
def preview(raw,fn,repeat):
 sr=22050;n=sr//50;clock=1773400;phase=np.zeros(3);noisephase=0.;lfsr=0x1ffff;data=[];vol=np.array([0,.006,.009,.014,.021,.031,.045,.065,.09,.13,.18,.25,.35,.49,.70,1.0]);reg=np.frombuffer(raw,np.uint8).reshape(-1,11)
 for r in np.tile(reg,(repeat,1)):
  p=[int(r[0])+256*int(r[1]),int(r[2])+256*int(r[3]),int(r[4])+256*int(r[5])];s=np.zeros(n);noise=np.zeros(n)
  for i in range(n):
   noisephase+=clock/(16*max(1,int(r[6]))*sr)
   while noisephase>=1:lfsr=(lfsr>>1)|(((lfsr^(lfsr>>3))&1)<<16);noisephase-=1
   noise[i]=1 if lfsr&1 else -1
  for c in range(3):
   f=clock/(16*max(1,p[c]));q=phase[c]+np.arange(n)*f/sr;phase[c]=(q[-1]+f/sr)%1;sig=np.where(q%1<.5,1.,-1.)
   if int(r[7])&(1<<c):sig=np.ones(n)
   if not int(r[7])&(1<<(3+c)):sig*=noise
   s+=sig*vol[r[8+c]]
  data.append(s)
 a=np.concatenate(data);a-=a.mean();a=a/3*.87
 with wave.open(str(fn),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((a*32767).astype('<i2').tobytes())
for ph,mode,name in tracks:
 data=music(ph,mode);raw=b''.join(data[i:i+11]*4 for i in range(0,len(data),11));(O/(name+'.bin')).write_bytes(raw);preview(raw[:32*11] if mode=='start' else raw,O/(name+'.wav'),1)
(O/'CENT_BLOCK_8x8.bin').write_bytes(font());(O/'LEEME.txt').write_text('Música original. BIN: registros AY 0-10, 11 bytes por tick de 50 Hz. WAV: simulación aproximada, no grabación Fuse. Temas 1 y 2 y jingles 6-9 integrados. 3-5 preparados para futuras cargas, no están en el TAP actual. Fuente: ASCII 32-95, 8 bytes por carácter.\n')
