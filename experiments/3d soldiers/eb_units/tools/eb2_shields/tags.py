"""First guess of every traced shield's tags (words of symbols/shield_tags.txt) -> guess.pkl; its border is measured along the edge and named by the pattern of borders.py that fits it best."""
import sys,os,json,lzma,math,pickle
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','symbols'))
import numpy as np,cv2,shapely
from shapely import affinity
from shapely.geometry import LinearRing,MultiLineString,Point,Polygon
from shapely.ops import unary_union
import borders,shield_parts
SH=json.loads(lzma.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'traces.json.xz')).read());BY={s['id']:s for s in SH}
def ringsof(s):
    out=[]
    for p,d in s['d']:q=np.vstack([p,np.array(p)+np.cumsum(np.array(d).reshape(-1,2),0)]);out.append(q)
    return out
def geom(s):
    """Even-odd area of the outlines, the shield 100 high, its middle at 0,0."""
    g=Polygon()
    R=[Polygon((q-[s['w']/2,500])/10).buffer(0) for q in ringsof(s) if len(q)>3];R.sort(key=lambda p:-p.area)
    for p in R:g=g.symmetric_difference(p)
    w=s['w']/20;keep=[];off=[]                                                              # without the boss's nails and the crumbs of its edge
    for p in shield_parts.polys(g.buffer(0)):
        x0,y0,x1,y1=p.bounds;sx,sy=(x1-x0)/2/w,(y1-y0)/100;x,y=(x0+x1)/2/w,(y0+y1)/100;r=math.hypot(x,y)
        if max(sx,sy)<.05 and abs(x)<.07 and .12<abs(y)<.62 or r<.3 and (sx<.2 and sy<.045 or sy<.2 and sx<.045 or max(sx,sy)<.09) or p.area<.25:off.append(p);continue
        keep.append(p)
    if keep and off and any(p.distance(Point(0,0))<5 for p in keep):keep+=[p for p in off if p.area>.6]        # no boss: the middle is painted
    return unary_union(keep) if keep else Polygon()
def raster(s):
    if 'im' not in s:
        g=geom(s);s['g']=g;im=np.zeros((1000,s['w']+1),np.uint8);f=lambda c:((np.array(c.coords)*10+[s['w']/2,500])*8).round().astype(np.int32)
        for p in shield_parts.polys(g):cv2.fillPoly(im,[f(c) for c in (p.exterior,*p.interiors)],1,8,3)
        s['im']=im
    return s['im']
def raster0(s):
    im=np.zeros((1000,s['w']+1),np.uint8);cv2.fillPoly(im,[q.astype(np.int32) for q in ringsof(s)],1);return im
def unroll(im,w):
    """Rows: radius 1 to .3 (steps of .0025), columns: equal steps along the shield's real edge."""
    t=np.linspace(0,2*np.pi,7201);p=np.stack([w/2*np.sin(t),-500*np.cos(t)],1);l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=1440;a=np.interp(np.arange(n)/n*l[-1],l,t);r=np.arange(1,.3,-.0025)[:,None]
    X=w/2+r*w/2*np.sin(a);Y=500-r*500*np.cos(a);return cv2.remap(im.astype(np.float32),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR)>.5,l[-1]/10
CACHE={}
def tile(kind,a,h,L,turned):
    k=(kind,round(a,2),h,L,turned)
    if k not in CACHE:
        g=borders.KINDS[kind][1](a*20,20.).g;im=np.zeros((h,L),np.uint8);u=a*20
        for i in range(-2,3):
            for p in getattr(g,'geoms',[g]):
                if p.geom_type!='Polygon':continue
                f=lambda c:(np.array(c)+[i*u,0])*[L/u,h/20]
                m=np.zeros_like(im);cv2.fillPoly(m,[(f(c.coords)*16).round().astype(np.int32) for c in (p.exterior,*p.interiors)],1,4 if 0 else 8,4);im|=m
        CACHE[k]=im[::-1] if turned else im
    return CACHE[k]
