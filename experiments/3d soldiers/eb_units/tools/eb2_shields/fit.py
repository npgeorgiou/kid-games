"""Moves the marks of a drawing onto the traced shape: every written position, size and angle may shift a little."""
import math,ast,re,json,sys,numpy as np,cv2,os,marks,time,glob
from grab import figure,best
from ink import even,ras,vec,solid,shield_parts,unary_union
from shapely.geometry import box,MultiPoint
HERE=os.path.dirname(os.path.abspath(__file__))
KIND=dict(ci='ppsr-',ri='ppswr',tg='pps---',wh='pps-ws-',mo='ppsak',st='pps-s'[:3]+'-sa',fl='pps-'[:2]+'-ssaw',to='ppswa--',bd='pps--a',bt='pps--a-',sq='ppssa',lz='ppss',ch='pppp---',cl='pppp--',ts='ppsa-w',ss='pppwa-',sp='pps-a-w',wg='pps-a',ta='pppw-',zz='ppp-pw',wa='ppp-pw',sw='ppp-p',ke='ppp-pw',mt='p',tf='ppsa',qf='ppsa',sun='pps-w',tr='ppsa--',tc='ppswa',cb='pppss-',do='s',X='',Y='',Q='',H='',N='',F='',mv='-pp-a',hm='ppsa--',ln='ppssa',swk='pps-a',lk='pps-a-',tu='ppsa',wr='s---s-',A_='ppss-',ry='pp-s-ass-',L_='ppss',M_='ppss',pl='ppsa',hk='ppsa-',wo='ss-p--',rw='---',st_='')
KIND['st']='pp-ssa';KIND['fl']='pp-ssas'
CEN={'ri','tg','ry','bd','st','wh','ci','hm','fl','sun'}
STEP=dict(p=1.0,s=.7,a=6,w=0,r=.6,k=.05);SIG=dict(p=1.8,s=1.0,a=14,r=1.2,k=.1)
class T(ast.NodeTransformer):
    def __init__(s):s.v=[];s.k=[];s.rr=[];s.cen={}
    def slot(s,x,k):s.v.append(float(x));s.k.append(k);return ast.Subscript(ast.Name('P_',ast.Load()),ast.Constant(len(s.v)-1),ast.Load())
    def visit_Call(s,n):
        f=n.func.id;ks=KIND.get(f,'')
        if f in CEN and len(n.args)>1:                                              # things drawn round one middle keep one middle; the shield's own middle stays put
            try:key=tuple(ast.literal_eval(a) for a in n.args[:2])
            except Exception:key=None
            if key==(0,0):ks='--'+ks[2:]
            elif key:
                if key not in s.cen:s.cen[key]=[s.slot(key[0],'p'),s.slot(key[1],'p')]
                n.args[0],n.args[1]=s.cen[key];n.args[2:]=[s.visit(a) if not isinstance(a,ast.Constant) and not isinstance(a,ast.UnaryOp) else (s.slot(ast.literal_eval(a),ks[j+2]) if j+2<len(ks) and ks[j+2] in 'psark' else a) for j,a in enumerate(n.args[2:])];return n
        for i,a in enumerate(n.args):
            if f=='fig':continue
            if isinstance(a,ast.Constant) and isinstance(a.value,str):
                parts=[];C_=[];n0=len(s.v)
                for t in a.value.split():
                    st=t.endswith('*');at=t.startswith('@');q=t.strip('*@').split(',');e=[]
                    for j,b in enumerate(q):e.append(s.slot(b,'p') if j<2 else ast.Constant(float(b)))
                    parts.append((at,st,e));C_.append((at,len(s.v)-2))
                if len(C_)>2 and C_[0][0]:s.rr.append((C_[0][1],C_[1][1]))
                if len(C_)>2 and C_[-1][0]:s.rr.append((C_[-1][1],C_[-2][1]))
                L=[]
                for at,st,e in parts:
                    if L:L.append(ast.Constant(' '))
                    if at:L.append(ast.Constant('@'))
                    for j,b in enumerate(e):
                        if j:L.append(ast.Constant(','))
                        L.append(ast.FormattedValue(b,-1,None))
                    if st:L.append(ast.Constant('*'))
                n.args[i]=ast.JoinedStr(L)
            elif f not in('k','fig') and i<len(ks) and ks[i] in 'psark':
                neg=isinstance(a,ast.UnaryOp) and isinstance(a.operand,ast.Constant)
                if isinstance(a,ast.Constant) or neg:
                    x=-a.operand.value if neg else a.value;n.args[i]=s.slot(x,ks[i])
                else:n.args[i]=s.visit(a)
            else:n.args[i]=s.visit(a)
        return n
