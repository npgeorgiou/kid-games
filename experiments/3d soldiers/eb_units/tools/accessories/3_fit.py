"""Step 3: moves worn pieces out of the base body's skin."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,pickle,json,numpy as np
from mathutils import Vector;from mathutils.bvhtree import BVHTree
R=json.load(open(os.environ['ACC_WORK']+'/ref.json'))['BASE BODY.001'];T=[(p[0],p[i],p[i+1]) for p in R['polys'] for i in range(1,len(p)-1)]
V=[Vector(v) for v in R['v']];bv=BVHTree.FromPolygons(V,T)
def sd(p):
    q,n,_,d=bv.find_nearest(Vector(p));
    # inside test by ray parity
    c=0;o=Vector(p);dr=Vector((.0137,.021,1)).normalized()
    while True:
        h,_,_,dd=bv.ray_cast(o,dr)
        if h is None: break
        c+=1;o=h+dr*1e-4
        if c>20: break
    return (-d if c%2 else d),np.array(q),np.array(n)
SAMP=[]
for a,b,c in T:
    A,B,C=V[a],V[b],V[c];n=(B-A).cross(C-A)
    if n.length<1e-9: continue
    n.normalize();k=max(2,int(max((B-A).length,(C-A).length,(C-B).length)/.03))
    if sd((A+B+C)/3+n*.002)[0]<0: n=-n
    for i in range(k+1):
        for j in range(k+1-i): SAMP.append((A+(B-A)*(i/k)+(C-A)*(j/k),n))
print('samples',len(SAMP))
O=pickle.load(open(os.environ['ACC_WORK']+'/out.pkl','rb'))
for o in O:
    if 'mode' not in o or o['cat']=='hair' and False: continue
    P=o['P']
    if o['mode']=='stiff':
        # slide whole piece away from the body axis until the deepest point is clear
        for _ in range(6):
            s=[sd(p) for p in P];m=min(range(len(s)),key=lambda k:s[k][0])
            if s[m][0]>-.004: break
            q=s[m][1]-P[m];l=np.linalg.norm(q);P=P+q/l*(l+.01)*[1,1,.0]
        o['P']=P
    else:
        gap=.014 if o['cat'] in('helmet','belt','skirt','strap') else .018 if o['cat']=='shoulder armour' else .010
        if o['cat'] in('cloak',): gap=.03
        N=P.copy()
        for k,p in enumerate(P):
            s,q,n=sd(p)
            if s<gap:
                d=(q-p) if s<0 else (p-q);l=np.linalg.norm(d);d=d/l if l>1e-5 else n
                N[k]=q+d*gap
        o['P']=N
        if o['cat']=='cloak' or o['cat']=='hair': continue
        P0=o['P'].copy();LIM=.05
        for it in range(10):
            g=BVHTree.FromPolygons([Vector(v) for v in o['P']],[tuple(map(int,f)) for f in o['F']]);mv=np.zeros_like(o['P']);any_=0
            for sp,sn in SAMP:
                h,hn,fi,dd=g.ray_cast(sp+sn*.0005,-sn,.045)
                if h is None or abs(hn.dot(sn))<.5: continue
                tri=o['P'][o['F'][fi]]
                any_+=1
                for v in o['F'][fi]:
                    d=np.array(sn)*(dd*.6+.003)
                    if np.linalg.norm(d)>np.linalg.norm(mv[v]): mv[v]=d
            if not any_: break
            t=o['P']+mv-P0;l=np.linalg.norm(t,axis=1,keepdims=True);o['P']=P0+t*np.minimum(1,LIM/np.maximum(l,1e-9))
pickle.dump(O,open(os.environ['ACC_WORK']+'/out2.pkl','wb'))
