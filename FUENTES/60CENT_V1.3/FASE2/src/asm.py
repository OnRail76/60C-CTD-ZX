"""Small explicit Z80 opcode assembler. Addresses are resolved at finish."""
import struct
class Asm:
 def __init__(s,base=0x8000):s.base=base;s.b=bytearray();s.labels={};s.fix=[]
 def emit(s,*a):s.b.extend(a)
 def label(s,n):assert n not in s.labels,n;s.labels[n]=s.base+len(s.b)
 def word(s,x):
  if isinstance(x,str):s.fix.append((len(s.b),x));x=0
  s.b.extend(struct.pack('<H',x))
 def op(s,o,x):s.emit(o);s.word(x)
 def jp(s,l,c=0xc3):s.op(c,l)
 def call(s,l,c=0xcd):s.op(c,l)
 def lda(s,l):s.op(0x3a,l)
 def sta(s,l):s.op(0x32,l)
 def hl(s,l):s.op(0x21,l)
 def de(s,l):s.op(0x11,l)
 def bc(s,l):s.op(0x01,l)
 def ix(s,l):s.emit(0xdd,0x21);s.word(l)
 def ldh(s,l):s.op(0x2a,l)
 def sth(s,l):s.op(0x22,l)
 def set(s,l,v):s.emit(0x3e,v);s.sta(l)
 def data(s,x):s.b.extend(x)
 def finish(s):
  for p,l in s.fix:struct.pack_into('<H',s.b,p,s.labels[l])
  return bytes(s.b)
