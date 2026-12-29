"""What he found wrong, as checks on the helmets of extrude.py: python3 test_extrude.py [numbers from 1]. Prints every FAIL and the count. Never loosen a limit."""
from extrude import *
def open_edges(Q):
    e={}
    for q in Q:
        u=list(dict.fromkeys(q))
        for a,b in zip(u,u[1:]+u[:1]):e[tuple(sorted((a,b)))]=e.get(tuple(sorted((a,b))),0)+1
    return sum(v==1 for v in e.values())
def checks(h):
    H,L=helmet(h);V,Q=L[0][:2];F=tris(Q);d=H.d;out=[];add=lambda name,ok,v:out.append((name,bool(ok),v))
    add('at most 12 points a ring',all(2*len(r)-2<=12 for r in H.R0),0)
    A=np.vstack(H.R0);B=H.T(A);far=B[:,2]>CROWN_+.10                             # above his head the helmet is the original in every corner, only stretched
    if far.sum()>4:X=np.c_[A[far],np.ones(far.sum())];e=abs(X@np.linalg.lstsq(X,B[far],rcond=None)[0]-B[far]).max();add('tip as the original',e<1e-6,e)
    K=dense(BP,SK,10);K=K[(K[:,2]>EYE+.035)];o=np.array([1e-4,CY,1.67]);u=K-o;r=np.linalg.norm(u,axis=1);g=hit(V,F,np.broadcast_to(o,u.shape),u/r[:,None])-r;add('his head stays inside',np.nanmin(g)>0,np.nanmin(g))
    W,G=[],[]
    for ax,sg in((1,1),(1,-1),(0,1)):                                              # room at the height of his crown's edge
        z=EYE+.06;p=np.array([[1e-4,CY,z]]);w=np.zeros((1,3));w[0,ax]=sg;G.append(np.nanmax([hit(P,tris(f),p,w)[0] for P,f,k in L if k in(0,2)]+[np.nan])-hit(BP,HEAD_F,p,w)[0])
    add('room in front, behind and beside alike',max(G)-min(G)<.045 and max(G)<.06,np.round(G,3).tolist())
    q=EYE_P.reshape(-1,3)
    if 'mask' not in d:
        S=[(P,tris(q_)) for P,q_,_ in L];see=[np.isfinite(hit(P,f,q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).any() for P,f in S];add('eyes free from straight ahead',not any(see),0)
    for P,q_,role in L[1:]:
        if role==1:
            t=P[:3];rim=segments(H.V[:7]).reshape(-1,2,3);x=min(np.linalg.norm(np.cross(b-a,p-a))/np.linalg.norm(b-a) for p in t for a,b in rim);add('cheek guard on the rim',x<.006,x)
            c=dense(P[:len(P)//2],tris(q_[:len(q_)//2]),6);o_=c*[0,1,1]+[1e-4,0,1e-5];k=hit(BP,HEAD_F,o_,np.tile([1.,0,0],(len(c),1)));add('cheek guard outside his face',np.nanmin(c[:,0]-k)>.001,np.nanmin(c[:,0]-k))
            z=P[:len(P)//2].reshape(-1,3,3);s_=np.array([f[0] for f in d['cheek']]);b=np.array([f[1] for f in d['cheek']]);
            for col,name in((2,'back'),):
                e=abs((on_face(H,np.c_[0*b[:,0],b/1000])[1:,1:]-z[1:,col,1:])).max();add('cheek guard as the original from the side, '+name,e<.002,e)
        if role in(3,4):add('crest closed',open_edges(q_)==0,open_edges(q_))
        if role==3:
            n=len(P)//4;P_=P.reshape(n,4,3);top=P_[:,1:3];w=top.reshape(-1,3);o_=np.array([0,CY,1.70]);u=w-o_;r=np.linalg.norm(u,axis=1);m=[(V,F)]+[(p,tris(f)) for p,f,k in L if k==4]
            i=max(np.nan_to_num(hit(p,f,np.broadcast_to(o_,u.shape)+[1e-5,1e-5,0],u/r[:,None])-r,nan=-1).max() for p,f in m);add('hair outside the metal',i<0,i)
    if d['end']=='flat':
        z=H.T(H.R0[-1]);c=z-z.mean(0);e=np.linalg.svd(np.vstack([c,c*[-1,1,1]]))[1][-1]/np.sqrt(14);add('tip ends flat',e<.003,e)
    if 'brim' in d:
        a=np.array(d['brim_at']);w=np.linalg.norm(V[len(H.V):len(H.V)+len(a)]-V[a],axis=1);w0=np.linalg.norm(H.T(np.array(d['brim'],float)/1000)-V[a],axis=1);add('brim further out than the original',(w>=w0-1e-3).all(),np.round(w-w0,3).tolist())
    return out
if __name__=='__main__':
    n=bad=0
    for h in [int(x) for x in sys.argv[1:]] or HAND:
        for name,ok,v in checks(h):
            n+=1
            if not ok:bad+=1;print('FAIL',h,name,v)
    print(bad,'of',n,'failed')
