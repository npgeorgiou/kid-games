"""Tests of the finished helmets against the raw originals: python3 check.py [numbers from 1] [-v]     --prove: spoils good helmets on purpose; every test must notice its own kind of damage.
Nothing here uses the builder's rings or fits. Both helmets are measured on their own heads, in shares of that head (half width at the brow; eyes and crown as zero marks), and compared.
FRONT, SIDE, BACK, TOP: width, height, length and outline.  RIM: even, tilted down behind, covers the neck.  PEAK, GUARD: how far out and how steep.  EYES, EARS, MOUTH: free where the original leaves them free.  MASK: straight from the side.
CREST: outline, metal holder.  HEAD: nothing of his head comes through.  JOINED: nothing hovers.  SIMPLE: few faces, flat rings."""
from slices import *
import recognise as recog
from crests import hit
HALF,MOD_HALF=.134,.129                                                          # half widths of both heads at the brow
MODFRONT,MODBACK=.207,-.118
HISFRONT,HISBACK=BP[abs(BP[:,2]-BROW)<.004][:,1].max(),BP[abs(BP[:,2]-BROW)<.004][:,1].min()
LIPS=1.520
EARBOX=(.030,.080),(EYE-.055,EYE-.005)
hand=recog.by_hand
def skin_at(z):return SKA[abs(SKA[:,2]-EYE-z*HALF)<.006]
class Pair:
    """the original and ours, both in head shares: x across, y from the middle of the head forwards, z above the eyes"""
    def __init__(s,n,N=None):
        s.n=n;d=np.load(f'c{n}.npz') if N is None else N;s.P,s.F,s.role,s.pc,s.diag=[d[k] for k in('P','F','role','pc','diag')]
        R=recog.pieces_of(n);e=landmarks(n)[0];s.old=[((p-[0,(MODFRONT+MODBACK)/2,e])/MOD_HALF,f,q) for p,f,q in R['out']];s.new=[((s.P-[0,(HISFRONT+HISBACK)/2,EYE])/HALF,s.F[s.pc==k],int(s.role[s.pc==k][0])) for k in np.unique(s.pc)];s.long=(HISFRONT-HISBACK)/HALF/((MODFRONT-MODBACK)/MOD_HALF)
    def cloud(s,which,roles,k=14):
        L=[dense(p,f,k).reshape(-1,3) for p,f,q in (s.old if which=='old' else s.new) if q in roles and len(f)];S=np.vstack(L) if L else np.zeros((0,3))
        if which=='old':S=S*[1,s.long,1]
        return S
def shape(S,a,b,lo,k=.02):
    """the filled outline in two of the directions, above lo"""
    S=S[S[:,2]>lo];m=np.zeros((260,260),np.uint8);x=((S[:,[a,b]]+2.6)/k).astype(int).clip(0,259);m[x[:,1],x[:,0]]=1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));cs=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];cv2.drawContours(m,cs,-1,1,-1);return m>0
def alike(a,b):
    """how much two outlines share when one may be slid a little"""
    best=0
    for dx in range(-4,5,2):
        for dy in range(-4,5,2):c=np.roll(np.roll(b,dx,1),dy,0);best=max(best,(a&c).sum()/max((a|c).sum(),1))
    return best
def edge_of(P,F,th):
    X=slice_(P,F,th,(HISFRONT+HISBACK)/2);return X[-1]
def our_edge(P,B,ang):
    """our lower edge all round: in each direction the lowest spot, and how far out its lip is"""
    S=dense(P,B,16).reshape(-1,3);v=S[:,:2]-[0,(HISFRONT+HISBACK)/2];a=np.arctan2(abs(v[:,0]),v[:,1]);r=np.hypot(*v.T);E=[]
    for t in ang:
        m=abs(a-t)<.035;z=S[m][:,2];k=z<z.min()+.010;E.append((r[m][k].max(),z.min()))
    return np.array(E)