def parse(t):
    t0=T();e=ast.fix_missing_locations(t0.visit(ast.parse(t,mode='eval')));return compile(e,'d','eval'),np.array(t0.v),t0.k,t0.rr
K_=3;N_=330;M_=165
def rast(o,fld,im=None):
    im=np.zeros((N_,N_),np.uint8) if im is None else im;g=lambda P:((np.asarray(P)*K_+M_)*16).round().astype(np.int32)
    for q in o:
        if q[0]=='keep':continue
        if q[0]=='p':cv2.fillPoly(im,[g(R) for R in q[1]],1,8,4)
        elif q[0]=='cut':a=rast(q[1],fld);b=rast(q[2],fld);im|=a&(1-b)
        elif q[0]=='and':im|=rast(q[1],fld)&rast(q[2],fld)
        elif q[0]=='field':im|=rast(q[1],fld)&fld
        elif q[0]=='z':cv2.polylines(im,[g(q[1])],False,1,max(1,int(round(q[2]*K_))),8,4)
        else:
            P=g(q[1]);w=np.maximum(1,(q[2]*K_).round()).astype(int)
            if w.min()==w.max():cv2.polylines(im,[P],False,1,int(w[0]),8,4)
            else:
                for i in range(len(P)-1):cv2.line(im,tuple(map(int,P[i])),tuple(map(int,P[i+1])),1,int((w[i]+w[i+1])//2 or 1),8,4)
    return im
def dt(m):return np.minimum(cv2.distanceTransform(1-m,cv2.DIST_L2,3)/K_,5)
def small(g):
    m=ras(g);return (cv2.resize(m.astype(np.float32),(N_,N_),interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)
def keeps(o):return [b for q in o for b in ([(q[1],q[2] if len(q)>2 else None)] if q[0]=='keep' else keeps(q[1]) if q[0]=='field' else [])]
def sal(i):
    """How much each point of the colour picture stands out from what lies around it."""
    from PIL import Image
    im=np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','symbols','originals','eb2',f'{i}.webp')).convert('RGB'));f=300/max(im.shape[:2]);im=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    L=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_RGB2LAB),(0,0),.8);b=cv2.medianBlur(L,41);d=np.linalg.norm(L.astype(np.float32)-b,axis=2);d=np.clip(d/(np.percentile(d,93)+1e-3),0,1)
    o=np.zeros((N_,N_),np.float32);h,w=d.shape;y,x=(N_-h)//2,(N_-w)//2;o[y:y+h,x:x+w]=d;return o
E3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3));E9=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
def fit(t,x,sweeps=5):
    still=t[0]=='!';t=t.lstrip('!');sweeps=0 if still else sweeps
    code,v,kd,rr=parse(t);G=dict(vars(marks));g=even(x['inner']);h=field(x)
    f0=small(h);ev=lambda v:eval(code,G,{'P_':v});o=ev(v);kb=keeps(o)
    for b,_ in kb:g=g.difference(box(*b))
    m=small(g);D=dt(m);n=max(20,m.sum());Sa=sal(x['id']);s0=max(20,rast(o,f0).sum())
    if len(v)==0:return v,1,o,kb,h,0
    def loss(v):
        try:a=rast(ev(v),f0)
        except Exception:return 99
        s=a.sum()
        if s==0:return 99
        d=(v-v0)/sig
        if abs(d).max()>1.4:return 99
        q=cv2.dilate(a,E9)-cv2.dilate(a,E3);R=max(s,s0);ct=(Sa*a).sum()/s-(Sa*q).sum()/max(1,q.sum())
        return .35*((D*a).sum()/R+(np.minimum(dt(a),2.5)*m).sum()/n+((1-m)*a).sum()/R+((1-a)*m).sum()/n)-1.2*ct+.25*abs(math.log(s/s0))+.05*(d*d).mean()*4+sum(.25*abs(math.log(max(.05,math.hypot(v[a]-v[b],v[a+1]-v[b+1]))/math.hypot(v0[a]-v0[b],v0[a+1]-v0[b+1]))) for a,b in rr)/max(1,len(rr))
    v0=v.copy();sig=np.array([SIG[c] for c in kd]);step=np.array([STEP[c] for c in kd]);best=loss(v)
    for w in range(sweeps):
        ch=0
        for i in range(len(v)):
            for sg in(1,-1):
                while True:
                    u=v.copy();u[i]+=sg*step[i];l=loss(u)
                    if l<best-1e-5:best,v,ch=l,u,ch+1
                    else:break
        if ch<len(v)*.3:step=step*.5
    if s0<150:pass
    a=rast(ev(v),f0);A=cv2.dilate(a,np.ones((5,5),np.uint8));B=cv2.dilate(m,np.ones((5,5),np.uint8));return v,min((a&B).sum()/max(1,a.sum()),(m&A).sum()/n),ev(v),kb,h,best
def field(x):
    """The shield inside its border, from the traced ink's outer edge."""
    g=even(x['inner']);h=MultiPoint([q for p in shield_parts.polys(g) for q in p.exterior.coords]).convex_hull;return h.simplify(1.2) if h.geom_type=='Polygon' else box(-1,-1,1,1)
def sides(t):
    """An S or spiral written with side 0: both ways round are tried."""
    if t[0]=='!':return [t]
    e=ast.parse(t,mode='eval');L=[n for n in ast.walk(e) if isinstance(n,ast.Call) and n.func.id in('ss','sp') and len(n.args)>5 and isinstance(n.args[5],ast.Constant) and n.args[5].value==0]
    if not L:return [t]
    out=[]
    for k in range(2**min(3,len(L))):
        for j,n in enumerate(L):n.args[5]=ast.Constant(1 if (k>>j)&1 else -1)
        out.append(ast.unparse(e))
    return out
def job(a):
    i,t=a
    try:
        x=X[i];TS=sides(t)
        if len(TS)>1:t=max(TS,key=lambda q:-fit(q,x,2)[-1])
        from grab import picture;q=picture(i).shape;f=q[1]/q[0]
        if f>1.05:                                                                  # a shield wider than high: written with the width as 100
            from shapely import affinity
            h=affinity.scale(field(x),1/f,1/f,origin=(0,0));o=eval(t.lstrip('!'),vars(marks));g=marks.geom(o,h)
            for b,md in keeps(o):g=g.union(best(i,b,md,even(x['inner']).intersection(box(*b))).intersection(field(x) if md[0] in 'dlrb' and max(b[2]-b[0],b[3]-b[1])>50 else box(-60,-60,60,60)) if md else affinity.scale(solid(vec(ras(even(x['inner']).intersection(box(*b))))),1/f,1/f,origin=(0,0)))
            return i,1.,affinity.scale(g,f,f,origin=(0,0)),[1.],bool(keeps(o)),t
        v,sc,o,kb,h,_=fit(t,x);g=marks.geom(o,h)
        for b,md in kb:g=g.union(best(i,b,md,even(x['inner']).intersection(box(*b))).intersection(field(x) if md[0] in 'dlrb' and max(b[2]-b[0],b[3]-b[1])>50 else box(-60,-60,60,60)) if md else solid(vec(ras(even(x['inner']).intersection(box(*b))))))
        return i,round(float(sc),2),g,[round(float(q),2) for q in v],bool(kb),t
    except Exception as e:import traceback;return i,-1,traceback.format_exc()[-250:],[],0,t
X={x['id']:x for x in json.load(open(os.path.join(HERE,'traced.json')))}
def read(f):return [(int(l.split(' ',1)[0]),l.split(' ',1)[1].strip()) for l in open(f) if l.strip()]
