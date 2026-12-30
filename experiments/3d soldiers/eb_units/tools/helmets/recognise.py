"""Which pieces of a mod's head are bowl, cheek guard, nose guard, crest, and which are hair or face: by rules, from shape and paint."""
from edge import *
import pickle,mapbox_earcut
from scipy.spatial import cKDTree
from scipy.signal import medfilt
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
import paint
from paint import cross
exec(src[src.index('def clip('):src.index('def islands(')])
WIDE,HIGH=360,HI
_M=None
EDGE_STRAY=2.                                                                     # rows (of 2.7 mm) the edge may stray from what the paint shows
def by_hand(kind,n,all_=False):
    """read off the original by eye, (direction, row): the edge where the model was wrong; a skirt (mail, scales, leather) that hangs below the edge"""
    d=json.load(open(HERE+'/data/lines_by_hand.json'))[kind]
    if all_:return d
    return d.get(str(n)) if isinstance(d,dict) else n in d
def edge_line(n):
    """row of the helmet's lower edge for 0..180 degrees, step 2"""
    global _M
    h=by_hand('edge',n)
    if h:return np.interp(np.arange(WI)*2,*np.array(h,float).T)
    f='lines.json';C=json.load(open(f)) if os.path.exists(f) else {}
    if str(n) not in C:
        if _M is None:_M=pickle.load(open('edge_model.pkl','rb'))
        P,F,U,t=original(n);X=features(unroll(P,F,U,t)[:4]);p=np.nanmean([np.where(h,_M.predict_proba(q.reshape(-1,q.shape[-1]))[:,1].reshape(HI,WI),np.nan) for q,h in X],0);L=np.nan_to_num(np.log(np.clip(p,.02,.98)/(1-np.clip(p,.02,.98))));a=nd.gaussian_filter(np.nan_to_num(p,nan=.5),(1,1.5));ed=np.maximum(np.roll(a,2,0)-np.roll(a,-2,0),0)*6;ed[:4]=ed[-4:]=0;C[str(n)]=path(L,ed).tolist();json.dump(C,open(f,'w'))
    s=np.array(C[str(n)],float);s=nd.grey_opening(nd.grey_closing(s,9,mode='nearest'),9,mode='nearest');s=medfilt(np.pad(s,3,mode='edge'),5)[3:-3];i=26
    while i<WI-1:                                                                     # what hangs down behind the ears and ends again before the back is hair: a neck guard goes on to the back
        if s[i+1]>s[i]+3.5 or s[min(i+3,WI-1)]>s[i]+7:
            j=next((j for j in range(i+3,WI) if s[j]<s[i]+4+.12*(j-i)),None)
            if j is not None:s[i:j+1]=np.interp(np.arange(i,j+1),[i,j],[s[i],s[j]]);i=j;continue
        i+=1
    k=cv2.approxPolyDP(np.c_[np.arange(WI),s].astype(np.float32)[:,None],EDGE_STRAY,False)[:,0];return np.interp(np.arange(WI),*k.T)            # the painted edge wobbles, the helmet's own does not
MU=lambda P:(P-[0,.052,1.663-.735*1.46])/1.46
def place(P):
    """direction (0 face .. 180 back) and row of points"""
    p=MU(P);return np.degrees(np.abs(np.arctan2(p[...,0],p[...,1]-AXIS))),(TOP-p[...,2])/(TOP-BOTTOM)*HI
def samples(P,F,n=10):
    W=np.array([(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)])/n;return np.einsum('ab,tbc->tac',W,P[F])
def region_of(s):
    x=180+np.arange(WI)*2;q=Polygon([(180,-600)]+list(zip(x,s))+[(360,-600)]).buffer(0);r=unary_union([q,affinity.scale(q,-1,1,origin=(180,0))]).buffer(.01);return unary_union([affinity.translate(r,d,0) for d in(-360,0,360)])
