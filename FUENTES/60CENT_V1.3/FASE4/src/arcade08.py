"""Original CENT BLOCK 5x7 pixel font and compact AY arrangements (50 Hz, 4 ticks per row)."""
from PIL import Image,ImageDraw
# 5x7 custom glyphs, condensed/angular capitals with slanted upper rows
G={
'A':'0E11111F111111','B':'1E111E1111111E','C':'0F10101010100F','D':'1E11111111111E','E':'1F10101E10101F','F':'1F10101E101010','G':'0F10101711110F','H':'1111111F111111','I':'1F04040404041F','J':'0702020212120C','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11191915131311','O':'0E11111111110E','P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211','S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E','V':'11111111110A04','W':'11111115151B11','X':'11110A040A1111','Y':'11110A04040404','Z':'1F01020408101F',
'0':'0E13151515190E','1':'040C040404041F','2':'0E11010204081F','3':'1E01010E01011E','4':'02060A121F0202','5':'1F10101E01011E','6':'0E10101E11110E','7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01010E',':':'00040400040400','!':'04040404040004','@':'04000404040404','-':'0000001F000000','.':'00000000000C0C','/':'01010204081010','?':'0E110102040004',' ':'00000000000000','+':'0004041F040400','*':'00150E1F0E1500','=':'00001F001F0000','_':'0000000000001F'}
def font():
 out=bytearray()
 for i in range(32,96):
  rows=bytes.fromhex(G.get(chr(i),G['?']));out.extend((0,));out.extend((((v<<1)|v)<<(2 if j<3 else 1)) for j,v in enumerate(rows))
 return bytes(out)
def decor(phase):
 rows=([0x46,0x45,0x47,0x46,0x45,0x46,0x47,0x47] if phase==1 else [0x45,0x46,0x45,0x43,0x43,0x45,0x46,0x47]);out=[]
 for st in range(4):
  a=rows.copy()
  if phase==1 and st==1:a[6:8]=[0x46,0x46]
  if phase==1 and st==2:a[6:8]=[0x42,0x42]
  if phase==2 and st==3:a[4:8]=[0x43,0x43,0x43,0x43]
  if phase==3:a=[0x46,0x43,0x45,0x46,0x45,0x43,0x46,0x47] if st!=2 else [0x46,0x45,0x43,0x46,0x43,0x45,0x46,0x47]
  out.extend(a)
 return bytes(out)
def period(n):return round(1773400/(16*440*2**((n-69)/12)))
def music(phase,mode):
 # distinct four-bar original hip-hop bass and melodic phrases; drum C uses noise on snare/hats.
 bass1=[36,36,None,39,36,None,43,None,34,34,None,41,34,None,39,None]
 bass2=[38,None,38,45,41,None,43,41,36,None,36,43,39,None,41,36]
 lead1=[None,72,None,70,None,67,None,None,65,None,67,None,63,None,None,None]
 lead2=[74,None,77,None,81,None,77,None,72,None,75,None,79,None,75,None]
 if mode=='game':
  bass,lead={1:(bass1,lead1),2:(bass2,lead2),3:([31,None,31,34,31,None,37,34,30,None,30,36,29,None,34,None],[67,None,70,None,73,None,70,67,66,None,69,None,72,None,66,None]),4:([40,None,40,47,45,None,43,47,38,None,45,38,43,45,None,47],[76,None,79,None,83,81,None,79,74,None,77,None,81,None,79,None]),5:([28,28,None,35,28,31,None,38,26,26,None,33,26,29,None,35],[64,None,71,64,None,67,None,70,62,None,69,62,None,65,None,68])}[phase];N=56
 else:
  bass={'title':[36,36,39,43,36,43,36,36,None,None,None,None],'over':[43,41,39,38,36,34,31,29,None,None,None,None],'win':[36,39,43,48,46,48,51,48,48,None,None,None]}[mode];lead={'title':[72,72,75,79,None,79,72,84,None,None,None,None],'over':[72,70,67,65,63,60,58,55,None,None,None,None],'win':[72,75,79,84,82,84,87,84,84,None,None,None]}[mode];N=12
 out=bytearray()
 for i in range(N):
  st=(i*4//7)%len(bass) if mode=='game' else i;sub=(i*4)%7 if mode=='game' else 0;b=bass[st];l=lead[st];pa=period(b or 36);pb=period(l or 67)
  kick=(st%8 in (0,3,6) and sub<4) if mode=='game' else i in (0,3,6);snare=(st%8 in (2,6) and sub<4) if mode=='game' else i in (2,5,7);hat=mode=='game' and st%2==1 and sub<4;pc=180 if kick else 280;noise=4 if snare else 13 if hat else 20;mix=0x1c if snare or hat else 0x38;vc=13 if kick else 10 if snare else 5 if hat else 0
  out.extend([pa&255,pa>>8,pb&255,pb>>8,pc&255,pc>>8,noise,mix,(11 if sub<4 else 8) if b is not None else 0,(7 if sub<4 else 4) if l is not None else 0,vc])
 return bytes(out)
