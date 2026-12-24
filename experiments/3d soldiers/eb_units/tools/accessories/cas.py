"""Reads a Rome Total War .cas unit model: bones, meshes, bone ids, texture coordinates."""
import os
import struct,re
class M: pass
def load(path):
    b=open(path,'rb').read()
    U=lambda f,o: struct.unpack_from('<'+f,b,o)
    names=[];end=0
    i=b.index(b'Scene Root\0')-4
    n_b=U('H',50)[0]
    for m in re.finditer(rb'(bone_\w+|Scene Root)\0',b):
        if len(names)<n_b and U('I',m.start()-4)[0]==len(m[0]): names.append(m[1].decode());end=m.end()
    par=U('%di'%n_b,52)
    # find table: Scene Root zeros then pelvis; default offset 25
    res=[];tab=None
    first=None
    def mesh(p):
        L=U('I',p)[0]
        if not 1<L<80: return None
        nm=b[p+4:p+4+L]
        if nm[-1:]!=b'\0' or not all(32<=c<127 for c in nm[:-1]): return None
        q=p+4+L; rigid=U('I',q+5)[0]
        if U('I',q)[0]!=1: return None
        if rigid==1: bone=U('I',q+10)[0]; q+=42
        elif rigid==0: bone=None; q+=33
        else: return None
        nv,nf,f1,f2=U('HHBB',q); q+=6
        if not nv or not nf: return None
        o=M();o.name=nm[:-1].decode()
        if bone is None: o.b=list(U('%dI'%nv,q)); q+=4*nv
        else: o.b=[bone]*nv
        o.rigid=bone
        if max(o.b)>=n_b: return None
        v=U('%df'%(3*nv),q);q+=12*nv
        o.n=U('%df'%(3*nv),q);q+=12*nv
        f=U('%dH'%(3*nf),q);q+=6*nf
        o.f=[f[k:k+3] for k in range(0,len(f),3)]
        if max(f)>=nv: return None
        o.tex=U('I',q)[0];q+=4
        uv=U('%df'%(2*nv),q);q+=8*nv
        o.uv=[uv[k:k+2] for k in range(0,len(uv),2)]
        if f2: q+=4*nv
        q+=4
        o.v=[v[k:k+3] for k in range(0,len(v),3)]
        return o,q
    for p in range(end+20,min(len(b)-60,end+400000)):
        try: r=mesh(p)
        except struct.error: r=None
        except IndexError: r=None
        if r: first=p;break
    if first is None: raise ValueError('no mesh')
    p=first
    while True:
        try:r=mesh(p)
        except (struct.error,IndexError): r=None
        if not r:
            try:r=mesh(p+18)
            except (struct.error,IndexError): r=None
        if not r: break
        res.append(r[0]);p=r[1]
    m=M();m.names=names;m.par=par;m.meshes=res;m.tail=len(b)-p;m.gap=first-end;m.nb=n_b
    ok=lambda t: all(all(abs(x)<2 for x in r) for r in t) and abs(t[7][1])>.1 and abs(t[2][0]-.095)<.05
    m.t=None
    for T in [first-12-12*n_b,end+25]+list(range(first-12*n_b-4,end-1,-1)):
        t=[U('3f',T+12*k) for k in range(n_b)]
        if ok(t): m.t=t;break
    if m.t is None: raise ValueError('no bone table')
    w=[]
    for k in range(n_b):
        a=(0,0,0) if k==0 else w[par[k]]
        w.append(tuple(a[j]+m.t[k][j] for j in range(3)))
    m.w=w
    t=re.findall(rb'([\w \-&.\\]+\.(?:tga|psd|dds)[\w.]*)',b[p:],re.I);m.texs=[x.decode() for x in t]
    for o in res: o.p=[tuple(o.v[k][j]+w[o.b[k]][j] for j in range(3)) for k in range(len(o.v))]
    return m
