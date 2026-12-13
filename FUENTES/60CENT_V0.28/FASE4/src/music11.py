"""Original AY arrangements. 24 bars, 32 rows/bar, 4 IRQ ticks/row (61.44 s).
Compact per-channel dictionaries and ordered bars; all data stays in fixed RAM.
"""
import struct
from arcade08 import period
ORDER=[0,1,0,2,3,4,3,5,0,1,2,1,6,7,6,5,3,4,5,4,0,2,1,7]
# Four independent motifs per phase; answer phrases and hook in bars 4–7.
# 8 eighth notes per bar. None denotes a rest. Bass and lead independently articulated.
KEYS={1: (36,[0,-4,-5,-2],[12,15,19,17,15,10,12, None]),2:(38,[0,3,-2,5],[19,17,15,12,15,19,22,None]),3:(33,[0,-1,-5,-3],[12,15,18,17,15,13,12,None]),4:(40,[0,-2,-5,-3],[19,16,14,12,14,16,21,None]),5:(28,[0,3,-2,-5],[19,15,12,17,19,22,17,None])}
def tone(note,vol):
 p=period(note) if note is not None else 1
 return bytes((p&255,p>>8,vol if note is not None else 0))
def bar(ph,k):
 root,changes,hook=KEYS[ph];r=root+changes[k%4];
 bass=[r,r,None,r+7,r+12,r+(4 if k%4 in (1,3) else 3),r,None] if k%2==0 else [r,None,r+12,r+7,r,r+(4 if k%4 in (1,3) else 3),None,r+7]
 # melodic minor motifs, hook/answer/bridge, high enough to sit over bass
 shift=[0,0,0,-2,0,3,-5,0][k]
 notes=[None if n is None else root+12+n+shift for n in hook]
 if k in (1,5):notes=notes[2:]+notes[:2]
 if k==2:notes=[notes[0],None,notes[2],notes[3],notes[4],notes[5],notes[6],notes[0]]
 if k==3:notes=[notes[4],notes[3],notes[2],None,notes[1],notes[4],notes[6],None]
 if k==6:notes=[notes[0],None,notes[3],None,notes[5],None,notes[6],None]
 if k==7:notes=[notes[2],notes[1],notes[4],notes[5],notes[6],notes[4],notes[0],None]
 out=[]
 for i in range(32):
  st=i//4;sub=i%4;bn=bass[st];ln=notes[st]
  # syncopated bass release, staccato lead pluck with softer tail
  a=tone(bn,[12,10,9,0][sub]);b=tone(ln,([9,7,5,0] if st%2==0 else [9,7,5,3])[sub]);
  if k in (3,7) and st in (3,7) and sub==3:b=tone(root+24,6)
  if k in (4,5) and st in (1,5) and sub==2:b=tone((ln or root+24)-12,6)
  # pitched kick sweep; noise snare on 2 and 4, closed/open hats and ghost notes
  if i%16 in (0,10) or (k%2 and i%16==6):p,no,mix,v=900,12,0x38,13
  elif (i-1)%16 in (0,10) or (k%2 and (i-1)%16==6):p,no,mix,v=1500,12,0x38,8
  elif i%16==8:p,no,mix,v=1,12,0x1c,11
  elif i%16==9:p,no,mix,v=1,14,0x1c,7
  elif i%4==2:p,no,mix,v=1,20,0x1c,4
  elif i%8==7:p,no,mix,v=1,24,0x1c,3
  else:p,no,mix,v=1,16,0x38,0
  out.append(a[:2]+b[:2]+bytes((p&255,p>>8,no,mix,a[2],b[2],v)))
 return out
def jingle(mode):
 if mode=='start':
  # Eight rows (640 ms), original low/mid-register confirmation chord.
  rows=[]
  for i in range(32):
   if i<6:
    a=tone([36,36,43,43,48,48][i],[11,7,10,7,10,5][i]);b=tone([60,60,67,67,72,72][i],[9,5,8,5,8,4][i]);v=8 if i in (0,4) else 0
   else:a=tone(None,0);b=tone(None,0);v=0
   rows.append(a[:2]+b[:2]+bytes((0x84,3,16,0x38,a[2],b[2],v)))
  return rows
 roots={'title':[36,36,39,43,36,43,48,48],'over':[43,41,39,38,36,34,31,29],'win':[36,39,43,48,46,48,51,48]}[mode]
 leads={'title':[72,75,79,77,75,79,84,84],'over':[79,77,75,74,72,70,67,65],'win':[72,75,79,84,82,84,87,84]}[mode]
 rows=[]
 for i in range(32):
  st=i//4;sub=i%4;v=0 if i>=30 else [12,10,8,4][sub];a=tone(roots[st],v);b=tone(leads[st]-12,max(0,v-4) if v else 0);p,no,mix,c=(900,12,0x38,12) if sub==0 and i<28 else (1,16,0x1c,5) if sub==2 and st%2 and i<28 else (1,16,0x38,0);rows.append(a[:2]+b[:2]+bytes((p&255,p>>8,no,mix,a[2],b[2],c)))
 return rows
def music(ph,mode):
 if mode=='game':return b''.join(r for i in ORDER for r in bar(ph,i))
 return b''.join(jingle(mode))
def pack(ph,base=0xa200):
 tones=[];drums=[];bars=[]
 def idx(arr,v):
  if v not in arr:arr.append(v)
  return arr.index(v)
 for rows in [bar(ph,k) for k in range(8)]+[jingle(m) for m in ('title','over','win','start')]:
  enc=bytearray()
  for r in rows:
   enc.extend((idx(tones,r[:2]+r[8:9]+b'\0'),idx(tones,r[2:4]+r[9:10]+b'\0'),idx(drums,r[4:8]+r[10:11]+b'\0'*3)))
  bars.append(bytes(enc))
 assert len(tones)<256 and len(drums)<256
 data=bytearray();symbols={}
 def add(n,b):symbols[n]=base+len(data);data.extend(b)
 add('tone_table',b''.join(tones));add('drum_table',b''.join(drums));ptr=[]
 for i,b in enumerate(bars):ptr.append(base+len(data));data.extend(b)
 for m,order in [('game',ORDER),('title',[8]),('over',[9]),('win',[10]),('start',[11])]:add('song_'+m,b''.join(struct.pack('<H',ptr[i]) for i in order)+b'\0\0')
 return bytes(data),symbols
if __name__=='__main__':
 for p in (1,2):print(p,len(pack(p)[0]))