def recognise(n,say=False):
    P,F,U,t=original(n);prt=parts(P,F);s=edge_line(n);H,W=t.shape[:2];X=np.arange(WI)*2;out=[];tab=[]
    def look(f):
        S=samples(P,f);uv=samples(np.c_[U,U[:,:1]],f)[...,:2];c=t[np.floor(uv[...,1]*H).astype(int)%H,np.floor(uv[...,0]*W).astype(int)%W];ar=np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1);w=np.repeat((ar/S.shape[1])[:,None],S.shape[1],1);ok=c[...,3]>110;return S[ok],c[ok][:,:3].astype(float),w[ok],w[ok].sum()/max(w.sum(),1e-9),w.sum()
    L=[look(f) for f in prt]
    def measure(k,f,l):
        S,c,w,seen_,ar=l
        if seen_<.03 or not len(S):return None
        th,y=place(S);up=y<np.interp(th,X,s)+1.5;z=S[:,2];r=np.hypot(S[:,0],S[:,1]-.069)
        b=up&(y>np.interp(th,X,s)-28)&(r<.24);cover=len(set(zip((S[b][:,0]>0).tolist(),(th[b]//15).astype(int).tolist())))/24      # how much of the way round it covers in a band above the edge, at head width
        return dict(k=k,f=f,n=len(f),seen=seen_,area=ar,cover=cover,up=float((w*up).sum()/w.sum()),z0=z.min(),z1=z.max(),th0=np.percentile(th,3),th1=np.percentile(th,97),x=abs(S[:,0]).max(),x0=np.percentile(abs(S[:,0]),5),y0=S[:,1].min(),y1=S[:,1].max(),col=np.average(c,axis=0,weights=w),face=float((w*((th<9)&(z<1.60)&(z>1.5))).sum()/w.sum()))
    tab=[m for m in(measure(k,prt[k],l) for k,l in enumerate(L)) if m]
    recognise.measure=lambda f:measure(-1,f,look(f))
    return P,F,U,t,prt,s,L,tab
Z=lambda row:1.46*(TOP-row/HI*(TOP-BOTTOM))+1.663-.735*1.46
def nose(P,F,s):
    """tip of the nose: the foremost point in the middle, below the helmet's edge"""
    S=samples(P,F,14);S=S.reshape(-1,3);m=S[(abs(S[:,0])<.006)&(S[:,2]<min(Z(s[0])-.03,1.65))&(S[:,2]>1.50)];return m[m[:,1].argmax()] if len(m) else None
def box(p):return np.r_[p.min(0),p.max(0)]
def alike(a,b,tol=.012):return abs(a-b).max()<tol
recog_hidden={}
def underside(S):
    """a sheet that runs from the lip inwards and down, or in: the under face of a flare, which nobody sees"""
    r=np.hypot(S[:,0],S[:,1]-.069);z=S[:,2];a,b=np.percentile(z,(25,75));return r[z<=a].mean()<r[z>=b].mean()-.004
def cheeklike(d,b):
    """beside the face, from the edge down to the jaw; not a lock of hair (narrow, much darker than the helmet)"""
    span=d['th1']-d['th0'];return d['up']<.4 and span>=(25 if d['col'].mean()>.45*b['col'].mean() else 40) and d['th1']<126 and d['n']<=30 and d['x0']>.012 and d['th0']>3 and d['z1']>1.58 and d['z0']>1.33
PLAIN=13                                                                         # a helmet with a plain bowl, for the one that is hidden under a hide
def pieces_of(n,under=False):
    """[(points, triangles, role)]: 0 bowl (first) and what continues it, 1 cheek guard, 2 nose guard, 3 crest, 4 ridge of the helmet itself; and what was done, in words"""
    from common import cards,weld
    P,F,U,t,prt,s,L,tab=recognise(n);T={d['k']:d for d in tab};X=np.arange(WI)*2;note=[];s_=s.copy()
    def visible(f):                                                                   # without triangles that the paint hides
        H,W=t.shape[:2];uv=samples(np.c_[U,U[:,:1]],f)[...,:2];a=t[np.floor(uv[...,1]*H).astype(int)%H,np.floor(uv[...,0]*W).astype(int)%W,3]>110;return f[a.mean(1)>.25]
    if (by_hand('skin over a helmet',n) or by_hand('skin',n)) and not under:                                  # the hide alone
        d=max(tab,key=lambda d:d['area']*(d['z1']>1.9)*(d['face']<.02));ears=[e['f'] for e in tab if e is not d and by_hand('skin',n) and e['z0']>1.74];V_=np.vstack([d['f'],*ears]);c_=P[V_].mean(1);e_=json.load(open('marks.json')).get(str(n),dict(eyes=1.65))['eyes'];V_=V_[~((c_[:,1]>.12)&(c_[:,2]<e_+.025)&(abs(c_[:,0])<.085))] if by_hand('skin',n) else V_;p,f=weld(P,visible(V_)[:,::-1]);      # the face under it is not part of it
        return dict(comp=(p,f),line=np.full(61,90.),whole=True,flares=[],stem=None,out=[(p,f,0)],ridge=False,face=F,P=P,s=s,rim=s,note=['hide'],tab=[d],nose=None)
    wide=[d for d in tab if d['cover']>=.75];whole=[d for d in wide if d['z1']>1.8 and d['cover']>=.79 and d['area']>.35 and d['x']>.09 and d['up']>.7 and d['face']<.02 and any(e['face']>max(.015,1.4*d['face']) for e in tab if e is not d)]
    used=set();out=[]
    if under:                                                                         # the helmet below an animal skin: the skin is not looked at
        hide=max(tab,key=lambda d:d['area']*(d['z1']>1.9)*(d['face']<.02));L_=[d for d in tab if d is not hide];tab[:]=L_;wide=[d for d in wide if d is not hide];whole=[]
    if whole:                                                                         # the helmet is a mesh of its own over the head
        b=max(whole,key=lambda d:d['area']);BP_,BF_=P,visible(prt[b['k']]);used|={d['k'] for d in wide if d['k']!=b['k'] and d['z1']<b['z1']+.0};note.append('own mesh')
        S=samples(P,BF_,16);th,y=place(S);low=np.full(WI,np.nan);x=np.round(th/2).astype(int).clip(0,WI-1);
        for i in range(WI):
            m=abs(x-i)<=1
            if m.any():                                                               # down to the first gap: not on to a strap under the chin
                q=np.unique(y[m].round().astype(int));q=q[q>60] if (q>60).any() else q;g=np.where(np.diff(q)>7)[0];low[i]=q[g[0]] if len(g) else np.percentile(y[m],99.5)
        s=np.interp(np.arange(WI),np.where(np.isfinite(low))[0],low[np.isfinite(low)]);s=medfilt(np.pad(s,3,mode='edge'),5)[3:-3]
    else:
        b=max([d for d in wide if d['z1']>1.76] or tab,key=lambda d:d['cover']*10+d['area']);BP_,BF_=P,visible(prt[b['k']])
    used.add(b['k']);own=[]
    from common import isl
    I=isl(BF_);q_=[]                                                                    # islands of the paint that are cheek guards of their own, though they touch the head
    for v in range(I.max()+1):
        f=BF_[I==v];m=recognise.measure(f) if len(f)<=.4*len(BF_) else None
        if m and (cheeklike(m,b) and m['area']>.02 or whole and m['up']<.5 and m['th1']<100 and m['z0']<1.55 and m['z1']-m['z0']>.1 and m['area']>.02):m['own']=True;own.append(m);q_.append(v)
    if q_:BF_=BF_[~np.isin(I,q_)]
    face_=[d['f'] for d in tab if d['face']>.01];face_=np.vstack(face_) if face_ else F
    # cheek guards that belong to the same mesh: the edge dips before the ear and comes back up
    rim=s.copy();dip=None;a,c=8,56
    for i in range(6,50):
        if s[i]-s[max(i-5,0)]>10 and s[i]>s[0]+14:
            j=next((j for j in range(i+4,62) if s[min(j+4,WI-1)]<max(s[i:j+1])-12 and s[j]<max(s[i:j+1])-10),None)
            if j and Z(max(s[i:j+1]))<1.57 and min(s[j:min(j+10,WI)])<s[0]+20:
                i0=max(i-5,0);j1=j
                while j1<WI-1 and s[j1+1]<s[j1]-.4:j1+=1
                rim[i0:j1+1]=np.interp(np.arange(i0,j1+1),[i0,j1],[s[i0],min(s[j1],s[i0]+16)]);dip=(i0,j1)
            break
    if not whole:
        for d in tab:
            if d['k']!=b['k'] and d['th0']>60 and .25<=d['cover']<=.8 and d['up']>=.6 and d['z1']<1.75:
                S=samples(P,d['f'],16)
                if underside(S.reshape(-1,3)):continue
                th,y=place(S);x=np.round(th/2).astype(int).clip(0,WI-1)
                for i in range(WI):
                    m=abs(x-i)<=1
                    if m.sum()>3:rim[i]=min(rim[i],np.percentile(y[m],4)+2)
        s=np.where(rim<s-1,rim,s) if dip is None else s
    if whole and dip is None:s=np.where(s>s_+30,s_+2,s);rim=s.copy()                    # a lining, a face or a strap of the same mesh: the painted edge knows better
    sk=by_hand('skirt',n);bare=s.copy()                                                  # mail, scales or cloth below the edge belong to it, down to their own edge
    if sk:
        k_=np.interp(X,*np.array(sk,float).T);s=np.maximum(s,k_);rim=np.maximum(rim,k_)
    strap=whole and not dip and any(place(P[f].mean(0)[None])[1][0]>np.interp(place(P[f].mean(0)[None])[0][0],X,s)+8 for f in BF_)                # a strap or lining below the edge is not the helmet
    full=region_of(s+(3 if whole else 0));gr=region_of(rim+(3 if whole and not dip else 0))
    if whole and not dip and not strap and not sk:p,f=BP_,BF_
    else:p,f,_=clip(MU(BP_),BF_,U,gr);p=np.asarray(p)*1.46+[0,.052,1.663-.735*1.46]
    # the underside of a brim is not part of the outside; the underside of a step in the wall is
    N_=-np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-12
    zz=p[f][:,:,2].mean(1);dn=(N_[:,2]<-.3)&(zz<1.79);key=np.unique((p*2e3).round().astype(int),axis=0,return_inverse=True)[1].ravel()[f];ed=lambda q:{tuple(sorted((key[i][j],key[i][(j+1)%3]))) for i in q for j in range(3)}
    left=set(np.where(dn)[0].tolist());okk=ed(np.where(~dn)[0]);kp=~dn
    while left:
        cc=[left.pop()]
        for i in cc:
            for j in [j for j in left if ed([i])&ed([j])]:left.discard(j);cc.append(j)
        LL=[x for i in cc for x in ed([i])];rm=[x for x in set(LL) if LL.count(x)==1]
        if rm and np.mean([x in okk for x in rm])>.9 and not whole:kp[cc]=True
    f=f[kp]
    if by_hand('nose',n):                                                              # a nose guard that is part of the helmet's own mesh
        c_=P[BF_].mean(1);k=(abs(P[BF_][:,:,0]).max(1)<.04)&(c_[:,1]>.2)&(P[BF_][:,:,2].min(1)<Z(s[0])-.015)&(c_[:,2]>1.57)
        if k.any():out.append((*weld(P,BF_[k][:,::-1]),2));note.append('nose guard')
    # a stem or spike on the top, thinner than 5 cm, is a piece of its own
    h=None;stem=None;S_=samples(p,f,14).reshape(-1,3);zt=S_[:,2].max()
    for h in np.arange(zt-.012,zt-.30,-.008):
        q=S_[abs(S_[:,2]-h)<.006]
        if len(q) and (np.ptp(q[:,0])>.055 or np.ptp(q[:,1])>.055):break
    if zt-h>.085:
        hi=p[f][:,:,2].max(1)>h+.012;st=hi&(p[f][:,:,2].min(1)>h-.02)&(np.ptp(p[f][:,:,0],axis=1)<.055)
        if st.any():stem=weld(p,f[st][:,::-1]);stem[0][stem[0][:,2]<h+.012,2]-=.025;f=f[~st];note.append('stem')
    # a ridge or comb that stands on the bowl as a thin sheet
    N_=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);ar=np.linalg.norm(N_,axis=1)/2;nx=abs(N_[:,0])/(2*ar+1e-12);cx=abs(p[f][:,:,0]).max(1);rg=(nx>.8)&(cx<.03)&(p[f][:,:,2].min(1)>1.66)
    ridge=f[rg] if ar[rg].sum()>.006 and np.ptp(p[f[rg]][:,:,1])>.13 else None
    rp=None
    if ridge is not None:rp=weld(p,ridge[:,::-1]);f=f[~rg];note.append('ridge')
    tl=by_hand('tail',n)                                                              # the tip of a cap that hangs down behind it: a piece of its own
    if tl:                                                                            # whatever hangs outside another sheet of the cap behind the head
        from common import first_hit
        c_=p[f].mean(1);v=c_[:,:2]-[0,.057];d_=np.hypot(*v.T);k=(c_[:,1]<0)&(c_[:,2]>tl)&(first_hit(p,f,np.c_[0*d_,0*d_+.057,c_[:,2]],np.c_[v/d_[:,None],0*d_])<d_-.012);tail=weld(p,f[k][:,::-1]);f=f[~k]
    out.insert(0,(*weld(p,f[:,::-1]),0))
    if tl:out.append((*tail,4));note.append('tail')
    if sk:
        for d in tab:
            if d['k'] not in used and d['cover']>=.4 and d['th1']>165:
                q,g,_=clip(MU(P),visible(d['f']),U,full);q=np.asarray(q)*1.46+[0,.052,1.663-.735*1.46];used.add(d['k'])
                if len(g):out.append((*weld(q,g[:,::-1]),0));note.append('skirt')
    if dip:
        if whole:full=region_of(np.where(X<78,200,s))                                   # below an eye opening its cheeks go on to the chin
        d_=full.difference(gr);q,g,_=clip(MU(BP_),BF_,U,d_);q=np.asarray(q)*1.46+[0,.052,1.663-.735*1.46]
        for h in(1,-1):
            k=(q[g][:,:,0].mean(1)*h>0) if len(g) else []
            if len(g) and k.any():out.append((*weld(q,g[k][:,::-1]),1))
        note.append('cheeks in the same mesh')
    if stem is not None and len(stem[1]):out.append((*stem,4))
    flares=[];boxes=[];mid=[];BZ=out[0][0][:,2].max();tree=cKDTree(samples(*out[0][:2],8).reshape(-1,3))
    for d in own+tab:
        k=d['k']
        if k in used:continue
        f=d['f'];dark=d['col'].mean();v=box(P[np.unique(f)]);twin=any(alike(v,w) for w in boxes)
        card=d['n']<=24 and d['seen']<.97
        if d['th1']<16 and d['x']<.035 and d['z1']>1.58 and d['z0']>1.5 and dark>70 and d['up']<.5 and d['area']>.002:out.append((*weld(P,f[:,::-1]),2));note.append('nose guard');continue
        if d['z1']<1.55 or d['area']<.0045:continue
        span=d['th1']-d['th0']
        if not (d['th1']<112 and d['y1']>.2 and d['z1']-d['z0']<.1 and d['x']>.1 and d['z1']<1.83) and (d['x']<.07 and d['z1']>1.8 and d['up']>.4 or d['cover']<.3 and d['z1']>BZ+.0 and d['x']<.1 and d['th0']>120 or d['cover']<.3 and d['up']>.8) and not(d['th1']<112 and d['z1']<1.77 and d['y1']>.2):     # stands on the bowl
            if twin:continue
            boxes.append(v);mid.append((f,card,d,v));continue
        if d['th0']>60 and .25<=d['cover']<=.8 and (d['up']>=.6 or d['up']>=.45 and dark>100):                       # behind the ears, painted like the helmet: neck guard
            if twin:continue
            if underside(samples(P,f,12).reshape(-1,3)):note.append('underside');continue
            boxes.append(v);out.append((*weld(P,visible(f)[:,::-1]),0));flares.append((d['th0'],d['th1']));note.append('neck guard');continue
        if d['cover']>=.75 and d['up']>=.8 and d['z1']<1.75:out.append((*weld(P,visible(f)[:,::-1]),0));flares.append((d['th0'],d['th1']));note.append('brim all round');continue
        if d['cover']>=.6 and d['up']>=.95 and d['z1']>1.8:out.append((*weld(P,visible(f)[:,::-1]),0));note.append('upper layer');continue
        if d['th1']<112 and d['y1']>.2 and d['z1']-d['z0']<.1 and d['z0']>1.6 and d['x']>.1:       # a peak over the face
            if twin:continue
            boxes.append(v);
            if d['z0']<Z(rim[2])+.015:out.append((*weld(P,visible(f)[:,::-1]),0));flares.append((d['th0'],d['th1']));note.append('peak')
            else:out.append((*weld(P,visible(f)[:,::-1]),4));note.append('bar')
            continue
        if d['th1']<16 and d['x']<.035 and d['z1']>1.58 and d['z0']>1.5 and dark>70:out.append((*weld(P,f[:,::-1]),2));note.append('nose guard');continue
        if d.get('own') or cheeklike(d,b):
            if twin or d['z1']-d['z0']<.05:continue
            boxes.append(v);p,g=(cards(P,f[:,::-1],U,t) if card else (P,f[:,::-1]));p,g=weld(np.asarray(p),np.asarray(g));x=p[g][:,:,0].mean(1)
            for h in ([x>0,x<=0]):
                if h.any():u,i=np.unique(g[h],return_inverse=True);out.append((p[u],i.reshape(-1,3),1))
            note.append('cheek');continue
        note.append(f"left out {k} ({d['n']})")
    # sheets that lie in one another in the middle are one crest
    g=[]
    for f,card,d,v in sorted(mid,key=lambda m:-m[2]['area']):
        for h in g:
            w=h['v'];lo=np.maximum(v[:3],w[:3]);hi=np.minimum(v[3:],w[3:]);sz=lambda q:np.prod(np.maximum(q[4:6]-q[1:3],.004));ov=np.prod(np.maximum(hi[1:]-lo[1:],0))
            if abs(v[0]+v[3])<.05 and abs(w[0]+w[3])<.05 and v[3]-v[0]<.13 and ov>.55*min(sz(v),sz(w)) and min(sz(v),sz(w))>.3*max(sz(v),sz(w)):h['l'].append((f,card));h['v']=np.r_[np.minimum(v[:3],w[:3]),np.maximum(v[3:],w[3:])];break
        else:g.append(dict(v=v,l=[(f,card)],c=d['col']))
    h_=h
    for h in g:
        Ps=[];Fs=[];o=0
        for f,card in h['l']:
            p,q=cards(P,f[:,::-1],U,t) if card else (P,f[:,::-1])
            if len(q):p=np.asarray(p);Ps.append(p);Fs.append(np.asarray(q)+o);o+=len(p)
        if Ps:
            p,q=weld(np.vstack(Ps),np.vstack(Fs))
            if len(q):
                c=h['c'];e=np.ptp(p,0);far=tree.query(samples(p,q,6).reshape(-1,3))[0];lies=(far<.02).mean();middle=abs(p[:,0].mean())<.012
                like=np.abs(c/c.sum()-b['col']/b['col'].sum()).max()<.06 and np.linalg.norm(c-b['col'])<60 and h['v'][3]-h['v'][0]<.07 and abs(h['v'][0]+h['v'][3])<.04 and h['v'][4]-h['v'][1]>.12        # a sheet in the middle painted like the helmet is part of it
                hairy=c[0]>1.9*c[1] or c.mean()<45 or np.ptp(c)<15 and np.ptp(b['col'])>40 and e.max()>.17                                  # red or black: plumes and feathers are, metal is not
                metal=not hairy and (e.max()<.17 and far.min()<.03 or middle and lies>.37 and e[1]>.15)     # knobs, holders and combs
                out.append((p,q,4 if like or metal or lies>.9 or tree.query(p)[0].max()<.04 and len(p)>12 and not hairy else 3))
    if ridge is not None:                                                             # the comb's painted outline (teeth) cut out of its sheet
        T_=P[BF_];n_=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]);a_=np.linalg.norm(n_,axis=1);k=(abs(n_[:,0])/(a_+1e-12)>.8)&(abs(T_[:,:,0]).max(1)<.03)&(T_[:,:,2].min(1)>1.66)
        if k.any() and not any(v[3]-v[0]<.1 and v[4]-v[1]>.2 for _,_,_,v in mid):
            try:q=cards(P,BF_[k][:,::-1],U,t);q=weld(np.asarray(q[0]),np.asarray(q[1]));rp=q if len(q[1]) and np.ptp(q[0][:,1])>.8*np.ptp(rp[0][:,1]) else rp
            except Exception:pass
    if rp is not None and len(rp[1]):
        z=rp[0][:,2].max()
        if not any(h['v'][5]>z and h['v'][2]<z and h['v'][3]-h['v'][0]<.1 and abs(h['v'][0]+h['v'][3])<.05 and h['v'][4]-h['v'][1]>.2 for h in g):out.append((*rp,4))    # hidden under a crest otherwise
    # layers that lie under another layer of the helmet are never seen: only the outside stays (not where the top curls over, there one part stands before another)
    Z0=[x for x in out if x[2]==0];off=0;PA=np.vstack([x[0] for x in Z0]);FA=[]
    for x in Z0:FA.append(x[1]+off);off+=len(x[0])
    if curls(PA,np.vstack(FA),Z(s[0]))[0] is None:
        c0=np.array([0,.05,1.64]);SS=[samples(x[0],x[1],12)-c0 for x in Z0]
        def bins(S):
            r=np.linalg.norm(S,axis=2);return r,((np.arcsin(np.clip(S[...,2]/r,-1,1))+1.6)/.07).astype(int),((np.arctan2(S[...,0],S[...,1])+3.2)/.09).astype(int)
        R=np.zeros((60,90))
        for S in SS:r,a_,b_=bins(S);np.maximum.at(R,(a_,b_),r)
        HA=0;TA=0;LH=[]
        for x,S in zip(Z0,SS):
            r,a_,b_=bins(S);hid=(r<R[a_,b_]-.014-.10*np.abs(S[...,2]/r)*0).mean(1)>.85;x_=out.index(x) if 0 else [i for i,y in enumerate(out) if y is x][0]
            q=x[0][x[1]];ar_=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);HA+=ar_[hid].sum();TA+=ar_.sum();LH.append((x_,x,hid))
        recog_hidden[n]=HA/TA
        if HA>.2*TA:
            for x_,x,hid in LH:out[x_]=(x[0],x[1][~hid],0)
        out[:]=[x for i,x in enumerate(out) if i==0 or len(x[1])]
    return dict(comp=(BP_,BF_[:,::-1]),line=np.interp(np.arange(0,181,3),X,bare if sk else rim if dip else s_),whole=bool(whole),flares=flares,stem=float(h_) if stem is not None else None,out=out,ridge=rp is not None,face=face_,P=P,s=s,rim=rim,note=note,tab=tab,nose=nose(P,face_,s))