def tests(n,N=None):
    """[(name, passed, what was measured)]"""
    p=Pair(n,N);T=[];ok=lambda name,good,say='':T.append((name,bool(good),say))
    hide=bool(hand('skin',n));cup=(0,);S0,S1=p.cloud('old',cup),p.cloud('new',cup);A0,A1=p.cloud('old',(0,4)),p.cloud('new',(0,4));P,F,role=p.P,p.F,p.role;B=F[role==0];lo=.35
    n4=[1 for _,_,q in p.old if q==4]
    if not hide:
        w=lambda S:np.array([np.percentile(abs(S[abs(S[:,2]-z)<.06][:,0]),99) if (abs(S[:,2]-z)<.06).sum()>8 else np.nan for z in(.4,.55,.75)]);head=np.array([abs(skin_at(z)[:,0]).max(initial=0)+.016 for z in(.4,.55,.75)])/HALF;d=np.where(w(S1)<head,np.minimum(w(S1)/w(S0),1.05),w(S1)/w(S0));ok('FRONT width',np.nanmax(d)<1.14 and np.nanmin(d)>.86,d.round(2))
        h=S1[:,2].max()/max(S0[:,2].max(),1e-3) if not n4 else np.percentile(A1[:,2],99.9)/np.percentile(A0[:,2],99.9);ok('FRONT height',.90<h<1.17,round(h,2))
        s=alike(shape(S0,0,2,lo),shape(S1,0,2,lo));ok('FRONT outline',s>.80 or n4 and s>.70,round(s,2))
        l=lambda S:np.ptp(S[(S[:,2]>.3)&(S[:,2]<.8)][:,1]);d=l(S1)/l(S0);ok('SIDE length',.86<d<1.12,round(d,2))
        s=alike(shape(A0,1,2,lo),shape(A1,1,2,lo));ok('SIDE outline',s>.765,round(s,2));top=alike(shape(S0,0,1,-9),shape(S1,0,1,-9));ok('TOP outline',top>.75,round(top,2))
    # the rim
    ang=np.radians(np.arange(0,181,6))
    if not hide:
        E=our_edge(P,B,ang);Zb=E[ang>np.radians(150)][:,1];ok('BACK covers the neck',Zb.max()<1.565 and Zb.min()>1.44,Zb.min().round(3));z=E[:,1];j=np.abs(np.diff(z,2));step=(np.abs(np.diff(z))>.035).sum();k=int(np.abs(np.diff(z)).argmax());far=np.abs(np.arange(len(j))-k+.5)>3;calm=j[far] if step else j;ok('RIM even',(j>.022).sum()<=4 and step<=2 and (calm>.014).sum()<=3,(int((j>.022).sum()),int(step),int((calm>.014).sum())))
        f=E[ang<.5];ok('RIM straight over the eyes',np.ptp(f[:,1])<.045 or hand('eye holes',n),np.ptp(f[:,1]).round(3))
        O=[(q_,f) for q_,f,q in p.old if q==0];Po=np.vstack([(q_*MOD_HALF) for q_,f in O]);o=np.cumsum([0]+[len(q_) for q_,_ in O]);Fo=np.vstack([f+a for (_,f),a in zip(O,o)]);eo=np.array([slice_(Po,Fo,t,0.)[-1] for t in ang])/MOD_HALF;en=np.c_[E[:,0],E[:,1]-EYE]/HALF
        ro=np.hypot(eo[:,0]*np.sin(ang),eo[:,0]*np.cos(ang)*p.long);d=en[:,0]/ro;d=d[(ang<1.2)|(ang>2.2)];q=np.percentile(d,(12,88));ok('TOP rim',q[1]<1.32 and d.min()>.80,(d.min().round(2),q[1].round(2)))
        back=eo[ang>2.6][:,0].mean()*p.long,en[ang>2.6][:,0].mean();ok('GUARD sticks out',back[1]>.80*back[0],np.round(back,2));front=eo[ang<.25][:,0].mean()*p.long,en[ang<.25][:,0].mean();ok('PEAK sticks out',.82*front[0]<front[1]<1.22*front[0] or hand('mask',n) or hand('pushed up',n),np.round(front,2))
        ear=eo[(ang>1.35)&(ang<1.75)][:,1];lobe=eo[(ang>2.1)&(ang<2.5)][:,1]
        if ear.min()-lobe.mean()>.62 and not hand('mask',n):
            y,z=np.meshgrid(np.linspace(*EARBOX[0],8),np.linspace(*EARBOX[1],8));o_=np.c_[0*y.ravel()+1e-5,y.ravel(),z.ravel()];c=np.isfinite(hit(P,B,o_,np.tile([1.,1e-5,1e-5],(len(o_),1)))).mean();ok('EARS free',c<.30,round(c,2))
    # the face, seen from straight ahead
    masked=hand('mask',n);q=EYES.reshape(-1,3);c=np.isfinite(hit(P,F[role!=2] if masked else F,q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).mean();ok('EYES free',c<.12,round(c,2))
    if not masked:x=np.linspace(-.03,.03,7);o_=np.c_[x+1e-5,0*x+.10,0*x+LIPS];c=np.isfinite(hit(P,F,o_,np.tile([0,1.,0],(7,1)))).mean();ok('MOUTH free',c<.01,round(c,2))
    if masked:
        M=dense(P,F[role==2],10).reshape(-1,3);zs=np.arange(M[:,2].min()+.01,EYE+.02,.01);f=np.array([M[(abs(M[:,2]-z)<.006)][:,1].max() for z in zs]);r=np.abs(f-np.polyval(np.polyfit(zs,f,1),zs)).max();ok('MASK straight from the side',r<.006,round(r,4));ok('MASK covers the face',M[:,2].min()<(1.60 if masked=='mail' else CHIN+.004),M[:,2].min().round(3))
    if any(q==1 for _,_,q in p.old):ok('CHEEK guards there',(role==1).any());C=dense(P,F[role==1],8).reshape(-1,3) if (role==1).any() else np.zeros((1,3));ok('CHEEK guards end at the chin',C[:,2].min()>CHIN-.055,C[:,2].min().round(3))
    c0,c1=p.cloud('old',(3,)),p.cloud('new',(3,))
    if len(c0) and not hide and np.ptp(c0,0).max()>1.0:fat=lambda m:cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))>0;s,s2=[alike(fat(shape(c0,a,2,-9)),fat(shape(c1,a,2,-9))) if len(c1) else 0 for a in(1,0)];ok('CREST outline',max(s,s2)>.60,(round(s,2),round(s2,2)))
    if n+1 in METAL:ok('CREST metal holder',(role==4).any())
    # his head, joints, simplicity
    sk=SKA[SKA[:,2]>BROW+.012];o_=np.array([0,CY,1.70]);u=sk-o_;r=np.linalg.norm(u,axis=1);d=hit(P,B,np.broadcast_to(o_,u.shape),u/r[:,None]+[1e-5,0,0]);bad=np.nan_to_num(r-d,nan=0);ok('HEAD inside',(bad>.002).mean()<(.10 if hide else .02),(bad>.002).mean().round(3))
    K=np.unique(p.pc);D=[dense(P,F[p.pc==k],24).reshape(-1,3) for k in K];g=[cKDTree(np.vstack([D[j] for j in range(len(K)) if j!=i])).query(D[i])[0].min() for i in range(len(K))] if len(K)>1 else [0];ok('JOINED',max(g)<.012,round(max(g),3))
    if not hide:
        k=len(B);ok('SIMPLE bowl',k<=430,k);e=[(F[p.pc==k]).shape[0] for k in K if (role[p.pc==k][0]>2)];ok('SIMPLE parts',max(e,default=0)<=130,max(e,default=0));ok('EVEN sides',cKDTree(P).query(P[np.unique(B)]*[-1,1,1])[0].max()<1e-4)
    return T
