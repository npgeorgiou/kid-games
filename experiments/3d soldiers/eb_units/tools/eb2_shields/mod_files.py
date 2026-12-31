import struct,re,os,io,sys
import numpy as np, cv2
from PIL import Image
D=os.environ['EB2_DATA'].rstrip('/')+'/'            # the mod's data folder
def mesh(path):
    """All groups (name, variant, triangles) with vertex positions, uvs."""
    d=open(path,'rb').read();G=[];pos=0
    end=d.find(b'bone_pelvis')
    for m in re.finditer(rb'[A-Za-z][\x20-\x7e]{2,60}',d[:end]):
        o=m.start()-4
        if o<pos or o<0:continue
        l,=struct.unpack_from('<I',d,o)
        if not 3<=l<=len(m[0]):continue
        a=d[o+4:o+4+l];q=o+4+l;l2,=struct.unpack_from('<I',d,q)
        if l2>80:continue
        c=d[q+4:q+4+l2];q+=4+l2
        if any(x<32 or x>126 for x in c):continue
        first=not G and d[q:q+2]==b'\0\0'
        if first:q+=2
        n,=struct.unpack_from('<I',d,q);q+=4
        if first:q+=2
        if not 0<n<60000 or q+n*6>len(d):continue
        G.append((a.decode(),c.decode(),np.frombuffer(d,'<u2',n*3,q).reshape(-1,3).astype(int)));pos=q+n*6
    N=int(max(g[2].max() for g in G))+1
    # vertex streams: count, then the data; the count comes back before each stream
    best=None
    for nv in range(N,N+400):
        p=struct.pack('<I',nv);L=[];o=pos+30
        while (o:=d.find(p,o))>0:L.append(o);o+=(1,8*nv,8*nv,12*nv,4*nv)[min(len(L)-1,4)]
        if len(L)>400:continue
        S=[(a,b-a-4) for a in L for b in L if b>a]
        uv=[a for a,s in S if 8*nv<=s<8*nv+64]; po=[a for a,s in S if 12*nv<=s<12*nv+64]
        if uv and po:best=(nv,uv,po);break
    if not best:raise ValueError('streams')
    nv,uv,po=best
    f=lambda o,k:np.frombuffer(d,'<f4',nv*k,o+4).reshape(-1,k).astype(float)
    U=next((u for u in (f(o,2) for o in uv) if np.isfinite(u).all() and abs(u).max()<50),None)
    P=next((u for u in (f(o,3) for o in po) if np.isfinite(u).all() and abs(u).max()<50),None)
    if U is None or P is None:raise ValueError('data')
    return G,P,U
def texture(p):
    b=open(p,'rb').read();return Image.open(io.BytesIO(b[b.find(b'DDS '):])).convert('RGBA')
