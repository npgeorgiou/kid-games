"""Runs on his PC in the desktop app's shell, with mods/ebii mounted at ~/mnt/ebii: python3 extract.py 0:1000 <out.pkl>. Every lod0 mesh of the foot and horse units; keeps helmet, shield, torc, wielded-weapon, scabbard and quiver groups (each variant one piece), the first variant of the body groups (for scale.py) and every variant of the head groups (helmets built into a head: heads.py)."""
import struct,re,os,sys,pickle
import numpy as np
D=os.path.expanduser('~/mnt/ebii/data/')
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

K=[('helmet',r'^(helmets?|helms?|hats?|headgear|headwear)$'),('shield',r'^(shield0?|shields|shieldpassive0|shieldactive0|backshield)$'),('torc',r'^(torcs?|torques?)$'),('weapon',r'^(primaryactive0?|prmaryactive0|secondaryactive0)$'),('scabbard',r'^(scabbards?|scabard|sheaths?)$'),('quiver',r'^(quivers?|scabquiver)$')]
BODY=r'^(body|bodies|arms|legs|torso|heads?|feet|foot|hands?|limbs|calves|pants&arms)$'
BAD=r'hand?le|hanle|strap|belt|grip|baldric|boss|back ?side|sh_back|aspis_back|_inv$|^inv'
out={};bad=[]
L=sorted(os.path.join(r,f)[len(D):].replace(os.sep,'/') for r,_,x in os.walk(D+'unit_models/_units') for f in x if f.lower().endswith('lod0.mesh'))
a,b=map(int,sys.argv[1].split(':'))
for m in L[a:b]:
    try:G,P,U=mesh(D+m)
    except Exception as e:bad.append((m,repr(e)));continue
    it=[];seen=set();bd=[];hd=[]
    for a,c,T in G:
        al=a.lower();k=next((k for k,r in K if re.match(r,al)),None)
        if k and len(T)>=4 and not re.search(BAD,c.lower()):
            v=np.unique(T);r=np.searchsorted(v,T)
            it.append(dict(group=a,variant=c,kind=k,P=P[v].astype(np.float32),F=r.astype(np.int32),U=U[v].astype(np.float32)))
        if re.match(BODY,al) and (al,) not in seen:
            seen.add((al,));v=np.unique(T);bd.append((a,c,P[v].astype(np.float32)))
        if re.match(r'^heads?$',al) and len(T)>=4:
            v=np.unique(T);hd.append(dict(group=a,variant=c,P=P[v].astype(np.float32),F=np.searchsorted(v,T).astype(np.int32),U=U[v].astype(np.float32)))
    out[m]=dict(items=it,body=bd,heads=hd)
pickle.dump(dict(out=out,bad=bad),open(sys.argv[2],'wb'))
print(len(out),'meshes',sum(len(x['items']) for x in out.values()),'items',len(bad),'failed',bad[:5])
