import zlib,struct
def read(path):
    d=open(path,'rb').read(); p=8; idat=b''
    while p<len(d):
        n,t=struct.unpack('>I4s',d[p:p+8]); c=d[p+8:p+8+n]; p+=12+n
        if t==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB',c[:10])
        if t==b'IDAT': idat+=c
    assert ct==6 and bd==8
    raw=zlib.decompress(idat); bpp=4; rows=[]; prev=bytearray(w*bpp); i=0
    for y in range(h):
        f=raw[i]; line=bytearray(raw[i+1:i+1+w*bpp]); i+=1+w*bpp
        for x in range(len(line)):
            a=line[x-bpp] if x>=bpp else 0; b=prev[x]; c2=prev[x-bpp] if x>=bpp else 0
            if f==1: line[x]=(line[x]+a)&255
            elif f==2: line[x]=(line[x]+b)&255
            elif f==3: line[x]=(line[x]+(a+b)//2)&255
            elif f==4:
                pp=a+b-c2; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c2)
                line[x]=(line[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c2))&255
        rows.append(line); prev=line
    return w,h,rows
def write(path,w,h,rows):
    def ch(t,c): return struct.pack('>I',len(c))+t+c+struct.pack('>I',zlib.crc32(t+c)&0xffffffff)
    raw=b''.join(b'\x00'+bytes(r) for r in rows)
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b''))