METAL=[2,5,21,28,32,38,46,47,50,79,80,81,84,101,102]                              # read off the originals' paint by eye: crests that sit in a metal holder, knob or rod
SPOILT={'TOP rim':lambda P,r:np.c_[P[:,0]*np.where((P[:,1]>CY)&(P[:,2]<1.74),.62,1.),P[:,1:]],'FRONT width':lambda P,r:P*[1.16,1,1],'FRONT height':lambda P,r:np.c_[P[:,:2],np.where(P[:,2]>BROW,BROW+(P[:,2]-BROW)*.75,P[:,2])],'SIDE length':lambda P,r:np.c_[P[:,0],CY+(P[:,1]-CY)*1.2,P[:,2]],'BACK covers the neck':lambda P,r:np.c_[P[:,:2],np.where(P[:,1]<CY,np.maximum(P[:,2],1.60),P[:,2])],
 'RIM even':lambda P,r:np.c_[P[:,:2],P[:,2]+np.where(P[:,2]<1.70,.022*np.sign(np.sin(np.arange(len(P))*2.4)),0)],'EYES free':lambda P,r:P-[0,0,.06],'HEAD inside':lambda P,r:np.c_[P[:,0]*.86,P[:,1:]],'TOP outline':lambda P,r:np.c_[P[:,0]*np.where(P[:,1]>CY,.62,1.12),P[:,1:]],'PEAK sticks out':lambda P,r:np.c_[P[:,0],np.where(P[:,1]>.12,P[:,1]+.07,P[:,1]),P[:,2]],'GUARD sticks out':lambda P,r:np.c_[P[:,0],np.where(P[:,1]<-.05,-.05,P[:,1]),P[:,2]]}
def prove(L):
    for name,f in SPOILT.items():
        seen=0;of=0
        for n in L:
            d=dict(np.load(f'c{n}.npz'))
            if not dict((a,b) for a,b,_ in tests(n)).get(name):continue
            of+=1;d['P']=f(d['P'],d['role']);seen+=not dict((a,b) for a,b,_ in tests(n,d)).get(name,True)
        print(f'{name:26} noticed {seen} of {of}')
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x[0]!='-'];L=[int(x)-1 for x in a] or [n for n in range(105) if not hand('not made',n)]
    if '--prove' in sys.argv:prove(L if a else [2,6,10,16,24,29,65,80]);sys.exit()
    bad=al=0;by={}
    for n in L:
        try:T=tests(n)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__)[-1];print('BROKEN',n+1,repr(e)[:100],t.filename[-10:],t.lineno);bad+=1;continue
        al+=len(T)
        for name,good,say in T:
            if not good:bad+=1;by.setdefault(name,[]).append(f'{n+1}: {say}')
            elif '-v' in sys.argv:print(n+1,name,say)
    for k,v in by.items():print('FAIL',k,len(v),'|','; '.join(v))
    print(bad,'of',al,'tests failed on',len(L),'helmets')
