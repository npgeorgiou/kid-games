"""The reviewed EB2 shields, traced, with homes and tags -> traced.json, which 9_draw.py draws anew."""
import re
from tags import *
HERE=os.path.dirname(os.path.abspath(__file__))
GU=pickle.load(open('guess.pkl','rb'));L=[s['id'] for s in SH if s['q']>=.5 and GU[s['id']]['tags']];FX={}
for w in open(os.path.join(HERE,'review.txt')).read().split('\n\n',1)[1].split():k,c=re.match(r'(\d+)(.*)',w).groups();FX[int(k)]=c
KEEP=L[:1008]+[i for i in L[1008:] if i in FX];HOME={'Sweboz':'Swêboz','Bosporan':'Bosporos','People - African':'african','People - Anatolian':'anatolian','People - Caucasian':'caucasian','People - Celtic':'celtic','People - Galatians':'galatian','People - Germanic':'germanic','People - Hellenistic':'hellenic','People - Iberian':'iberian','People - Illyrian':'illyrian','People - Iranian':'eastern','People - Italic':'italic','People - Thracian':'thracian','People - Officer Thracian':'thracian'}
ORDER=['Makedonia','Epeiros','Koinon Hellenon','Arche Seleukeia','Ptolemaioi','Pergamon','Bosporos','Arverni','Pritanoi','Boii','Belgai','Getai','Pontos','Hayasdan','Swêboz','Lugia','Lusotannan','Arevaci','Carthage','Numidia','Rome','Aedui','Baktria','Pahlava','hellenic','celtic','galatian','thracian','illyrian','eastern','anatolian','caucasian','germanic','iberian','carthaginian','italic','african']
def one(i):
    s=BY[i];c=FX.get(i,'');u=GU[i]['tags'];w=s['w']/20;g=geom(s);raw=c[1:].replace('_',' ') if c[:1]=='=' else None;c='' if raw else c;bits=c.split(';') if c else [];kind=None
    if c=='x':return None
    b=border(s,raster(s)) if 'border' in u or 'drop' in u or any(x[0]=='B' for x in bits) else None
    if bits and bits[0][0]=='B':kind=bits.pop(0)[1:]
    given=None
    if bits and bits[0][0]=='G':
        q,at=bits.pop(0)[1:].replace('_',' ').rsplit('@',1);given=(float(at)/50-borders.strip(q)['T']/50-.006,float(at),q)
    code=bits[0] if bits else '';plain=code[:1]=='n';code=code.lstrip('n')
    n=affinity.scale(g,1/w,1/50,origin=(0,0));P=shield_parts.polys(n);long=s['w']<850;keep=[]
    mid=[p for p in P if max(map(abs,(p.bounds[1],p.bounds[3])))<.19 and max(map(abs,(p.bounds[0],p.bounds[2])))<.66] if long else []
    for p in P:
        x0,y0,x1,y1=p.bounds;cx,cy=(x0+x1)/2,(y0+y1)/2;q=Polygon(p.exterior)
        if math.hypot(cx,cy)<.07 and max(x1,y1)<.36 and q.area>.7*(x1-x0)*(y1-y0) and x1-x0>.2 and y1-y0>.17:continue     # the boss, filled
        if len(mid)<=6 and p in mid:continue                                                                             # its plate
        if long and abs(cx)<.09 and x1-x0<.16 and (y1-y0)*50>2.2*(x1-x0)*w and p.area<.12*(y1-y0):continue               # what is left of the rib
        keep.append(p)
    if code[:1]=='r':keep=[p for p in keep if not(abs(p.bounds[0]+p.bounds[2])<.24 and p.bounds[2]-p.bounds[0]<.2)]
    n=unary_union(keep) if keep else Polygon();t=[];ringed=None
    if kind and b:
        r,_,_,r0=b;U,per=unroll(raster(s),s['w']);cov=U.mean(1);j=[k for k in range(len(U)) if 1-k*.0025>r-.004 and cov[k]>=.03];row=[];k=0
        while k<len(j):
            e=k
            while e+1<len(j) and j[e+1]==j[e]+1:e+=1
            row.append((j[k],j[e]+1));k=e+1
        row=[q for q in row if q[1]-q[0]>2];big=max(range(len(row)),key=lambda q:row[q][1]-row[q][0]);tx=[]
        for q,(x,y) in enumerate(row):
            if q:tx.append(f'. {max(.5,(x-row[q-1][1])*.125):.1f}')
            h=(y-x)*.125;tx.append(f'{"line" if kind=="line" or q!=big else kind} {h:.1f}')
        ringed=(r-.006,(1-row[0][0]*.0025)*50,' '.join(tx))
    elif b and 'border' in u and not plain and not c.startswith('C'):
        m=re.match(r'border ([\d.]+) = @([\d.]+) (.*?)(?:; |$)',u);ringed=(float(m[1]),float(m[2]),m[3])
    if given:ringed=given
    disc=lambda r:Point(0,0).buffer(r,128)
    if code[:1] in('C','c') and code[1:]:R=float(code[1:]);inside=n.intersection(disc(R));inside=unary_union(tidy_disc(shield_parts.polys(inside)))
    else:R=None;inside=n
    if ringed:inside=inside.intersection(disc(ringed[0]))
    if code[:1]=='C' or not c and 'drop' in u or kind=='line' and 0:
        if code[:1]!='C' and b:inside=inside.intersection(disc(b[0]-.006))
        rim=borders_ring(.965,1.4,w)                                                # a clean line for the shield's rim
    else:rim=None
    if code[:1]=='c':inside=n if not ringed else inside
    if code=='-':inside=Polygon()
    draw=affinity.scale(inside,w,50,origin=(0,0));inner=draw
    if ringed:draw=draw.union(ring_of(ringed[2],ringed[1]/50,w));t.append(f'border {ringed[0]:.3f} = @{ringed[1]:.1f} {ringed[2]}')
    elif rim is not None:draw=draw.union(rim);t.append('drop r .9 3')
    how={'m':'main','w':'whole','e':'main each','d':'decoration','r':'main each','C':'main','M':'main','-':''}.get(code[:1])
    if code[:1]=='c':how=f'main {code[1:]}; decoration'
    if code[:1]=='M':how=f'main {code[1:]}; drop'
    if how is None:how=next((x for x in reversed(u.split('; ')) if x in('main','main each','whole')),'')
    if raw:how=raw
    if how and not inside.is_empty:t.append(how)
    draw=unary_union([p for p in shield_parts.polys(draw.buffer(0)) if p.area>.3]) if not draw.is_empty else draw
    if draw.is_empty or draw.area<12:return None
    homes=[];un=[]
    for h,x in s['homes'].items():h=HOME.get(h,h);homes.append(h);un+=[re.sub(r'\s*\(.*','',y).strip() for y in x]
    if any(h not in ORDER for h in homes):raise ValueError(homes)
    k=100;rings_=[[[round(a*k),round(b_*k)] for a,b_ in r.simplify(.07).coords[:-1]] for p in shield_parts.polys(draw) for r in (p.exterior,*p.interiors)]
    line=lambda G:[[[round(a,2),round(b_,2)] for a,b_ in r.coords[:-1]] for p in shield_parts.polys(G) for r in (p.exterior,*p.interiors)]
    return dict(inner=line(inner),ringed=ringed,rim=rim is not None,long=long,id=i,homes=sorted(set(homes),key=ORDER.index),units=list(dict.fromkeys(un)),tags='; '.join(t) or 'whole',rings=[r for r in rings_ if len(r)>2],w=round(2*w,1))
