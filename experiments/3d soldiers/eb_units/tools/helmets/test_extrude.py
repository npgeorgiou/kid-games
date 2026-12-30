"""What he found wrong, as checks on the helmets of extrude.py: python3 test_extrude.py [numbers from 1]. Prints every FAIL and the count. Never loosen a limit."""
from extrude import *
def open_edges(Q):
    e={}
    for q in Q:
        u=list(dict.fromkeys(q))
        for a,b in zip(u,u[1:]+u[:1]):e[tuple(sorted((a,b)))]=e.get(tuple(sorted((a,b))),0)+1
    return sum(v==1 for v in e.values())
def sharpest(V,Q):
    """the sharpest fold between two neighbouring squares, in degrees"""
    e={};n=[]
    for i,q in enumerate(Q):
        u=list(dict.fromkeys(q));a=V[u];k=np.cross(a[1]-a[0],a[2]-a[0]) if len(u)==3 else np.cross(a[2]-a[0],a[3]-a[1]);l=np.linalg.norm(k);n.append(k/l if l>2e-6 else None)
        for a,b in zip(u,u[1:]+u[:1]):e.setdefault(tuple(sorted((a,b))),[]).append(i)
    return max((np.degrees(np.arccos(np.clip(n[i]@n[j],-1,1))) for i,j in [v for v in e.values() if len(v)==2] if n[i] is not None and n[j] is not None),default=0)
def checks(h):
    H,L=helmet(h);out=[];add=lambda name,ok,v:out.append((name,bool(ok),v));q=EYE_P.reshape(-1,3);every=[(P,tris(q_)) for P,q_,_ in L]
    if 'mask' not in (d:=getattr(H,'d',{})) and 'mail' not in d:add('eyes free from straight ahead',not any(np.isfinite(hit(P,f,q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).any() for P,f in every),0)
    if not hasattr(H,'R0'):return out
    V,Q=L[0][:2];F=tris(Q);add('at most 12 points a ring',all(2*len(r)-2<=12 for r in H.R0),0)
    P,q_=H.cup();add('no folds in the cup',sharpest(*(lambda k:(P[:k],[x for x in q_ if max(x)<k]))(7*max(2,sum(H.T(x)[:,2].mean()<CROWN_ for x in H.R0))))<78,round(sharpest(*(lambda k:(P[:k],[x for x in q_ if max(x)<k]))(7*max(2,sum(H.T(x)[:,2].mean()<CROWN_ for x in H.R0))))))
    K=dense(BP,SK,10);K=K[K[:,2]>EYE+.05];o=np.array([1e-4,CY,1.67]);u=K-o;r=np.linalg.norm(u,axis=1);g=np.nanmax([hit(p,f,np.broadcast_to(o,u.shape),u/r[:,None]) for p,f in every],0)-r;add('his head stays inside',np.nanmin(g)>-1e-3,np.nanmin(g))
    G=[];z=EYE+.06
    for ax,sg in((1,1),(1,-1),(0,1)):p=np.array([[1e-4,CY,z]]);w=np.zeros((1,3));w[0,ax]=sg;G.append(np.nanmax([hit(P,tris(q_),p,w)[0]]+[hit(P2,tris(f),p,w)[0] for P2,f,k in L if k==2])-hit(BP,HEAD_F,p,w)[0])
    if not d.get('face'):G=[g for g in G if np.isfinite(g)] or [0];add('room in front, behind and beside alike',max(G)-min(G)<.05 and max(G)<.067,np.round(G,3).tolist())
    low=min(L[0][0][abs(L[0][0][:,0])<.02][:,2][L[0][0][abs(L[0][0][:,0])<.02][:,1]<0]);m=MARKS[H.n];want=EYE-(m['eyes']-H.low)/(m['eyes']-m['chin'])*(EYE-CHIN);add('back as far down his neck as the original',low<want+.030 or low<DEEPEST+.012,(round(low,3),round(want,3)))
    for P,q_,role in L[1:]:
        if role==1:
            n=len(P)//2;R=P[:n].reshape(-1,4,3);rim=segments(H.V[:7]).reshape(-1,2,3);x=min(np.linalg.norm(np.cross(b-a,p-a))/np.linalg.norm(b-a) for p in R[0] for a,b in rim);add('cheek guard on the edge',x<.006,x)
            c=dense(P[:n],tris(q_[:len(q_)//2]),6);c=c[c[:,2]<R[0,:,2].min()-.003];k=hit(BP,HEAD_F,c*[0,1,1]+[1e-4,0,1e-5],np.tile([1.,0,0],(len(c),1)));add('cheek guard outside his face',np.nanmin(c[:,0]-k)>0,np.nanmin(c[:,0]-k))
            a,b=guard_rows(H);z=on_face(H,np.array([[0,.1,min(a[:,1].min(),b[:,1].min())]]))[0,2];add('cheek guard as far down as the original',abs(R[...,2].min()-z)<.004,(R[...,2].min(),z))
            w=max(np.linalg.norm(np.cross(R[-1,k]-R[1,k],R[1:,k]-R[1,k]),axis=1).max() for k in(0,)) if len(R)>2 else 0;x=R[1:].reshape(-1,3);A=np.c_[x[:,1:],np.ones(len(x))];side=x[:,1]<.12
            if side.sum()>4:e=abs(A[side]@np.linalg.lstsq(A[side],x[side,0],rcond=None)[0]-x[side,0]).max();add('cheek guard flat beside his cheek, no waves',e<.004,e)
        if role==2 and 'mask' not in d and 'mail' not in d:add('nose guard down to his nose',P[:,2].min()<NOSE_BASE+.02,P[:,2].min())
    if 'strips' in d:
        for P,q_,role in L:
            if role==3 and not any(s.get('x') for s in d['strips']):
                add('crest closed',open_edges(q_)==0,open_edges(q_));w=P.reshape(-1,4,3)[:,1:3].reshape(-1,3);o_=np.array([0,CY,1.70]);u=w-o_;r=np.linalg.norm(u,axis=1);i=max(np.nan_to_num(hit(p,tris(f),np.broadcast_to(o_,u.shape)+[1e-5,1e-5,0],u/r[:,None])-r,nan=-1).max() for p,f,k in L if k in(0,4));add('hair outside the metal',i<0,i)
    if d['end']=='flat':z=H.T(H.R0[-1]);c=z-z.mean(0);e=np.linalg.svd(np.vstack([c,c*[-1,1,1]]))[1][-1]/np.sqrt(14);add('tip ends flat',e<.003,e)
    if d.get('smurf') and h!=37:t=H.top0;a=H.T(t)[1];s_=d.pop('smurf');b=H.T(t)[1];d['smurf']=s_;add('tip further forward',a-b>.02,a-b)
    return out
if __name__=='__main__':
    n=bad=0
    for h in [int(x) for x in sys.argv[1:]] or sorted({*FOUND,*HAND,105}):
        try:C=checks(h)
        except Exception as e:C=[("check runs",False,repr(e)[:80])]
        for name,ok,v in C:
            n+=1
            if not ok:bad+=1;print('FAIL',h,name,v)
    print(bad,'of',n,'failed')