if __name__=='__main__':
    for n in [int(a) for a in sys.argv[1:]] or range(105):
        P,F,U,t,prt,s,L,tab=recognise(n);dr=HE.DROP.get(NAMES[n][1],[])
        print(f'--{n} {NAMES[n][0][:24]} drop{dr} parts{HE.PARTS.get(NAMES[n][1],"")}')
        for d in tab:print('  ',d['k'],'face%.3f'%d['face'],'n%d seen%.2f ar%.3f cov%.2f up%.2f z%.2f-%.2f th%d-%d x%.2f-%.2f y%.2f..%.2f'%(d['n'],d['seen'],d['area'],d['cover'],d['up'],d['z0'],d['z1'],d['th0'],d['th1'],d['x0'],d['x'],d['y0'],d['y1']),d['col'].round().astype(int).tolist())
def curls(P,F,above):
    """the height from which a helmet has to be followed along its own bend: a neck, well narrower than the head, whose top hangs over; or None"""
    N=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);A=np.linalg.norm(N,axis=1)/2;c=P[F].mean(1);o=c-[0,P[:,1].mean(),above];sg=np.sign((N*o).sum());nz=sg*N[:,2]/(2*A+1e-12);k=(nz<-.25)&(c[:,2]>above+.06)
    if A[k].sum()<.0012:return None,0
    z=P[F[k]][:,:,2].min()-.004;W=np.random.default_rng(1).dirichlet((1,1,1),60);S=np.einsum('rk,fkc->frc',W,P[F]).reshape(-1,3);q=S[abs(S[:,2]-z)<.012];y=np.ptp(q[:,1]) if len(q) else 9
    return (z if .1<y<.25 and np.ptp(q[:,0])<.2 and P[:,2].max()-z>.07 else None),A[k].sum()