def tidy_disc(P):
    """The figure in the middle without the arcs and crumbs the shading left round it."""
    P=[p for p in P if p.area>.0012]
    if not P:return P
    big=max(P,key=lambda p:p.area);out=[]
    for p in P:
        r=np.hypot(*np.array(p.exterior.coords).T)
        if p is not big and (r.min()>.25 and np.ptp(r)<.12 and max(p.bounds[2]-p.bounds[0],p.bounds[3]-p.bounds[1])>.12 or p.area<.04*big.area and p.distance(big)>.09):continue
        out.append(p)
    return out
def borders_ring(r,t,w):
    a=affinity.scale(Point(0,0).buffer(1,96),w*r,50*r);return a.difference(a.buffer(-t))
def ring_of(text,r,w):
    """The generated border laid along the shield's edge, its outer side at radius r."""
    u=borders.strip(text);T,P=u['T'],u['P'];a=np.linspace(0,2*np.pi,2881);p=np.stack([(w*r-T/2)*np.sin(a),-(50*r-T/2)*np.cos(a)],1);d=np.hypot(*np.diff(p,axis=0).T);l=np.r_[0,np.cumsum(d)];n=max(4,round(l[-1]/(P*T)));st=l[-1]/n
    def lay(c):
        c=np.array(c);s_=(c[:,0]/P*st+off)%l[-1];x=np.interp(s_,l,p[:,0]);y=np.interp(s_,l,p[:,1]);an=np.interp(s_,l,a);nx,ny=np.sin(an)/w,-np.cos(an)/50;q=np.hypot(nx,ny);e=(.5-c[:,1])*T;return np.stack([x+nx/q*e,y+ny/q*e],1)
    out=[]
    if u['plain']:
        for q in shield_parts.polys(u['g']):
            y0,y1=q.bounds[1],q.bounds[3];A=[Polygon([(x,y) for x,y in np.stack([(w*r-T*v)*np.sin(a[:-1:8]),-(50*r-T*v)*np.cos(a[:-1:8])],1)]) for v in (y0,y1)];out.append(A[0].difference(A[1]))
    else:
        for i in range(n):
            off=i*st
            for q in shield_parts.polys(u['g'].segmentize(.12)):
                f=Polygon(lay(q.exterior.coords),[lay(h.coords) for h in q.interiors])
                if f.area<1.4*P*T*T:out.append(f.buffer(.03))
                
    return unary_union(out)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool() as p:X=[x for x in p.map(one,KEEP,8) if x]
    import collections;cnt=collections.Counter();names=set()
    for x in X:
        u=x['units'][0];cnt[u]+=1;x['name']=f'{u} {cnt[u]}'
    print(len(X),sum(len(json.dumps(x['rings'])) for x in X)//len(X),collections.Counter(h for x in X for h in x['homes']))
    json.dump(X,open(os.path.join(HERE,'traced.json'),'w'),ensure_ascii=False,separators=(',',':'))      # for 9_draw.py