def row_kind(b,h,per):
    """The pattern of borders.py that lies best on a row (b: its ink, unrolled), and how well."""
    n=b.shape[1];best=(0,None)
    s=b.sum(0)-b.sum(0).mean();F=abs(np.fft.rfft(s));sy=np.abs(np.fft.rfft(b.astype(float)-b.mean(1,keepdims=True),axis=1)).sum(0);cand=[k for k in np.argsort(-sy[:200])[:4] if k>=6]
    H=24;B=cv2.resize(b.astype(np.uint8),(n,H),interpolation=cv2.INTER_AREA)
    for k in cand:
        L=n/k;a=per/k/h
        if L<7 or not .2<a<8:continue
        c=np.stack([cv2.resize(np.roll(B,-int(i*L),1)[:,:int(L)+1].astype(np.float32),(48,H)) for i in range(k)]).mean(0)      # the mean unit
        sharp=np.abs(c-.5).mean()*2
        for kind in borders.KINDS:
            if kind in('line','fret','cloth','laurel','ivy') and kind!='laurel':continue
            for t in (False,True):
                m=tile(kind,a,H,48,t).astype(np.float32)
                for ph in range(0,48,3):
                    q=np.roll(c,ph,1);i=np.minimum(q,m).sum()/np.maximum(q,m).sum()
                    if i>best[0]:best=(i,('^' if t else '')+kind,a,k,sharp)
    return best
def border(s,im):
    """The rings of ink all round near the edge: (inner radius, rows as text, how well they fit)."""
    U,per=unroll(im,s['w']);R=1-np.arange(len(U))*.0025;cov=U.mean(1);sec=U.reshape(len(U),24,-1);i=0;rows=[];last=None;N=len(U)
    while i<N and R[i]>.42:
        while i<N and cov[i]<.03:i+=1
        if i>=N or R[i]<.45:break
        j=i
        while j<N and cov[j]>=.03:j+=1
        full=sec[i:j].any((0,2)).mean() if j>i else 0;thick=(j-i)*.0025
        if thick<.006:i=j;continue
        if full<.85 or thick>.24 or j>=N:break
        c=U[i:j].mean();rows.append((R[i],R[j-1],c,i,j));i=j
    if not rows:return None
    out=[];fit=1
    for k,(a,b,c,i,j) in enumerate(rows):
        h=(a-b)*50
        if k:out.append(f'. {max(.4,(rows[k-1][1]-a)*50):.1f}')
        if c>.8:out.append(f'line {h:.1f}');continue
        q=row_kind(U[i:j],h,per)
        if q[0]<.45 and c>.5 and h<2.2:out.append(f'line {h:.1f}')
        else:
            fit=min(fit,q[0])
            if q[1] is None:return rows[-1][1],None,0,rows[0][0]
            out.append(f'{q[1]} {h:.1f}:{q[2]:.2f}')
    return rows[-1][1],' '.join(out),fit,rows[0][0]
def guess(s):
    im=raster(s);b=border(s,im);g=s['g'];t=[];w=s['w']/20;note=''
    n=affinity.scale(g,1/w,1/50,origin=(0,0));left=n
    if b:
        r,rows,fit,r0=b;r-=.006
        if rows and fit>=.42:t.append(f'border {r:.3f} = '+(f'@{r0*50:.1f} ')+rows);note=f'{fit:.2f}'
        else:t.append(f'drop r {r:.3f} 3');note='?'
        left=n.difference(Point(0,0).buffer(r,128).symmetric_difference(shapely.box(-3,-3,3,3)))
    P=[p for p in shield_parts.polys(left) if p.area>.0015]
    if P:
        cl=shield_parts.polys(unary_union([p.buffer(.045) for p in P]));x0,y0,x1,y1=unary_union(P).bounds;size=max(x1-x0,y1-y0)
        if len(cl)==1:t.append('whole' if size>1.45 and (len(P)>6 or Point(0,0).distance(unary_union(P))>.15 and len(P)>1) else 'main')
        elif len(P)>40:t.append('whole')
        else:
            G=shield_parts.groups(unary_union(P));G=[q for q in G if q[0].area>shield_parts.SPECK];f=lambda q:max(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])
            t.append('whole' if len(G)>5 or G and max(f(q[0]) for q in G)>1.5 and len(G)>1 else 'main each');note+=f' {len(G)}'
    s.pop('im');s.pop('g')
    return dict(id=s['id'],tags='; '.join(t),note=note,g=g)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool() as p:G=p.map(guess,SH,8)
    pickle.dump({g['id']:g for g in G},open('guess.pkl','wb'))
    import collections;print(collections.Counter('; '.join(x.split()[0]+(' each' if 'each' in x else '') for x in g['tags'].split('; ')) for g in G if g['tags']));print([g['tags'] for g in G if 'border' in g['tags']][:12],sum(not g['tags'] for g in G))
