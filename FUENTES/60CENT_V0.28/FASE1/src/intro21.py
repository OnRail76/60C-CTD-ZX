"""Small LZ stream: 1..63 literal bytes; 64..127 runs; 128..255 length 3..130 + negative offset LE; 0 EOF."""
from collections import defaultdict

def pack_intro(data):
    seen=defaultdict(list); out=bytearray(); literals=bytearray(); i=0
    def flush():
        if literals: out.append(len(literals));out.extend(literals);literals.clear()
    while i<len(data):
        best=0; pos=0; key=data[i:i+3]
        if len(key)==3:
            for j in reversed(seen[key]):
                k=3
                while k<min(130,len(data)-i) and data[j+k]==data[i+k]:k+=1
                if k>best:best=k;pos=j
                if k==130:break
        run=1
        while run<min(66,len(data)-i) and data[i+run]==data[i]:run+=1
        if run>=3 and run>=best-1:
            flush();out.extend((64+run-3,data[i]));n=run
        elif best>=4:
            flush();out.append(128+best-3);out.extend(((pos-i)&65535).to_bytes(2,'little'));n=best
        else:
            literals.append(data[i]);n=1
            if len(literals)==63:flush()
        for j in range(i,i+n):seen[data[j:j+3]].append(j)
        i+=n
    flush();out.append(0);return bytes(out)
