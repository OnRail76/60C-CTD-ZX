from pathlib import Path
import json, hashlib, wave, re, math, sys, shutil, zipfile, os, runpy
import numpy as np
from PIL import Image,ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape

BASE=Path(os.environ.get('CENT_ATLAS_BASE','/mnt/data/centpub')); SRC=Path(os.environ.get('CENT_ATLAS_SRC',str(BASE/'work/60CENT_V0.28'))); OUT=BASE/'out'; OUT.mkdir(parents=True,exist_ok=True)
ROOT=Path(os.environ.get('CENT_ATLAS_ART','/mnt/data')); CAP=BASE/'capturas'; ART=BASE/'arte_atlas'; ART.mkdir(exist_ok=True)
cover=Path(os.environ['CENT_ATLAS_COVER']) if 'CENT_ATLAS_COVER' in os.environ else next((BASE/'work/60CENT_Caratula_Tricefalo_ZX').glob('*.png'))
for n,f in [('Body','/usr/share/fonts/truetype/lato/Lato-Regular.ttf'),('Bold','/usr/share/fonts/truetype/lato/Lato-Bold.ttf'),('Heavy','/usr/share/fonts/truetype/lato/Lato-Heavy.ttf'),('Italic','/usr/share/fonts/truetype/lato/Lato-Italic.ttf'),('Serif','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'),('SerifB','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,f))
W,H=A4; M=40; CW=W-2*M
BLACK='#111218'; INK='#202027'; PAPER='#f6f1e7'; RED='#b31d28'; CYAN='#00c5d3'; YELLOW='#f5d529'; GRAY='#68636b'; LIGHT='#e4ded2'; WHITE='#fffdf7'
NAMES=['EL BARRIO','PASEO MALÍSIMO','CATEDRAL DEL MAL','PASEO DE LA DESGRACIA','ESTACIÓN SINSANTS']
BOSSES=['EL CUÑAO','LA FINAL DANUTA','EL SANTÍSIMO TRICÉFALO','EL TELEVANGELISTA','EL PIGTERVENTOR']
MAPPINGS=[ [('sin','Quinqui'),('pater','Gorras'),('blasphemy','Patinetero'),('papa','El Cuñao')], [('sin','Samantha'),('blasphemy','Sabrina'),('pater','Marta'),('papa','La Final Danuta')], [('sin','Sister Sin'),('blasphemy','Sister Blasphemy'),('pater','Páter Muerte'),('papa','El Santísimo Tricéfalo')], [('dog','Perro Pijo'),('sin','El del Diario'),('blasphemy','Doña Fachísima'),('pater','El de los Churros'),('papa','El Televangelista')], [('sin','Turista Borracho'),('blasphemy','Segurata Chungo'),('pater','La de la Escoba Cabreada'),('papa','El Pigterventor')]]
# Check the actual phase 4 mapping from project documentation, override if needed.
print('Phase4 notes:',(SRC/'V0.22_CAMBIOS.md').read_text()[:2500])

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def C(h):return HexColor(h)
class Book:
 def __init__(self,path,manual=False):
  self.c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1); self.c.setTitle('60 CENT: CONTRA TODO DIOS — '+('Instrucciones' if manual else 'Atlas supremo y memoria ilustrada')+' V1.0');self.c.setAuthor('Tony C. Ware · dirección creativa; colaboración con ChatGPT');self.c.setSubject('ZX Spectrum 128K · edición de preservación 2026');self.page=0;self.pages=[];self.manual=manual;self.dark=False
 def rect(self,x,t,w,h,fill,stroke=None):
  c=self.c;c.setFillColor(C(fill));c.setStrokeColor(C(stroke or fill));c.rect(x,H-t-h,w,h,fill=1,stroke=int(stroke is not None))
 def line(self,x,t,x2,t2,col=LIGHT,width=.7):
  self.c.setStrokeColor(C(col));self.c.setLineWidth(width);self.c.line(x,H-t,x2,H-t2)
 def label(self,s,x,t,size=9,col=None,font='Bold',align='left'):
  c=self.c;c.setFillColor(C(col or (WHITE if self.dark else INK)));c.setFont(font,size)
  {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,H-t-size,s)
 def para(self,s,x,t,w=CW,size=11,leading=None,font='Body',color=None,after=0):
  st=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.35,textColor=C(color or (WHITE if self.dark else INK)),spaceAfter=0,allowWidows=1,allowOrphans=1)
  p=Paragraph(escape(s).replace('\n','<br/>'),st);pw,ph=p.wrap(w,H);p.drawOn(self.c,x,H-t-ph);return t+ph+after
 def image(self,p,x,t,w,h,fit='contain',border=False):
  p=Path(p);im=Image.open(p).convert('RGB'); iw,ih=im.size
  if fit=='crop':
   ratio=w/h; actual=iw/ih
   if actual>ratio:
    nw=int(ih*ratio);im=im.crop(((iw-nw)//2,0,(iw+nw)//2,ih))
   else:
    nh=int(iw/ratio);im=im.crop((0,(ih-nh)//2,iw,(ih+nh)//2))
   dw,dh=w,h
  else:
   s=min(w/iw,h/ih);dw,dh=iw*s,ih*s
  dx=x+(w-dw)/2;dt=t+(h-dh)/2
  self.c.drawImage(ImageReader(im),dx,H-dt-dh,dw,dh)
  if border:self.c.setStrokeColor(C('#bdb5aa'));self.c.rect(dx,H-dt-dh,dw,dh,stroke=1,fill=0)
 def cap(self,s,x,t,w=CW):return self.para(s,x,t,w,8.2,10.5,'Italic', '#b9b7b3' if self.dark else GRAY)
 def start(self,kicker,title,sub='',dark=False,accent=RED):
  self.page+=1;self.dark=dark;self.pages.append((self.page,title));self.rect(0,0,W,H,BLACK if dark else PAPER)
  self.rect(0,0,W,7,accent);self.label('60 CENT  /  CONTRA TODO DIOS',M,20,8.4,'#aaa8a1' if dark else GRAY,'Bold');self.label('V1.0  ·  2026',W-M,20,8.4,'#aaa8a1' if dark else GRAY,'Bold','right')
  self.label(kicker.upper(),M,49,10,CYAN if dark else RED,'Heavy');sz=31
  while pdfmetrics.stringWidth(title,'Heavy',sz)>CW and sz>17:sz-=1
  self.label(title,M,66,sz,WHITE if dark else INK,'Heavy');
  if sub:self.para(sub,M,109,CW,10.5,13,'Italic','#c7c5c1' if dark else GRAY)
  self.line(M,143,W-M,143,'#44444c' if dark else '#cfc6ba');return 157
 def end(self):
  self.line(M,H-42,W-M,H-42,'#44444c' if self.dark else '#cfc6ba');self.label('TONY C. WARE  /  '+('MANUAL' if self.manual else 'ATLAS SUPREMO'),M,H-32,8,'#aaa8a1' if self.dark else GRAY,'Bold');self.label(f'{self.page:02d}',W-M,H-35,12,CYAN if self.dark else RED,'Heavy','right');self.c.showPage()
 def cover(self):
  self.page+=1;self.dark=True;self.pages.append((self.page,'Portada'));self.rect(0,0,W,H,BLACK)
  self.image(cover,0,0,W,H-55,fit='contain');self.rect(0,H-55,W,55,BLACK);self.rect(0,H-55,W,4,YELLOW)
  self.label('INSTRUCCIONES' if self.manual else 'ATLAS SUPREMO · MEMORIA ILUSTRADA',M,H-42,14,YELLOW,'Heavy');self.label('TONY C. WARE  /  ZX SPECTRUM 128K',M,H-23,9,WHITE,'Bold');self.label('V1.0',W-M,H-43,17,WHITE,'Heavy','right');self.c.showPage()
 def heading(self,s,x,t,col=None):self.label(s,x,t,12,col or (CYAN if self.dark else RED),'Heavy');return t+20
 def bullets(self,items,x,t,w=CW,size=11):
  for s in items:
   self.rect(x,t+5,4,4,CYAN if self.dark else RED); t=self.para(s,x+13,t,w-13,size,14,after=7)
  return t
 def fact(self,x,t,w,number,txt):
  self.rect(x,t,w,70,'#e6e0d5' if not self.dark else '#282932');self.label(number,x+13,t+7,27,RED if not self.dark else YELLOW,'Heavy');self.para(txt,x+13,t+42,w-26,9,11,'Bold')
 def quote(self,s,x,t,w=CW,size=21):
  self.rect(x,t,5,72,RED if not self.dark else CYAN);return self.para(s,x+17,t+2,w-24,size,size*1.25,'SerifB', RED if not self.dark else YELLOW)
 def close(self):self.c.save()

def phase_scr(i):return next((SRC/'SCR_OFICIALES'/f'FASE{i}').glob('*preview_x4.png'))
def fcap(i,j):return CAP/f'FASE{i}'/f'tramo{j}.png'
def bcap(i):return CAP/f'FASE{i}'/'jefe.png'
# Direct decoding from the native ink and AND mask streams; does not depend on old previews.
def frames(i,key):
 p=SRC/f'FASE{i}'/'assets'/key;j=json.loads((p/'frames.json').read_text());w,h=j['width'],j['height'];data=(p/'SPRITES.bin').read_bytes();masks=(p/'MASKS_AND.bin').read_bytes();folder=ART/f'FASE{i}'/key;folder.mkdir(parents=True,exist_ok=True)
 out=[]
 for f in j['frames']:
  off=f['offset'];size=f['size'];a=np.unpackbits(np.frombuffer(data[off:off+size],np.uint8)).reshape(h,w);m=np.unpackbits(np.frombuffer(masks[off:off+size],np.uint8)).reshape(h,w);rgb=np.zeros((h,w,3),np.uint8);rgb[:]=[42,43,49];rgb[m==0]=[0,0,0];rgb[a>0]=[255,255,255];im=Image.fromarray(rgb);path=folder/(f['name']+'.png');im.resize((w*3,h*3),Image.Resampling.NEAREST).save(path);out.append((f['name'],path))
 return j,out
ALL={}
for i in range(1,6):
 for key,n in MAPPINGS[i-1]+[('cent','60 Cent'),('mecha','ANTISYSTEM')]:ALL[i,key]=frames(i,key)

def cellgrid(b,fs,t,cols=8,cellh=64,size=52,x=M,w=CW):
 cw=w/cols
 for n,(name,p) in enumerate(fs):
  col=n%cols;row=n//cols;xx=x+col*cw;yy=t+row*cellh
  b.rect(xx+2,yy,cw-4,cellh-4,'#2a2b31');b.image(p,xx+4,yy+1,cw-8,cellh-17);b.label(name,xx+cw/2,yy+cellh-15,6.6,'#dedbd6','Body','center')
 return t+math.ceil(len(fs)/cols)*cellh

def charblock(b,i,key,name,t,cols=8,cellh=55):
 j,fs=ALL[i,key]; b.label(f'{name.upper()}  /  {j["width"]}×{j["height"]}  ·  {len(fs)} poses',M,t,9.5,CYAN if b.dark else RED,'Bold');t+=14
 for dir in ['D','I']:
  # Display full rows and preserve actual pose names.
  t=cellgrid(b,[(n,p) for n,p in fs if n.endswith('_'+dir)],t,cols,cellh)
 return t+10

def story(b):
 b.start('Prólogo / historia oficial','Una ciudad después del encierro','Texto original de Tony C. Ware · ficción satírica ambientada en Barcelona')
 storyparts=[
 'En el mundo post COVID, la Barcelona que todo el mundo conocía se había transformado en un infierno de personas que tras la cuarentena, enloquecieron al ver tanta libertad...',
 'Bandas de criminales en Patinete Eléctrico, gente con capucha, quinquis y cuñados locos han tomado el Barrio, el Paseo Malísimo de la ciudad está siendo invadido por pijas violentas que no han soportado tanto encierro, la Catedral del Mal ha caído en el influjo de un Señor que fue a Misa, por fin, y vió LA LUZ...',
 'El Paseo de la Desgracia, sometido al castigo de señores que van a por el Diario y nunca volvieron, los que fueron a por churros y se perdieron, perros pijos y señoras fascistas... para llegar a la Estación de Sinsants... Última salida a ningún lugar, con Kelis que vuelven al trabajo con un mosqueo superior, seguratas que se creen la ley, turistas borrachos desde las 9 de la mañana...',
 'en todos deberás luchar contra sus jefes finales, porque eres 60 Cent el Rapero con diez céntimos mas, mas actitud, mas mala hostia y capaz de hacer temblar el mismísimo sistema. Solo 60 puede salvar la ciudad. Para ello luchará,,, CONTRA TODO DIOS.'
 ]
 t=157
 for s in storyparts:t=b.para(s,M,t,CW,12,17,'Serif',after=12)
 b.image(SRC/'FASE1/loading/original.png',M,t+8,CW, min(780-t-26,250),fit='contain');b.cap('Ilustración original de la pantalla de carga. El texto se conserva tal como lo dictó el autor.',M,774);b.end()

def controls(b):
 b.start('Manual / controles','Pulsa fuego','Un jugador · teclado y joystick Kempston · Spectrum 128K')
 b.image(SRC/'FASE1/TITULO_PREVIEW.png',M,159,300,225);b.image(ALL[1,'cent'][1][0][1],M+319,162,CW-319,180);b.cap('Título nativo: ilustración original y CENT BLOCK.',M,390)
 t=420; ww=(CW-14)/2
 for j,(k,desc) in enumerate([('O / P','Izquierda / derecha'),('Q / A','Arriba / abajo (profundidad)'),('ESPACIO','Atacar; fuego en menús'),('X','Saltar'),('M','Activar ANTISYSTEM (mín. 2 PV)'),('KEMPSTON','Direcciones y fuego; X y M en teclado')]):
  x=M+(j%2)*(ww+14);y=t+(j//2)*58;b.rect(x,y,ww,49,LIGHT);b.label(k,x+10,y+5,14,RED,'Heavy');b.para(desc,x+10,y+23,ww-20,9.5,12,'Bold')
 b.heading('CÓMO JUGAR',M,604);b.para('Avanza por cada tramo, esquiva y busca la profundidad del enemigo. Encadena golpes con fuego y usa el salto para eludir ataques. Cuando limpies una zona, continúa al siguiente tramo. Tres vidas, 32 puntos de energía por vida. No malgastes tus recursos antes del jefe.',M,625,CW,11,15);b.para('El HUD muestra vidas (L), fase (ST), enemigos eliminados (KILLS) y energía. Los jefes tienen nombre y barra roja propios.',M,708,CW,10,14);b.end()

def loading(b):
 b.start('Manual / soportes','Cinta y disco','Dos transportes para una misma aventura · no se trata de emulación del juego')
 b.image(SRC/'FASE1/loading/60_CENT_PREVIEW_4X.png',M,155,CW,235);b.cap('Pantalla de carga original en formato Spectrum.',M,394)
 ww=(CW-22)/2;x2=M+ww+22
 t=b.heading('TAP · SPECTRUM 128K',M,421);b.bullets(['Selecciona Spectrum 128K e inserta el TAP completo. Usa LOAD "" desde BASIC o el cargador correspondiente.', 'Tras la carga y el aviso, pulsa fuego. El título precede al SCR de El Barrio.', 'Al superar una fase, deja avanzar la cinta. Sigue los avisos de carga; no rebobines entre fases.', 'Tras el final, espera el rótulo y pulsa fuego; rebobina al principio y confirma de nuevo.'],M,t,ww,10)
 t=b.heading('DSK · SPECTRUM +3',x2,421);b.bullets(['Configura la unidad A para doble cara y 80 pistas; formato de 720 KiB.', 'Inserta el DSK en A, reinicia y elige Loader. No necesita CAT ni LOAD de BASIC.', 'Las transiciones cargan directamente desde disco. Tras la ilustración final y fuego, vuelve al título.', 'En disco físico, requiere una unidad o emulador de disquetera compatible. No cabe en un disco original de 180 KiB.'],x2,t,ww,10)
 b.end()

def combat(b):
 b.start('Manual / combate','El director no perdona','41 enemigos normales y un jefe por fase · cuatro plazas enemigas simultáneas')
 b.fact(M,158,161,'205','Enemigos normales');b.fact(M+177,158,161,'5','Jefes finales');b.fact(M+354,158,CW-354,'20','Tramos totales')
 b.image(bcap(3),M,247,321,240);b.cap('Captura del modelo Z80, fase 3: nombre y barra de jefe.',M,491,321)
 t=b.heading('DIRECTOR',M+338,247);b.para('Tres tramos ordinarios por fase y un cuarto para el jefe. Diez refuerzos por tramo ordinario, cuatro más que en la V0.27. Entradas alternas.',M+338,t,CW-338,10.5,14)
 t=b.heading('BERSERKER',M+338,374);b.para('Solo determinados enemigos fuertes: tras dos golpes, pueden protegerse y encadenar dos ataques con +3 de daño. No es una regla universal.',M+338,t,CW-338,10.5,14)
 t=b.heading('EL COMBATE FINAL',M,531);b.para('Después de tres impactos, un jefe que siga vivo prepara su respuesta protegida. No insistas a ciegas: aléjate o cambia de profundidad. Su nombre parpadea durante la defensa; después vuelve a ser vulnerable. Los cinco jefes tienen 56 PV en los datos de esta edición.',M,t,CW,11,15)
 t=b.heading('EL ARCADE NO DEBE SER INJUSTO',M,635);b.para('La dificultad nace de la colocación, del número de refuerzos y de las respuestas de algunos enemigos; no de inflar indiscriminadamente sus barras. Patinetero y perro quedan fuera del modo berserker. Los contraataques pueden evitarse.',M,t,CW,11,15);b.end()

def items(b):
 b.start('Manual / recursos','Tres ráfagas y un cubo','La satisfacción de un beat’em up está también en lo que cae al suelo.')
 for x,p,head,body in [(M,ROOT/'60CENT_POLLO_V020.png','POLLO POPEYE','Rompe la caja del segundo tramo. Acércate al cubo: recuperas 16 de los 32 PV, sin exceder el máximo. Jingle de tres notas y el mensaje inmortal de Little Nicky. No hay voz digital.'),(M+(CW+14)/2,ROOT/'60CENT_UZI_V028.png','UZI','En la caja del tercer tramo. Tres ráfagas, aciertes o no. Acaba con enemigos normales alineados en profundidad y causa 3 PV a los jefes. Se pierde al morir o cambiar de fase.')]:
  ww=(CW-14)/2;b.image(p,x,158,ww,188);b.label(head,x,360,17,RED,'Heavy');b.para(body,x,387,ww,11,15)
 b.image(ROOT/'60CENT_POPEYE_V020.png',M,510,252,189);b.image(SRC/'FASE5/CAPTURA_UZI_RAFAGA_V028.png',M+263,510,CW-263,189);b.cap('Izquierda: mensaje de recogida (V0.20). Derecha: disparo y fogonazo en el motor V0.28.',M,707)
 b.para('La UZI no altera el banco de 60: es una superposición independiente anclada a la mano, con orientación y fogonazo propios. Una aplicación práctica de la regla de oro.',M,737,CW,10,13);b.end()

def anti(b):
 b.start('Manual / transformación','ANTISYSTEM','Cinco segundos de superioridad balística. No cinco segundos para saltarse un jefe.',dark=True,accent=YELLOW)
 b.image(ROOT/'60CENT_LASER_ROJO_V019.png',M,157,CW,320);b.cap('Captura de la implantación del láser rojo V0.19. Su aspecto se conserva; el daño se reequilibró en V0.28.',M,482)
 b.fact(M,511,161,'5 s','Duración nominal');b.fact(M+177,511,161,'3 PV','Daño por impacto a jefe');b.fact(M+354,511,CW-354,'1 PV','Al volver a humano')
 t=b.heading('UNA DECISIÓN DE RIESGO',M,600);b.para('Activa con M si dispones de al menos dos puntos de energía. El blindaje te protege, el contacto destruye enemigos normales y fuego dispara el vector láser rojo brillante. Al finalizar vuelves a la forma humana con un punto de energía.',M,t,CW,11,15)
 b.para('Contra jefes: láser y contacto equivalen al puñetazo base. No se acumulan ambos daños y existe una ventana de 11 actualizaciones entre impactos especiales. ANTISYSTEM atraviesa la guardia, pero no trivializa el combate.',M,698,CW,11,15);b.end()

def route(b):
 b.start('Campaña / recorrido','De Los Cuñaos a Sinsants','Una Barcelona ficticia y delirante · cinco capítulos, cada uno con su identidad')
 for i in range(1,6):
  y=157+(i-1)*122;b.image(phase_scr(i),M,y,152,114);b.label(f'{i:02d}',M+168,y+4,21,RED,'Heavy');b.label(NAMES[i-1],M+207,y+6,15,INK,'Heavy');b.para('Jefe: '+BOSSES[i-1],M+207,y+29,CW-207,10.2,13,'Bold');b.para(' · '.join(n for _,n in MAPPINGS[i-1][:-1]),M+207,y+49,CW-207,10,13);b.line(M+168,y+110,W-M,y+110)
 b.end()

PHASE_TEXT=[
 ('Todo empieza en casa.','Las fachadas, el bar y el restaurante chino convierten El Barrio en el punto de partida reconocible del delirio. Quinquis y Gorras presionan a 60 mientras el patinete cruza la calle; El Cuñao aguarda como primer jefe.','El Patinetero es un caso especial: una pasada rápida, esquivable por salto, vulnerable de un único golpe y con una explosión exclusiva. El Cuñao replica con un golpe que empuja.'),
 ('Marítimo, malísimo.','El Paseo Malísimo nace del chiste entre paseo marítimo y malísimo. Palmeras, mar, neones y KE PACHA son la cara nocturna de una ciudad que ha perdido los nervios. Samantha, Sabrina y Marta son personajes ficticios de inspiración pop.','La Final Danuta cierra el capítulo con un golpe de alcance ampliado. Hay que respetar su contraataque. El archivo musical mantiene el nombre histórico PUERTO_MAL, no el nombre público de la fase.'),
 ('El hombre que vio LA LUZ.','La catedral cae bajo el influjo de una revelación desmedida. Sister Sin, Sister Blasphemy y Páter Muerte preceden a un señor que fue a misa vestido de domingo y terminó con tres cabezas de dragón. No pierde ni el traje ni la corbata.','El Santísimo Tricéfalo utiliza cabezazos a corta distancia y proyectil a distancia. Las tres cabezas comparten el sprite; el jefe no necesita tres entidades ni un motor nuevo.'),
 ('El pijerío también tiene su apocalipsis.','Farolas, escaparates, fachadas modernistas y árboles: arriba, espectáculo; abajo, la calle se mantiene legible. Aparecen el Perro Pijo, El del Diario, Doña Fachísima y El de los Churros.','El Televangelista tiene cabeza de televisor y combina el golpe con su libro y una descarga a distancia. Los churros son un ataque de alcance corto, no un proyectil autónomo.'),
 ('Última salida a ningún lugar.','Turistas borrachos, seguratas chungos y una limpiadora que está más quemada que la moto de un hippy. La estación cambia la calle por el lenguaje de andenes, paneles y trenes sin servicio.','EL PIGTERVENTOR exige el billete con su validadora; contraataca y empuja a 60. Es el jefe definitivo. No se incorporó RODAS LIAS ni la embestida independiente: se prefirió perfeccionar el juego completo.')]

def phase_open(b,i):
 title=NAMES[i-1];lead,body,boss=PHASE_TEXT[i-1]
 b.start(f'Fase {i:02d} / presentación',title,lead,dark=True,accent=[YELLOW,CYAN,'#cc38ae',YELLOW,CYAN][i-1]);b.image(phase_scr(i),M,157,CW,350);b.cap('SCR oficial de capítulo · 256×192 · 6.912 bytes · presentación, no captura de combate.',M,514)
 t=b.para(body,M,546,CW,12,16,'Serif');j,fs=ALL[i,'papa']; b.image(fs[0][1],M,632,120,125);b.label(BOSSES[i-1],M+139,635,15,YELLOW,'Heavy');b.para(boss,M+139,658,CW-139,10.6,14);b.end()

def phase_rooms(b,i):
 b.start(f'Fase {i:02d} / atlas de pantallas','Cuatro tramos',NAMES[i-1]+' · capturas generadas desde los binarios V0.28 mediante el intérprete funcional Z80')
 ww=(CW-16)/2
 for j in range(1,5):
  x=M+((j-1)%2)*(ww+16);y=157+((j-1)//2)*218
  b.image(fcap(i,j),x,y,ww,ww*0.75);b.label('TRAMO '+str(j)+'  /  '+('JEFE' if j==4 else 'COMBATE'),x,y+ww*.75+5,10,RED,'Bold')
 # A wider live boss preview; maintain provenance of forced state.
 b.image(bcap(i),M,599,213,160);b.label(BOSSES[i-1],M+230,600,13,RED,'Heavy');b.para('Cuarto tramo: nombre, barra y enfrentamiento. La captura se prepara colocando a ambos actores en una situación de prueba; no simula una partida completa.',M+230,625,CW-230,10.5,14)
 b.end()

def hero_atlas(b,dir):
 j,fs=ALL[1,'cent'];b.start('Atlas / protagonista','60 CENT · '+('derecha' if dir=='D' else 'izquierda'),'Banco íntegro de 26 poses por orientación · caja de 48×48 · anclaje (24,45)',dark=True,accent=YELLOW)
 t=cellgrid(b,[(n,p) for n,p in fs if n.endswith('_'+dir)],158,5,96);b.para('Se documentan todos los fotogramas del banco fuente, no solo las poses que invoca el motor: el conjunto runtime de 60 usa 12 acciones por lado. Las poses auxiliares conservadas no implican que exista una mecánica de agarre o una animación de caída completa en la V1.0.',M,t+14,CW,10.5,14);b.end()

def native_pages(b):
 for i in range(1,6):
  groups=[MAPPINGS[i-1]] if i not in (1,4) else ([[(k,n) for k,n in MAPPINGS[0] if k!='blasphemy']] if i==1 else [MAPPINGS[3][:3],MAPPINGS[3][3:]])
  for gi,group in enumerate(groups):
   b.start(f'Atlas / fase {i:02d}',NAMES[i-1],('Banco nativo · reposo, marcha, ataque y daño · D = derecha / I = izquierda' + (f' · parte {gi+1}' if i==4 else '')),dark=True,accent=CYAN)
   t=156
   for key,name in group:t=charblock(b,i,key,name,t,cols=9 if i==4 else 8,cellh=61 if len(group)>=4 else 68)
   b.cap('Decodificación directa de SPRITES.bin y MASKS_AND.bin; gris = transparencia, negro = máscara opaca, blanco = tinta. Nombres de archivo históricos preservados.',M,min(t+3,773));b.end()
  if i==1:
   b.start('Atlas / vehículos y forma especial','Patinetero y ANTISYSTEM','Banco íntegro de ambos personajes, incluyendo la explosión exclusiva.',dark=True,accent=YELLOW)
   t=charblock(b,1,'blasphemy','Patinetero',156,cols=11,cellh=65);t=charblock(b,1,'mecha','ANTISYSTEM',t+8,cols=6,cellh=83)
   b.para('El Patinetero no usa una marcha humana: dos poses montadas por lado para el desplazamiento, más los fotogramas de explosión. El banco conserva otras poses de origen. ANTISYSTEM posee reposo, cuatro pasos y disparo.',M,t+5,CW,11,15);b.image(ROOT/'60CENT_EXPLOSION_PATINETE.png',M,t+85,CW,125);b.end()

def tiles_atlas(b,i):
 p=SRC/f'FASE{i}'/'assets/street';mp=json.loads((p/'map.json').read_text());raw=(p/'TILES_8x8.bin').read_bytes();n=len(raw)//8;cols=32;rows=math.ceil(n/cols);im=Image.new('RGB',(cols*12,rows*12),'#22242b');d=ImageDraw.Draw(im)
 for k in range(n):
  arr=np.unpackbits(np.frombuffer(raw[k*8:k*8+8],np.uint8)).reshape(8,8);t=Image.fromarray((arr*255).astype('uint8'),'L').convert('RGB');im.paste(t,((k%cols)*12+2,(k//cols)*12+2))
 f=ART/f'tiles_fase{i}.png';im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST).save(f)
 b.start(f'Atlas / tiles {i:02d}',NAMES[i-1],f'{n} tiles de 8×8 · mapa de {mp["width_tiles"]}×{mp["height_tiles"]} celdas · cuatro pantallas')
 b.image(f,M,157,CW,280);b.cap('Banco TILES_8x8.bin íntegro; orden de índice de izquierda a derecha y de arriba abajo. Separación de dos píxeles para lectura.',M,440)
 for j in range(1,5):
  ww=(CW-16)/2;x=M+((j-1)%2)*(ww+16);y=472+((j-1)//2)*151;b.image(p/f'TRAMO_{j}.png',x,y,ww,132);b.label(f'MAPA {j} · SIN ACTORES',x,y+133,8,RED,'Bold')
 b.end()

def font_atlas(b):
 b.start('Atlas / interfaz y objetos','CENT BLOCK','Tipografía propia del juego y recursos de interfaz, extraídos de los datos originales.',dark=True,accent=YELLOW)
 raw=runpy.run_path(str(SRC/'FASE1/src/arcade08.py'))['font']();assert len(raw)==512;(ART/'CENT_BLOCK_RUNTIME.bin').write_bytes(raw)
 b.label('64 GLIFOS · ASCII 32–95 · 8 BYTES POR CARÁCTER',M,157,10,CYAN,'Bold')
 cw=CW/8; rh=48
 for k in range(64):
  x=M+(k%8)*cw;y=179+(k//8)*rh;arr=np.unpackbits(np.frombuffer(raw[k*8:k*8+8],np.uint8)).reshape(8,8)
  im=Image.fromarray((arr*255).astype('uint8'),'L').convert('RGB');f=ART/f'glyph_{k+32:02X}.png';im.resize((64,64),Image.Resampling.NEAREST).save(f)
  b.rect(x+2,y,cw-4,rh-4,'#282932');b.image(f,x+5,y+2,cw-10,30);ch=chr(k+32);display='ESP' if ch==' ' else ch;b.label(f'{k+32:02X} · {display}',x+cw/2,y+32,7.6,'#d7d2c8','Body','center')
 b.cap('Datos del generador activo arcade08.py: @ se reutiliza para ¡. Los valores sin diseño propio usan interrogación.',M,570)
 b.image(SRC/'FASE1/assets/POPEYE.png',M,610,111,105);b.label('OBJETO NATIVO',M+127,616,10,CYAN,'Bold');b.para('El cubo de pollo se conserva como PNG fuente. La caja, la UZI y el fogonazo se dibujan por rutinas del motor: no son personajes ni necesitan bancos completos.',M+127,638,CW-127,11,15)
 b.end()

def visual_essay(b):
 b.start('Dirección de arte','Arriba, color. Abajo, acción.','La regla gráfica que hizo legible el combate a pesar de las limitaciones de Spectrum.')
 b.image(ROOT/'pelea_retro_en_el_barrio.png',M,158,CW,300);b.cap('Ilustración conceptual de El Barrio; no es una captura ni especifica el HUD definitivo.',M,463)
 b.image(fcap(1,1),M,500,245,184);b.image(fcap(4,1),M+260,500,CW-260,184);b.cap('Capturas del motor V0.28: suelo tramado, sprites de doble contraste y atributos de color fuera de la zona de lucha.',M,689)
 b.para('PUNKS DON\'T DIE fue la referencia de partida para el combate monocromo. El tramado inferior modula el fondo; el negro opaco preserva la silueta. En la mitad superior, rótulos, fachadas, luces y colores construyen una ciudad propia.',M,725,CW,10.5,14);b.end()

def illustrations(b):
 b.start('Dirección de arte / cuaderno','Lo imaginado y lo construido','Láminas de preproducción, conservadas como parte de la memoria visual; no son pantallas del programa.',dark=True,accent=YELLOW)
 b.image(ROOT/'puerto_mal_combate_neon_costero.png',M,158,CW,280);b.cap('Paseo marítimo, neones y noche: concepto anterior al nombre Paseo Malísimo.',M,443)
 b.image(ROOT/'fase_4_paseo_de_la_desgracia.png',M,480,CW,280);b.cap('Paseo de la Desgracia: referencia de atmósfera y reparto. La adaptación final es la que consta en las páginas de capturas nativas.',M,765);b.end()

def gold(b):
 b.start('Producción / metodología','Nunca se parchean sprites','Regla de oro universal · todos los proyectos presentes y futuros.',dark=True,accent=RED)
 b.quote('NUNCA SE PARCHEAN SPRITES.',M,159,CW,30)
 b.para('No es una recomendación estética: es una regla de producción. Si falla la marcha, no se injertan piernas ni se desplaza un torso sobre un conjunto ajeno. Se rehace el personaje entero, incluyendo sus acciones de combate, con la misma identidad visual del reparto aprobado.',M,262,CW,12,17)
 j,fs=ALL[5,'sin']; t=cellgrid(b,[(n,p) for n,p in fs if n in [f'walk_{k}_D' for k in range(1,5)]],371,4,104)
 b.cap('Turista Borracho · las cuatro poses del banco aprobado V0.27, decodificadas sin redibujar.',M,t+6)
 b.image(ROOT/'60CENT_SPRITES_SINSANTS_V026.png',M,510,CW,160);b.cap('V0.26 descartada: el cambio de estilo y la mala marcha motivaron una nueva reconstrucción.',M,675)
 b.para('La aceptación del autor en juego manda. Una compilación correcta, una máscara bien empaquetada o cuatro PNG distintos no certifican una marcha natural. Contacto, paso, contacto opuesto y paso opuesto; proporción, anclaje y estilo.',M,714,CW,10.7,14);b.end()

def tech(b):
 b.start('Arquitectura / Z80','128K, no 128K de sprites','El motor trabaja con RAM paginada, atributos y dos pantallas físicas.')
 b.para('El programa se ejecuta en Z80. La pantalla normal ocupa el banco 5 y la alternativa el banco 7; el render compone el fotograma oculto y alterna la visualización por 0x7FFD. Los fondos se reconstruyen con tiles; la restauración de rectángulos permite borrar el actor anterior sin destruir el escenario.',M,157,CW,11,15)
 t=247;cols=[M,M+120,M+257,M+385];b.rect(M,t,CW,27,BLACK);[b.label(x,cols[j]+7,t+7,9,WHITE,'Bold') for j,x in enumerate(['Fase','Residente','Datos banco 2','Tiles'])]
 for i in range(1,6):
  p=SRC/f'FASE{i}';r=(p/'RESIDENT_8000.bin').stat().st_size;bn=(p/'bancos/BANK_2.bin').stat().st_size;tc=(p/'assets/street/TILES_8x8.bin').stat().st_size//8;y=t+27+(i-1)*30;b.rect(M,y,CW,29,LIGHT if i%2 else '#eee9df');
  for j,v in enumerate([str(i),f'{r:,} B'.replace(',','.'),f'{bn:,} B'.replace(',','.'),str(tc)]):b.label(v,cols[j]+7,y+7,11,INK,'Bold' if j==0 else 'Body')
 b.cap('Tamaños de archivos reales por carga. El banco 2 se vuelca en el residente; no es un banco adicional libre de 16 KiB.',M,431)
 t=b.heading('MÁSCARAS Y COMPRESIÓN',M,469);b.para('Los bancos fuente codifican filas lineales, MSB primero; las máscaras AND usan 1 para conservar fondo y 0 para opacidad. Composición: (fondo AND máscara) OR tinta. El constructor recorta filas vacías, comparte bloques idénticos y prepara desplazamientos de 0 y 4 píxeles. La fase 3 deja solo 8 bytes de margen de residente (límite B7A0).',M,t,CW,11,15)
 t=b.heading('MEMORIA DE CARGA',M,597);b.para('Extensión de 1.280 B en 7B00–7FFF. SCR de El Barrio comprimido sin pérdida en la primera carga; el resto de SCR se carga en la memoria de pantalla. Se conserva la imagen final independiente del motor de combate. Mapas de índices de 9 bits y filas compartidas.',M,t,CW,11,15);b.end()

def audio(b):
 b.start('Recursos / sonido','La banda sonora AY','Composiciones originales para el chip AY · percusión, bajo y motivo melódico.')
 b.para('IN DA HOOD fija el carácter hip hop del barrio. El resto de fases tiene su propio arreglo. Durante el desarrollo se alargaron los bucles y se suavizaron los sonidos agudos; no se debía convertir el ritmo en un pitido irritante. Los efectos de ruido y tono dan peso al combate.',M,157,CW,11.5,15)
 t=238;b.rect(M,t,CW,25,BLACK);b.label('PISTA / ARCHIVO HISTÓRICO',M+8,t+6,9,WHITE);b.label('DATOS AY',W-M-7,t+6,9,WHITE,'Bold','right')
 files=sorted((SRC/'BSO_AY').glob('[0-9][0-9]_*.bin'))
 for j,f in enumerate(files):
  y=t+25+j*30;bn=f.stat().st_size;dur=bn/11/50;b.rect(M,y,CW,29,LIGHT if j%2==0 else '#eee9df');b.label(f.stem.replace('_',' '),M+8,y+7,10,INK,'Bold');b.label(f'{bn//11} ticks · {dur:.2f} s',W-M-8,y+7,9.8,INK,'Body','right')
 b.cap('Duración del BIN fuente a 50 Hz; los jingles pueden usar menos ticks que el archivo completo (inicio: 32 ticks / 0,64 s). WAV incluidos: simulación aproximada, no grabaciones de AY real.',M,540)
 t=b.heading('IDENTIDAD SONORA',M,589);b.para('Golpes, patadas, saltos, desaparición Sinclair, explosión del patinete, recogida del pollo, ráfagas de UZI, láser, alarma de contraataque, confirmación y victoria. Los efectos comparten el canal C; la música preserva sus canales principales. No hay voces digitalizadas.',M,t,CW,11,15)
 b.para('Los nombres PUERTO_MAL y SANTS_SIN_SANTOS se mantienen en el archivo histórico aunque las fases se titularon finalmente PASEO MALÍSIMO y ESTACIÓN SINSANTS.',M,707,CW,10.5,14);b.end()

def disk(b):
 b.start('Arquitectura / fastloader','Un disco, cinco fases','Spectrum +3 · cargador Z80 directo al controlador uPD765 · DSK 720 KiB')
 b.fact(M,157,161,'80×2','Cilindros × caras');b.fact(M+177,157,161,'9','Sectores por pista');b.fact(M+354,157,CW-354,'46','Bloques de datos')
 t=b.heading('GEOMETRÍA Y OCUPACIÓN',M,252);b.para('Cada sector contiene 512 bytes. La capacidad de datos es 737.280 bytes; la imagen DSK estándar ocupa 778.496 bytes con cabeceras. Se usan 1.193 de los 1.440 sectores, incluidos boot y servicio. El TAP completo contiene 49 bloques y 605.289 bytes; el disco original de 180 KiB no basta.',M,t,CW,11,15)
 b.rect(M,350,CW,22,LIGHT);b.rect(M,350,CW*1193/1440,22,RED);b.label('82,8 % de sectores utilizados',M,378,10,RED,'Bold')
 t=b.heading('RUTA DE ARRANQUE',M,415)
 labels=['BOOT FE10','SERVICIO B900','CARGA DE SCR + BANCOS','TÍTULO / SIGUIENTE FASE']
 for j,s in enumerate(labels):
  y=t+j*40;b.rect(M,y,205,30,BLACK);b.label(s,M+102.5,y+7,10,WHITE,'Bold','center');
  if j<3:b.line(M+102.5,y+30,M+102.5,y+40,RED,2)
 b.para('Lee grupos de hasta 9 sectores, comprueba los estados, reintenta errores y apaga el motor durante el combate. El servicio se conserva a partir de 5B40, con trampolín en 5B00. El cargador no depende de un directorio +3DOS.',M+226,435,CW-226,11,15)
 b.para('El modelo FDC verificó las cuatro transiciones, 46 hashes, un CRC inyectado y la recuperación, además del final y vuelta al título. No se midió tiempo físico de carga ni se certificó el arranque ROM real. La celebración del autor se registra como aprobación de la edición; no como una medición de rendimiento.',M,625,CW,11,15);b.end()

def chronology(b):
 b.start('Memoria / evolución','Veintiocho revisiones','La primera versión que compila no es necesariamente la versión que se debe publicar.')
 entries=[('V0.1–0.6','Nace el beat’em up monocromo a partir del lenguaje visual de PUNKS DON’T DIE. Prototipos de 60, ANTISYSTEM y carga 128K.'),('V0.7–0.13','Doble búfer, separación, contraste, CENT BLOCK, marcha, Patinetero y nueva música. Varias correcciones de marcha fracasan.'),('V0.14–0.16','Revisión del reparto de las dos primeras fases, poses completas y título original con PULSA FUEGO.'),('V0.17–0.18','IA de marcha y retroceso, tolerancia del Patinetero y su explosión de tres poses. El combate gana naturalidad.'),('V0.19–0.21','Catedral, láser rojo, cambio a Paseo Malísimo, pollo Popeye y SCR oficiales de las cinco fases y final.'),('V0.22–0.24','Paseo de la Desgracia, jefes con guardia/contraataque y barra, Estación Sinsants y final integrado.'),('V0.25–0.27','Marchas de Sinsants rechazadas. La V0.27 recupera el lenguaje gráfico del juego y recibe el «AHORA» del autor.'),('V0.28','Director, berserkers, oleada adicional, UZI, equilibrio ANTISYSTEM y reinicio final; cargador directo de disco +3.'),('V1.0','Edición definitiva documental y de distribución: mismos binarios aprobados V0.28, fuentes, arte, pruebas y memoria.')]
 for j,(v,s) in enumerate(entries):
  y=156+j*67;b.rect(M,y,102,58,BLACK);b.label(v,M+51,y+19,13,YELLOW,'Heavy','center');b.para(s,M+118,y+6,CW-118,10.5,14)
 b.end()

def metaphysics(b):
 b.start('Memoria / conversación','La metafísica del desarrollo compartido','O dos señores con la voz rota debatiendo en La 2 a las cuatro de la mañana.',dark=True,accent=YELLOW)
 b.quote('«esto, todo esto, no existiría sin tí y sin mí, ojo».',M,164,CW,26)
 b.label('TONY C. WARE · CONVERSACIÓN DE MADRUGADA',M,253,9,CYAN,'Bold')
 t=286
 for s in [
 'La historia de 60 CENT no es únicamente la de un juego que ha pasado de una idea a una cinta y un disco. Es la historia de una conversación. Una intención humana, un repertorio de recuerdos, el humor de una ciudad y una forma muy concreta de entender el arcade encontraron una herramienta capaz de convertir propuestas en código, gráficos, sonido y pruebas.',
 'Tony aporta la dirección creativa: el mundo, las referencias, el tono, el criterio y el juicio final. ChatGPT aporta alternativas, materialización y trabajo técnico asistido. Las ideas rebotan entre ambos; el cerdo, el dragón trajeado, el pollo o la explosión del patinete no aparecen como elementos aislados, sino como consecuencias de ese intercambio.',
 'La transparencia es parte de la obra. Debe conservarse lo que funcionó y lo que salió mal: las láminas rechazadas, el defecto de marcha, las correcciones y el momento de aprobación. La IA no sustituye la decisión artística del autor, ni la compilación sustituye jugar. El valor de esta colaboración está en la intención, el diálogo y en que el resultado pueda abrirse, entenderse y reconstruirse.'
 ]:t=b.para(s,M,t,CW,11.6,16,'Serif',after=14)
 b.line(M,t+4,W-M,t+4,'#44444c');b.para('El moderador agradece nuestra presencia. Son las 4:47. A continuación, un documental sobre la reproducción del percebe en la costa gallega.',M,t+22,CW,13,18,'Italic',YELLOW);b.end()

def preservation(b):
 b.start('Memoria / preservación','Lo que se entrega','V1.0 es la edición aprobada, no una reescritura del programa.')
 t=b.heading('EDICIÓN REPRODUCIBLE',M,157);b.para('Los archivos TAP y DSK V1.0 se distribuyen byte a byte desde V0.28 y su fastloader. Los nombres internos de los fuentes y de los bloques conservan V0.28 para mantener la trazabilidad; no se cambió código ni se fingió una recompilación.',M,t,CW,11,15)
 items=[('JUEGO','TAP 605.289 B y DSK 778.496 B; fase 5 autónoma conservada como herramienta de prueba.'),('FUENTES','Proyecto completo V0.28, ensamblador, scripts Python, bancos, símbolos y pruebas.'),('ARTE','Carátula oficial del Tricéfalo, ilustración de carga, título, 5 SCR de fase, final, láminas, fotogramas, máscaras, mapas y tiles.'),('SONIDO','Nueve archivos AY fuente y WAV de referencia; fuente tipográfica CENT BLOCK.'),('DOCUMENTACIÓN','Atlas ilustrado, manual separado, historia, créditos, registro de versiones y verificaciones.')]
 for j,(a,s) in enumerate(items):
  y=252+j*60;b.label(a,M,y,10,RED,'Heavy');b.para(s,M+105,y,CW-105,10.5,14);b.line(M,y+49,W-M,y+49)
 b.heading('RECONSTRUCCIÓN',M,565);b.para('En la carpeta 60CENT_V0.28: bash COMPILAR_V028.sh; bash PROBAR_V028.sh. Para disco: python DSK_FASTLOADER/build_dsk.py y python DSK_FASTLOADER/test_dsk.py. Dependencias: Python 3, Pillow, NumPy; SciPy para importación de arte.',M,585,CW,10.5,14)
 b.para('El ZIP contiene un manifiesto SHA-256 de distribución. Los scripts de versiones históricas se conservan como documentación: no deben aplicarse de nuevo al banco definitivo. Los nombres históricos de los archivos no cambian los nombres oficiales del juego.',M,668,CW,10.5,14);b.end()

def validation(b):
 b.start('Memoria / pruebas','Lo comprobado y sus límites','No confundir pruebas funcionales con una partida completa ni con una certificación de hardware.')
 checks=[('1.220','Fotogramas de referencia de combate: 244 por fase, doble búfer y restauración frente al compositor independiente.'),('1.535','Archivos gráficos comparados con V0.27: intactos al introducir el director y la UZI.'),('49','Bloques TAP; cuatro transiciones verificadas mediante victorias forzadas y lecturas ROM simuladas.'),('46','Bloques DSK con hashes, modelo del FDC y reintento de CRC. 320 fotogramas de combate con servicio preservado.'),('250','Interrupciones de ilustración final (5 s nominales), fuego y reinicio por el soporte correspondiente.')]
 for j,(n,s) in enumerate(checks):
  y=156+j*92;b.label(n,M,y,31,RED,'Heavy');b.para(s,M+135,y+6,CW-135,11,15);b.line(M,y+79,W-M,y+79)
 b.heading('LÍMITES CONOCIDOS',M,629);b.para('Las pruebas conservadas son de un intérprete funcional de instrucciones Z80, no de un emulador ciclo a ciclo. No se han registrado aquí FPS, tiempos de carga medidos ni audio real. El autor probó y aprobó revisiones en juego; tras el fastloader declaró «HABEMUS PUTO JUEGO». Se adopta su decisión de publicar V1.0 sin inventar resultados adicionales.',M,650,CW,11,15);b.end()

def endpage(b):
 b.start('Epílogo / spoilers','Contra todo Dios… y he ganado.','El viaje termina donde empezó: el BAR LOS CUÑAOS.',dark=True,accent=YELLOW)
 b.image(next((SRC/'SCR_OFICIALES/FINAL').glob('*preview_x4.png')),M,159,CW,350);b.cap('SCR final oficial, 6.912 bytes. Imagen íntegra durante cinco segundos nominales antes del rótulo.',M,516)
 b.para('No era necesario inventar otro jefe. RODAS LIAS quedó fuera para poder dedicar el trabajo al combate y a la experiencia global. La aventura termina al derrotar al Pigterventor; el héroe se toma una cerveza. El disco regresa al título y la cinta solicita rebobinar.',M,550,CW,12,16,'Serif')
 b.quote('HABEMUS PUTO JUEGO.',M,670,CW,25);b.label('12 DE DICIEMBRE DE 2026 · TONY C. WARE',M,736,10,CYAN,'Bold');b.end()

# Full illustrated book.
b=Book(OUT/'60CENT_V1.0_ATLAS_SUPREMO.pdf');b.cover()
b.start('Edición / créditos','Una obra, una conversación','60 CENT: CONTRA TODO DIOS · ZX Spectrum 128K · edición V1.0 · diciembre de 2026')
b.image(SRC/'FASE1/TITULO_PREVIEW.png',M,157,245,184);b.label('DIRECCIÓN CREATIVA',M+262,160,11,RED,'Heavy');b.para('Tony C. Ware (Antonio Cuesta). Historia, humor, criterios gráficos, pruebas de juego y aprobación final.',M+262,181,CW-262,11,15);b.label('COLABORACIÓN CREATIVA Y TÉCNICA',M+262,251,10.5,RED,'Heavy');b.para('ChatGPT: asistencia de diseño, programación, ilustraciones, música, conversiones, pruebas y documentación.',M+262,272,CW-262,11,15)
b.cap('Pantalla de título oficial reconstruida en ZX Spectrum.',M,348,245)
b.heading('ÍNDICE DE LECTURA',M,385)
for i,(name,pg) in enumerate([('Historia oficial',3),('Instrucciones, combate y recursos',4),('Recorrido y cinco capítulos',9),('Atlas de personajes y máscaras',20),('Atlas de tiles, mapas e interfaz',29),('Dirección de arte y regla de oro',35),('Arquitectura, AY y fastloader',38),('Memoria, metafísica y preservación',41),('Epílogo',45)]):
 y=410+i*31;b.label(name,M,y,11.5,INK,'Bold');b.label(f'{pg:02d}',W-M,y,11.5,RED,'Heavy','right');b.line(M,y+23,W-M,y+23)
b.para('Carátula: Tricéfalo, edición aprobada por el autor. Personajes y ciudad pertenecen al universo ficticio y satírico del juego. Referencias culturales y nombres evocadores son parte de su humor; no implican colaboración de terceros.',M,711,CW,10,14);b.end()
story(b);controls(b);loading(b);combat(b);items(b);anti(b);route(b)
for i in range(1,6):phase_open(b,i);phase_rooms(b,i)
hero_atlas(b,'D');hero_atlas(b,'I');native_pages(b)
for i in range(1,6):tiles_atlas(b,i)
font_atlas(b);visual_essay(b);illustrations(b);gold(b);tech(b);audio(b);disk(b);chronology(b);metaphysics(b);preservation(b);validation(b);endpage(b);b.close();print('ATLAS PAGES',b.pages)
# Pocket instructions. 6 pages with spoiler-free controls.
m=Book(OUT/'60CENT_V1.0_INSTRUCCIONES.pdf',manual=True);m.cover();story(m);controls(m);loading(m);combat(m);items(m);anti(m);m.close()
# Package authoritative binary + original project + documentation, no mutation of game.
for src,name in [(SRC/'FASE1/60CENT_MULTICARGA_V0.28.tap','60CENT_CONTRA_TODO_DIOS_V1.0.tap'),(SRC/'DSK_FASTLOADER/60CENT_V0.28_FASTLOADER_720K.dsk','60CENT_CONTRA_TODO_DIOS_V1.0_FASTLOADER_720K.dsk')]:shutil.copy2(src,OUT/name)
shutil.copy2(cover,OUT/'60CENT_V1.0_CARATULA_OFICIAL.png')
