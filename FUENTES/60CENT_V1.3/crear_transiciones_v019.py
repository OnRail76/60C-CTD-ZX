"""Native ZX SCR chapter cards; no runtime art allocation. Exact 6912-byte screens."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).parent
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COLORS=np.array([(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)],np.uint8)
def create(ph,name,sub):
 p=R/f'FASE{ph}';im=Image.new('1',(256,192));d=ImageDraw.Draw(im);a=np.full((24,32),0x47,np.uint8)
 def center(y,s,size):
  f=ImageFont.truetype(FONT,size);d.text(((256-d.textlength(s,font=f))//2,y),s,font=f,fill=1)
 # Deliberate 8-pixel cell boundaries keep color clash controlled.
 center(0,f'FASE 0{ph}',20);d.line((8,27,247,27),fill=1,width=2);a[:4]=0x46
 bg=Image.open(p/'assets/street/TRAMO_1.png').convert('1');im.paste(bg.crop((0,24,160,120)),(0,32));a[4:8,:20]=0x45;a[8:12,:20]=0x43;a[12:16,:20]=0x46
 # Boss teaser takes right panel; true native sprite, enlarged with integer-safe hard pixels.
 spr=Image.open(p/'assets/papa/frames/idle_I.png').convert('RGBA');spr=spr.crop(spr.getbbox());scale=min(96/spr.height,88/spr.width);spr=spr.resize((round(spr.width*scale),round(spr.height*scale)),Image.Resampling.NEAREST)
 d.rectangle((160,32,255,127),fill=0);d.line((160,32,160,127),fill=1);a[4:16,20:]=0x47 if ph==2 else 0x46
 ink=spr.getchannel('R').point(lambda x:255 if x else 0).convert('1');im.paste(ink,(160+(96-spr.width)//2,128-spr.height),spr.getchannel('A'))
 center(131,name,16);center(153,sub,9);center(177,'CARGANDO... / PULSA FUEGO',9);a[16:19]=0x46;a[19:21]=0x45;a[22:]=0x47
 bits=np.packbits(np.asarray(im,dtype=np.uint8),axis=1);raw=bytearray(6144)
 for y in range(192):off=((y&192)<<5)|((y&7)<<8)|((y&56)<<2);raw[off:off+32]=bits[y].tobytes()
 raw+=a.tobytes();assert len(raw)==6912;(p/'loading/60_CENT_LOADING.scr').write_bytes(raw)
 pix=np.array(im,dtype=bool);at=np.repeat(np.repeat(a,8,axis=0),8,axis=1);rgb=COLORS[np.where(pix,at&7,(at>>3)&7)];Image.fromarray(rgb).save(p/'loading/60_CENT_LOADING.png');Image.fromarray(rgb).resize((1024,768),Image.Resampling.NEAREST).save(p/'loading/60_CENT_PREVIEW_4X.png')
create(2,'PASEO MALÍSIMO','EL PASEO MARÍTIMO DEL MAL');create(3,'CATEDRAL DEL MAL','EL SANTÍSIMO HA TOMADO SU CUERPO')
